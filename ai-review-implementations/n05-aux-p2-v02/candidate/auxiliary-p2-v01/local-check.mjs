import {authoredCollected as makeAuthored,writeAuthoredEvidence} from './authored-evidence.mjs';
import {withCaseReport} from './case-envelope.mjs';
import {createEnvironmentContract,inspectEnvironment,verifyEnvironmentTrace} from './environment-contract.mjs';
import {assessProcessRoles} from './process-roles.mjs';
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
const {plan,ref}=readFixedPlan(root,planPath,planHash),directory=join(root,'records/p2-v02',tag);fs.mkdirSync(directory);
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

function authoredCollected(c,options){return makeAuthored(root,c,options);}

async function simulatedBatch(name,edit=()=>{},controller=null){
 const p=clone(plan);p.output_rel=rel(join(directory,name));for(const c of p.cases)c.directory_rel=p.output_rel+'/'+c.id;
 const data=new Map(),calls=[];
 const result=await executeBatch({root,plan:p,planRef:ref,authorizationRef:testAuth,signal:controller?.signal},{inspectReadiness:()=>({status:'passed'}),simulatedAuthorization:()=>({status:'passed',evidence_origin:'authored_simulator_not_user_authorization'}),environmentProbe:()=>({status:'passed',evidence_origin:'authored_simulator_not_os_processes'}),
  ownedRun:async options=>{const c=p.cases.find(x=>x.id===options.shardId),f=authoredCollected(c,options);calls.push(c.id);fs.mkdirSync(options.directory);edit(c,f,p);writeAuthoredEvidence(options.directory,f);data.set(options.directory,f.collected);return {tests_started:1,job:f.collected.job};},
  collectShard:dir=>data.get(dir)});
 return {result,calls,plan:p};
}
await check('simulated eight-case sequence preserves two unavailable results',async()=>{const {result:r,calls}=await simulatedBatch('all-eight');assert.deepEqual(calls,plan.case_ids);assert.equal(r.status,'passed');assert.equal(r.outcomes.filter(x=>x.collection_status==='unavailable').length,2);assert.equal(r.actual_reproduction_cases_started,0);assert.equal(r.simulated_case_requests,8);});
await check('settled ordinary mismatch remains failed and retains other cases',async()=>{const {result:r,calls}=await simulatedBatch('ordinary-mismatch',(c,f)=>{if(c.id==='R02')f.collected.status='failed';});assert.equal(r.status,'failed');assert.equal(calls.length,8);assert.equal(r.outcomes[1].status,'failed');});
await check('unsettled owned job stops later cases without retry',async()=>{const {result:r,calls}=await simulatedBatch('unsettled',(c,f)=>{if(c.id==='R04')f.collected.job.active_processes=1;});assert.deepEqual(calls,['R01','R02','R03','R04']);assert.equal(r.stop_reason,'unsettled_owned_job');assert.equal(r.results.filter(x=>x.actual_status==='not_run').length,4);});
await check('dependency change stops the next case without touching source files',async()=>{const {result:r,calls}=await simulatedBatch('dependency-drift',(c,f,p)=>{if(c.id==='R01')p.required_files[0].sha256='0'.repeat(64);});assert.deepEqual(calls,['R01']);assert.equal(r.stop_reason,'source_or_original_preservation_failure');});
await check('pre-existing cancellation starts no probe or case',async()=>{const ac=new AbortController();ac.abort();const {result:r,calls}=await simulatedBatch('cancelled',()=>{},ac);assert.equal(calls.length,0);assert.equal(r.reason,'user_cancel');});
await check('unexpected error is not accepted as an expected unavailable case',()=>{const c=plan.cases[6],o=caseOptions(root,plan,ref,c),f=authoredCollected(c,o);f.collected.errors.push({code:'AUX_RESOURCE_INTEGRITY',status:'failed'});assert.equal(assessCase(c,f.expected,f.collected,f.report,f.evidence).status,'failed');});
await check('wrong owner cannot reuse an otherwise correct case result',()=>{const c=plan.cases[0],o=caseOptions(root,plan,ref,c),f=authoredCollected(c,o);f.report.owner_pid=999;assert.ok(assessCase(c,f.expected,f.collected,f.report,f.evidence).errors.includes('P2_HOST_RESULT_BINDING'));});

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
  assert.equal(cfg.local_containment_ms,195000);assert.equal(cfg.executable,process.execPath);
  if(input.p2_case){
   assert.equal(input.p2_case.plan_sha256,ref.sha256);assert.equal(cfg.p2_process_evidence,true);assert.deepEqual(cfg.p2_environment_contract,plan.environment_contract);
   assert.equal(hash(fs.readFileSync(join(cfg.directory,input.aux_plan.path))),input.aux_plan.sha256);
   assert.equal(fs.existsSync(join(cfg.directory,'environment-controller.json')),true);
  }else{
   assert.equal(input.aux_plan,undefined);assert.equal(cfg.p2_environment_contract,undefined);assert.equal(cfg.p2_process_evidence,undefined);
   assert.equal(cfg.env_remove.includes('NODE_TEST_WORKER_ID'),false);assert.equal(fs.existsSync(join(cfg.directory,'environment-controller.json')),false);
  }
  assert.equal(input.execution_context.scope,'diagnostic');assert.equal(input.args_override,false);
  const child=new EventEmitter();child.stdout=new EventEmitter();child.stderr=new EventEmitter();child.pid=123456;
  queueMicrotask(()=>{put(join(cfg.directory,'job-summary.json'),{status:'passed',evidence_origin:'authored_substituted_helper_not_os_job'});child.emit('close',0,null);});
  return child;
 };
 try{const m=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
  const o=caseOptions(root,plan,ref,plan.cases[0]);o.directory=join(directory,'owned-run-wiring');
  const r=await m.ownedRun(o);assert.equal(calls,1);assert.equal(r.status,'passed');
  const legacy=await m.ownedRun({...o,directory:join(directory,'owned-run-non-p2-wiring'),auxiliaryPlan:null,p2Case:null,p2EnvironmentContract:null,p2ProcessEvidence:false});
  assert.equal(calls,2);assert.equal(legacy.status,'passed');
 }finally{delete globalThis.__p2TestSpawn;}
});
await check('environment probe used no fixture and verified readable append failure',()=>{const p=JSON.parse(fs.readFileSync(join(root,plan.environment_ref.path)));assert.equal(p.status,'passed');assert.equal(p.fixture_processes_started,0);assert.equal(p.process_assignment_tested,false);assert.equal(p.journal_fault_probe,true);});
await check('environment stage contract explicitly adds Node worker identity',()=>{
 const c=createEnvironmentContract({Path:'private-value',SystemRoot:'private-value',NODE_OPTIONS:'remove-for-helper',N05_COLLECT_OLD:'discard-root'});
 assert.ok(!c.stages.helper_received.keys.includes('NODE_OPTIONS'));
 assert.ok(!c.stages.root.keys.includes('N05_COLLECT_OLD'));
 assert.deepEqual(c.stages.host.keys.filter(k=>!c.stages.root.keys.includes(k)),['NODE_TEST_CONTEXT','NODE_TEST_WORKER_ID']);
 assert.equal(JSON.stringify(c).includes('private-value'),false);
});
await check('case-insensitive duplicate environment keys fail closed',()=>assert.throws(()=>createEnvironmentContract({Path:'a',PATH:'b'}),e=>e.code==='P2_ENV_DUPLICATE_KEY'));
for(const stage of ['controller','helper_received','root','host']){
 await check('unexpected environment key blocks at '+stage,()=>{
  const env=Object.fromEntries(plan.environment_contract.stages[stage].keys.map(k=>[k,'value-must-not-escape']));env.P2_UNDECLARED_KEY='value-must-not-escape';
  const trace=inspectEnvironment(stage,env,plan.environment_contract,{run_id:'authored',shard_id:'R01',plan_sha256:ref.sha256});
  assert.equal(trace.status,'failed');assert.deepEqual(trace.added_keys,['P2_UNDECLARED_KEY']);assert.ok(!JSON.stringify(trace).includes('value-must-not-escape'));
 });
}
await check('missing worker identity is distinguished from an added key',()=>{
 const env=Object.fromEntries(plan.environment_contract.stages.host.keys.filter(k=>k!=='NODE_TEST_WORKER_ID').map(k=>[k,'test']));
 const r=inspectEnvironment('host',env,plan.environment_contract,{});assert.equal(r.status,'failed');assert.deepEqual(r.removed_keys,['NODE_TEST_WORKER_ID']);assert.equal(r.added_keys.length,0);
});
await check('stage traces cannot forge passed status or a different run binding',()=>{
 const c=plan.cases[0],f=authoredCollected(c,caseOptions(root,plan,ref,c)),identity={run_id:'N05-AUX-P2-R01',shard_id:'R01',plan_sha256:ref.sha256},trace=f.evidence.environment.traces.host;
 assert.equal(verifyEnvironmentTrace(trace,'host',plan.environment_contract,identity),true);
 const bad=clone(trace);bad.actual.keys.push('P2_UNKNOWN');assert.equal(verifyEnvironmentTrace(bad,'host',plan.environment_contract,identity),false);
 assert.equal(verifyEnvironmentTrace(trace,'host',plan.environment_contract,{...identity,shard_id:'R02'}),false);
});

