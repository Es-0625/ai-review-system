import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {EventEmitter} from 'node:events';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {collectShard} from '../acceptance-v02/collect.mjs';
import {makeFixture} from './aux-static-fixtures.mjs';
import {createJournal,bindAuxiliary,registerAuxiliary} from '../auxiliary-v01/journal.mjs';
import {inspectAuxReadiness,withAuxReadiness} from '../auxiliary-v01/readiness.mjs';
import {hash,put,safePath} from '../auxiliary-v01/common.mjs';

const root=resolve(import.meta.dirname,'../..');
const tag=process.argv[2];if(!/^p1-run-\d{2}$/.test(tag??''))throw new Error('Explicit unused P1 run ID required');
let admission,executionRequest;
try{executionRequest=JSON.parse(fs.readFileSync(safePath(root,process.argv[3]??'')));admission=inspectAuxReadiness(root,executionRequest);if(admission.ready&&executionRequest.phase!=='P1_static')admission={status:'failed',ready:false,errors:['AUX_P1_ENTRY_ONLY'],spawns_started:0,actual_model_calls:0};}
catch(e){admission={status:'failed',ready:false,errors:[e.code??'AUX_REQUEST_UNAVAILABLE'],spawns_started:0,actual_model_calls:0};}
put(join(root,'records/aux-v01',tag+'-admission.json'),admission);
if(!admission.ready){console.log(JSON.stringify({phase:'admission',...admission,static_variants_started:0}));process.exit(2);}
const dir=join(root,'records/aux-v01',tag);fs.mkdirSync(dir);
const spec=JSON.parse(fs.readFileSync(join(root,'aux-protocol-plan/reproduction-cases-v01.json')));
const results=[],extras=[];
for(const c of spec.static_cases){for(const [i,variant] of c.variants.entries()){
 const path=join(dir,c.id+'-'+String(i+1).padStart(2,'0'));let result;
 try{
  const f=makeFixture(root,path,c.id,variant),r=collectShard(path,{expectedBindings:f.input.bindings,expectedFiles:f.input.files,expectedConcurrency:1});put(join(path,'collected.json'),r);
  result={case_id:c.id,variant,expected:c.expected_evidence_status,actual:r.status,matched:r.status===c.expected_evidence_status,error_codes:r.errors.map(e=>e.code),eligible_assessments:r.auxiliary_evidence?.map(a=>({status:a.evidence_status,pid:a.eligible_pid,expectation:a.fixture_expectation})),path_kind:f.path_kind,actual_child_spawns:0};
 }catch(e){result={case_id:c.id,variant,expected:c.expected_evidence_status,actual:'harness_error',matched:false,error:e.message,stack:e.stack,actual_child_spawns:0};}
 results.push(result);
}}
function extra(name,fn){try{fn();extras.push({name,status:'passed'});}catch(e){extras.push({name,status:'failed',error:e.message,stack:e.stack});}}
const required={path:'candidate/test/aux-static-check.mjs',sha256:hash(fs.readFileSync(join(root,'candidate/test/aux-static-check.mjs')))};
const request={required_files:[required],phase:'P1_static',actual_model_execution_allowed:false,automatic_retry:false,R3_B:'undetermined',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false,user_final_semantic_review:'not_run'};
extra('exact existing static selection passes',()=>assert.equal(inspectAuxReadiness(root,request).ready,true));
extra('missing declared file stops before action',()=>{let called=0;const r=withAuxReadiness(root,{...request,required_files:[{path:'candidate/test/no-such-required-test.mjs',sha256:'a'.repeat(64)}]},()=>called++);assert.equal(called,0);assert.deepEqual(r.errors,['AUX_REQUIRED_FILE_MISSING']);});
extra('empty file list never discovers tests',()=>assert.equal(inspectAuxReadiness(root,{...request,required_files:[]}).ready,false));
extra('changed hash blocks',()=>assert.equal(inspectAuxReadiness(root,{...request,required_files:[{...required,sha256:'0'.repeat(64)}]}).ready,false));
extra('unready actual process phase blocks before action',()=>{let calls=0;const r=withAuxReadiness(root,{...request,phase:'P2_local_process',authorized:false,execution_ready:false,execution_argv:null,prior_static_status:'passed'},()=>calls++);assert.equal(calls,0);assert.equal(r.status,'unavailable');});
extra('formal and model scope remain blocked',()=>{assert.equal(inspectAuxReadiness(root,{...request,phase:'formal_acceptance'}).ready,false);assert.equal(inspectAuxReadiness(root,{...request,actual_model_execution_allowed:true}).ready,false);});
extra('approval scope and undetermined meaning cannot be expanded',()=>{assert.equal(inspectAuxReadiness(root,{...request,approval_ids_only:['DEC01','DEC02','DEC03','DEC04']}).ready,false);assert.equal(inspectAuxReadiness(root,{...request,R3_B:'approved'}).ready,false);});
extra('unregistered transport handle is rejected',()=>assert.throws(()=>bindAuxiliary({},{executable:process.execPath,args:[],environment:{},workingDirectory:root,artifactDirectory:dir}),/AUX_UNREGISTERED_HANDLE/));

