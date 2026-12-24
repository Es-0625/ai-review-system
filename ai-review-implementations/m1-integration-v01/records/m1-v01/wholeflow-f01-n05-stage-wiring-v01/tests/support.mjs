import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {syntheticReady,development,jsonBytes,meaningRows,hash} from '../../wholeflow-f01-stage-contract-v01/tests/support.mjs';
import {prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {ArtifactStore,readArtifact,readPath} from '../n05/src/artifacts.mjs';
import {createMonitoredF01Session} from '../session.mjs';
export {syntheticReady,development,jsonBytes,meaningRows,hash,ArtifactStore,readArtifact,readPath};
export const context={slot_id:'SYNTHETIC-WIRING',event_number:1,mandatory_semantics:[{item_id:'LOCAL-ONLY',description:'Authored connection check, not an actual meaning judgment.'}]};
export const bundle=()=>prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});
export function directory(){const root=process.env.F01_WIRING_PROOF_DIR;assert.ok(root);fs.mkdirSync(root,{recursive:true});return fs.mkdtempSync(path.join(root,'case-'));}
export function waiting(){
 const p=syntheticReady(),r={source_id:p.input.sources[0].id,line_start:1,line_end:1};
 p.output.unknowns.unshift({id:'N002',kind:'user_decision',description:'Select the note scene.',status:'open',blocking:true,requirement_stage:'current_result',affects:['use_context'],summary_ids:[],impact:'Scene is needed for this result.',refs:[r],depends_on:[],resolution:{method:'ask_user',detail:'Ask for the note scene.'},resolved_by:[]});
 p.output.completion[1]={...p.output.completion[1],result:'not_met',unknown_ids:['N002']};p.output.completion[3]={...p.output.completion[3],result:'not_met',unknown_ids:['N002']};
 p.output.questions=[{id:'Q001',unknown_ids:['N002'],text:'Choose the note scene.',purpose:'Set the current use context.',prerequisite_ids:[],options:['Meeting notes','Personal notes'],recommendation:null,repeat_reason:null}];
 p.output.decision={status:'clarifying',reason_code:'needs_user_decision',reason:'Ask for the missing scene.',refs:[r],unknown_ids:['N002']};p.output.next_action={type:'ask_user',target_ids:['Q001'],resume_condition:null};return p;
}
export function setup(p=syntheticReady(),config={}){
 const dir=config.directory??directory(),store=new ArtifactStore(path.join(dir,'external'));
 const snapshot={runtime:structuredClone(p.input.runtime),mandatory_limits:false,record_ref:'fixture://wiring-runtime',control_sources:[]};
 let generation=0,meaning=0,delivered=0;const seen=[];
 const stop=kind=>{if(kind==='withdraw'){snapshot.runtime.authorization.clarify=false;return;}
  snapshot.control_sources=[{id:'TEST-CONTROL',kind:'user_message',synthetic:true,locator:'fixture://control',lines:[{n:1,text:kind==='cancel'?'Cancel this request.':'Pause this request.'}]}];
  snapshot.runtime.control=kind;snapshot.runtime.control_refs=[{source_id:'TEST-CONTROL',line_start:1,line_end:1}];};
 const transportFactory=async({role,turn_index})=>({kind:'local_simulation',async invoke(args){
  const {inputBytes,input_sha256,onEvent}=args;role==='f01_generation'?generation++:meaning++;seen.push({role,turn_index,system:args.system,outputSchema:args.outputSchema,input:JSON.parse(inputBytes)});
  await onEvent({type:'turn_started',dispatch_count:1});
  if(config.stopRole===role){stop(config.stopKind??'pause');await onEvent({type:'control_observed'});}
  if(config.failRole===role)throw Object.assign(new Error('Authored no-output transport failure'),{code:'SYNTHETIC_TRANSPORT_FAILURE'});
  let out;
  if(role==='f01_generation')out=config.outputFor?config.outputFor(JSON.parse(inputBytes),generation):p.output;
  else{out=meaningRows(JSON.parse(inputBytes),config.violation??null);if(config.undetermined)out.ai_rows[0].ai_result='undetermined';if(config.mutateMeaning)config.mutateMeaning(out);}
  const outputBytes=jsonBytes(out),wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:'completed',received_input_sha256:input_sha256,output_sha256:hash(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
  if(config.badReceipt&&role==='f01_generation')wire.output_sha256='0'.repeat(64);
  return {outputBytes,received_input_sha256:input_sha256,transport:wire.kind,status:'completed',actual_model_calls:0,simulated_model_calls:1,transport_record:store.append('wire',wire),usage:null};
 }});
 const session=createMonitoredF01Session({directory:path.join(dir,config.name??'session'),roots:[dir],executionMode:'simulation',contractVersion:'F01-CONTRACT-0.4',bundle:bundle(),checkpoint:config.checkpoint,
  outputSchema:JSON.parse(fs.readFileSync(new URL('../../wholeflow-f01-stage-contract-v01/schema/output.json',import.meta.url))),transportFactory,
  runtimeProvider:async()=>structuredClone(snapshot),finalRuntimeProvider:()=>structuredClone(snapshot),
  deliverySink:async args=>{delivered++;const r=store.append('delivery',{status:'sent',request_id:args.requestId,turn_id:args.turnId,questions:args.questions,actual_user_delivery:false});return {kind:'synthetic_test_sink',status:'sent',record_ref:r.record_ref};}});
 const run=async(input=p.input,event_number=1)=>{
  const result=await session.process(jsonBytes(input),{context:{...context,event_number}});
  store.append('local-receipt',{schema_version:'LOCAL-WIRING-RECEIPT-0.1',synthetic_responses:true,actual_model_calls:0,observed_generation:result.record.generation_calls,observed_meaning:result.record.semantic_calls,
   outcome:result.artifact,monitor:result.monitor_artifact,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});return result;
 };return {dir,store,session,snapshot,run,seen,stop,counts:()=>({generation,meaning,delivered})};
}
