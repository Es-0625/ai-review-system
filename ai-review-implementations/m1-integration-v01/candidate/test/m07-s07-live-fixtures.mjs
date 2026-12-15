import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,readPath,jsonBytes,sha256} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {REQUIRED_CONTROL_TESTS} from '../evaluation/environment.mjs';
import {REQUIRED_V05_TESTS} from '../controller-v05/preflight.mjs';
import {REQUIRED_V05_PROBE_TESTS} from '../controller-v05/environment.mjs';
import {REQUIRED_LIVE18_TESTS} from '../controller-v06/conditions.mjs';
import {REQUIRED_CONNECTION_TESTS} from '../controller-s07-live-v01/local-proof.mjs';
export {fs,join,resolve,ArtifactStore,readPath,jsonBytes,sha256,candidateSnapshot};
export const ROOT=resolve(import.meta.dirname,'../..');
export const ORIGIN='authored_synthetic_connection_test_not_operational_evidence';
export const names=[...REQUIRED_CONTROL_TESTS,...REQUIRED_V05_TESTS,...REQUIRED_V05_PROBE_TESTS,...REQUIRED_LIVE18_TESTS,...REQUIRED_CONNECTION_TESTS];
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
let sandbox;
export function syntheticProof(store,code,patch={}){
 const raw={origin:ORIGIN,full_suite:true,candidate_sha256:code,candidate_sha256_after:code,exit_code:0,signal:null,error:null,failed:0,cancelled:0,skipped:0,todo:0,passed:2000,actual_model_calls:0,test_count:2000,stdout:names.map(n=>'✔ '+n+' (1ms)').join('\n'),...patch};
 const raw_test_record=store.append('synthetic-full-proof-raw',raw);
 return store.append('synthetic-full-proof',{origin:ORIGIN,schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:code,exit_code:0,failed:0,actual_model_calls:0,test_count:2000,raw_test_record});
}
async function prepareSandbox(){
 if(sandbox)return sandbox;
 const base=join(ROOT,'records/connection-s07-v01/sandboxes');fs.mkdirSync(base,{recursive:true});
 const directory=fs.mkdtempSync(join(base,'s-'));
 for(const entry of fs.readdirSync(ROOT,{withFileTypes:true}))if(entry.isDirectory()&&entry.name!=='records')fs.cpSync(join(ROOT,entry.name),join(directory,entry.name),{recursive:true,errorOnExist:true,force:false});
 const helpers=read(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json')).files.map(x=>x.path);
 for(const rel of [...helpers,'records/current-user-request.md','records/routing-preflight-v01/current-user-request.md','records/live-connection-v01/current-user-request.md','records/connection-v01/current-user-request.md','records/connection-s07-v01/current-user-request.md']){
  const file=join(directory,rel);fs.mkdirSync(resolve(file,'..'),{recursive:true});fs.copyFileSync(join(ROOT,rel),file);
 }
 const changes=[];
 function replaceModule(rel,source){const file=join(directory,rel),before=fs.readFileSync(file);fs.writeFileSync(file,source);changes.push({path:rel,original_sha256:sha256(before),test_sha256:sha256(source)});}

 // External executable bytes belong to this authored synthetic fixture only.
 // Retain the real byte-hash comparison instead of returning a canned pass.
 const runtimeBytes=Buffer.from('Authored synthetic runtime bytes; never executable or operational evidence.\n');
 const runtimePath=join(directory,'records/synthetic-runtime.bin');
 fs.writeFileSync(runtimePath,runtimeBytes,{flag:'wx'});
 const runtimeByteFixture={path:'records/synthetic-runtime.bin',sha256:sha256(runtimeBytes),bytes:runtimeBytes.length,source_kind:'authored_synthetic_bytes',installed_runtime_validated:false};
 const environmentPath='candidate/evaluation/environment.mjs',environmentSource=fs.readFileSync(join(directory,environmentPath),'utf8');
 const runtimeNeedle='sha256(readFileSync(INSTALLED_RUNTIME.executable))===INSTALLED_RUNTIME.sha256';
 assert.equal(environmentSource.split(runtimeNeedle).length,2,'Exactly one external runtime-byte boundary is required');
 replaceModule(environmentPath,environmentSource.replace(runtimeNeedle,`sha256(readFileSync(new URL('../../records/synthetic-runtime.bin',import.meta.url)))===${JSON.stringify(runtimeByteFixture.sha256)}`));
 replaceModule('candidate/controller-v06/provenance.mjs',`// Test-owned provenance substitution; every result has a synthetic origin marker.\nexport function inspectOperationalProvenance(){return {test_only:true,origin:${JSON.stringify(ORIGIN)}};}\n`);
 replaceModule('candidate/transport-s07-live-v01/appserver.mjs',"export {runSyntheticAppServer as runAppServer} from '../test/support/s07-connection-runtime.mjs';\n");
 replaceModule('candidate/transport-s07-live-v01/runtime-operations.mjs',`import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';export {INSTALLED_RUNTIME};
export async function verifyRuntimeSelection(value){if(JSON.stringify(value)!==JSON.stringify(INSTALLED_RUNTIME))throw new Error('Synthetic runtime selection differs');return INSTALLED_RUNTIME;}
export async function withIsolatedHome(options,callback){const value=await callback({workingDirectory:${JSON.stringify(directory)},environment:{},secrets:[]});return {value,isolation:{kind:'isolated_access_snapshot',permissions:{status:'passed'},cleanup_status:'passed',source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false,origin:${JSON.stringify(ORIGIN)}}};}\n`);
 fs.writeFileSync(join(directory,'synthetic-origin.json'),jsonBytes({origin:ORIGIN,actual_model_calls:0,network_calls:0,runtime_byte_fixture:runtimeByteFixture,replaced_modules:changes}));
 sandbox=directory;return directory;
}
export async function liveFixture(config={}){
 const root=await prepareSandbox(),api=name=>import(pathToFileURL(join(root,'candidate/controller-s07-live-v01',name+'.mjs')));
 const {loadLive18Plan}=await api('plan'),plan=loadLive18Plan();
 const base=join(root,'records/live-connection-v01/s07-live-v01');fs.mkdirSync(base,{recursive:true});
 const directory=fs.mkdtempSync(join(base,'f-')),store=new ArtifactStore(directory);
 store.append('synthetic-origin',{origin:ORIGIN,actual_model_calls:0,network_calls:0});
 const code=candidateSnapshot(join(root,'candidate')).sha256,localCheckRef=syntheticProof(store,code);
 const quote='Synthetic fixture only: evaluate the fixed eighteen outputs and connection checks.';
 const requestRef=store.writeBytes('synthetic-request',quote,'md'),controlFile=join(directory,'control.json');
 const control={schema_version:'N05-M07-LIVE18-CONTROL-0.6',action:'none',authorized:true,revision:1,plan_sha256:plan.plan_sha256,candidate_sha256:code,directory,request:requestRef};
 fs.writeFileSync(controlFile,jsonBytes(control));
 const authorizationRef=store.append('synthetic-permission',{schema_version:'N05-M07-LIVE18-PERMISSION-0.6',source_kind:'explicit_user_message',user_message:requestRef,authorization_quote:quote,live_evaluation:true,environment_probe:true,planned:18,generation_calls:0,batch_ids:['EP01','EP02','EP03'],automatic_next_batch:false,automatic_retries:0,scope:plan.manifest.scope,plan_sha256:plan.plan_sha256,base_plan_sha256:plan.base.plan_sha256,candidate_sha256:code,directory,control:readPath(controlFile,{roots:[root]}).descriptor,local_check:localCheckRef});
 fs.writeFileSync(join(directory,'test-options.json'),jsonBytes({...config,origin:ORIGIN,controlFile}));
 const options={executionMode:'live',directory,batchId:'EP01',requestRef,controlFile,localCheckRef,authorizationRef};
 const probe=await api('environment'),runner=await api('runner');
 return {root,directory,store,plan,options,controlFile,control,code,api,read,invocations:()=>fs.existsSync(join(directory,'synthetic-invocations.jsonl'))?fs.readFileSync(join(directory,'synthetic-invocations.jsonl'),'utf8').trim().split('\n').map(JSON.parse):[],probe:async(batchId='EP01')=>{
  const result=await probe.probeLive18Environment({...options,batchId});
  return result;
 },run:async(batchId,environmentEvidenceRef)=>runner.runLive18Batch({...options,batchId,environmentEvidenceRef})};
}
