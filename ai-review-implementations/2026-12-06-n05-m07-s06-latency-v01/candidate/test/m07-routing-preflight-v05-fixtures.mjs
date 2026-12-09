// Controlled dependency substitution: the production orchestrator is exercised,
// but no subprocess, authentication, network or inference is allowed.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import childProcess from 'node:child_process';
import {syncBuiltinESMExports} from 'node:module';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,readPath,jsonBytes} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';
import {REQUIRED_CONTROL_TESTS} from '../evaluation/environment.mjs';
import {REQUIRED_V05_TESTS,CURRENT_REQUEST_PATH} from '../controller-v05/preflight.mjs';
export {fs,join,resolve,readPath,jsonBytes,syncBuiltinESMExports,candidateSnapshot,INSTALLED_RUNTIME,CURRENT_REQUEST_PATH};
export const ROOT=resolve(import.meta.dirname,'../..'),HERE=join(ROOT,'records/routing-preflight-v01');
const originals={},attempts=[];
for(const name of ['spawn','spawnSync','execFile','execFileSync','exec','execSync','fork']){originals[name]=childProcess[name];childProcess[name]=()=>{attempts.push(name);throw new Error('Process forbidden in v05 synthetic probe tests');};}syncBuiltinESMExports();
test.after(()=>{for(const [name,value] of Object.entries(originals))childProcess[name]=value;syncBuiltinESMExports();assert.deepEqual(attempts,[]);delete globalThis.__m07V05ProbeStub;});
let module;
export async function probeAPI(){
 const path=join(ROOT,'candidate/controller-v05/environment.mjs');
 assert.ok(fs.existsSync(path),'Missing v05 no-inference environment module');
 if(!module){
  const original=fs.readFileSync(path,'utf8');
  const adapted=original.replace("import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport/runtime.mjs';","import {INSTALLED_RUNTIME} from '../transport/runtime.mjs'; const runIsolatedAppServer=options=>globalThis.__m07V05ProbeStub(options);").replace(/from '([^']+)'/g,(all,spec)=>spec.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,'candidate/controller-v05',spec)).href}'`:all);
  assert.notEqual(original,adapted);module=await import('data:text/javascript;base64,'+Buffer.from(adapted).toString('base64'));
 }
 return module;
}
export async function fixture({omitProbeTests=false}={}){
 const api=await probeAPI(),base=join(HERE,'tests');fs.mkdirSync(base,{recursive:true});const directory=fs.mkdtempSync(join(base,'probe-')),store=new ArtifactStore(directory),codeHash=candidateSnapshot().sha256,origin='synthetic_v05_probe_test_only_no_runtime_invocation';
 const names=[...REQUIRED_CONTROL_TESTS,...REQUIRED_V05_TESTS,...(omitProbeTests?[]:api.REQUIRED_V05_PROBE_TESTS)];
 const raw_test_record=store.append('synthetic-local-raw',{origin,full_suite:true,candidate_sha256:codeHash,candidate_sha256_after:codeHash,exit_code:0,failed:0,actual_model_calls:0,test_count:1500,stdout:names.map(n=>'✔ '+n+' (1ms)').join('\n')});
 const localCheckRef=store.append('synthetic-local-proof',{origin,schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:codeHash,exit_code:0,failed:0,actual_model_calls:0,test_count:1500,raw_test_record});
 return {api,directory,store,origin,options:{directory,planDirectory:join(ROOT,'controller-plan-v05'),localCheckRef,requestRef:readPath(CURRENT_REQUEST_PATH,{roots:[ROOT]}).descriptor,probeOnly:true}};
}
export function response(args,origin){
 fs.mkdirSync(args.artifactDirectory,{recursive:true});const save=(name,value)=>{const file=join(args.artifactDirectory,name);fs.writeFileSync(file,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return readPath(file,{roots:[ROOT]}).descriptor;};
 const params={model:'gpt-6.2-astra',baseInstructions:args.instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{project_doc_max_bytes:0}};
 save('thread-params.json',params);save('instructions.txt',args.instructions);save('input.raw.json',args.inputBytes.toString('utf8'));save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params})+'\n');save('stderr.raw.txt','');
 const transport={origin,kind:'codex_app_server_transport',probe_only:true,status:'completed',spawn_count:1,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,record_persisted:true,tool_events:[],warnings:[],environment:{authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{matching:[{model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false}};
 transport.record_ref=save('transport.json',transport).record_ref;
 const runtimeObservation={origin,kind:'isolated_runtime_observation',runtime:INSTALLED_RUNTIME,isolation:{kind:'isolated_access_snapshot',permissions:{status:'passed'},cleanup_status:'passed',source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false},probe_only:true,transport_record:transport.record_ref,evaluation_model_calls:0};runtimeObservation.record_ref=save('runtime-observation.json',runtimeObservation).record_ref;return {transport,runtimeObservation};
}
export const read=ref=>JSON.parse(fs.readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));
