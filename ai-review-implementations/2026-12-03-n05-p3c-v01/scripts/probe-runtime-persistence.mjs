// Fault injection at one local evidence write, never a model inference turn.
import {createRequire,syncBuiltinESMExports} from 'node:module';
import {mkdirSync,writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../candidate/transport/runtime.mjs';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
const root=resolve(import.meta.dirname,'..'),directory=join(root,'records','runtime-persistence-probe-'+Date.now());mkdirSync(directory);
const artifactDirectory=join(directory,'app-server'),faultPath=join(artifactDirectory,'runtime-observation.json'),fs=createRequire(import.meta.url)('node:fs/promises'),originalWrite=fs.writeFile,code=candidateSnapshot().sha256;
let intercepted=0,error;
try{
 fs.writeFile=async(file,...args)=>{if(resolve(String(file))===faultPath){intercepted++;const e=new Error('Injected runtime observation persistence failure');e.code='EIO';throw e;}return originalWrite(file,...args);};syncBuiltinESMExports();
 await runIsolatedAppServer({runtimeSelection:INSTALLED_RUNTIME,inputBytes:Buffer.from('{"purpose":"local_evidence_failure_probe"}'),instructions:'Environment inspection only; no inference authorized.',artifactDirectory,workingDirectory:root,probeOnly:true});
}catch(e){error=e;}
finally{fs.writeFile=originalWrite;syncBuiltinESMExports();}
const result={kind:'current_runtime_persistence_fault_probe',candidate_sha256:code,candidate_sha256_after:candidateSnapshot().sha256,injected_failures:intercepted,status:intercepted===1&&error?.runtimeObservation?.isolation?.cleanup_status==='passed'&&error?.runtimeObservation?.isolation?.source_auth_unchanged===true?'passed':'failed',expected_transport_error:error?.code==='EIO',evaluation_model_calls:error?.response?.transport?.turn_start_dispatch_count??null,transport_ref:error?.response?.transport?.record_ref??null,runtime_observation:error?.runtimeObservation??null,output_bytes_preserved:error?.response?.outputBytes===null,error:error?.message??null};
writeFileSync(join(directory,'observation.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({directory,...result}));if(result.status!=='passed'||result.evaluation_model_calls!==0)process.exitCode=1;
