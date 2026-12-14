import fs from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
import {EventEmitter} from 'node:events';
import assert from 'node:assert/strict';
import {readFixedPlan,inspectReadiness,inspectAuthorization,caseOptions} from './plan.mjs';
import {executeBatch,sourceIntegrity} from './pipeline.mjs';
import {assessCase} from './assessment.mjs';
import {hash,put} from '../auxiliary-v01/common.mjs';

const root=resolve(import.meta.dirname,'../..'),[planPath,planHash,tag]=process.argv.slice(2);
if(!/^local-check-\d{2}$/.test(tag??'')||process.argv.length!==5)throw new Error('Explicit plan hash and unused local-check ID required');
const {plan,ref}=readFixedPlan(root,planPath,planHash),directory=join(root,'records/p2-v01',tag);fs.mkdirSync(directory);
const checks=[],clone=x=>structuredClone(x),rel=p=>relative(root,p).replaceAll('\\','/');
async function check(name,fn){try{await fn();checks.push({name,status:'passed'});}catch(e){checks.push({name,status:'failed',error:e.message,stack:e.stack});}}
function deny(edit,code){const p=clone(plan);edit(p);const r=inspectReadiness(root,p);assert.equal(r.technical_ready,false);assert.ok(r.errors.includes(code),JSON.stringify(r.errors));}
await check('complete fixed preparation passes without execution',()=>{const r=inspectReadiness(root,plan);assert.equal(r.status,'passed',JSON.stringify(r.errors));assert.equal(r.actual_reproduction_cases_started,0);assert.equal(r.execution_authorized,false);});
await check('missing selected host blocks without fallback discovery',()=>deny(p=>p.required_files[0].path='candidate/auxiliary-p2-v01/cases/missing.test.mjs','P2_REQUIRED_FILE_MISSING'));
await check('empty exact file selection blocks',()=>deny(p=>p.required_files=[],'P2_REQUIRED_FILES_EMPTY'));
await check('changed dependency hash blocks',()=>deny(p=>p.required_files[0].sha256='0'.repeat(64),'P2_REQUIRED_FILE_CHANGED'));
await check('duplicate or missing case blocks',()=>deny(p=>p.cases[1]=p.cases[0],'P2_EXACT_CASE_SET'));
await check('modified child arguments block',()=>deny(p=>p.cases[0].argv_template[1]='different','P2_CASE_ARGUMENTS_OR_ENVIRONMENT'));
await check('modified inherited environment shape blocks',()=>deny(p=>p.cases[2].environment.has_node_options=false,'P2_CASE_ARGUMENTS_OR_ENVIRONMENT'));
await check('R05 cannot use an existing runtime as an absent target',()=>deny(p=>p.cases[4].executable.path=process.execPath,'P2_AUTHORED_MISSING_TARGET'));
await check('ordinary R08 cannot acquire the auxiliary exemption',()=>deny(p=>p.cases[7].registered=true,'P2_CASE_SCOPE'));
await check('diagnostic protection cannot change silently',()=>deny(p=>p.policy.outer_case_ms=196000,'P2_POLICY_BINDING'));
await check('formal execution cannot use this preparation',()=>deny(p=>p.scope='formal_acceptance','P2_EXECUTION_SCOPE'));
await check('actual model calls remain forbidden',()=>deny(p=>p.actual_model_execution_allowed=true,'P2_AUTOMATION_SCOPE'));
await check('automatic retry remains forbidden',()=>deny(p=>p.automatic_retry=true,'P2_AUTOMATION_SCOPE'));
await check('R3-B cannot be promoted',()=>deny(p=>p.R3_B='approved','P2_APPROVAL_SCOPE'));
await check('DEC01-03 approval scope cannot expand',()=>deny(p=>p.approval_ids_only.push('DEC04'),'P2_APPROVAL_SCOPE'));
await check('user final meaning cannot be inferred',()=>deny(p=>p.user_final_semantic_review='approved','P2_APPROVAL_SCOPE'));
await check('original live latency gate still blocks',async()=>{const m=await import('../transport-latency-v01/appserver.mjs');await assert.rejects(m.runAppServer({}),e=>e.code==='LIVE_SCOPE_NOT_ENABLED');});
await check('derived local adapter rejects callers outside observation scope',async()=>{const m=await import('./local-latency-adapter.mjs');await assert.rejects(m.runAppServer({}),e=>e.code==='P2_LOCAL_FIXTURE_SCOPE_REQUIRED');});