async function envelope(name,mutate=()=>{},body=async()=>{}){
 const c=plan.cases[2],o=caseOptions(root,plan,ref,c),dir=join(directory,'envelope-'+name);fs.mkdirSync(dir);
 const env=Object.fromEntries(plan.environment_contract.stages.host.keys.map(k=>[k,'authored-value']));
 const args={id:c.id,scope:{root,directory:dir,input:{bindings:o.bindings,shard_id:c.id,execution_context:plan.execution_context,p2_case:o.p2Case}},environment:env,fixtureEnvironment:env};
 mutate(args);let caught=null,calls=0;
 try{await withCaseReport(args,async(...a)=>{calls++;await body(...a);});}catch(e){caught=e;}
 return {caught,calls,report:JSON.parse(fs.readFileSync(join(dir,'case-result.json'))),dir};
}
for(const [name,edit,code] of [
 ['scope',a=>a.scope.input.execution_context={scope:'formal_acceptance'},'P2_SCOPE_BINDING'],
 ['plan-hash',a=>a.scope.input.p2_case={...a.scope.input.p2_case,plan_sha256:'0'.repeat(64)},'P2_PLAN_BINDING'],
 ['plan-missing',a=>a.scope.input.p2_case={...a.scope.input.p2_case,plan_path:'records/p2-v02/absent-plan.json'},'ENOENT'],
 ['environment',a=>delete a.environment.NODE_TEST_WORKER_ID,'P2_ENVIRONMENT_BINDING'],
 ['fixture-environment',a=>a.fixtureEnvironment={},'P2_FIXTURE_ENVIRONMENT_BINDING']]){
 await check('early '+name+' failure persists its original cause before body',async()=>{const x=await envelope(name,edit);assert.equal(x.calls,0);assert.equal(x.caught.code,code);assert.equal(x.report.error.code,code);assert.equal(x.report.blocking,true);assert.equal(x.report.host_assertions,'failed');});
}
await check('ordinary body assertion remains a functional failure',async()=>{const x=await envelope('functional',()=>{},async()=>{throw new Error('authored functional mismatch');});assert.equal(x.calls,1);assert.equal(x.report.phase,'case_execution');assert.equal(x.report.blocking,false);assert.equal(x.report.host_assertions,'failed');});
await check('successful envelope writes a nonblocking completed report',async()=>{const x=await envelope('normal');assert.equal(x.caught,null);assert.equal(x.calls,1);assert.equal(x.report.phase,'complete');assert.equal(x.report.blocking,false);assert.equal(x.report.host_assertions,'passed');});
await check('untrusted missing scope has no output-directory fallback',async()=>assert.rejects(withCaseReport({id:'R03',scope:null},async()=>assert.fail('body must not run')),e=>e.code==='P2_SCOPE_UNAVAILABLE'));

