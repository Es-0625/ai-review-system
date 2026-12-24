import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectFormalCore} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectMeaningAdoption} from '../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectPromptBindings} from '../wholeflow-stage-evaluation-v01/prompt-overlay/index.mjs';
import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
import {runIsolatedAppServer} from '../wholeflow-dispatch-proposal-v01/runtime.mjs';
import {redactDiagnosticText} from '../general-m07-candidate-proposal-v02/candidate/transport/codex.mjs';
import {ROOT,roots,limits,scope,read,parse,desc,fixedPaths,inspectPaths,inspectPrepared,currentInputs} from './preparation.mjs';import {inspectProbeGrant,inspectControl} from './authorization.mjs';
// Probe-only entry: it never imports or dispatches the model evaluation controller.
export async function runPreparedPreflight({signal}={}){
 const paths=fixedPaths();inspectPaths(paths);const authorizationRef=desc(paths.authorizationFile),authorization=inspectProbeGrant(authorizationRef),prepared=inspectPrepared(),c=prepared.coordinates;
 const current=()=>{inspectPaths(paths);assert.equal(signal?.aborted??false,false,'Current control interrupted');readArtifact(authorizationRef,{roots});readArtifact(authorization.user_message,{roots});readArtifact(prepared.coordinates_ref,{roots});inspectControl(parse(paths.controlFile),{authorizationRef,coordinates:c});return true;};
 current();assert.equal(fs.existsSync(paths.environmentDirectory),false,'Never reuse a previous probe directory');assert.equal(fs.existsSync(paths.modelDirectory),false,'Model evaluation path must remain unused');
 const formal=inspectFormalCore(paths.formalCore);const adoption=await inspectMeaningAdoption(c.meaning_adoption.record_ref);current();const prompt=inspectPromptBindings();currentInputs();current();
 fs.mkdirSync(paths.environmentDirectory);const store=new ArtifactStore(path.join(paths.environmentDirectory,'records'));
 store.append('preflight-start',{scope,prepared:prepared.coordinates_ref,authorization:authorizationRef,formal_status:formal.status,meaning_adoption:adoption.adoptionRef,prompt_bindings:prompt.bindingRef,model_turn_permitted:false,actual_model_calls:0,...limits});
 const abort=new AbortController(),combined=AbortSignal.any([abort.signal,...(signal?[signal]:[])]),monitor=setInterval(()=>{try{current();}catch(e){abort.abort(e);}},25);
 let response=null,proof=null,error=null,calls=null,transportRef=null,runtimeRef=null;
 try{
  response=await runIsolatedAppServer({inputBytes:jsonBytes({kind:'environment_probe_only',model_turn_permitted:false}),artifactDirectory:path.join(paths.environmentDirectory,'app-server'),workingDirectory:paths.environmentDirectory,
   instructions:'Environment and transport probe only. No model turn is permitted.',runtimeSelection:c.runtime.runtime,probeOnly:true,signal:combined,
   beforeDispatch:async()=>{currentInputs();return current();},finalCheck:current});
  transportRef=desc(response.transport.record_ref);runtimeRef=desc(response.runtimeObservation.record_ref);
  const checked=inspectEnvironmentEvidence({transportRef,runtimeRef,runtimeSelection:c.runtime.runtime,roots});assert.equal(checked.actual_model_calls,0);calls=0;currentInputs();current();
  proof=store.append('probe-proof',{schema_version:'M1-STAGE-PROBE-PROOF-0.1',status:'passed',scope,preparation:prepared.coordinates_ref,authorization:authorizationRef,source_manifest:c.source_manifest,local_proof:c.local_proof,runtime_selection:c.runtime.runtime,transport:transportRef,runtime_observation:runtimeRef,actual_model_calls:0,model_evaluation_authorized:false,...limits});
 }catch(e){error={code:e.code??'PREFLIGHT_UNAVAILABLE',message:redactDiagnosticText(e.message)};const source=response?.transport??e.record??e.response?.transport;calls=Number.isSafeInteger(source?.turn_start_dispatch_count)?source.turn_start_dispatch_count:null;if(e.runtimeObservation)store.append('runtime-failure',e.runtimeObservation);}
 finally{clearInterval(monitor);}
 const result={schema_version:'M1-STAGE-PREFLIGHT-RESULT-0.1',status:proof?'passed':'unavailable',scope,proof,transport:transportRef,runtime_observation:runtimeRef,error,actual_model_calls:calls,model_evaluation_authorized:false,model_evaluation_status:'not_run',automatic_retries:0,...limits};
 return {result,artifact:store.append('preflight-result',result)};
}
