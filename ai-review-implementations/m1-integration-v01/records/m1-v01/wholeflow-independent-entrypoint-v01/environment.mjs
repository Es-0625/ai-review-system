import assert from 'node:assert/strict';
import {mkdirSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {ArtifactStore,readArtifact,readPath,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {redactDiagnosticText} from '../general-m07-candidate-proposal-v02/candidate/transport/codex.mjs';
import {runIsolatedAppServer} from '../wholeflow-dispatch-proposal-v01/runtime.mjs';
import {inspectExecutionAsync} from '../wholeflow-independent-failure-v01/inspection-worker.mjs';
import {currentControl} from '../wholeflow-controller-proposal-v10/preflight.mjs';

import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
export {inspectEnvironmentEvidence};

// This entry has no injected probe runner. Its prerequisite failure occurs before
// any authentication read, process spawn, or environment evidence directory.
export async function prepareWholeflowEnvironment(original){
 assert.equal(original.executionMode,'live');assert.equal(original.probeRunner,undefined);assert.equal(original.localRunnerFactory,undefined);
 assert.equal(original.simulationEvidenceRef,undefined,'Live simulationEvidenceRef forbidden');
 const keys=['roots','executionMode','planRef','sourceManifestRef','controlFile','permissionRef','formalCore','localProofRef','runtimeSelection','policyRef','wiringRef','signal','environmentDirectory'];
 const args=Object.fromEntries(keys.filter(k=>original[k]!==undefined).map(k=>[k,original[k]])),initial=await inspectExecutionAsync(args,{environmentRequired:false});
 const permission=JSON.parse(readArtifact(args.permissionRef,{roots:args.roots}));assert.equal(permission.environment_probe,true);
 const directory=resolve(args.environmentDirectory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(join(directory,'records')),roots=[...args.roots,directory],observations=[store.append('inspection',initial.inspection)];
 const aborter=new AbortController(),signal=AbortSignal.any([aborter.signal,...(args.signal?[args.signal]:[])]);
 const current=()=>{const c=currentControl(args.controlFile,args);assert.equal(c.authorized,true);assert.equal(c.action,'none');assert.equal(signal.aborted,false);return true;};
 const checked=async()=>{const result=await inspectExecutionAsync({...args,signal},{environmentRequired:false});observations.push(store.append('inspection',result.inspection));return current();};
 const monitor=setInterval(()=>{try{current();}catch(error){aborter.abort(error);}},25);
 let response=null,transportRef=null,runtimeRef=null,proofRef=null,error=null,actualCalls=null;
 try{
  response=await runIsolatedAppServer({inputBytes:jsonBytes({kind:'environment_probe_only',model_turn_permitted:false}),artifactDirectory:join(directory,'app-server'),workingDirectory:directory,
   instructions:'Environment probe only. No model turn is permitted.',runtimeSelection:args.runtimeSelection,authSource:original.authSource,probeOnly:true,signal,beforeDispatch:checked,finalCheck:current});
  transportRef=readPath(response.transport.record_ref,{roots}).descriptor;
  runtimeRef=readPath(response.runtimeObservation.record_ref,{roots}).descriptor;
  const evidence=inspectEnvironmentEvidence({transportRef,runtimeRef,runtimeSelection:args.runtimeSelection,roots});actualCalls=evidence.actual_model_calls;
  await checked();current();
  proofRef=store.append('environment-proof',{schema_version:'M1-WHOLEFLOW-ENVIRONMENT-0.1',status:'passed',actual_model_calls:0,
   plan:args.planRef,source_manifest:args.sourceManifestRef,local_proof:args.localProofRef,permission:args.permissionRef,runtime_selection:args.runtimeSelection,
   transport:transportRef,runtime_observation:runtimeRef,inspection_records:observations,automatic_retries:0,user_final:'not_run',approval_expanded:false,R3_B:'undetermined'});
 }catch(cause){
  error={code:cause.code??'ENVIRONMENT_UNAVAILABLE',message:redactDiagnosticText(cause.message)};
  const source=response?.transport??cause.record??cause.response?.transport;
  actualCalls=Number.isSafeInteger(source?.turn_start_dispatch_count)?source.turn_start_dispatch_count:null;
  if(cause.inspection)observations.push(store.append('inspection-failure',cause.inspection));
  if(cause.runtimeObservation)store.append('runtime-failure',cause.runtimeObservation);
 }finally{clearInterval(monitor);}
 const result={schema_version:'M1-WHOLEFLOW-ENVIRONMENT-RESULT-0.1',status:proofRef?'passed':'unavailable',proof:proofRef,
  transport:transportRef,runtime_observation:runtimeRef,actual_model_calls:actualCalls,error,automatic_retries:0,inspection_records:observations,
  M1_complete:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined'};
 return {result,artifact:store.append('environment-result',result)};
}
