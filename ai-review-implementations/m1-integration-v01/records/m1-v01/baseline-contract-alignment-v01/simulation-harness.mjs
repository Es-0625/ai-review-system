import assert from 'node:assert/strict';
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {ArtifactStore,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {bytes,hash,syntheticFixture} from './synthetic-fixture.mjs';

// Only the transport is authored: the actual turn, bound adapter, controls, checker and renderer execute.
export function setupSimulation({runner,directory,fixture=syntheticFixture(),mutateOutput,semanticRequired=false,transportFailure=false}={}){
 mkdirSync(directory,{recursive:true});const store=new ArtifactStore(join(directory,'external'));
 const authorization=store.append('synthetic-authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:fixture.input.request_id,
  revision:1,next_review:true,mode:'simulation',source:'Explicit independent local simulation; no user approval or live authorization'});
 const control={revision:1,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:authorization,
  observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 let calls=0,meaningCalls=0,captured=null;
 const transportFactory=async()=>({kind:'local_simulation',async invoke(request){
  calls++;captured=request;
  writeFileSync(join(directory,'generation-instructions.txt'),request.system,{flag:'wx'});
  writeFileSync(join(directory,'generation-output-schema.json'),bytes(request.outputSchema),{flag:'wx'});
  writeFileSync(join(directory,'generation-input.raw.json'),request.inputBytes,{flag:'wx'});
  await request.onEvent({type:'turn_started',dispatch_count:1});
  const output=structuredClone(fixture.output);mutateOutput?.(output);
  const outputBytes=bytes(output),wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:transportFailure?'failed':'completed',
   received_input_sha256:request.input_sha256,turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1,output_sha256:hash(outputBytes)};
  const response={outputBytes,received_input_sha256:request.input_sha256,transport:wire.kind,status:wire.status,
   actual_model_calls:0,simulated_model_calls:1,transport_record:store.append('synthetic-wire',wire),usage:null};
  if(transportFailure)throw Object.assign(new Error('Synthetic transport failure with receipt'),{response});
  return response;
 }});
 const semanticProvider=Object.assign(async()=>{meaningCalls++;throw new Error('Semantic model deliberately unavailable in this local test');},
  {stats:{actual_model_calls:0,simulated_model_calls:0,usage:null}});
 const options={inputBytes:bytes(fixture.input),directory:join(directory,'turn-1'),roots:[directory],revision:1,executionMode:'simulation',
  transportFactory,currentProvider:async()=>structuredClone(control),finalCurrentProvider:()=>structuredClone(control),semanticRequired,semanticProvider,
  deliverySink:async args=>store.append('synthetic-delivery',{kind:'evaluation_question_delivery',status:'sent',...args,actual_user_delivery:false})};
 return {fixture,control,options,calls:()=>calls,meaningCalls:()=>meaningCalls,captured:()=>captured,
  run:extra=>runner.runBaselineTurn({...options,...extra}),
  read:ref=>readArtifact(ref,{roots:[directory]}),
  verify(result){
   assert.equal(result.actual_model_calls,0);assert.equal(result.automatic_retries,0);
   assert.equal(result.user_final,'not_run');assert.equal(result.approval_expanded,false);assert.equal(result.f01_evidence_created,false);
   assert.equal(result.semantic_accuracy,'not_evaluated');
  }};
}
