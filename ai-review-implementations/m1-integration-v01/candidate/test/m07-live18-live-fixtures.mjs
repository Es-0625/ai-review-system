// All apparent live/probe observations in this fixture are authored synthetic
// records. The dependency substitution exists only in test-owned data modules.
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {dirname} from 'node:path';
import {fixture,api,ROOT,ORIGIN,fs,join,resolve,jsonBytes,readPath,read,sha256,ArtifactStore,candidateSnapshot} from './m07-live18-fixtures.mjs';
import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';
import {REQUIRED_CONTROL_TESTS} from '../evaluation/environment.mjs';
import {REQUIRED_V05_TESTS} from '../controller-v05/preflight.mjs';
import {REQUIRED_V05_PROBE_TESTS} from '../controller-v05/environment.mjs';
export {ORIGIN};
export async function adapted(file,replacements){let source=fs.readFileSync(join(ROOT,file),'utf8');for(const [a,b] of replacements){assert.ok(source.includes(a),'Missing test dependency seam '+a);source=source.replace(a,b);}source=source.replace(/from '([^']+)'/g,(a,s)=>s.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,dirname(file),s)).href}'`:a);return import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));}
// Resolve the actual graph as test-owned data modules. Only operational
// provenance and the external runtime boundary are replaced. All controllers,
// permission scope checks, monitors, validators and accounting remain real code.
async function graph(file,cache=new Map(),runtimeByteRef){
 if(cache.has(file))return cache.get(file);
 if(file==='candidate/controller-v06/provenance.mjs'){
  const url='data:text/javascript;base64,'+Buffer.from(`export function inspectOperationalProvenance(){return {test_only:true,origin:${JSON.stringify(ORIGIN)}};}`).toString('base64');cache.set(file,url);return url;
 }
 let source=fs.readFileSync(join(ROOT,file),'utf8');
 if(file==='candidate/evaluation/environment.mjs'){
  const needle='sha256(readFileSync(INSTALLED_RUNTIME.executable))===INSTALLED_RUNTIME.sha256';
  assert.equal(source.split(needle).length,2,'Exactly one external runtime-byte boundary is required');
  assert.ok(runtimeByteRef&&runtimeByteRef.bytes>0);
  source=source.replace(needle,`sha256(readFileSync(${JSON.stringify(runtimeByteRef.record_ref)}))===${JSON.stringify(runtimeByteRef.sha256)}`);
 }
 if(file==='candidate/controller-v05/environment.mjs')source=source.replace("import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport/runtime.mjs';","import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';const runIsolatedAppServer=args=>globalThis.__live18Probe(args);");
 if(file==='candidate/transport/n05.mjs')source=source.replace("import {runIsolatedAppServer} from './runtime.mjs';","const runIsolatedAppServer=args=>globalThis.__live18Inference(args);");
 for(const match of [...source.matchAll(/from '([^']+)'/g)]){
  const spec=match[1];if(!spec.startsWith('.'))continue;const absolute=resolve(ROOT,dirname(file),spec),key=absolute.slice(ROOT.length+1).replaceAll('\\','/');
  const url=key.startsWith('candidate/controller-v06/')||['candidate/controller-v05/environment.mjs','candidate/controller-v05/preflight.mjs','candidate/evaluation/environment.mjs','candidate/transport/n05.mjs'].includes(key)?await graph(key,cache,runtimeByteRef):pathToFileURL(absolute).href;
  source=source.replace(match[0],`from '${url}'`);
 }
 const url='data:text/javascript;base64,'+Buffer.from(source).toString('base64');cache.set(file,url);return url;
}
export function probeResponse(args,{unknown=false}={}){
 const store=new ArtifactStore(args.artifactDirectory);const save=(name,value)=>{const file=join(args.artifactDirectory,name);fs.writeFileSync(file,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return readPath(file,{roots:[ROOT]}).descriptor;};
 const params={model:'gpt-6.2-astra',baseInstructions:args.instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{project_doc_max_bytes:0}};
 save('thread-params.json',params);save('instructions.txt',args.instructions);save('input.raw.json',args.inputBytes.toString('utf8'));save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params})+'\n');save('stderr.raw.txt','');
 const transport={origin:ORIGIN,kind:'codex_app_server_transport',probe_only:true,status:'completed',spawn_count:unknown?null:1,turn_start_dispatch_count:unknown?null:0,turn_start_acknowledged_count:unknown?null:0,record_persisted:true,tool_events:[],warnings:[],environment:{authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{matching:[{model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false}};
 transport.record_ref=save('transport.json',transport).record_ref;
 const runtimeObservation={origin:ORIGIN,kind:'isolated_runtime_observation',runtime:INSTALLED_RUNTIME,isolation:{kind:'isolated_access_snapshot',permissions:{status:'passed'},cleanup_status:'passed',source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false},probe_only:true,transport_record:transport.record_ref,evaluation_model_calls:unknown?null:0};runtimeObservation.record_ref=save('runtime-observation.json',runtimeObservation).record_ref;return {transport,runtimeObservation};
}
export async function liveFixture(){
 const f=await fixture(),c=await api('conditions'),store=new ArtifactStore(f.directory),code=candidateSnapshot().sha256;
 const names=[...REQUIRED_CONTROL_TESTS,...REQUIRED_V05_TESTS,...REQUIRED_V05_PROBE_TESTS,...c.REQUIRED_LIVE18_TESTS];
 const raw_test_record=store.append('synthetic-full-proof-raw',{origin:ORIGIN,full_suite:true,candidate_sha256:code,candidate_sha256_after:code,exit_code:0,failed:0,actual_model_calls:0,test_count:2000,stdout:names.map(n=>'✔ '+n+' (1ms)').join('\n')});
 const localCheckRef=store.append('synthetic-full-proof',{origin:ORIGIN,schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:code,exit_code:0,failed:0,actual_model_calls:0,test_count:2000,raw_test_record});
 // The separate immutable origin artifact explicitly marks this quoted message
 // as fabricated test data. No test artifact is offered as operational authority.
 const quote='Please evaluate the fixed eighteen outputs and perform the required connection check.';
 const requestRef=store.writeBytes('synthetic-user-message-fixture',quote,'md');f.control={...f.control,request:requestRef};fs.writeFileSync(f.controlFile,jsonBytes(f.control));
 const authorizationRef=store.append('synthetic-permission-fixture',{schema_version:'N05-M07-LIVE18-PERMISSION-0.6',source_kind:'explicit_user_message',user_message:requestRef,authorization_quote:quote,live_evaluation:true,environment_probe:true,planned:18,generation_calls:0,batch_ids:['EP01','EP02','EP03'],automatic_next_batch:false,automatic_retries:0,scope:f.plan.manifest.scope,plan_sha256:f.plan.plan_sha256,base_plan_sha256:f.plan.base.plan_sha256,candidate_sha256:code,directory:f.directory,control:readPath(f.controlFile,{roots:[ROOT]}).descriptor,local_check:localCheckRef});
 f.options={executionMode:'live',directory:f.directory,batchId:'EP01',requestRef,controlFile:f.controlFile,localCheckRef,authorizationRef};
 const runtimeByteRef=store.writeBytes('synthetic-runtime-bytes','Authored synthetic runtime bytes; never executable or operational evidence.','bin');
 store.append('synthetic-runtime-byte-origin',{origin:ORIGIN,runtime:runtimeByteRef,installed_runtime_validated:false,actual_model_calls:0});
 f.runtimeByteRef=runtimeByteRef;
 const cache=new Map();f.probe=await import(await graph('candidate/controller-v06/environment.mjs',cache,runtimeByteRef));f.runner=await import(await graph('candidate/controller-v06/runner.mjs',cache,runtimeByteRef));f.proof=await import(await graph('candidate/controller-v06/environment-proof.mjs',cache,runtimeByteRef));f.conditions=await import(await graph('candidate/controller-v06/conditions.mjs',cache,runtimeByteRef));
 f.probeCalls=[];globalThis.__live18Probe=async args=>{f.probeCalls.push(args);return probeResponse(args);};
 f.liveCalls=[];globalThis.__live18Inference=async args=>{
  f.liveCalls.push(args);await args.onEvent?.({type:'turn_started',dispatch_count:1});
  const wrapper=args.inputBytes.toString('utf8'),payload=JSON.parse(wrapper.slice(wrapper.indexOf('\n\n')+2));const source=f.plan.base.sources.find(s=>JSON.stringify(s.inputValue)===JSON.stringify(payload.input)&&JSON.stringify(s.outputValue)===JSON.stringify(payload.output));assert.ok(source);
  const outputBytes=fs.readFileSync(join(ROOT,'plan-v05/samples',source.source_id+'.meaning.json')),store=new ArtifactStore(args.artifactDirectory);
  const save=(name,value)=>{const file=join(args.artifactDirectory,name);fs.writeFileSync(file,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return file;};
  save('invocation.json',{input_sha256:sha256(args.inputBytes),instructions_sha256:sha256(args.instructions)});
  save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params:{baseInstructions:args.instructions}})+'\n'+JSON.stringify({method:'turn/start',params:{input:[{text:wrapper}]}})+'\n');
  const transport={origin:ORIGIN,kind:'codex_app_server_transport',probe_only:false,status:'completed',spawn_count:1,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0};transport.record_ref=save('transport.json',transport);
  return {outputBytes,transport,runtimeObservation:{origin:ORIGIN,kind:'isolated_runtime_observation',probe_only:false,evaluation_model_calls:1,isolation:{cleanup_status:'passed',source_auth_unchanged:true}},usage:null};
 };
 return f;
}