function authorization(name,approved=true,planDigest=ref.sha256){
 const path=join(directory,name+'.json');put(path,{schema_version:'N05-AUX-P2-AUTHORIZATION-0.1',approved,scope:'P2_local_process',plan_sha256:planDigest,case_ids:plan.case_ids,repeats_per_case:1,actual_model_execution_allowed:false,evidence_origin:'authored_test_only_not_user_authorization'});
 return {path:rel(path),sha256:hash(fs.readFileSync(path))};
}
const falseAuth=authorization('unapproved',false),testAuth=authorization('simulated-authorization');
await check('preparation authorization does not authorize execution',()=>assert.equal(inspectAuthorization(root,falseAuth,ref).execution_authorized,false));
await check('authorization for a different plan blocks',()=>assert.equal(inspectAuthorization(root,authorization('wrong-plan',true,'0'.repeat(64)),ref).execution_authorized,false));
await check('missing authorization is unavailable',()=>assert.equal(inspectAuthorization(root,{},ref).status,'unavailable'));
await check('authored test authorization cannot authorize actual execution',()=>assert.equal(inspectAuthorization(root,testAuth,ref).execution_authorized,false));
await check('changed fixed-plan digest blocks the next execution boundary',()=>assert.ok(sourceIntegrity(root,plan,{planRef:{...ref,sha256:'0'.repeat(64)}}).changed_files.includes('execution_plan')));
await check('changed authorization digest blocks the next execution boundary',()=>assert.ok(sourceIntegrity(root,plan,{authorizationRef:{...falseAuth,sha256:'0'.repeat(64)}}).changed_files.includes('execution_authorization')));
await check('changed runtime digest blocks the next execution boundary',()=>{const p=clone(plan);p.node.sha256='0'.repeat(64);assert.ok(sourceIntegrity(root,p).changed_files.includes('node_runtime'));});
await check('unauthorized entry invokes neither probe nor owned runner',async()=>{let calls=0;const r=await executeBatch({root,plan,planRef:ref,authorizationRef:falseAuth},{ownedRun:async()=>calls++,environmentProbe:()=>calls++});assert.equal(calls,0);assert.equal(r.P2,'not_run');assert.equal(fs.existsSync(join(root,plan.output_rel)),false);});

