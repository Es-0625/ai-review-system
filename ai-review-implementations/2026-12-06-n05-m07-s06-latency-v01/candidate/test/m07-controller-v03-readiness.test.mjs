// Synthetic evidence fixtures exercise only the unmodified production monitor.
// They are not actual environment observations or execution authorization.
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
import {inspectEnvironmentBundle,REQUIRED_CONTROL_TESTS} from '../evaluation/environment.mjs';
import {inspectLocalProof} from '../controller-v03/preflight.mjs';
import {loadControllerPlan} from '../controller-v03/plan.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),originalProcesses={},attempts=[];
for(const name of ['spawn','spawnSync','execFile','execFileSync','exec','execSync','fork']){
 originalProcesses[name]=childProcess[name];childProcess[name]=(...args)=>{attempts.push({method:name,args:String(args[0])});throw new Error('Process invocation forbidden in readiness monitor tests');};
}
syncBuiltinESMExports();
test.after(()=>{for(const [name,value] of Object.entries(originalProcesses))childProcess[name]=value;syncBuiltinESMExports();assert.deepEqual(attempts,[]);});

const runnerPath=join(ROOT,'candidate/controller-v03/runner.mjs'),originalSource=fs.readFileSync(runnerPath,'utf8');
// Adapt only import locations and private visibility, preserving monitor logic.
const adapted=originalSource.replace(/from '([^']+)'/g,(all,spec)=>spec.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,'candidate/controller-v03',spec)).href}'`:all)+'\nexport {monitorFor as monitorForTest};\n';
const {monitorForTest}=await import('data:text/javascript;base64,'+Buffer.from(adapted).toString('base64'));

function fixture(){
 const base=join(ROOT,'records/controller-readiness-tests');fs.mkdirSync(base,{recursive:true});const directory=fs.mkdtempSync(join(base,'case-')),store=new ArtifactStore(directory),roots=[ROOT],plan=loadControllerPlan(),codeHash=candidateSnapshot().sha256;
 store.writeBytes('production-runner-original',originalSource,'mjs');store.writeBytes('production-runner-export-only',adapted,'mjs');
 const synthetic='synthetic_monitor_test_only_no_runtime_or_execution_authority';
 const raw=()=>store.append('synthetic-local-raw',{origin:synthetic,full_suite:true,candidate_sha256:codeHash,candidate_sha256_after:codeHash,exit_code:0,failed:0,actual_model_calls:0,test_count:827,stdout:REQUIRED_CONTROL_TESTS.map(n=>'✔ '+n+' (1ms)').join('\n')});
 const localRaw=raw(),controlRaw=raw(),probeLocalRaw=raw();
 const proof=raw_test_record=>store.append('synthetic-local-proof',{origin:synthetic,schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:codeHash,exit_code:0,failed:0,actual_model_calls:0,test_count:827,raw_test_record});
 const localCheckRef=proof(localRaw),probeLocalProof=proof(probeLocalRaw),instructions='Synthetic monitor test only. No model may be invoked.';
 const params={model:'gpt-6.2-astra',baseInstructions:instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{project_doc_max_bytes:0}};
 const transport=store.append('synthetic-probe-transport',{origin:synthetic,kind:'codex_app_server_transport',probe_only:true,status:'completed',turn_start_dispatch_count:0,turn_start_acknowledged_count:0,record_persisted:true,tool_events:[],warnings:[],environment:{authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{matching:[{model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false}});
 const runtime=store.append('synthetic-probe-runtime',{origin:synthetic,runtime:INSTALLED_RUNTIME,isolation:{kind:'isolated_access_snapshot',permissions:{status:'passed'},cleanup_status:'passed',source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false},probe_only:true,transport_record:transport.record_ref,evaluation_model_calls:0});
 const request=store.writeBytes('synthetic-non-authorizing-message','LOCAL MONITOR TEST ONLY. Not user execution authorization.','txt');
 const probe=store.append('synthetic-probe',{origin:synthetic,kind:'current_environment_probe',candidate_sha256:codeHash,candidate_sha256_after:codeHash,source_unchanged:true,status:'passed',evaluation_model_calls:0,transport_ref:transport.record_ref,request,local_check:probeLocalProof});
 const observations={probe,runtime,transport,thread_params:store.append('synthetic-params',params),instructions:store.writeBytes('synthetic-instructions',instructions,'txt'),sent_messages:store.writeBytes('synthetic-sent',JSON.stringify({method:'thread/start',params})+'\n','jsonl'),diagnostics:store.writeBytes('synthetic-diagnostics','','txt'),control:store.append('synthetic-control-proof',{origin:synthetic,schema_version:'N05-CONTROL-CHECK-0.1',candidate_sha256:codeHash,raw_test_record:controlRaw})};
 const environment={origin:synthetic,schema_version:'N05-ENVIRONMENT-0.2',source_kind:'actual_local_probe',readiness_scope:'pre_inference_only',directory,plan_sha256:plan.plan_sha256,candidate_sha256:codeHash,runtime_selection:INSTALLED_RUNTIME,observations};
 const environmentEvidenceRef=store.append('synthetic-environment-envelope',environment),controlFile=join(directory,'control.json');
 fs.writeFileSync(controlFile,jsonBytes({schema_version:'N05-M07-CONTROLLER-CONTROL-0.3',action:'none',authorized:true,plan_sha256:plan.plan_sha256,revision:1}));
 const userMessage=store.writeBytes('synthetic-authority-message','SYNTHETIC AUTHORITY ENVELOPE TEST ONLY. Never execute a model.','txt');
 const authorizationRef=store.append('synthetic-authorization-envelope',{origin:synthetic,schema_version:'N05-M07-CONTROLLER-AUTHORIZATION-0.3',source_kind:'explicit_user_message',live_evaluation:true,scope:'fixed_output_m07_details_only',planned:6,generation_calls:0,plan_sha256:plan.plan_sha256,candidate_sha256:codeHash,directory,control_file:controlFile,user_message:userMessage});
 const options={executionMode:'live',directory,controlFile,authorizationRef,localCheckRef,environmentEvidenceRef},binding={candidate_sha256:codeHash,plan_sha256:plan.plan_sha256};
 const monitor=monitorForTest({options,plan,roots,store,binding});
 return {directory,store,options,monitor,environment,plan,codeHash,roots,targets:{local_raw:localRaw,environment_transport:transport,environment_control_raw:controlRaw,environment_probe_local_raw:probeLocalRaw,environment_request:request}};
}
function mutate(ref){fs.copyFileSync(ref.record_ref,ref.record_ref+'.before-change');fs.appendFileSync(ref.record_ref,' ');}
function failedGate(m,checkpoint){let accepted=false,error=null;try{accepted=m.gate(checkpoint);}catch(e){error=e;}return {accepted,error};}
for(const target of ['local_raw','environment_transport','environment_control_raw','environment_probe_local_raw','environment_request'])for(const checkpoint of ['before_dispatch','before_publication'])test(`live ${checkpoint} rejects changed nested ${target} without invoking a runtime`,()=>{
 const f=fixture();try{
  assert.equal(f.monitor.gate('before_mutation'),true);const envelopeBefore=fs.readFileSync(f.options.environmentEvidenceRef.record_ref),proofBefore=fs.readFileSync(f.options.localCheckRef.record_ref);mutate(f.targets[target]);
  if(target==='local_raw')assert.throws(()=>inspectLocalProof(f.options.localCheckRef,f.codeHash,f.roots),/SHA|length|hash/i);
  if(target==='environment_transport'||target==='environment_control_raw')assert.ok(inspectEnvironmentBundle({environment:f.environment,runDirectory:f.directory,planHash:f.plan.plan_sha256,codeHash:f.codeHash,roots:f.roots}).some(r=>r.status!=='passed'));
  const observed=failedGate(f.monitor,checkpoint);f.store.append('mutation-observation',{target,checkpoint,accepted:observed.accepted,error:observed.error?.message??null,aborted:f.monitor.signal.aborted,actual_model_calls:0,process_invocations:attempts.length});
  assert.equal(observed.accepted,false,'Nested evidence mutation must stop current live gate');assert.equal(f.monitor.signal.aborted,true);assert.equal(f.monitor.interrupted,true);assert.deepEqual(fs.readFileSync(f.options.environmentEvidenceRef.record_ref),envelopeBefore);assert.deepEqual(fs.readFileSync(f.options.localCheckRef.record_ref),proofBefore);
 }finally{f.monitor.dispose();}
});
for(const target of ['local_raw','environment_transport','environment_control_raw','environment_probe_local_raw'])test('pending live monitor aborts after nested '+target+' changes',async()=>{
 const f=fixture();try{
  assert.equal(f.monitor.gate('before_pending'),true);
  let timeout;const pending=f.monitor.track(()=>new Promise(resolve=>{timeout=setTimeout(()=>resolve('not_interrupted'),1500);f.monitor.signal.addEventListener('abort',()=>{clearTimeout(timeout);resolve('interrupted');},{once:true});mutate(f.targets[target]);}));
  assert.equal(await pending,'interrupted');assert.equal(f.monitor.interrupted,true);assert.equal(failedGate(f.monitor,'before_publication').accepted,false);
 }finally{f.monitor.dispose();}
});
test('explicit current cancellation wins over newly invalid nested readiness proof',()=>{
 const f=fixture();try{assert.equal(f.monitor.gate('before_mutation'),true);mutate(f.targets.local_raw);const control=JSON.parse(fs.readFileSync(f.options.controlFile));control.action='cancel';fs.writeFileSync(f.options.controlFile,jsonBytes(control));assert.equal(f.monitor.gate('before_dispatch'),false);assert.equal(f.monitor.terminal(),'cancelled');assert.equal(f.monitor.signal.aborted,true);}finally{f.monitor.dispose();}
});
test('cancellation remains the terminal status after a readiness failure has latched',()=>{
 const f=fixture();try{assert.equal(f.monitor.gate('before_mutation'),true);mutate(f.targets.local_raw);assert.equal(failedGate(f.monitor,'before_dispatch').accepted,false);const control=JSON.parse(fs.readFileSync(f.options.controlFile));control.action='cancel';fs.writeFileSync(f.options.controlFile,jsonBytes(control));assert.equal(f.monitor.terminal(),'cancelled');}finally{f.monitor.dispose();}
});
test('healthy live polling reads bound dependencies without repeatedly hashing installed executable',async()=>{
 const f=fixture(),read=fs.readFileSync;let installedReads=0;
 try{
  assert.equal(f.monitor.gate('before_pending'),true);
  fs.readFileSync=function(path,...args){if(resolve(String(path))===resolve(INSTALLED_RUNTIME.executable))installedReads++;return read.call(this,path,...args);};syncBuiltinESMExports();
  await f.monitor.track(()=>new Promise(resolve=>setTimeout(resolve,110)));
  assert.equal(f.monitor.signal.aborted,false);assert.equal(installedReads,0,'Pending polling should check pinned evidence bytes without rehashing executable');
  assert.equal(f.monitor.gate('before_publication'),true);assert.ok(installedReads>=1,'Publication must fully revalidate executable/environment semantics');
 }finally{fs.readFileSync=read;syncBuiltinESMExports();f.monitor.dispose();}
});
test('full readiness error remains primary if current control becomes unreadable during that check',()=>{
 const f=fixture(),read=fs.readFileSync;try{
  assert.equal(f.monitor.gate('before_mutation'),true);
  fs.readFileSync=function(path,...args){if(resolve(String(path))===resolve(INSTALLED_RUNTIME.executable)){fs.renameSync(f.options.controlFile,f.options.controlFile+'.preserved');throw new Error('primary synthetic executable read failure');}return read.call(this,path,...args);};syncBuiltinESMExports();
  const observed=failedGate(f.monitor,'before_dispatch');assert.equal(observed.accepted,false);assert.match(observed.error?.message??'',/primary synthetic executable read failure/);assert.equal(f.monitor.signal.aborted,true);
 }finally{fs.readFileSync=read;syncBuiltinESMExports();f.monitor.dispose();}
});
