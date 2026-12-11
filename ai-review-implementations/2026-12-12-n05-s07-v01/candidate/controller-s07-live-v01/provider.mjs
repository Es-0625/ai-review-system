import {renderDiagnostics,failureDetails,mergeDiagnostics,requirePassed} from '../v07/diagnostics.mjs';
import {ArtifactStore,sha256} from '../src/artifacts.mjs';
import {buildModelRequest} from '../v07/model-request.mjs';
import {ROOT,requireValue,payloadBytes} from './base-plan.mjs';
import {runDirectory} from './plan.mjs';
import {isOperationalTransport} from '../transport-s07-live-v01/n05.mjs';
import {controllerRequest,inspectControllerRequest,inspectControllerTransport,controllerValidation,inspectControllerEvidence,inspectControllerAccounting,evaluateControllerAssessment,semanticLimit} from './semantic-evidence.mjs';
const errorObservation=error=>({name:error?.name??'Error',code:error?.code??null,status:failureDetails(error).status,message:String(error?.message??error)});

/** Exactly one transport attempt. Local answers go through the same request/wire
 * checks as future model answers; the authored-only workflow is never relabeled. */
export async function evaluateControllerSource({source,plan,executionMode,transport,directory,roots=[ROOT],monitor,onEvent}){
 const evidence={request:null,context:null,raw_response:null,transport_record:null,validation:null},result={status:'failed',validity:'failed',evidence,assessment:null,scoped_decisions:null,relationship_validation:{status:'unavailable',errors:['Not yet validated']},policy_coverage:{status:'unavailable',errors:['Not yet validated']},catalog_gaps:[],semantic_truth:semanticLimit,actual_model_calls:0,simulated_model_calls:0,transport_terminal_unknown:false,usage:null,transport_settlement:null,verification_failure:null,failure:null,failure_persistence_error:null,persistence_errors:[],observer_errors:[],automatic_retry:false,errors:[],diagnostics:[],failure_markdown:null};
 let store,response=null,primary=null,invoked=false;
 try{
  if(executionMode==='live')requireValue(isOperationalTransport(transport),'Live provider requires the currently authorized operational transport','unavailable');
  requireValue(['live','simulation'].includes(executionMode),'Explicit execution mode required');
  store=new ArtifactStore(runDirectory(directory));requireValue(transport?.kind===(executionMode==='live'?'live_model':'local_simulation'),'Controller transport kind differs');
  const body=buildModelRequest(source),bytes=payloadBytes(source),dataRef=store.writeBytes('controller-input',bytes,'json');
  evidence.request=store.append('controller-model-request',body);
  evidence.context=store.append('controller-execution-context',controllerRequest({source,plan,executionMode,dataRef,requestRef:evidence.request}));
  const inspected=inspectControllerRequest({requestRef:evidence.request,contextRef:evidence.context,source,plan,executionMode,roots});
  requireValue(await monitor.gate('before_dispatch'),'Current control blocks controller dispatch','unavailable');
  invoked=true;result.transport_terminal_unknown=true;result[executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
  try{response=await monitor.track(()=>transport.invoke({inputBytes:bytes,input_sha256:sha256(bytes),system:body.system,outputSchema:body.output_schema,signal:monitor.signal,beforeDispatch:()=>monitor.gate('before_actual_dispatch'),finalCheck:()=>monitor.quickCheck(),onEvent:async event=>{await onEvent?.(event);await monitor.gate('transport_event');}}));result.transport_settlement={status:'fulfilled',error:null};}
  catch(error){
   primary=error;response=error?.response??null;
   const settled=error?.operation_outcome??'rejected',original=error?.operation_outcome?error.operation_error:error;
   result.transport_settlement={status:settled,error:settled==='rejected'?errorObservation(original):null};
   if(error?.verification_error)result.verification_failure=errorObservation(error.verification_error);
  }
  result.usage=response?.usage??primary?.usage??null;
  // Preserve late bytes even when transport/control failed. No failed bytes are adopted.
  evidence.transport_record=response?.transport_record??null;
  if(evidence.transport_record){
   try{
    const observed=inspectControllerAccounting({transportRef:evidence.transport_record,executionMode,roots});
    result[executionMode==='live'?'actual_model_calls':'simulated_model_calls']=observed.dispatch_count;
    result.transport_terminal_unknown=observed.terminal_unknown;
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
  requireValue(await monitor.gate('after_transport'),'Current control blocks controller response','unavailable');
  requireValue(evidence.raw_response&&evidence.transport_record,'Required raw/wire response unavailable','unavailable');
  const wire=inspectControllerTransport({transportRef:evidence.transport_record,rawRef:evidence.raw_response,context:inspected.context,plan,executionMode,roots});
  const validated=evaluateControllerAssessment({inspected,rawRef:evidence.raw_response,roots});
  for(const key of ['relationship_validation','policy_coverage','catalog_gaps','semantic_truth','diagnostics','errors'])result[key]=validated[key];
  evidence.validation=store.append('controller-validation',controllerValidation({requestRef:evidence.request,contextRef:evidence.context,rawRef:evidence.raw_response,transportRef:evidence.transport_record,inspected,transport:wire,result:validated}));
  requirePassed(validated);
  const handoff=inspectControllerEvidence({evidence,source,plan,executionMode,roots});requirePassed(handoff,'Handoff invalid');
  requireValue(await monitor.gate('before_adoption'),'Current control blocks controller adoption','unavailable');
  Object.assign(result,{status:'completed',validity:'passed',assessment:handoff.assessment,scoped_decisions:handoff.scoped_decisions,candidates:handoff.candidates,source_checks:handoff.source_checks});
 }catch(error){
  const failure=failureDetails(error,{sourceId:source.source_id});
  result.validity=result.policy_coverage.status==='failed'||result.relationship_validation.status==='failed'?'failed':failure.status;result.error=String(error.message??error);result.errors=[...new Set([...result.errors,...failure.errors])];result.diagnostics=mergeDiagnostics(result.diagnostics,result.policy_coverage.diagnostics,failure.diagnostics);result.assessment=null;result.scoped_decisions=null;
  if(invoked&&!evidence.transport_record)result.transport_terminal_unknown=true;
  if(store)persistSourceFailure({result,store,executionMode,sourceId:source.source_id});
 }
 if(result.transport_terminal_unknown){result.status='unknown';result.original_validity=result.validity;if(result.validity!=='failed')result.validity='unavailable';result.halt_remaining=true;result.halt_reason='Controller transport terminal/count unconfirmed; no automatic continuation';}
 if(monitor.interrupted){result.status=monitor.terminal();if(result.validity!=='failed')result.validity='unavailable';result.assessment=null;result.scoped_decisions=null;result.halt_remaining=true;result.halt_reason='Current control interrupted controller';}
 if(result.status!=='completed'){result.halt_remaining=true;result.halt_reason??='Controller evidence failed or unavailable; remaining slots not_run and no automatic continuation';}
 return result;
}

/** Failure evidence is append-only and private, including failures before the
 * provider is entered. Storage problems never replace the original diagnosis. */
export function persistSourceFailure({result,store,executionMode,sourceId}){
 try{result.failure=store.append('controller-failure',{schema_version:'N05-M07-CONTROLLER-FAILURE-0.7',source_id:sourceId,source_kind:executionMode==='simulation'?'authored_synthetic_simulation':'model_transport',whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',status:result.validity,error:result.error,errors:result.errors??[result.error],diagnostics:result.diagnostics??[],observer_errors:result.observer_errors??[],persistence_errors:result.persistence_errors??[],evidence:result.evidence??null,relationship_validation:result.relationship_validation??null,policy_coverage:result.policy_coverage??null,catalog_gaps:result.catalog_gaps??[],semantic_truth:semanticLimit,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,usage:result.usage??null,transport_settlement:result.transport_settlement??null,verification_failure:result.verification_failure??null,automatic_retry:false});}catch(error){result.failure_persistence_error={status:'unavailable',message:error.message};}
 try{result.failure_markdown=store.writeBytes('controller-failure-diagnostics',renderDiagnostics({status:result.validity,errors:result.errors??[result.error],diagnostics:result.diagnostics??[]}),'md');}catch(error){result.failure_markdown_persistence_error={status:'unavailable',message:error.message};}
}