function authoredCollected(c,options){
 const e=JSON.parse(fs.readFileSync(join(root,c.expectation_ref.path))),pid=1000+Number(c.id.slice(1));
 const processes=[{pid:10},{pid:11},...(c.id==='R05'?[]:[{pid}])];
 const a=c.registered?[{case_id:c.id,evidence_status:e.expected_collection_status,fixture_expectation:c.id==='R07'?'unverified':'matched',functional:{status:c.id==='R07'?'unverified':'passed'}}]:[];
 const collected={status:e.expected_collection_status,bindings:options.bindings,shard_id:c.id,counts:e.expected_native,files:[{host_pid:11}],job:{owned_tree_observation_complete:true,quiescent:true,active_processes:0,root_exit_code:0,interventions:[],total_processes:e.expected_job_processes,processes},errors:e.required_collection_errors.map(code=>({code,status:'unavailable'})),auxiliary_evidence:a};
 const report={evidence_origin:'authored_simulator_not_os_processes',case_id:c.id,run_id:options.bindings.run_id,shard_id:c.id,owner_pid:11,host_assertions:'passed',child_pid:c.id==='R05'?null:pid,spawn_error:c.id==='R05'?'ENOENT':null,actual_model_calls:0};
 if(e.expected_fake_dispatches!==undefined)report.transport={turn_start_dispatch_count:e.expected_fake_dispatches,status:e.expected_transport_status};
 if(c.id==='R04')report.fake_dispatch_receipt={pid,dispatches:1,actual_model_calls:0};
 return {collected,report,expected:e};
}
async function simulatedBatch(name,edit=()=>{},controller=null){
 const p=clone(plan);p.output_rel=rel(join(directory,name));for(const c of p.cases)c.directory_rel=p.output_rel+'/'+c.id;
 const data=new Map(),calls=[];
 const result=await executeBatch({root,plan:p,planRef:ref,authorizationRef:testAuth,signal:controller?.signal},{inspectReadiness:()=>({status:'passed'}),simulatedAuthorization:()=>({status:'passed',evidence_origin:'authored_simulator_not_user_authorization'}),environmentProbe:()=>({status:'passed',evidence_origin:'authored_simulator_not_os_processes'}),
  ownedRun:async options=>{const c=p.cases.find(x=>x.id===options.shardId),f=authoredCollected(c,options);calls.push(c.id);fs.mkdirSync(options.directory);edit(c,f,p);put(join(options.directory,'case-result.json'),f.report);data.set(options.directory,f.collected);return {tests_started:1,job:f.collected.job};},
  collectShard:dir=>data.get(dir)});
 return {result,calls,plan:p};
}
await check('simulated eight-case sequence preserves two unavailable results',async()=>{const {result:r,calls}=await simulatedBatch('all-eight');assert.deepEqual(calls,plan.case_ids);assert.equal(r.status,'passed');assert.equal(r.outcomes.filter(x=>x.collection_status==='unavailable').length,2);assert.equal(r.actual_reproduction_cases_started,0);assert.equal(r.simulated_case_requests,8);});
await check('settled ordinary mismatch remains failed and retains other cases',async()=>{const {result:r,calls}=await simulatedBatch('ordinary-mismatch',(c,f)=>{if(c.id==='R02')f.collected.status='failed';});assert.equal(r.status,'failed');assert.equal(calls.length,8);assert.equal(r.outcomes[1].status,'failed');});
await check('unsettled owned job stops later cases without retry',async()=>{const {result:r,calls}=await simulatedBatch('unsettled',(c,f)=>{if(c.id==='R04')f.collected.job.active_processes=1;});assert.deepEqual(calls,['R01','R02','R03','R04']);assert.equal(r.stop_reason,'unsettled_owned_job');assert.equal(r.results.filter(x=>x.actual_status==='not_run').length,4);});
await check('dependency change stops the next case without touching source files',async()=>{const {result:r,calls}=await simulatedBatch('dependency-drift',(c,f,p)=>{if(c.id==='R01')p.required_files[0].sha256='0'.repeat(64);});assert.deepEqual(calls,['R01']);assert.equal(r.stop_reason,'source_or_original_preservation_failure');});
await check('pre-existing cancellation starts no probe or case',async()=>{const ac=new AbortController();ac.abort();const {result:r,calls}=await simulatedBatch('cancelled',()=>{},ac);assert.equal(calls.length,0);assert.equal(r.reason,'user_cancel');});
await check('unexpected error is not accepted as an expected unavailable case',()=>{const c=plan.cases[6],o=caseOptions(root,plan,ref,c),f=authoredCollected(c,o);f.collected.errors.push({code:'AUX_RESOURCE_INTEGRITY',status:'failed'});assert.equal(assessCase(c,f.expected,f.collected,f.report).status,'failed');});
await check('wrong owner cannot reuse an otherwise correct case result',()=>{const c=plan.cases[0],o=caseOptions(root,plan,ref,c),f=authoredCollected(c,o);f.report.owner_pid=999;assert.ok(assessCase(c,f.expected,f.collected,f.report).errors.includes('P2_HOST_RESULT_BINDING'));});

