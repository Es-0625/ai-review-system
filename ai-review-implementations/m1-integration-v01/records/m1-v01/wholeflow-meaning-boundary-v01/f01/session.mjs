import assert from 'node:assert/strict';
import {mkdirSync,readFileSync} from 'node:fs';
import {dirname,join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {ArtifactStore as F01Store} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/artifacts.mjs';
import {createWorkflow} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/workflow.mjs';
import {validateInput,budgetBlock,directRefs} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {createControlMonitor} from '../../general-m07-candidate-proposal-v02/candidate/evaluation/control-monitor.mjs';
import {createF01TransportAdapter} from '../../wholeflow-transport-proposal-v01/f01-transport.mjs';
import {createF01SemanticValidator} from './meaning-validator.mjs';
import {inspectAttributionPolicy} from '../policy/f01-prompt.mjs';
import {validateBoundReview} from '../policy/request-binding.mjs';
import {strictParse} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
const copy=structuredClone;
import {verifyLocalBundle,buildGenerationRequest} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {verifyWiringSources,PROFILE} from '../../wholeflow-f01-n05-stage-wiring-v01/binding.mjs';
const prompt=readFileSync(new URL('../../wholeflow-f01-stage-contract-v01/prompts/generation.txt',import.meta.url),'utf8');
const schema=JSON.parse(readFileSync(new URL('../../wholeflow-f01-stage-contract-v01/schema/output.json',import.meta.url),'utf8'));

// One persistent F01 state machine. Every actual turn has a fresh transport/meaning
// record directory. Source/meaning data cannot supply these trusted capabilities.
export function createMonitoredF01Session({directory,roots,executionMode,outputSchema,transportFactory,
 runtimeProvider,finalRuntimeProvider,deliverySink,signal,contractVersion,bundle,checkpoint}){
 verifyWiringSources();verifyLocalBundle(bundle);assert.equal(contractVersion,PROFILE.contract_version);
 assert.ok(['simulation','live'].includes(executionMode));
 for(const fn of [transportFactory,runtimeProvider,finalRuntimeProvider,deliverySink])assert.equal(typeof fn,'function');
 assert.deepEqual(outputSchema,schema,'Output schema must match the pinned stage contract');
 directory=resolve(directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(join(directory,'records')),allowed=[...roots,directory];let active=null,sequence=0;
 const workflow=createWorkflow({store:new F01Store(join(directory,'product')),checkpoint,
  model:args=>{assert.ok(active);verifyWiringSources();buildGenerationRequest({inputBytes:args.inputBytes,bundle});return active.monitor.track(()=>active.model({...args,signal:active.monitor.signal}));},
  validator:args=>{assert.ok(active);return active.monitor.track(()=>active.validator({...args,signal:active.monitor.signal}));},
  runtimeProvider:async args=>{
   assert.ok(active);active.phase=args.phase;
   try{await active.monitor.observe(args.phase);return active.boundary(args.phase);}catch(error){active.errors.push(store.append('runtime-error',{phase:args.phase,message:error.message}));return null;}
  },
  deliverySink:async args=>{
   assert.ok(active);active.phase='before_delivery_sink';
   active.assertSync();active.checkPolicy('before_delivery_sink');active.assertSync();return deliverySink({...args,signal:active.monitor.signal});
  }});

 async function process(inputBytes,{context}={}){
  verifyWiringSources();verifyLocalBundle(bundle);
  assert.equal(active,null,'Concurrent F01 turns cannot share one state machine');
  const bytes=Buffer.from(inputBytes),input=JSON.parse(bytes),state=workflow.getState(input.request_id);
  const turnDirectory=join(directory,'turn-'+String(++sequence).padStart(4,'0'));
  mkdirSync(turnDirectory);const turnStore=new ArtifactStore(turnDirectory);
  let current=null,latch=null,lastKey=null,controlKey=null;
  const a={input,phase:'before_call',errors:[],observations:[],monitor:null,model:null,validator:null,assertSync:null,checkPolicy:null,boundary:null};
  function inspect(value){
   const runtime=value?.runtime,sources=[...input.sources,...(value?.control_sources??[])];
   let reason=null;
   if(runtime&&['pause','cancel'].includes(runtime.control)&&directRefs(runtime.control_refs,sources))reason=runtime.control==='cancel'?'user_cancelled':'user_paused';
   else{
    const boundInput={...input,runtime};
    const check=validateInput({inputBytes:jsonBytes(boundInput),runtimeSnapshot:value,state});
    if(check.automatic.status!=='passed')reason='verification_unavailable';
    else if(runtime.control!=='none')reason='verification_unavailable';
    else if(budgetBlock(runtime))reason=budgetBlock(runtime);
    else if(runtime.input_status!=='complete')reason=runtime.input_status==='over_limit'?'input_over_limit':'input_incomplete';
    else if(!runtime.authorization.clarify)reason='authorization_missing';
   }
   return {row:{status:reason?'unavailable':'passed'},reason_code:reason,execution_status:reason==='user_cancelled'?'cancelled':'on_hold'};
  }
  function remember(value,channel){
   const checked=inspect(value),key=JSON.stringify({value,reason:checked.reason_code});
   if(key!==lastKey){lastKey=key;a.observations.push(turnStore.append('runtime-observation',{channel,phase:a.phase,input_sha256:sha256(bytes),snapshot:copy(value),check:checked}));}
   if(checked.row.status!=='passed'&&(!latch||value?.runtime?.control==='cancel'))latch={value:copy(value)};
   if(['user_cancelled','user_paused'].includes(checked.reason_code)){
    const k=JSON.stringify([value.runtime.control,value.runtime.control_refs,value.control_sources]);
    if(k!==controlKey){controlKey=k;
     // The existing core records real source-backed controls; do not synthesize a user command.
     const control=workflow.control(input.request_id,{control:value.runtime.control,refs:value.runtime.control_refs,
      sources:[...input.sources,...(value.control_sources??[])],eventId:input.turn_id+':observed-control:'+a.observations.length});
     control.catch(error=>a.errors.push(turnStore.append('control-error',{message:error.message})));
    }
   }
  }
  function readCurrent(){
   if(current!==null)remember(current,'previous_async_snapshot');
   const found=finalRuntimeProvider({requestId:input.request_id,turnId:input.turn_id,phase:a.phase,state:workflow.getState(input.request_id)});
   if(found?.then){Promise.resolve(found).catch(()=>{});throw new Error('Final runtime reader must be synchronous');}
   current=copy(found??null);remember(current,'synchronous_current_source');
   // An external signal is operational cancellation, not invented source-backed user approval/control.
   if(signal?.aborted)throw Object.assign(new Error('Explicit execution signal interrupted F01'),{code:'CANCELLED'});
   return copy(latch?latch.value:current);
  }
  a.monitor=createControlMonitor({signal,enabled:true,readCurrent,readPriority:readCurrent,
   updateCurrent:phase=>runtimeProvider({requestId:input.request_id,turnId:input.turn_id,phase,state:workflow.getState(input.request_id)}),
   applyUpdate:value=>{current=copy(value??null);remember(current,'asynchronous_current_source');},inspect});
  a.assertSync=()=>{
   const found=a.monitor.snapshot();assert.equal(inspect(found).row.status,'passed','Current F01 runtime blocked');
   assert.equal(a.monitor.signal.aborted,false,'F01 monitor interrupted');return true;
  };
  // Vendor no-new-input reuse bypasses the validator. Guard its accepted evidence
  // before workflow entry as well as the real runtime/delivery boundaries.
  a.checkPolicy=(phase,report=null)=>{
   const accepted=workflow.getState(input.request_id),review=accepted.accepted_review_status;
   const refs=report?.review_evidence??{request_record:review?.ai?.request_record??null,response_record:review?.ai?.response_record??null};
   const check={schema_version:'M1-F01-SESSION-POLICY-CHECK-0.1',phase,input_sha256:sha256(bytes),accepted_revision:accepted.revision,
    policy_ref:null,lock_ref:null,review_evidence:copy(refs),status:'unavailable',error:null,user_final:'not_run',approval_expanded:false};
   try{
    const policy=inspectAttributionPolicy();check.policy_ref=policy.policy_ref;check.lock_ref=policy.lock_ref;
    if(accepted.accepted_output){
     assert.deepEqual(refs,{request_record:review?.ai?.request_record,response_record:review?.ai?.response_record},'Reused report must keep the accepted review references');
     const request=strictParse(readArtifact(refs.request_record,{roots:allowed})),response=strictParse(readArtifact(refs.response_record,{roots:allowed}));
     const bound=validateBoundReview(request,response);
     assert.equal(bound.ai_result,'provisionally_aligned','Accepted F01 meaning must remain provisionally aligned');
     assert.equal(review.ai.status,bound.ai_result);
     assert.deepEqual(review.subject,{request_id:request.input.request_id,turn_id:request.turn_id,input_sha256:request.input_sha256,output_sha256:request.output_sha256});
     assert.equal(request.input.request_id,accepted.request_id);assert.deepEqual(request.output,accepted.accepted_output,'Accepted output differs from exact reviewed bytes');
     for(const source of request.input.sources){
      const known=accepted.source_history.find(value=>value.id===source.id);assert.ok(known,'Reviewed source missing from accepted history');
      assert.deepEqual({...known,lines:source.lines},source,'Reviewed source identity changed');
      for(const line of source.lines)assert.deepEqual(known.lines.find(value=>value.n===line.n),line,'Reviewed source bytes changed');
     }
     if(report){
      assert.equal(report.profile,'model_output');
      for(const key of ['contract_version','request_id','turn_id','base_revision'])assert.equal(report[key],request.input[key],'Reused report identity mismatch');
      for(const key of ['input_sha256','output_sha256'])assert.equal(report[key],request[key],'Reused report subject mismatch');
     }
    }
    check.status='passed';
   }catch(error){check.status='failed';check.error={code:error.code??'F01_SESSION_POLICY_INVALID',message:error.message};throw error;}
   finally{turnStore.append('session-policy-check',check);}
  };
  a.boundary=phase=>{
   const current=a.monitor.snapshot();
   if(inspect(current).row.status!=='passed')return current;
   try{a.checkPolicy(phase);}catch(error){
    // An observed pause/cancel or other current block retains original priority.
    const latest=a.monitor.snapshot();if(inspect(latest).row.status!=='passed')return latest;
    throw error;
   }
   return a.monitor.snapshot();
  };
  const currentAsync=async()=>{await a.monitor.observe(a.phase);return a.assertSync();};
  const factory=role=>async args=>{
   verifyWiringSources();verifyLocalBundle(bundle);a.assertSync();const t=await transportFactory({...args,role,turn_id:input.turn_id,turn_index:sequence,directory:turnDirectory});
   a.assertSync();return {...t,invoke:request=>a.monitor.track(()=>t.invoke({...request,signal:a.monitor.signal}))};
  };
  a.model=createF01TransportAdapter({executionMode,instructions:prompt,outputSchema,transportFactory:factory('f01_generation'),readArtifact,roots:allowed,store:turnStore,assertCurrent:currentAsync});
  a.validator=createF01SemanticValidator({directory:join(turnDirectory,'meaning'),roots:allowed,executionMode,transportFactory:factory('f01_meaning'),assertCurrent:currentAsync,assertCurrentSync:a.assertSync,context,signal:a.monitor.signal,bundle});
  active=a;
  try{
   a.boundary('before_workflow');
   const outcome=await workflow.process(bytes);
   if(outcome.kind==='model_output'||outcome.kind==='reuse'&&outcome.report){
    a.assertSync();a.checkPolicy('before_result_return',outcome.report);a.assertSync();
   }
   const ref=turnStore.append('f01-outcome',outcome),meaning=a.validator.getEvidence();
   const record={schema_version:'M1-MONITORED-F01-TURN-0.2',f01_profile:copy(PROFILE),execution_mode:executionMode,input_sha256:sha256(bytes),
    outcome_ref:ref,meaning_artifact:meaning?.artifact??null,control_observations:a.observations,errors:a.errors,
    generation_calls:outcome.usage?.actual_model_calls??(outcome.artifacts.call?null:0),
    semantic_calls:a.validator.stats.actual_model_calls,semantic_usage:copy(a.validator.stats.usage),
    user_final:'not_run',approval_expanded:false,automatic_retries:0,whole_execution_deadline_ms:null,
    monitor_interrupted:a.monitor.interrupted,monitor_disposed:true,owned_transport_cleanup:'outer_execution_controller_required'};
   a.monitor.dispose();return {outcome,artifact:ref,record,monitor_artifact:turnStore.append('monitored-turn',record)};
  }catch(error){turnStore.append('session-failure',{input_sha256:sha256(bytes),message:error.message,actual_model_calls:null,automatic_retries:0,user_final:'not_run',approval_expanded:false});throw error;}
  finally{a.monitor.dispose();active=null;}
 }
 return {process,getState:workflow.getState,control:workflow.control};
}
