import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {strictParse} from '../wholeflow-baseline-proposal-v02/contracts.mjs';
import {createReceiptBoundModelAdapter} from '../wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs';
import {outputSchema,meaningRequest,validateBaselineMeaning,instructions} from '../d07-meaning-policy-v04/baseline-contract.mjs';
import {POLICY_VERSION} from '../d07-meaning-policy-v04/index.mjs';
export {instructions};
export const policyVersion=POLICY_VERSION;
const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;

export function readBaselineMeaning({artifact,inputRef,outputRef,roots,executionMode}){
 const state=strictParse(readArtifact(artifact,{roots}));assert.equal(state.schema_version,'M1-BASELINE-MEANING-RESULT-0.1');
 assert.equal(state.status,'passed');assert.equal(state.execution_mode,executionMode);assert.equal(state.policy_version,POLICY_VERSION);assert.equal(state.expectations_visible_to_model,false);
 assert.deepEqual(state.input_ref,inputRef);assert.deepEqual(state.output_ref,outputRef);
 const inputBytes=readArtifact(inputRef,{roots}),outputBytes=readArtifact(outputRef,{roots});
 const request=strictParse(readArtifact(state.request_ref,{roots}));assert.deepEqual(request,meaningRequest({inputBytes,outputBytes}));
 const raw=readArtifact(state.raw_ref,{roots}),parsed=strictParse(raw),actual=validateBaselineMeaning({inputBytes,outputBytes,response:parsed});
 const validation=strictParse(readArtifact(state.validation_ref,{roots}));
 assert.deepEqual(validation,{...actual,input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,raw_sha256:state.raw_ref.sha256});
 const bridge=strictParse(readArtifact(state.transport_ref,{roots}));
 assert.equal(bridge.status,'completed');assert.equal(bridge.receipt_bound,true);assert.equal(bridge.input_sha256,state.request_ref.sha256);assert.equal(bridge.output_sha256,state.raw_ref.sha256);
 assert.equal(bridge.actual_model_calls,executionMode==='live'?1:0);assert.equal(bridge.simulated_model_calls,executionMode==='simulation'?1:0);assert.equal(bridge.observed_dispatches,1);
 const wire=strictParse(readArtifact(bridge.transport_record,{roots}));
 assert.equal(wire.status,'completed');assert.equal(wire.kind,executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport');
 assert.equal(wire.received_input_sha256,state.request_ref.sha256);assert.equal(wire.output_sha256,state.raw_ref.sha256);assert.equal(wire.turn_start_dispatch_count,1);
 assert.equal(wire.actual_model_calls,bridge.actual_model_calls);assert.equal(wire.simulated_model_calls,bridge.simulated_model_calls);
 for(const ref of bridge.events)readArtifact(ref,{roots});
 assert.equal(state.actual_model_calls,bridge.actual_model_calls);assert.equal(state.simulated_model_calls,bridge.simulated_model_calls);
 assert.equal(state.semantic_status,actual.semantic_status);assert.equal(state.can_adopt,actual.can_adopt);assert.equal(state.user_final,'not_run');assert.equal(state.approval_expanded,false);assert.equal(state.automatic_retries,0);
 return {result:state,assessment:parsed,validation:actual};
}

// One semantic call per exact pair. Rechecking saved evidence never retries the model.
// Outer controller supplies the existing current-control monitor and owned transport cleanup.
export function createBaselineMeaningProvider({directory,roots,executionMode,transportFactory,assertCurrent,assertCurrentSync,signal}){
 assert.ok(['live','simulation'].includes(executionMode));
 for(const fn of [transportFactory,assertCurrent,assertCurrentSync])assert.equal(typeof fn,'function');
 directory=resolve(directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(directory),allowed=[...roots,directory];let key=null,pending=null;
 const stats={actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0};
 async function perform({inputRef,outputRef,signal:callSignal}){
  const effectiveSignal=callSignal??signal;
  const state={schema_version:'M1-BASELINE-MEANING-RESULT-0.1',execution_mode:executionMode,status:'unavailable',semantic_status:'not_run',can_adopt:false,
   input_ref:inputRef,output_ref:outputRef,policy_version:POLICY_VERSION,expectations_visible_to_model:false,request_ref:null,raw_ref:null,validation_ref:null,transport_ref:null,
   actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0,user_final:'not_run',approval_expanded:false,error:null};
  let response=null;
  const recheck=()=>{readArtifact(inputRef,{roots:allowed});readArtifact(outputRef,{roots:allowed});if(state.request_ref)readArtifact(state.request_ref,{roots:allowed});};
  try{
   const inputBytes=readArtifact(inputRef,{roots:allowed}),outputBytes=readArtifact(outputRef,{roots:allowed});
   state.request_ref=store.writeBytes('meaning-request',jsonBytes(meaningRequest({inputBytes,outputBytes})),'json');
   const adapter=createReceiptBoundModelAdapter({executionMode,instructions,outputSchema,transportFactory,readArtifact,roots:allowed,store,
    assertCurrent:async ctx=>{recheck();return await assertCurrent(ctx);}});
   try{response=await adapter({inputBytes:readArtifact(state.request_ref,{roots:allowed}),signal:effectiveSignal});}
   catch(error){response={outputBytes:error.outputBytes,transport:error.transport,usage:error.usage};throw error;}
   finally{
    if(response?.outputBytes instanceof Uint8Array)state.raw_ref=store.writeBytes('meaning-raw',response.outputBytes,'bin');
    state.actual_model_calls=response?.transport?count(response.transport.actual_model_calls):null;state.simulated_model_calls=response?.transport?count(response.transport.simulated_model_calls):null;
    state.usage={input_tokens:count(response?.usage?.input_tokens),output_tokens:count(response?.usage?.output_tokens),cost:null};
    if(response?.transport?.record_ref)state.transport_ref={record_ref:response.transport.record_ref,sha256:response.transport.record_sha256,bytes:readFileSync(response.transport.record_ref).length};
   }
   let checked;
   try{checked=validateBaselineMeaning({inputBytes,outputBytes,response:strictParse(readArtifact(state.raw_ref,{roots:allowed}))});}
   catch(error){state.status='failed';state.validation_ref=store.append('meaning-validation',{status:'failed',message:error.message,input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,raw_sha256:state.raw_ref.sha256});throw error;}
   state.validation_ref=store.append('meaning-validation',{...checked,input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,raw_sha256:state.raw_ref.sha256});
   recheck();const current=assertCurrentSync();if(current?.then){Promise.resolve(current).catch(()=>{});throw new Error('Final semantic control observation must be synchronous');}assert.equal(current,true);
   for(const ref of [state.raw_ref,state.validation_ref,state.transport_ref])readArtifact(ref,{roots:allowed});
   state.status='passed';state.semantic_status=checked.semantic_status;state.can_adopt=checked.can_adopt;
  }catch(error){state.can_adopt=false;state.error={code:error.code??'BASELINE_MEANING_UNAVAILABLE',message:error.message};}
  Object.assign(stats,{actual_model_calls:state.actual_model_calls,simulated_model_calls:state.simulated_model_calls,usage:structuredClone(state.usage)});
  return {result:structuredClone(state),artifact:store.append('meaning-result',state)};
 }
 const provider=args=>{
  const currentKey=JSON.stringify([args.inputRef,args.outputRef]);
  if(key!==null&&currentKey!==key)return Promise.reject(new Error('Semantic provider is bound to another input/output'));
  if(!pending){key=currentKey;pending=perform(args);}
  return pending.then(saved=>{
   if(saved.result.status==='passed')readBaselineMeaning({artifact:saved.artifact,...args,roots:allowed,executionMode});
   else for(const ref of [saved.artifact,saved.result.request_ref,saved.result.raw_ref,saved.result.validation_ref,saved.result.transport_ref].filter(Boolean))readArtifact(ref,{roots:allowed});
   return structuredClone(saved);
  });
 };
 provider.stats=stats;return provider;
}