for(const [name,edit,error] of [
 ['environment-failed',(c,f)=>{f.report.phase='environment_validation';f.report.host_assertions='failed';f.report.blocking=true;f.report.error={code:'P2_ENVIRONMENT_BINDING',message:'authored mismatch'};},null],
 ['missing-report',(c,f)=>{f.omitReport=true;},'P2_CASE_RESULT_MISSING'],
 ['invalid-report',(c,f)=>{f.invalidReport=true;},'P2_CASE_RESULT_INVALID'],
 ['missing-helper-trace',(c,f)=>{f.omitEnvironment='helper_received';},null],
 ['modified-trace',(c,f)=>{f.evidence.environment.traces.root.actual.keys.push('UNDECLARED_KEY');},null]]){
 await check('R03 '+name+' blocks R04-R08 and writes outer failure',async()=>{
  const x=await simulatedBatch('stop-'+name,(c,f)=>{if(c.id==='R03')edit(c,f);});
  assert.deepEqual(x.calls,['R01','R02','R03']);assert.equal(x.result.stop_reason,'preflight_or_binding_failure');assert.equal(x.result.results.filter(r=>r.actual_status==='not_run').length,5);
  const outer=JSON.parse(fs.readFileSync(join(root,x.plan.output_rel,'R03/outer-assessment.json')));
  assert.equal(outer.status,'failed');assert.equal(outer.requires_stop,true);
  if(error)assert.equal(outer.error.code,error);else if(name==='environment-failed')assert.equal(outer.case_failure.code,'P2_ENVIRONMENT_BINDING');
 });
}
await check('helper original failure survives missing case report',async()=>{
 const x=await simulatedBatch('helper-cause',(c,f)=>{if(c.id==='R01'){f.omitReport=true;f.collected.job.failure={code:'P2_ENVIRONMENT_BINDING',message:'helper_received'};}});
 assert.equal(x.calls.length,1);assert.equal(x.result.outcomes[0].source_failure.code,'P2_ENVIRONMENT_BINDING');
});

