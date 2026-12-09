import {existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,readArtifact} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectEnvironmentBundle} from '../evaluation/environment.mjs';
import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport/runtime.mjs';
import {redactDiagnosticText} from '../transport/codex.mjs';
import {ROOT,loadControllerPlan,requireValue,instructionsFor,payloadBytes} from './plan.mjs';
import {inspectLocalProof,CURRENT_REQUEST_PATH} from './preflight.mjs';

/** No injection, authority creation or retry. The installed runtime's probeOnly
 * contract permits ephemeral thread/start but forbids inference turn/start. */
export async function probeControllerEnvironment(options={}){
 const directory=resolve(options.directory),result={schema_version:'N05-M07-CONTROLLER-PROBE-0.4',status:'unavailable',actual_model_calls:0,spawn_count:0,live_evaluation_authorized:false,environmentEvidenceRef:null,artifact:null,checks:[],error:null,persistence_errors:[],automatic_retry:false};
 let store;try{store=new ArtifactStore(join(directory,'environment-records'));}catch(error){result.persistence_errors.push({artifact:'environment_store',message:redactDiagnosticText(error.message)});return result;}
 const before=candidateSnapshot().sha256,observations={};let plan=null,response=null,runtimeObservation=null,failure=null,attempted=false;
 const preserve=(name,operation)=>{try{return operation();}catch(error){const message=redactDiagnosticText(error.message??String(error));result.persistence_errors.push({artifact:name,status:'unavailable',message});result.persistence_error??=message;return null;}};
 const currentRequest=()=>{const request=readPath(CURRENT_REQUEST_PATH,{roots:[ROOT]});requireValue(options.requestRef&&readArtifact(options.requestRef,{roots:[ROOT]}).equals(request.bytes)&&options.requestRef.sha256===request.descriptor.sha256&&resolve(options.requestRef.record_ref)===resolve(request.descriptor.record_ref),'Probe must bind the current no-inference user request','unavailable');return request;};
 try{
  requireValue(Object.keys(options).every(k=>['directory','planDirectory','localCheckRef','requestRef','probeOnly','signal'].includes(k)),'Unsupported probe option; runner/live authorization injection forbidden');
  requireValue(options.probeOnly===true,'Explicit probeOnly true required','unavailable');
  plan=loadControllerPlan(options.planDirectory);currentRequest();
  const local=inspectLocalProof(options.localCheckRef,before,[ROOT]);
  observations.control=store.append('control-proof',{schema_version:'N05-CONTROL-CHECK-0.1',candidate_sha256:before,raw_test_record:local.proof.raw_test_record});
  requireValue(!options.signal?.aborted,'Probe cancelled before runtime access','unavailable');
  attempted=true;result.actual_model_calls=null;result.spawn_count=null;
  response=await runIsolatedAppServer({runtimeSelection:INSTALLED_RUNTIME,probeOnly:true,inputBytes:payloadBytes(plan.sources[0]),instructions:instructionsFor(plan),artifactDirectory:join(directory,'environment-transport'),workingDirectory:directory,signal:options.signal});
  runtimeObservation=response.runtimeObservation;
  requireValue(!options.signal?.aborted,'Probe cancelled before readiness publication','unavailable');
  requireValue(candidateSnapshot().sha256===before,'Controller code changed during environment observation','unavailable');
  requireValue(loadControllerPlan(plan.directory).plan_sha256===plan.plan_sha256,'Controller plan changed during environment observation','unavailable');
  currentRequest();inspectLocalProof(options.localCheckRef,before,[ROOT]);
 }catch(error){failure=error;response=error.response??response;runtimeObservation=error.runtimeObservation??runtimeObservation;result.error=redactDiagnosticText(error.message??String(error));}
 const transport=response?.transport??failure?.record??null,transportDirectory=join(directory,'environment-transport');
 if(transport){result.actual_model_calls=Number.isSafeInteger(transport.turn_start_dispatch_count)&&transport.turn_start_dispatch_count>=0?transport.turn_start_dispatch_count:null;result.spawn_count=Number.isSafeInteger(transport.spawn_count)&&transport.spawn_count>=0?transport.spawn_count:null;}
 // Independent preservation keeps the primary failure and other observations
 // available even when one observation cannot be stored or reread.
 if(transport)observations.transport=preserve('transport',()=>transport.record_ref&&existsSync(transport.record_ref)?readPath(transport.record_ref,{roots:[ROOT,directory]}).descriptor:store.append('unavailable-transport',transport));
 if(runtimeObservation)observations.runtime=preserve('runtime',()=>runtimeObservation.record_ref&&existsSync(runtimeObservation.record_ref)?readPath(runtimeObservation.record_ref,{roots:[ROOT,directory]}).descriptor:store.append('unavailable-runtime',runtimeObservation));
 for(const [key,name] of Object.entries({thread_params:'thread-params.json',instructions:'instructions.txt',sent_messages:'stdin.raw.jsonl',diagnostics:'stderr.raw.txt'}))if(existsSync(join(transportDirectory,name)))observations[key]=preserve(key,()=>readPath(join(transportDirectory,name),{roots:[ROOT,directory]}).descriptor);
 const after=preserve('final_code_snapshot',()=>candidateSnapshot().sha256);
 observations.probe=preserve('probe',()=>store.append('environment-probe',{kind:'current_environment_probe',status:failure||result.persistence_errors.length?'failed':'passed',candidate_sha256:before,candidate_sha256_after:after,source_unchanged:before===after,plan_sha256:plan?.plan_sha256??null,request:options.requestRef??null,local_check:options.localCheckRef??null,evaluation_model_calls:result.actual_model_calls,spawn_count:result.spawn_count,attempted,transport_ref:observations.transport?.record_ref??null,error:result.error,automatic_retry:false}));
 const environment={schema_version:'N05-ENVIRONMENT-0.2',source_kind:'actual_local_probe',readiness_scope:'pre_inference_only',directory,plan_sha256:plan?.plan_sha256??null,candidate_sha256:before,runtime_selection:INSTALLED_RUNTIME,observations,live_evaluation_authorized:false};
 result.checks=inspectEnvironmentBundle({environment,runDirectory:directory,planHash:plan?.plan_sha256??null,codeHash:before,roots:[ROOT,directory]});
 result.status=!failure&&!result.persistence_errors.length&&result.checks.length>0&&result.checks.every(r=>r.status==='passed')?'passed':failure?.status==='unavailable'||!attempted||result.persistence_errors.length?'unavailable':'failed';
 result.environmentEvidenceRef=preserve('environment_envelope',()=>store.append('controller-environment',environment));if(!result.environmentEvidenceRef)result.status='unavailable';
 result.artifact=preserve('probe_result',()=>store.append('controller-environment-result',result));if(!result.artifact)result.status='unavailable';return result;
}
