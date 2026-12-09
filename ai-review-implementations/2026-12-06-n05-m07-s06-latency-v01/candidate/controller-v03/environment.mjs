import {existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,readArtifact} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectEnvironmentBundle} from '../evaluation/environment.mjs';
import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport/runtime.mjs';
import {redactDiagnosticText} from '../transport/codex.mjs';
import {ROOT,loadControllerPlan,requireValue,instructionsFor,payloadBytes} from './plan.mjs';
import {inspectLocalProof} from './preflight.mjs';

/** Actual pre-inference observation only. No injectable runner, no live authority
 * creation and no retry. The app-server itself forbids turn/start in probeOnly. */
export async function probeControllerEnvironment(options={}){
 const directory=resolve(options.directory),store=new ArtifactStore(join(directory,'environment-records'));
 const result={schema_version:'N05-M07-CONTROLLER-PROBE-0.3',status:'unavailable',actual_model_calls:0,spawn_count:0,live_evaluation_authorized:false,environmentEvidenceRef:null,artifact:null,checks:[],error:null};
 const before=candidateSnapshot().sha256,observations={};let plan=null,response=null,runtimeObservation=null,failure=null,attempted=false;
 try{
  requireValue(Object.keys(options).every(k=>['directory','planDirectory','localCheckRef','requestRef','probeOnly','signal'].includes(k)),'Unsupported probe option; runner/live authorization injection forbidden');
  requireValue(options.probeOnly===true,'Explicit probeOnly true required','unavailable');
  plan=loadControllerPlan(options.planDirectory);
  const request=readPath(join(ROOT,'records/current-user-request.md'),{roots:[ROOT]});requireValue(options.requestRef&&readArtifact(options.requestRef,{roots:[ROOT]}).equals(request.bytes)&&options.requestRef.sha256===request.descriptor.sha256,'Probe must bind the current no-inference user request','unavailable');
  const local=inspectLocalProof(options.localCheckRef,before,[ROOT]);
  observations.control=store.append('control-proof',{schema_version:'N05-CONTROL-CHECK-0.1',candidate_sha256:before,raw_test_record:local.proof.raw_test_record});
  attempted=true;result.actual_model_calls=null;result.spawn_count=null;
  response=await runIsolatedAppServer({runtimeSelection:INSTALLED_RUNTIME,probeOnly:true,inputBytes:payloadBytes(plan.sources[0]),instructions:instructionsFor(plan),artifactDirectory:join(directory,'environment-transport'),workingDirectory:directory,signal:options.signal});
  runtimeObservation=response.runtimeObservation;
 }catch(error){failure=error;response=error.response??response;runtimeObservation=error.runtimeObservation??runtimeObservation;result.error=redactDiagnosticText(error.message??String(error));}
 try{
  const transport=response?.transport??failure?.record??null,transportDirectory=join(directory,'environment-transport');
  if(transport){result.actual_model_calls=Number.isSafeInteger(transport.turn_start_dispatch_count)&&transport.turn_start_dispatch_count>=0?transport.turn_start_dispatch_count:null;result.spawn_count=Number.isSafeInteger(transport.spawn_count)?transport.spawn_count:null;}
  if(transport?.record_ref&&existsSync(transport.record_ref))observations.transport=readPath(transport.record_ref,{roots:[ROOT,directory]}).descriptor;
  else if(transport)observations.transport=store.append('unavailable-transport',transport);
  if(runtimeObservation?.record_ref&&existsSync(runtimeObservation.record_ref))observations.runtime=readPath(runtimeObservation.record_ref,{roots:[ROOT,directory]}).descriptor;
  else if(runtimeObservation)observations.runtime=store.append('unavailable-runtime',runtimeObservation);
  for(const [key,name] of Object.entries({thread_params:'thread-params.json',instructions:'instructions.txt',sent_messages:'stdin.raw.jsonl',diagnostics:'stderr.raw.txt'}))if(existsSync(join(transportDirectory,name)))observations[key]=readPath(join(transportDirectory,name),{roots:[ROOT,directory]}).descriptor;
  const after=candidateSnapshot().sha256;
  observations.probe=store.append('environment-probe',{kind:'current_environment_probe',status:failure?'failed':'passed',candidate_sha256:before,candidate_sha256_after:after,source_unchanged:before===after,plan_sha256:plan?.plan_sha256??null,request:options.requestRef??null,local_check:options.localCheckRef??null,evaluation_model_calls:result.actual_model_calls,spawn_count:result.spawn_count,attempted,transport_ref:observations.transport?.record_ref??null,error:result.error,automatic_retry:false});
  const environment={schema_version:'N05-ENVIRONMENT-0.2',source_kind:'actual_local_probe',readiness_scope:'pre_inference_only',directory,plan_sha256:plan?.plan_sha256??null,candidate_sha256:before,runtime_selection:INSTALLED_RUNTIME,observations,live_evaluation_authorized:false};
  result.checks=inspectEnvironmentBundle({environment,runDirectory:directory,planHash:plan?.plan_sha256??null,codeHash:before,roots:[ROOT,directory]});
  result.status=!failure&&result.checks.every(r=>r.status==='passed')?'passed':failure?.status==='unavailable'||!attempted?'unavailable':'failed';
  result.environmentEvidenceRef=store.append('controller-environment',environment);
 }catch(error){result.error??=redactDiagnosticText(error.message);result.status='unavailable';result.persistence_error=redactDiagnosticText(error.message);}
 try{result.artifact=store.append('controller-environment-result',result);}catch(error){result.persistence_error=redactDiagnosticText(error.message);result.status='unavailable';}return result;
}