function roleFixture(){const c=plan.cases[0],f=authoredCollected(c,caseOptions(root,plan,ref,c));return {c,f};}
function roleResult(c,f){return assessProcessRoles(c,f.expected,f.collected,f.report,f.evidence.jobEvents);}
await check('verified support processes preserve total and role counts',()=>{const {c,f}=roleFixture(),r=roleResult(c,f);assert.equal(r.status,'passed');assert.deepEqual(r.counts,{root:1,host:1,auxiliary:1,support:2});assert.equal(r.total,5);});
for(const [name,mutate,want] of [
 ['same name outside pinned system path',(c,f)=>{f.collected.job.processes.at(-1).image='C:\\authored\\conhost.exe';},'P2_ROLE_IMAGE_IDENTITY'],
 ['right path wrong binary hash',(c,f)=>{f.collected.job.processes.at(-1).image_identity.sha256='0'.repeat(64);},'P2_ROLE_IMAGE_IDENTITY'],
 ['unavailable binary identity',(c,f)=>{f.collected.job.processes.at(-1).image_identity.status='unavailable';},'P2_ROLE_IMAGE_IDENTITY'],
 ['support substituted for target child',(c,f)=>{f.report.child_pid=2000;},'P2_ROLE_IMAGE_IDENTITY'],
 ['outside the owned Job',(c,f)=>{f.collected.job.processes.at(-1).in_owned_job=false;},'P2_ROLE_PROCESS_IDENTITY'],
 ['missing kernel creation identity',(c,f)=>{f.collected.job.processes.at(-1).creation_filetime=null;},'P2_ROLE_PROCESS_IDENTITY'],
 ['missing creation linkage',(c,f)=>{f.evidence.jobEvents.find(e=>e.event==='process_created'&&e.pid===2000).creation_filetime='999';},'P2_ROLE_CREATION_LINK'],
 ['wrong individual exit identity',(c,f)=>{f.evidence.jobEvents.find(e=>e.event==='process_exited'&&e.pid===2000).creation_filetime='999';},'P2_ROLE_EXIT_LINK'],
 ['missing exit evidence',(c,f)=>{f.collected.job.processes.at(-1).exit_observation=null;},'P2_ROLE_EXIT_LINK'],
 ['unknown additional process',(c,f)=>{const p=clone(f.collected.job.processes[1]);p.pid=9999;f.collected.job.processes.push(p);f.collected.job.total_processes++;},'P2_ROLE_IMAGE_IDENTITY'],
 ['duplicate PID accounting',(c,f)=>{f.collected.job.processes.at(-1).pid=10;},'P2_ROLE_ACCOUNTING'],
 ['root resume without assignment',(c,f)=>{f.evidence.jobEvents.find(e=>e.event==='root_assigned').event='not_assigned';},'P2_ROLE_ROOT_LINK'],
 ['unbound host',(c,f)=>{f.report.owner_pid=999;},'P2_ROLE_HOST_LINK'],
 ['aggregate count only',(c,f)=>{f.collected.job.total_processes=3;},'P2_ROLE_ACCOUNTING'],
 ['support pin without OS directory provenance',(c,f)=>{c.process_images.console_host={...c.process_images.console_host,source:'basename_only'};},'P2_ROLE_SUPPORT_POLICY']]){
 await check('role verifier rejects '+name,()=>{const original=roleFixture(),c=clone(original.c),f=original.f;mutate(c,f);const r=roleResult(c,f);assert.equal(r.status,'failed');assert.ok(r.errors.includes(want),JSON.stringify(r.errors));});
}
await check('unknown process blocks the next batch case',async()=>{const x=await simulatedBatch('unknown-role',(c,f)=>{if(c.id==='R02')f.collected.job.processes.at(-1).image_identity.sha256='0'.repeat(64);});assert.deepEqual(x.calls,['R01','R02']);assert.equal(x.result.stop_reason,'preflight_or_binding_failure');});
await check('missing host and a coincidentally matching total cannot pass',()=>{const {c,f}=roleFixture();f.collected.job.processes=f.collected.job.processes.filter(p=>p.pid!==11&&p.pid!==f.report.child_pid);f.collected.job.total_processes=3;const r=roleResult(c,f);assert.equal(r.status,'failed');assert.ok(r.errors.includes('P2_ROLE_COUNTS'));});
await check('support image drift blocks before another case',()=>{const p=clone(plan);p.support_image.sha256='0'.repeat(64);assert.ok(sourceIntegrity(root,p).changed_files.includes('support_image'));});
for(const count of [0,1])await check('verified support count '+count+' remains valid',()=>{
 const {c,f}=roleFixture(),removed=new Set(f.collected.job.processes.filter(p=>p.pid>=2000+count).map(p=>p.pid));
 f.collected.job.processes=f.collected.job.processes.filter(p=>!removed.has(p.pid));f.collected.job.total_processes=f.collected.job.processes.length;
 f.evidence.jobEvents=f.evidence.jobEvents.filter(e=>!removed.has(e.pid));f.evidence.jobEvents.forEach((e,i)=>e.seq=i+1);
 f.evidence.jobEvents.find(e=>e.event==='kernel_active_zero_verified').total=f.collected.job.total_processes;
 assert.equal(roleResult(c,f).status,'passed');
});
await check('third support process exceeds the fixed allowance',()=>{
 const {c,f}=roleFixture(),p=clone(f.collected.job.processes.at(-1));p.pid=2002;f.collected.job.processes.push(p);f.collected.job.total_processes++;
 assert.ok(roleResult(c,f).errors.includes('P2_ROLE_COUNTS'));
});
await check('kernel active zero can bound an unobserved individual exit',()=>{
 const {c,f}=roleFixture(),p=f.collected.job.processes.at(-1);p.exit_ms=null;p.exit_observation='kernel_job_active_zero';
 f.evidence.jobEvents=f.evidence.jobEvents.filter(e=>!(e.event==='process_exited'&&e.pid===p.pid));f.evidence.jobEvents.forEach((e,i)=>e.seq=i+1);
 assert.equal(roleResult(c,f).status,'passed');
 f.evidence.jobEvents.find(e=>e.event==='kernel_active_zero_verified').total++;
 assert.ok(roleResult(c,f).errors.includes('P2_ROLE_EXIT_LINK'));
});
await check('ordinary host assertion failure preserves failure and continues only with valid bindings',async()=>{
 const x=await simulatedBatch('ordinary-host-failure',(c,f)=>{if(c.id==='R02'){
  f.report.phase='case_execution';f.report.host_assertions='failed';f.report.error={code:'P2_CASE_ASSERTION',message:'authored functional mismatch'};
  f.collected.status='failed';f.collected.counts={...f.collected.counts,passed:0,failed:1};f.collected.job.root_exit_code=1;
 }});
 assert.equal(x.calls.length,8);assert.equal(x.result.status,'failed');assert.equal(x.result.stop_reason,null);
 assert.equal(x.result.outcomes[1].requires_stop,false);assert.ok(x.result.outcomes[1].errors.includes('P2_HOST_FUNCTIONAL_RESULT'));
});
await check('auxiliary PID mismatch blocks the following case',async()=>{
 const x=await simulatedBatch('aux-pid-mismatch',(c,f)=>{if(c.id==='R01')f.collected.auxiliary_evidence[0].eligible_pid=999999;});
 assert.deepEqual(x.calls,['R01']);assert.ok(x.result.outcomes[0].errors.includes('P2_AUX_CHILD_BINDING'));assert.equal(x.result.stop_reason,'preflight_or_binding_failure');
});
const vectors=[];
for(const stage of ['controller','helper_received','root','host']){
 const env=Object.fromEntries(plan.environment_contract.stages[stage].keys.map(k=>[k,'authored-value-not-a-secret'])),identity={run_id:'authored-cross-language',shard_id:'R03',plan_sha256:ref.sha256};
 vectors.push({stage,environment:env,identity,expected:inspectEnvironment(stage,env,plan.environment_contract,identity)});
 vectors.push({stage,environment:{...env,P2_UNEXPECTED:'authored-value-not-a-secret'},identity,expected:inspectEnvironment(stage,{...env,P2_UNEXPECTED:'authored-value-not-a-secret'},plan.environment_contract,identity)});
}
put(join(directory,'environment-contract-vectors.json'),{evidence_origin:'authored_test_values_only',contract:plan.environment_contract,vectors});

const failures=checks.filter(c=>c.status!=='passed');
const summary={schema_version:'N05-AUX-P2-LOCAL-CHECK-0.1',status:failures.length?'failed':'passed',checks:checks.length,passed:checks.length-failures.length,results:checks,plan:ref,evidence_scope:'static guards, authored simulated control flow and substituted helper spawn; no R01-R08 process execution',actual_reproduction_cases_started:0,actual_model_calls:0,P2:'not_run',P3:'not_run',P4:'not_run',R3_B:'undetermined',approval_expanded:false,user_final_semantic_review:'not_run'};
put(join(directory,'summary.json'),summary);
console.log(JSON.stringify({...summary,results:failures.map(x=>({name:x.name,error:x.error}))}));process.exitCode=failures.length?1:0;