await check('owned runner writes auxiliary bindings before the substituted helper spawn',async()=>{
 let source=fs.readFileSync(join(root,'candidate/acceptance-v02/owned-run.mjs'),'utf8');
 for(const marker of ["import {spawn} from 'node:child_process';","const ROOT=resolve(import.meta.dirname,'../..');",'const base=import.meta.dirname,'])assert.equal(source.split(marker).length-1,1,'Exact test substitution must be present once: '+marker);
 source=source.replace("import {spawn} from 'node:child_process';","const spawn=(...args)=>globalThis.__p2TestSpawn(...args);");
 source=source.replace("const ROOT=resolve(import.meta.dirname,'../..');",'const ROOT='+JSON.stringify(root)+';');
 source=source.replace('const base=import.meta.dirname,','const base='+JSON.stringify(join(root,'candidate/acceptance-v02'))+',');
 source=source.replace(/from '([^']+)'/g,(all,s)=>s.startsWith('.')?"from '"+pathToFileURL(resolve(root,'candidate/acceptance-v02',s)).href+"'":all);
 assert.equal(source.includes("from 'node:child_process'"),false,'Test copy cannot retain the real spawn import');
 let calls=0;
 globalThis.__p2TestSpawn=(executable,args,options)=>{
  calls++;assert.equal(executable,plan.python.path);assert.equal(options.windowsHide,true);
  const cfg=JSON.parse(fs.readFileSync(args[1])),input=JSON.parse(fs.readFileSync(join(cfg.directory,'input.json')));
  assert.equal(cfg.local_containment_ms,195000);assert.equal(cfg.executable,process.execPath);assert.equal(input.p2_case.plan_sha256,ref.sha256);
  assert.equal(hash(fs.readFileSync(join(cfg.directory,input.aux_plan.path))),input.aux_plan.sha256);
  assert.equal(input.execution_context.scope,'diagnostic');assert.equal(input.args_override,false);
  const child=new EventEmitter();child.stdout=new EventEmitter();child.stderr=new EventEmitter();child.pid=123456;
  queueMicrotask(()=>{put(join(cfg.directory,'job-summary.json'),{status:'passed',evidence_origin:'authored_substituted_helper_not_os_job'});child.emit('close',0,null);});
  return child;
 };
 try{const m=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
  const o=caseOptions(root,plan,ref,plan.cases[0]);o.directory=join(directory,'owned-run-wiring');
  const r=await m.ownedRun(o);assert.equal(calls,1);assert.equal(r.status,'passed');
 }finally{delete globalThis.__p2TestSpawn;}
});
await check('environment probe used no fixture and verified readable append failure',()=>{const p=JSON.parse(fs.readFileSync(join(root,plan.environment_ref.path)));assert.equal(p.status,'passed');assert.equal(p.fixture_processes_started,0);assert.equal(p.process_assignment_tested,false);assert.equal(p.journal_fault_probe,true);});
const failures=checks.filter(c=>c.status!=='passed');
const summary={schema_version:'N05-AUX-P2-LOCAL-CHECK-0.1',status:failures.length?'failed':'passed',checks:checks.length,passed:checks.length-failures.length,results:checks,plan:ref,evidence_scope:'static guards, authored simulated control flow and substituted helper spawn; no R01-R08 process execution',actual_reproduction_cases_started:0,actual_model_calls:0,P2:'not_run',P3:'not_run',P4:'not_run',R3_B:'undetermined',approval_expanded:false,user_final_semantic_review:'not_run'};
put(join(directory,'summary.json'),summary);
console.log(JSON.stringify({...summary,results:failures.map(x=>({name:x.name,error:x.error}))}));process.exitCode=failures.length?1:0;
