import {existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readPath,readArtifact} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectEnvironmentBundle} from '../evaluation/environment.mjs';
import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport-s06-live-v01/runtime.mjs';
import {redactDiagnosticText} from '../transport/codex.mjs';
import {ROOT,loadControllerPlan,requireValue,instructionsFor,payloadBytes} from './base-plan.mjs';
import {inspectCurrentEnvironmentProof} from './component-proof.mjs';
import {inspectLive18LocalProof as inspectProbeLocalProof} from './local-proof.mjs';
import {failureDetails,mergeDiagnostics} from '../v06/diagnostics.mjs';
import {inspectObservedProbe} from '../controller-v05/observed-probe.mjs';
/** No injection, authority creation or retry. The installed runtime's probeOnly
 * contract permits ephemeral thread/start but forbids inference turn/start. */
export async function probeControllerEnvironment(options={}){
 requireValue(typeof options.directory==='string'&&options.directory.trim(),'Explicit probe directory required');
 const directory=resolve(options.directory),result={schema_version:'N05-M07-CONTROLLER-PROBE-0.6',status:'unavailable',actual_model_calls:0,spawn_count:0,live_evaluation_authorized:false,environmentEvidenceRef:null,artifact:null,checks:[],error:null,errors:[],diagnostics:[],persistence_errors:[],automatic_retry:false};
 let store;try{store=new ArtifactStore(join(directory,'environment-records'));}catch(error){result.persistence_errors.push({artifact:'environment_store',message:redactDiagnosticText(error.message)});return result;}
 let before=null,plan=null,response=null,runtimeObservation=null,failure=null,attempted=false;const observations={};
 const preserve=(name,operation)=>{try{return operation();}catch(error){const message=redactDiagnosticText(error.message??String(error));result.persistence_errors.push({artifact:name,status:'unavailable',message});result.persistence_error??=message;return null;}};
 const noteFailure=error=>{failure??=error;const detail=failureDetails(error);result.error??=redactDiagnosticText(error.message??String(error));result.errors=[...new Set([...result.errors,...detail.errors.map(message=>redactDiagnosticText(message))])];result.diagnostics=mergeDiagnostics(result.diagnostics,detail.diagnostics);if(detail.status==='failed')result.status='failed';};
 const currentRequest=()=>{const request=readPath(options.requestRef?.record_ref,{roots:[ROOT]});requireValue(options.requestRef&&equal(options.requestRef,request.descriptor)&&readArtifact(options.requestRef,{roots:[ROOT]}).equals(request.bytes),'Probe must bind the exact current no-inference user request','unavailable');return request;};
 const recheck=()=>{requireValue(!options.signal?.aborted,'Probe cancelled before readiness publication','unavailable');requireValue(candidateSnapshot().sha256===before,'Controller code changed during environment observation','unavailable');requireValue(loadControllerPlan(plan.directory).plan_sha256===plan.plan_sha256,'Controller plan changed during environment observation','unavailable');currentRequest();inspectProbeLocalProof(options.localCheckRef,before,[ROOT]);};
 try{
  requireValue(Object.keys(options).every(k=>['directory','planDirectory','localCheckRef','requestRef','probeOnly','signal','beforeDispatch','finalCheck','operationalCapability'].includes(k)),'Unsupported probe option; runner/live authorization injection forbidden');
  requireValue(options.probeOnly===true,'Explicit probeOnly true required','unavailable');
  before=candidateSnapshot().sha256;plan=loadControllerPlan(options.planDirectory);currentRequest();
  const local=inspectProbeLocalProof(options.localCheckRef,before,[ROOT]);
  observations.control=store.append('control-proof',{schema_version:'N05-CONTROL-CHECK-0.1',candidate_sha256:before,raw_test_record:local.proof.raw_test_record});
  requireValue(!options.signal?.aborted,'Probe cancelled before runtime access','unavailable');
  attempted=true;result.actual_model_calls=null;result.spawn_count=null;
  response=await runIsolatedAppServer({runtimeSelection:INSTALLED_RUNTIME,probeOnly:true,inputBytes:payloadBytes(plan.sources[0]),instructions:instructionsFor(plan),artifactDirectory:join(directory,'environment-transport'),workingDirectory:directory,signal:options.signal,liveAuthorized:true,beforeDispatch:options.beforeDispatch,finalCheck:options.finalCheck,operationalCapability:options.operationalCapability});
  runtimeObservation=response.runtimeObservation;recheck();
 }catch(error){noteFailure(error);response=error.response??response;runtimeObservation=error.runtimeObservation??runtimeObservation;}
 const transport=response?.transport??failure?.record??null,transportDirectory=join(directory,'environment-transport');
 if(transport){result.actual_model_calls=Number.isSafeInteger(transport.turn_start_dispatch_count)&&transport.turn_start_dispatch_count>=0?transport.turn_start_dispatch_count:null;result.spawn_count=Number.isSafeInteger(transport.spawn_count)&&transport.spawn_count>=0?transport.spawn_count:null;}
 // Independent preservation retains the primary failure and every available
 // observation even if another artifact cannot be stored or reread.
 if(transport)observations.transport=preserve('transport',()=>transport.record_ref&&existsSync(transport.record_ref)?readPath(transport.record_ref,{roots:[ROOT,directory]}).descriptor:store.append('unavailable-transport',transport));
 if(runtimeObservation)observations.runtime=preserve('runtime',()=>runtimeObservation.record_ref&&existsSync(runtimeObservation.record_ref)?readPath(runtimeObservation.record_ref,{roots:[ROOT,directory]}).descriptor:store.append('unavailable-runtime',runtimeObservation));
 for(const [key,name] of Object.entries({thread_params:'thread-params.json',instructions:'instructions.txt',staged_input:'input.raw.json',sent_messages:'stdin.raw.jsonl',diagnostics:'stderr.raw.txt'}))if(existsSync(join(transportDirectory,name)))observations[key]=preserve(key,()=>readPath(join(transportDirectory,name),{roots:[ROOT,directory]}).descriptor);
 let observed=inspectObservedProbe({observations,roots:[ROOT,directory],returnedTransport:transport,returnedRuntime:runtimeObservation});
 if(transport){result.actual_model_calls=observed.actual_model_calls;result.spawn_count=observed.spawn_count;}result.accounting_evidence=observed.accounting_evidence;
 let after=preserve('final_code_snapshot',()=>candidateSnapshot().sha256);
 if(!failure&&attempted)try{recheck();}catch(error){noteFailure(error);}
 const saveProbe=()=>preserve('probe',()=>store.append('environment-probe',{kind:'current_environment_probe',status:result.status==='failed'||observed.status==='failed'?'failed':failure||result.persistence_errors.length||observed.status!=='passed'?'unavailable':'passed',candidate_sha256:before,candidate_sha256_after:after,source_unchanged:before===after,plan_sha256:plan?.plan_sha256??null,request:options.requestRef??null,local_check:options.localCheckRef??null,evaluation_model_calls:result.actual_model_calls,spawn_count:result.spawn_count,accounting_evidence:result.accounting_evidence,attempted,transport_ref:observations.transport?.record_ref??null,error:result.error,errors:result.errors,diagnostics:result.diagnostics,automatic_retry:false}));
 observations.probe=saveProbe();
 const environment={schema_version:'N05-ENVIRONMENT-0.2',source_kind:'actual_local_probe',readiness_scope:'pre_inference_only',staged_input_scope:'local_payload_integrity_only_no_model_transmission',directory,plan_sha256:plan?.plan_sha256??null,candidate_sha256:before,runtime_selection:INSTALLED_RUNTIME,observations,live_evaluation_authorized:false};
 result.checks=inspectEnvironmentBundle({environment,runDirectory:directory,planHash:plan?.plan_sha256??null,codeHash:before,roots:[ROOT,directory]});
 result.checks=result.checks.map(check=>check.id==='ENV_PROBE'&&check.status==='failed'&&observed.status!=='failed'?{...check,status:'unavailable',original_status:check.status,observation_status:'independent_observations_do_not_establish_a_contradiction'}:check);
 result.checks.push(...observed.checks);
 const invalidRawCounts=[transport?.spawn_count,transport?.turn_start_dispatch_count].some(n=>n!=null&&(!Number.isSafeInteger(n)||n<0));
 result.checks.push({id:'S06_ACCOUNTING',status:invalidRawCounts||result.actual_model_calls>0||result.spawn_count>1?'failed':result.actual_model_calls===0&&result.spawn_count===1?'passed':'unavailable',reason:'Pre-inference readiness requires exactly one observed spawn and zero observed inference dispatches; missing counts remain null; malformed observed counts fail'});
 try{requireValue(plan&&observations.instructions,'Exact current public instructions observation missing','unavailable');requireValue(readArtifact(observations.instructions,{roots:[ROOT,directory]}).equals(Buffer.from(instructionsFor(plan))),'Saved instructions differ from exact semantic0.6 public prompt/schema');result.checks.push({id:'S06_PUBLIC_INSTRUCTIONS',status:'passed'});}catch(error){result.checks.push({id:'S06_PUBLIC_INSTRUCTIONS',status:failureDetails(error).status,reason:error.message});}
 try{requireValue(plan&&observations.staged_input,'Exact staged public payload observation missing','unavailable');requireValue(readArtifact(observations.staged_input,{roots:[ROOT,directory]}).equals(payloadBytes(plan.sources[0])),'Saved staged payload differs from exact semantic0.6 public input');result.checks.push({id:'S06_STAGED_INPUT',status:'passed',scope:'local_payload_integrity_only_no_model_transmission'});}catch(error){result.checks.push({id:'S06_STAGED_INPUT',status:failureDetails(error).status,reason:error.message});}
 // A typed preparation outage before any spawn/dispatch does not establish a
 // contradiction in values that were never observed. Retain the original check
 // and reason; a present bad value is never reclassified.
 if(failure&&failureDetails(failure).status==='unavailable'&&transport?.preparation_failed===true&&transport.spawn_count===0&&transport.turn_start_dispatch_count===0){
  const absent={ENV_EXECUTABLE:runtimeObservation?.runtime==null,ENV_AUTHENTICATION:transport.environment?.authentication==null,ENV_MODEL_METADATA:transport.environment?.catalog==null,ENV_ISOLATION:runtimeObservation?.isolation==null};
  result.checks=result.checks.map(check=>check.status==='failed'&&absent[check.id]?{...check,status:'unavailable',original_status:check.status,observation_status:'not_observed_after_preparation_failure'}:check);
 }
 if(!failure&&attempted)try{recheck();result.checks.push({id:'S06_FINAL_BINDINGS',status:'passed'});}catch(error){noteFailure(error);after=preserve('late_code_snapshot',()=>candidateSnapshot().sha256);observations.probe=saveProbe();result.checks.push({id:'S06_FINAL_BINDINGS',status:failureDetails(error).status,reason:error.message});}
 const derivative=new Set(['ENV_BINDING']);
 const knownFailed=result.status==='failed'||result.actual_model_calls>0||result.checks.some(r=>r.status==='failed'&&(!(failure||result.persistence_errors.length)||!derivative.has(r.id)));
 result.status=knownFailed?'failed':failure||result.persistence_errors.length||!result.checks.length||result.checks.some(r=>r.status!=='passed')?'unavailable':'passed';
 result.environmentEvidenceRef=preserve('environment_envelope',()=>store.append('controller-environment',environment));if(!result.environmentEvidenceRef&&result.status!=='failed')result.status='unavailable';
 if(result.status==='passed')try{inspectCurrentEnvironmentProof(result.environmentEvidenceRef,{runDirectory:directory,planHash:plan.plan_sha256,codeHash:before,roots:[ROOT,directory],requestRef:options.requestRef});recheck();result.checks.push({id:'S06_PERSISTED_PROOF',status:'passed'});}catch(error){noteFailure(error);observed=inspectObservedProbe({observations,roots:[ROOT,directory],returnedTransport:transport,returnedRuntime:runtimeObservation});result.actual_model_calls=observed.actual_model_calls;result.spawn_count=observed.spawn_count;result.accounting_evidence=observed.accounting_evidence;result.status=result.status==='failed'||observed.status==='failed'?'failed':'unavailable';result.checks.push({id:'S06_PERSISTED_PROOF',status:result.status,reason:error.message});after=preserve('final_failed_snapshot',()=>candidateSnapshot().sha256);observations.probe=saveProbe();result.environmentEvidenceRef=preserve('failed_environment_envelope',()=>store.append('controller-environment',environment));}
 result.artifact=preserve('probe_result',()=>store.append('controller-environment-result',result));if(!result.artifact&&result.status!=='failed')result.status='unavailable';return result;
}
