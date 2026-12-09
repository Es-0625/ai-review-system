import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../candidate/transport/runtime.mjs';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {sha256} from '../candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),directory=join(root,'records','environment-probe-'+Date.now());mkdirSync(directory);
const code=candidateSnapshot().sha256,controller=new AbortController();
const stop=()=>controller.abort();process.once('SIGINT',stop);process.once('SIGTERM',stop);
const sourcePaths=[resolve(root,'../../AGENTS.md'),'<USER_HOME>/.codex/AGENTS.md','<USER_HOME>/.codex/config.toml'];
const sourceSnapshot=()=>sourcePaths.map(path=>{try{const b=readFileSync(path);return {path,sha256:sha256(b),bytes:b.length};}catch(e){return {path,error:e.code};}});
const before=sourceSnapshot();let response,error;
try{response=await runIsolatedAppServer({runtimeSelection:INSTALLED_RUNTIME,inputBytes:Buffer.from('{"purpose":"environment_preflight_only"}'),instructions:'Inspect environment only; no model turn is authorized.',artifactDirectory:join(directory,'app-server'),workingDirectory:root,signal:controller.signal,probeOnly:true});}
catch(e){error={message:e.message,code:e.code??null,runtime:e.runtimeObservation??null};response=e.response??null;}
const after=sourceSnapshot();
const result={kind:'current_environment_probe',observed_at:new Date().toISOString(),candidate_sha256:code,candidate_sha256_after:candidateSnapshot().sha256,runtime_selection:INSTALLED_RUNTIME,source_instruction_config_before:before,source_instruction_config_after:after,source_unchanged:JSON.stringify(before)===JSON.stringify(after),evaluation_model_calls:response?.transport?.turn_start_dispatch_count??0,status:error?'failed':'passed',runtime:response?.runtimeObservation??error?.runtime??null,transport_ref:response?.transport?.record_ref??null,environment:response?.transport?.environment??null,error,limitations:['No inference turn, backend request body, response quality or billing tested.','File control is tested separately; actual UI stop delivery remains unverified.']};
writeFileSync(join(directory,'observation.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({directory,...result}));process.off('SIGINT',stop);process.off('SIGTERM',stop);if(result.status!=='passed')process.exitCode=1;
