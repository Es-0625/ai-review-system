import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,jsonBytes,sha256} from '../src/artifacts.mjs';
import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';
import {preflightEvaluation,candidateSnapshot} from '../evaluation/preflight.mjs';
const contract=await import('../evaluation/environment.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const root=resolve(import.meta.dirname,'../..');
function fixture(change=()=>{}){
 const parent=join(root,'records/environment-tests');mkdirSync(parent,{recursive:true});const directory=mkdtempSync(join(parent,'case-')),store=new ArtifactStore(directory),instructions='fixture only';
 const params={model:'gpt-6.2-astra',baseInstructions:instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{'project_doc_max_bytes':0}};
 const observed={authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{count:12,matching:[{id:'gpt-6.2-astra',model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false};
 const data={params,observed,metadata_warning:false,diagnostic:'',cleanup:'passed',permissions:'passed',local_status:0,inference:false,control_name_missing:false};change(data);
 const rawTests=store.append('test-raw',{full_suite:true,candidate_sha256:'code',candidate_sha256_after:'code',actual_model_calls:0,exit_code:data.local_status,failed:data.local_status?1:0,test_count:350,stdout:(contract.REQUIRED_CONTROL_TESTS??[]).slice(data.control_name_missing?1:0).filter(n=>!data.omit_stalled||!n.includes('never resolves')).map(n=>'✔ '+n+' (1ms)').join('\n')});
 const control=store.append('control',{schema_version:'N05-CONTROL-CHECK-0.1',candidate_sha256:'code',raw_test_record:rawTests});
 const transport=store.append('transport',{kind:'codex_app_server_transport',probe_only:true,status:'completed',turn_start_dispatch_count:data.inference?1:0,turn_start_acknowledged_count:0,environment:observed,record_persisted:true,tool_events:[],warnings:[]});
 const runtime=store.append('runtime',{kind:'isolated_runtime_observation',runtime:INSTALLED_RUNTIME,isolation:{kind:'isolated_access_snapshot',home:'synthetic',cleanup_status:data.cleanup,permissions:{status:data.permissions},source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false},probe_only:true,transport_record:transport.record_ref,evaluation_model_calls:0});
 const probe=store.append('probe',{kind:'current_environment_probe',candidate_sha256:'code',candidate_sha256_after:'code',source_unchanged:true,status:'passed',evaluation_model_calls:0,transport_ref:transport.record_ref});
 const thread=store.append('params',params),instructionFile=join(directory,'instructions.txt');writeFileSync(instructionFile,instructions);
 const sent=join(directory,'stdin.jsonl');writeFileSync(sent,[{method:'thread/start',params},...(data.inference?[{method:'turn/start',params:{}}]:[])].map(x=>JSON.stringify(x)).join('\n'));
 const diagnostic=join(directory,'stderr.txt');writeFileSync(diagnostic,data.diagnostic);
 const environment={schema_version:'N05-ENVIRONMENT-0.2',source_kind:'actual_local_probe',readiness_scope:'pre_inference_only',directory,plan_sha256:'plan',candidate_sha256:'code',runtime_selection:INSTALLED_RUNTIME,observations:{probe,transport,runtime,thread_params:thread,instructions:readPath(instructionFile,{roots:[directory]}).descriptor,sent_messages:readPath(sent,{roots:[directory]}).descriptor,diagnostics:readPath(diagnostic,{roots:[directory]}).descriptor,control}};
 return {environment,runDirectory:directory,planHash:'plan',codeHash:'code',roots:[directory]};
}
function inspect(f){assert.equal(typeof contract.inspectEnvironmentBundle,'function');return contract.inspectEnvironmentBundle(f);}
test('valid bounded environment evidence passes all separate gates without declaring inference verified',()=>{const rows=inspect(fixture());assert.ok(rows.every(r=>r.status==='passed'));assert.ok(rows.some(r=>r.id==='ENV_INSTRUCTIONS'));});
for(const [name,change,id]of [
 ['unknown catalog',d=>d.observed.catalog.matching=[],'ENV_MODEL_METADATA'],
 ['metadata warning',d=>d.diagnostic='failed to load models cache: missing field','ENV_MODEL_METADATA'],
 ['loaded instruction',d=>d.observed.instruction_sources=['AGENTS.md'],'ENV_INSTRUCTIONS'],
 ['missing instruction evidence',d=>d.observed.instruction_sources=null,'ENV_INSTRUCTIONS'],
 ['tool exposed',d=>d.observed.mcp_inventory.servers=[{explicitly_disabled:true,tool_count:1,resource_count:0,resource_template_count:0}],'ENV_TOOLS'],
 ['cleanup failure',d=>d.cleanup='failed','ENV_ISOLATION'],
 ['private permissions unavailable',d=>d.permissions='unavailable','ENV_ISOLATION'],
 ['control suite failure',d=>d.local_status=1,'ENV_CONTROL'],
 ['control case omitted',d=>d.control_name_missing=true,'ENV_CONTROL'],
 ['stalled provider regressions omitted',d=>d.omit_stalled=true,'ENV_CONTROL'],
 ['unexpected inference',d=>d.inference=true,'ENV_PROBE'],
 ['effective effort drift',d=>d.observed.effective.effort='low','ENV_SETTINGS']
])test('environment rejects '+name,()=>{assert.notEqual(inspect(fixture(change)).find(r=>r.id===id).status,'passed');});
test('missing evidence is unavailable; readable contradictory evidence is failed',()=>{let f=fixture();f.environment.observations.transport.record_ref=join(f.runDirectory,'absent.json');assert.equal(inspect(f).find(r=>r.id==='ENV_SETTINGS').status,'unavailable');f=fixture(d=>d.observed.effective.model='other');assert.equal(inspect(f).find(r=>r.id==='ENV_SETTINGS').status,'failed');});
test('legacy self-reported environment label cannot pass live environment gate',async()=>{
 const f=fixture(),h=candidateSnapshot().sha256,store=new ArtifactStore(f.runDirectory),planDirectory=join(root,'plan');
 const legacy=store.append('legacy',{schema_version:'N05-ENVIRONMENT-0.1',source_kind:'actual_local_probe',directory:f.runDirectory,plan_sha256:readPath(join(planDirectory,'bundle-manifest.json'),{roots:[root]}).descriptor.sha256,candidate_sha256:h,auth_status:'available',model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',tools_disabled:true,observations:[f.environment.observations.probe]});
 const result=await preflightEvaluation({planDirectory,executionMode:'live',directory:f.runDirectory,environmentEvidenceRef:legacy,roots:[root]});
 assert.notEqual(result.checks.find(x=>x.id==='LIVE_ENVIRONMENT').status,'passed');
});