// A scripted EventEmitter exercises the writer. It is explicitly not an OS child.
const baseIntent=JSON.parse(fs.readFileSync(join(dir,'S01-01/aux/aux-static/intent.json')));
function scripted(name,body){const p=join(dir,'writer-'+name);const journal=createJournal({directory:p,intent:{...baseIntent,invocation_id:name,owner_pid:process.pid}});const proc=new EventEmitter();proc.pid=12345;let kills=0;proc.kill=()=>{kills++;return true;};journal.attempt();journal.attach(proc);proc.emit('spawn');body(journal,proc,()=>kills,p);}
extra('writer records actual event order and separate code/signal',()=>scripted('order',(j,p,k,d)=>{j.stop(p,'caller_cancel');p.emit('exit',null,'SIGTERM');p.emit('close',null,'SIGTERM');assert.equal(j.finish({transport_status:'cancelled'}).status,'recorded');const rows=fs.readFileSync(join(d,'events.jsonl'),'utf8').trim().split('\n').map(JSON.parse);assert.deepEqual(rows.map(r=>r.event),['spawn_attempt','spawn_observed','control_requested','control_result','exit_observed','close_observed']);assert.equal(rows.at(-1).code,null);assert.equal(k(),1);}));
extra('closed child repeated control cannot kill again',()=>scripted('closed',(j,p,k)=>{p.emit('exit',0,null);p.emit('close',0,null);j.stop(p,'caller_cancel');assert.equal(k(),0);assert.equal(j.finish().status,'recorded');assert.equal(j.finish().already_finalized,true);}));
extra('async error remains distinct from synchronous return',()=>scripted('async-error',(j,p,k,d)=>{j.stop(p,'caller_cancel');p.emit('error',Object.assign(new Error('sensitive detail not persisted'),{code:'EPIPE'}));p.emit('exit',0,null);p.emit('close',0,null);j.finish();const text=fs.readFileSync(join(d,'events.jsonl'),'utf8'),rows=text.trim().split('\n').map(JSON.parse);assert.ok(rows.some(r=>r.event==='process_error'&&r.code==='EPIPE'));assert.ok(rows.some(r=>r.event==='control_result'&&r.result==='sent'));assert.ok(!text.includes('sensitive detail'));}));
extra('storage failure after spawn still permits owned cleanup',()=>scripted('storage',(j,p,k,d)=>{fs.renameSync(join(d,'events.jsonl'),join(d,'events-before-failure.jsonl'));fs.mkdirSync(join(d,'events.jsonl'));j.stop(p,'caller_cancel');p.emit('exit',null,'SIGTERM');p.emit('close',null,'SIGTERM');assert.equal(k(),1);assert.equal(j.finish().status,'unavailable');}));
extra('wrong process object cannot be stopped',()=>scripted('ownership',(j,p,k)=>{assert.throws(()=>j.stop({pid:p.pid,kill:p.kill},'caller_cancel'),/AUX_STOP_OWNERSHIP/);p.emit('exit',0,null);p.emit('close',0,null);j.finish();assert.equal(k(),0);}));
extra('pending cleanup request is recorded without a second kill',()=>scripted('pending-reuse',(j,p,k,d)=>{j.stop(p,'caller_cancel');j.stop(p,'cleanup');p.emit('exit',null,'SIGTERM');p.emit('close',null,'SIGTERM');j.finish();const rows=fs.readFileSync(join(d,'events.jsonl'),'utf8').trim().split('\n').map(JSON.parse),requests=rows.filter(r=>r.event==='control_requested'),results=rows.filter(r=>r.event==='control_result');assert.equal(requests.length,2);assert.notEqual(requests[0].control_id,requests[1].control_id);assert.equal(results[1].reused_control_id,requests[0].control_id);assert.equal(results[1].api_invoked,false);assert.equal(results[1].api_return,null);assert.equal(k(),1);}));
extra('valid observation with mismatched expectation cannot pass collection',()=>{const p=join(dir,'expectation-mismatch'),f=makeFixture(root,p,'S01','authored_expectation_mismatch');const r=collectShard(p,{expectedBindings:f.input.bindings,expectedFiles:f.input.files,expectedConcurrency:1});put(join(p,'collected.json'),r);assert.equal(r.status,'failed');assert.equal(r.auxiliary_evidence[0].evidence_status,'passed');assert.equal(r.auxiliary_evidence[0].fixture_expectation,'mismatched');assert.equal(r.auxiliary_evidence[0].functional.status,'failed');assert.ok(r.errors.some(e=>e.code==='AUX_EXPECTATION_MISMATCH'));});
extra('both adapters preserve pre-dispatch controls and use optional hooks',()=>{for(const f of ['transport/appserver.mjs','transport-latency-v01/appserver.mjs']){const t=fs.readFileSync(join(root,'candidate',f),'utf8');for(const marker of ['auxiliaryObservation=null','bindAuxiliary','auxiliary?.attempt()','auxiliary?.attach(proc)','stopChild','auxiliary.finish'])assert.ok(t.includes(marker),f+':'+marker);if(f.includes('latency'))for(const marker of ['requireLiveScope();','await Promise.race','finalCheck()!==true'])assert.ok(t.includes(marker));}});
extra('registered host binds exact invocation without changing child environment',()=>{
 const local=join(dir,'registration'),f=makeFixture(root,local,'S01','natural_zero_complete');
 const env={N05_COLLECT_ROOT:root,N05_COLLECT_DIR:local,N05_COLLECT_SHARD_ID:f.input.shard_id,N05_COLLECT_BINDINGS_SHA:f.input.bindings_sha256,N05_ACCEPTANCE_RUN_ID:f.input.bindings.run_id,N05_ACCEPTANCE_BINDINGS:JSON.stringify(f.input.bindings)};
 const prior=Object.fromEntries(Object.keys(env).map(k=>[k,process.env[k]]));Object.assign(process.env,env);
 try{const h=registerAuxiliary('S01');assert.throws(()=>registerAuxiliary('S01'),/AUX_DUPLICATE_REGISTRATION/);const profile={};const artifact=join(local,'transport');const j=bindAuxiliary(h,{executable:process.execPath,args:[join(root,'candidate/test/support/fake-appserver.mjs').replaceAll('\\','/'),'success'],environment:profile,workingDirectory:root,artifactDirectory:artifact});assert.deepEqual(profile,{});const p=new EventEmitter();p.pid=22222;p.kill=()=>true;j.attempt();j.attach(p);p.emit('spawn');p.emit('exit',0,null);p.emit('close',0,null);assert.equal(j.finish().status,'recorded');assert.throws(()=>bindAuxiliary(h,{}),/AUX_UNREGISTERED_HANDLE/);}finally{for(const [k,v] of Object.entries(prior))if(v===undefined)delete process.env[k];else process.env[k]=v;}
});
extra('first malformed accounting evidence remains failed',()=>{const p=join(root,'records/aux-v01/p1-run-01/S13-01');assert.ok(fs.existsSync(p),'Historical failed artifact required');const input=JSON.parse(fs.readFileSync(join(p,'input.json')));const r=collectShard(p,{expectedBindings:input.bindings,expectedFiles:input.files,expectedConcurrency:1});assert.equal(r.status,'failed');assert.ok(r.errors.some(e=>e.code==='PROCESS_ACCOUNTING'));});
for(const file of ['transport/appserver.mjs','transport-latency-v01/appserver.mjs']){
 const name='actual adapter rejects invalid handle before substituted spawn: '+file;
 try{
  let source=fs.readFileSync(join(root,'candidate',file),'utf8');
  // Only this imported test copy replaces spawn; it cannot create an OS child.
  source=source.replace("import {spawn} from 'node:child_process';","const spawn=()=>{globalThis.__auxStaticSpawnAttempts++;throw new Error('TEST_SPAWN_FORBIDDEN');};");
  source=source.replace("import {requireLiveScope} from './scope.mjs';","const requireLiveScope=()=>{}; // authored local graph only");
  source=source.replace(/from '([^']+)'/g,(all,s)=>s.startsWith('.')?"from '"+pathToFileURL(resolve(join(root,'candidate',file,'..'),s)).href+"'":all);
  globalThis.__auxStaticSpawnAttempts=0;
  const module=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
  await assert.rejects(module.runAppServer({inputBytes:Buffer.from('{}'),instructions:'authored static fixture',artifactDirectory:join(dir,'adapter-'+(file.includes('latency')?'latency':'plain')),workingDirectory:root,executable:process.execPath,prefixArgs:[join(root,'candidate/test/support/fake-appserver.mjs'),'success'],environment:{},auxiliaryObservation:{}}),/AUX_UNREGISTERED_HANDLE/);
  assert.equal(globalThis.__auxStaticSpawnAttempts,0);extras.push({name,status:'passed',actual_child_spawns:0});
 }catch(e){extras.push({name,status:'failed',error:e.message,stack:e.stack});}finally{delete globalThis.__auxStaticSpawnAttempts;}
}
const failed=results.filter(r=>!r.matched),extraFailures=extras.filter(r=>r.status!=='passed');
const summary={schema_version:'N05-AUX-P1-RESULT-0.1',status:failed.length||extraFailures.length?'failed':'passed',scope:'authored static evidence plus scripted writer, readiness and source wiring checks; not actual child processes',runtime:{node_version:process.version,platform:process.platform,executable_sha256:hash(fs.readFileSync(process.execPath))},cases:16,variants:results.length,matched:results.length-failed.length,mismatched:failed.length,extra_checks:extras.length,extra_passed:extras.length-extraFailures.length,results,extras,actual_child_spawns:0,actual_model_calls:0,P2:'not_run',P3:'not_run',P4:'not_run',R3_B:'undetermined',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false,user_final_semantic_review:'not_run',full_proof_issued:false};
put(join(dir,'summary.json'),summary);
console.log(JSON.stringify({status:summary.status,variants:summary.variants,matched:summary.matched,extra_checks:extras.length,extra_passed:summary.extra_passed,failures:failed.map(r=>({variant:r.variant,expected:r.expected,actual:r.actual,codes:r.error_codes,error:r.error})),extra_failures:extraFailures.map(r=>({name:r.name,error:r.error})),actual_child_spawns:0,actual_model_calls:0}));
process.exitCode=summary.status==='passed'?0:1;
