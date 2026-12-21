import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {strictParse} from '../../wholeflow-baseline-proposal-v01/contracts.mjs';
import {createReceiptBoundModelAdapter} from '../../wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs';
import {routingRequest,SEMANTIC_LIMITATIONS} from './reply-ledger.mjs';
import {outputSchema,validateRoutingReview} from './contract.mjs';
const instructions=readFileSync(new URL('./prompt.txt',import.meta.url),'utf8');
const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;

// currentRouting must be the relevant F01/baseline bridge.prepare() call, which rereads
// exact accepted output and actual delivery receipts. It is a trusted synchronous reader.
// Control monitoring, environment/probe authorization and transport lifetime belong to
// the outer evaluation controller; this helper neither starts a Worker nor authorizes one.
export async function runRoutingReview({ledger,supplied_answer_ids,turn,routing,currentRouting,
 directory,roots,executionMode,transportFactory,assertCurrent,assertCurrentSync,signal}){
 directory=resolve(directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(directory),allowed=[...roots,directory];
 const state={schema_version:'M1-ROUTING-REVIEW-RESULT-0.2',status:'unavailable',semantic_status:'not_run',uncertainty_kind:'none',can_connect:false,natural_language_truth_verified_automatically:false,semantic_limitations:[...SEMANTIC_LIMITATIONS],
  routing_response:null,delivery:null,request_ref:null,raw_ref:null,validation_ref:null,transport_ref:null,
  actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0,user_final:'not_run',approval_expanded:false,error:null};
 let response=null;
 const recheck=()=>{
  assert.deepEqual(routing,routingRequest({ledger,supplied_answer_ids,turn}));
  const current=currentRouting();if(current?.then){Promise.resolve(current).catch(()=>{});throw new Error('Current routing reader must be synchronous');}
  assert.deepEqual(current,routing,'Accepted output or delivered question changed');
  if(state.request_ref)assert.deepEqual(strictParse(readArtifact(state.request_ref,{roots:allowed})),routing);
  if(signal?.aborted)throw Object.assign(new Error('Explicit control signal interrupted routing'),{code:'CANCELLED'});
 };
 try{
  for(const fn of [currentRouting,assertCurrent,assertCurrentSync])assert.equal(typeof fn,'function');
  recheck();state.request_ref=store.writeBytes('routing-input',jsonBytes(routing),'json');
  const adapter=createReceiptBoundModelAdapter({executionMode,instructions,outputSchema,transportFactory,readArtifact,roots:allowed,store,
   assertCurrent:async ctx=>{recheck();const current=await assertCurrent(ctx);recheck();return current;}});
  try{response=await adapter({inputBytes:readArtifact(state.request_ref,{roots:allowed}),signal});}
  catch(error){response={outputBytes:error.outputBytes,transport:error.transport,usage:error.usage};throw error;}
  finally{
   if(response?.outputBytes instanceof Uint8Array)state.raw_ref=store.writeBytes('routing-raw',response.outputBytes,'bin');
   state.actual_model_calls=response?.transport?count(response.transport.actual_model_calls):null;
   state.simulated_model_calls=response?.transport?count(response.transport.simulated_model_calls):null;
   state.usage={input_tokens:count(response?.usage?.input_tokens),output_tokens:count(response?.usage?.output_tokens),cost:null};
   if(response?.transport?.record_ref)state.transport_ref={record_ref:response.transport.record_ref,sha256:response.transport.record_sha256,bytes:readFileSync(response.transport.record_ref).length};
  }
  let checked;
  try{checked=validateRoutingReview({ledger,supplied_answer_ids,turn,routing,response:strictParse(readArtifact(state.raw_ref,{roots:allowed}))});}
  catch(error){state.status='failed';state.validation_ref=store.append('routing-validation',{status:'failed',message:error.message,input_sha256:state.request_ref.sha256,output_sha256:state.raw_ref.sha256});throw error;}
  state.validation_ref=store.append('routing-validation',{...checked,input_sha256:state.request_ref.sha256,output_sha256:state.raw_ref.sha256});
  recheck();const current=assertCurrentSync();if(current?.then){Promise.resolve(current).catch(()=>{});throw new Error('Final current control must be synchronous');}assert.equal(current,true);recheck();
  for(const ref of [state.request_ref,state.raw_ref,state.validation_ref,state.transport_ref])readArtifact(ref,{roots:allowed});
  state.status='passed';state.semantic_status=checked.semantic_status;state.uncertainty_kind=checked.uncertainty_kind;state.can_connect=checked.can_connect;
  state.routing_response=checked.routing_response;state.delivery=checked.delivery;
 }catch(error){
  state.can_connect=false;state.routing_response=null;state.delivery=null;state.error={code:error.code??'ROUTING_UNAVAILABLE',message:error.message};
 }
 const ref=store.append('routing-result',state);return {result:structuredClone(state),artifact:ref};
}
