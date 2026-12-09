import {ArtifactStore,readArtifact,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {validateAssessment} from '../v03/validator.mjs';
import {readComparisonTransport} from '../evaluation/comparison-evidence.mjs';
import {ROOT,requireValue,payloadBytes} from './plan.mjs';
import {controllerRequest,inspectControllerRequest,inspectControllerTransport,controllerValidation,inspectControllerEvidence} from './evidence.mjs';

/** Exactly one transport attempt. Local answers go through the same request/wire
 * checks as future model answers; runLocalV03 is intentionally never used. */
export async function evaluateControllerSource({source,plan,executionMode,transport,directory,roots=[ROOT],monitor,approvalBinding,onEvent}){
 const evidence={request:null,raw_response:null,transport_record:null,validation:null},result={status:'failed',validity:'failed',evidence,assessment:null,scoped_decisions:null,actual_model_calls:0,simulated_model_calls:0,transport_terminal_unknown:false,failure:null,failure_persistence_error:null,persistence_errors:[],observer_errors:[],automatic_retry:false};
 let store,response=null,primary=null,invoked=false;
 try{
  store=new ArtifactStore(directory);requireValue(transport?.kind===(executionMode==='live'?'live_model':'local_simulation'),'Controller transport kind differs');
  const bytes=payloadBytes(source),dataRef=store.writeBytes('controller-input',bytes,'json');
  evidence.request=store.append('controller-request',controllerRequest({source,plan,executionMode,dataRef,approvalBinding}));
  const inspected=inspectControllerRequest({requestRef:evidence.request,source,plan,executionMode,roots});
  requireValue(monitor.gate('before_dispatch'),'Current control blocks controller dispatch','unavailable');
  invoked=true;result.transport_terminal_unknown=true;result[executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
  try{response=await monitor.track(()=>transport.invoke({inputBytes:bytes,input_sha256:sha256(bytes),system:plan.system,outputSchema:plan.outputSchema,signal:monitor.signal,onEvent:async event=>{await onEvent?.(event);monitor.gate('transport_event');}}));}
  catch(error){primary=error;response=error.response??null;}
  // Preserve late bytes even when transport/control failed. No failed bytes are adopted.
  evidence.transport_record=response?.transport_record??null;
  if(evidence.transport_record){
   try{
    const observed=readComparisonTransport(evidence.transport_record,{roots}),wire=observed.record;
    const count=wire.turn_start_dispatch_count;
    const unknown=observed.records.some(r=>r.turn_start_dispatch_count===null)||!Number.isSafeInteger(count)||count<0;
    result[executionMode==='live'?'actual_model_calls':'simulated_model_calls']=unknown?null:count;
    result.transport_terminal_unknown=observed.terminal_unknown||unknown;
   }catch(error){result.transport_terminal_unknown=true;result.transport_observation_error=error.message;}
  }else result.transport_terminal_unknown=true;
  let rawPersistenceError=null;
  if(response?.outputBytes instanceof Uint8Array)try{evidence.raw_response=store.writeBytes('controller-raw-response',response.outputBytes,'bin');}catch(error){rawPersistenceError=error;result.persistence_errors.push({artifact:'controller_raw_response',status:'unavailable',message:error.message});}
  let observerFailure=null;
  if(evidence.raw_response)try{await onEvent?.({type:'raw_preserved',raw_response:evidence.raw_response});}catch(error){
   observerFailure=error instanceof Error?error:new Error(String(error?.message??error));
   result.observer_errors.push({event:'raw_preserved',status:observerFailure.status??'failed',code:observerFailure.code??null,message:observerFailure.message});
  }
  // A late observer failure is preserved separately; it cannot replace an
  // already observed transport failure, and by itself still blocks adoption.
  if(primary)throw primary;
  if(rawPersistenceError)throw rawPersistenceError;
  if(observerFailure)throw observerFailure;
  requireValue(monitor.gate('after_transport'),'Current control blocks controller response','unavailable');
  requireValue(evidence.raw_response&&evidence.transport_record,'Required raw/wire response unavailable','unavailable');
  const wire=inspectControllerTransport({transportRef:evidence.transport_record,rawRef:evidence.raw_response,request:inspected.request,plan,executionMode,roots});
  const assessment=strictParse(readArtifact(evidence.raw_response,{roots})),validated=validateAssessment({...inspected,assessment,approvalBinding:inspected.request.approval_binding});
  evidence.validation=store.append('controller-validation',controllerValidation({requestRef:evidence.request,rawRef:evidence.raw_response,transportRef:evidence.transport_record,inspected,transport:wire,result:validated}));
  requireValue(validated.status==='passed',validated.errors.join(' | '),validated.status);
  const handoff=inspectControllerEvidence({evidence,source,plan,executionMode,roots});requireValue(handoff.status==='passed',handoff.errors?.join(' | ')??'Handoff invalid',handoff.status);
  requireValue(monitor.gate('before_adoption'),'Current control blocks controller adoption','unavailable');
  Object.assign(result,{status:'completed',validity:'passed',assessment:handoff.assessment,scoped_decisions:handoff.scoped_decisions});
 }catch(error){
  result.validity=error.status??'failed';result.error=String(error.message??error);result.assessment=null;result.scoped_decisions=null;
  if(invoked&&!evidence.transport_record)result.transport_terminal_unknown=true;
  if(store)try{result.failure=store.append('controller-failure',{status:result.validity,error:result.error,observer_errors:result.observer_errors,evidence,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,automatic_retry:false});}catch(e){result.failure_persistence_error={status:'unavailable',message:e.message};}
 }
 if(result.transport_terminal_unknown){result.status='unknown';result.original_validity=result.validity;result.validity='unavailable';result.halt_remaining=true;result.halt_reason='Controller transport terminal/count unconfirmed; no automatic continuation';}
 if(monitor.interrupted){result.status=monitor.terminal();result.validity='unavailable';result.assessment=null;result.scoped_decisions=null;result.halt_remaining=true;result.halt_reason='Current control interrupted controller';}
 return result;
}
