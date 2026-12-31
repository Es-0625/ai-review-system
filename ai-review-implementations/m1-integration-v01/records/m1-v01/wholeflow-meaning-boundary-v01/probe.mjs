import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectFormalCore} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectMeaningAdoption} from '../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectPolicy} from './policy/materials.mjs';
import {inspectPromptBindings} from './prompt-overlay/index.mjs';
import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
import {runIsolatedAppServer} from '../wholeflow-dispatch-proposal-v01/runtime.mjs';
import {redactDiagnosticText} from '../general-m07-candidate-proposal-v02/candidate/transport/codex.mjs';
import {roots,limits,scope,read,parse,desc,save,fixedPaths,inspectPaths,inspectPrepared,currentInputs,inspectProbeGrant,inspectProbeControl} from './preparation.mjs';
// No import or dispatch of the evaluation controller in this probe-only entry.
export async function runProbe({runDirectory,preparationRef,signal}={}){
 const ROOT=runDirectory,context={runDirectory,preparationRef},paths=fixedPaths(ROOT);inspectPaths(paths,ROOT);const prepared=inspectPrepared(context),authorizationRef=desc(paths.authorizationFile),authorization=inspectProbeGrant(authorizationRef,prepared),c=prepared.coordinates;
 const current=()=>{inspectPaths(paths,ROOT);assert.equal(signal?.aborted??false,false,'Preflight interrupted');readArtifact(authorizationRef,{roots});readArtifact(authorization.user_message,{roots});readArtifact(prepared.coordinates_ref,{roots});inspectProbeControl(parse(paths.controlFile),{authorizationRef,coordinates:c});return true;};
 current();assert.equal(fs.existsSync(paths.environmentDirectory),false,'Never repeat a probe in an existing directory');assert.equal(fs.existsSync(paths.modelDirectory),false,'Model path must remain unused');
 fs.mkdirSync(paths.environmentDirectory);const store=new ArtifactStore(path.join(paths.environmentDirectory,'records'));
 store.append('preflight-start',{scope,prepared:prepared.coordinates_ref,authorization:authorizationRef,model_turn_permitted:false,actual_model_calls:0,...limits});
 const abort=new AbortController(),combined=AbortSignal.any([abort.signal,...(signal?[signal]:[])]),monitor=setInterval(()=>{try{current();}catch(e){abort.abort(e);}},25);
 let response=null,proof=null,error=null,calls=0,transportRef=null,runtimeRef=null,runtimeStarted=false;
 try{
  const formal=inspectFormalCore(paths.formalCore);const adoption=await inspectMeaningAdoption(c.meaning_adoption.record_ref);current();const prompt=inspectPromptBindings(),attribution=inspectPolicy();currentInputs();current();
  store.append('pre-dispatch-checks',{formal_status:formal.status,meaning_adoption:adoption.adoptionRef,prompt_bindings:prompt.bindingRef,attribution_policy:attribution.boundary_ref});
  runtimeStarted=true;calls=null;
  response=await runIsolatedAppServer({inputBytes:jsonBytes({kind:'environment_probe_only',model_turn_permitted:false}),artifactDirectory:path.join(paths.environmentDirectory,'app-server'),workingDirectory:paths.environmentDirectory,
   instructions:'Environment and transport probe only. No model turn is permitted.',runtimeSelection:c.runtime,probeOnly:true,signal:combined,
   beforeDispatch:async()=>{currentInputs();return current();},finalCheck:current});
  transportRef=desc(response.transport.record_ref);runtimeRef=desc(response.runtimeObservation.record_ref);
  const checked=inspectEnvironmentEvidence({transportRef,runtimeRef,runtimeSelection:c.runtime,roots});assert.equal(checked.actual_model_calls,0);calls=0;currentInputs();current();
  proof=store.append('probe-proof',{schema_version:'M1-ATTRIBUTION-PROBE-PROOF-0.1',status:'passed',scope,preparation:prepared.coordinates_ref,authorization:authorizationRef,source_manifest:c.source_manifest,local_proof:c.local_proof,runtime_selection:c.runtime,transport:transportRef,runtime_observation:runtimeRef,actual_model_calls:0,model_evaluation_authorized:false,...limits});
 }catch(e){
  error={code:e.code??'PREFLIGHT_UNAVAILABLE',message:redactDiagnosticText(e.message)};
  const source=response?.transport??e.record??e.response?.transport;calls=Number.isSafeInteger(source?.turn_start_dispatch_count)?source.turn_start_dispatch_count:runtimeStarted?null:0;
  if(e.runtimeObservation)runtimeRef=store.append('runtime-failure',e.runtimeObservation);
  if(source)transportRef=store.append('transport-failure',source);
 }finally{clearInterval(monitor);}
 const result={schema_version:'M1-ATTRIBUTION-PREFLIGHT-RESULT-0.1',status:proof?'passed':'unavailable',scope,proof,transport:transportRef,runtime_observation:runtimeRef,error,actual_model_calls:calls,model_evaluation_authorized:false,model_evaluation_status:'not_run',automatic_retries:0,...limits};
 const artifact=store.append('preflight-result',result);save(path.join(ROOT,'probe-result-ref.json'),artifact);return {result,artifact};
}
