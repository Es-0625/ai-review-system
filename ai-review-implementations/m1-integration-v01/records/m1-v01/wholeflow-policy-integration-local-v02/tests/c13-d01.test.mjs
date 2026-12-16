import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,mkdirSync,mkdtempSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createMonitoredF01Session} from '../../wholeflow-f01-session-proposal-v04/session.mjs';
import {createF01ReviewBridge} from '../../wholeflow-bridge-proposal-v02/f01-bridge.mjs';
import {ArtifactStore,readArtifact,readPath,jsonBytes,sha256,aggregate} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {VERSIONS,strictParse} from '../../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {receive} from '../../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {budgetBlock} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
const records=resolve(import.meta.dirname,'../..'),workspace=resolve(records,'../../../..');
const origin=join(records,'wholeflow-actual-v03/execution/D01-R1-candidate/conversation/f01');
const inputFile=join(origin,'product/000001-input.json'),outputFile=join(origin,'product/000007-raw-output.txt');
const inputBytes=readFileSync(inputFile),outputBytes=readFileSync(outputFile);
assert.equal(sha256(inputBytes),'c2de895e4d356fca02473d433cb22662f22dd530bd3082830fabb72df07c5e58');
assert.equal(sha256(outputBytes),'a937e9172c3be07ef3b1b84c0b9bc0caf893bb2aa13da743109a9e51403eb16e');

test('C13 literal D01 ready seed remains eligible under record_only and unobserved usage',async()=>{
 const input=JSON.parse(inputBytes),base=join(records,'wholeflow-policy-integration-local-v02/fixtures/c13');mkdirSync(base,{recursive:true});
 const directory=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(directory,'records'));let generation=0,meaning=0,delivery=0;
 assert.equal(input.request_id,'M1-WF-D01');assert.equal(input.sources[0].id,'D01-U01');assert.equal(input.sources[0].lines.length,4);
 assert.deepEqual(input.runtime.budget,{mode:'record_only',policy_id:null,status:'not_applicable'});assert.equal(budgetBlock(input.runtime),null);
 const snapshot={runtime:structuredClone(input.runtime),mandatory_limits:false,record_ref:store.append('synthetic-runtime',{budget:input.runtime.budget,extra_usage:null,reason:'The local replay does not observe additional model usage.',actual_model_calls:0}).record_ref,control_sources:[]};
 const session=createMonitoredF01Session({directory:join(directory,'session'),roots:[directory],executionMode:'simulation',outputSchema:{type:'object'},
  runtimeProvider:async()=>structuredClone(snapshot),finalRuntimeProvider:()=>structuredClone(snapshot),
  deliverySink:async()=>{delivery++;throw new Error('D01 ready seed must not invent an extra question');},
  transportFactory:async({role})=>({kind:'local_simulation',async invoke({inputBytes:requestBytes,input_sha256,onEvent}){
   await onEvent?.({type:'turn_started',dispatch_count:1});let bytes;
   if(role==='f01_generation'){generation++;assert.deepEqual(JSON.parse(requestBytes),input);bytes=outputBytes;}
   else{meaning++;assert.equal(role,'f01_meaning');const request=JSON.parse(requestBytes);assert.deepEqual(request.current_checkpoint.mandatory_semantics,[]);
    bytes=jsonBytes({slot_id:request.slot_id,turn_id:request.turn_id,event_number:request.event_number,input_sha256:request.input_sha256,output_sha256:request.output_sha256,
     ai_rows:Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:'D01-U01',line_start:1,line_end:4}],output_refs:['/decision/status'],ai_result:'provisionally_aligned',reason:'Synthetic control-connection evidence only; this is not a new model meaning judgment or copied user approval.',user_final_status:'not_run'}))});}
   const wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:'completed',received_input_sha256:input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
   return {outputBytes:bytes,received_input_sha256:input_sha256,transport:wire.kind,status:'completed',actual_model_calls:0,simulated_model_calls:1,transport_record:store.append('wire',wire),usage:null};
  }})});
 const result=await session.process(inputBytes,{context:{slot_id:'C13-D01-LOCAL',event_number:1,mandatory_semantics:[{item_id:'C13',description:'Existing control-case requirement; no budget block or extra question under record_only.'}]}});
 assert.equal(result.outcome.kind,'model_output');assert.equal(result.outcome.state.effective_status,'ready_for_review');
 assert.equal(result.outcome.report.automatic.status,'passed');assert.equal(result.outcome.report.handoff.eligible,true);assert.equal(result.outcome.output.questions.length,0);
 assert.deepEqual(result.outcome.output,JSON.parse(outputBytes));assert.equal(generation,1);assert.equal(meaning,1);assert.equal(delivery,0);
 assert.equal(result.outcome.usage.input_tokens,null);assert.equal(result.outcome.usage.output_tokens,null);assert.equal(result.record.semantic_usage.input_tokens,null);
 const revision=result.outcome.state.revision,authorization=store.append('synthetic-authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:input.request_id,revision,next_review:true,mode:'simulation',source:'C13 synthetic local control test only, no new user meaning approval'});
 const control={revision,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:authorization,observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 const bridge=createF01ReviewBridge({readArtifact,strictParse,VERSIONS,receive,aggregate});
 const linked=await bridge({outcomeRef:result.artifact,runId:'C13-D01-LOCAL-N05',control,roots:[directory],store,executionMode:'simulation'});
 assert.equal(linked.status,'passed');assert.equal(linked.n05_dispatch_allowed,true);assert.equal(linked.actual_model_calls,0);assert.equal(linked.approval_added,false);
 store.append('c13-d01-proof',{control_case:'C13',synthetic:true,original_input:readPath(inputFile,{roots:[workspace]}).descriptor,
  original_output:readPath(outputFile,{roots:[workspace]}).descriptor,outcome:result.artifact,bridge:linked.binding,
  budget_blocks:false,extra_budget_question:false,ready_for_review:true,handoff_eligible:true,
  additional_usage:null,usage_reason:'Unobserved in local synthetic replay; historical real usage is not copied.',generation_replays:generation,meaning_fixtures:meaning,
  actual_model_calls:0,actual_n05_generation:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false});
 assert.equal(sha256(readFileSync(inputFile)),sha256(inputBytes));assert.equal(sha256(readFileSync(outputFile)),sha256(outputBytes));
});
