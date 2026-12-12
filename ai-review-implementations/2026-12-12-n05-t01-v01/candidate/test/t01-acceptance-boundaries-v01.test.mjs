import test from 'node:test';import assert from 'node:assert/strict';
import fs from 'node:fs';import {resolve,join,toNamespacedPath} from 'node:path';import {createHash,randomUUID} from 'node:crypto';
import {inspectAdditional,startAfterPreparation} from '../acceptance-v01/readiness.mjs';
import {aggregateFull,startFullIfReady,validateStages} from '../acceptance-v01/aggregate.mjs';
import {runStages} from '../acceptance-v01/stages.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),hash=b=>createHash('sha256').update(b).digest('hex');
const write=(root,path,v)=>{const b=Buffer.isBuffer(v)?v:Buffer.from(typeof v==='string'?v:JSON.stringify(v));const p=toNamespacedPath(join(root,path));fs.mkdirSync(toNamespacedPath(resolve(p,'..')),{recursive:true});fs.writeFileSync(p,b);return {path,sha256:hash(b),bytes:b.length};};
function fixture(count=5){
 const root=join(ROOT,'records/t01-v01/readiness-fixtures',randomUUID());fs.mkdirSync(root,{recursive:true});let files=[];const rebinding={};
 for(let i=0;i<count-2;i++){const path=i===0?'records/'+('long-path-segment/'.repeat(15))+'seed.txt':'records/seed-'+i+'.txt';const r=write(root,path,'authored local seed '+i);files.push({...r,historical_seed_sha256:r.sha256,target_rebinding_allowed:false});}
 for(const [path,value] of [['records/copy-completion.json',{target:'old-root',retained:'same'}],['records/preparation-dependencies.json',{historical_preparation:{record_ref:'old-root/preparation.json',bytes:1},retained:'same'}]]){
  const before=write(root,'before/'+path,JSON.stringify(value));const r={...before,path};files.push({...r,historical_seed_sha256:r.sha256,target_rebinding_allowed:true});
  if(path.endsWith('copy-completion.json'))value.target=root;else value.historical_preparation.record_ref=join(root,'records/preparation.json');
  const now=write(root,path,value);rebinding[path]={before_ref:before.path,current_sha256:now.sha256};
 }
 const manifest=write(root,'manifest.json',{files:files.map(({path,sha256,bytes})=>({path,sha256,bytes}))});
 const inventory={manifest:manifest.path,manifest_sha256:manifest.sha256,seed_count:count,files};const inv=write(root,'inventory.json',inventory);
 return {root,inventory,policy:{inventory:inv.path,inventory_sha256:inv.sha256,manifest:manifest.path,manifest_sha256:manifest.sha256,seed_count:count,rebinding}};
}
test('L09 full 4723 authored seed set and normal Windows long path pass; one missing blocks',()=>{
 const f=fixture(4723),ok=inspectAdditional(f.root,f.policy);assert.equal(ok.status,'passed');assert.equal(ok.verified_seeds,4723);assert.equal(ok.rebinding_verified,2);
 const missing=f.inventory.files[1].path;fs.unlinkSync(toNamespacedPath(join(f.root,missing)));const bad=inspectAdditional(f.root,f.policy);assert.equal(bad.status,'unavailable');assert.equal(bad.tests_started,0);assert.equal(bad.verified_seeds,4722);
});
test('L09 missing inventory or manifest is unavailable before spawn',()=>{
 for(const key of ['inventory','manifest']){const f=fixture();fs.unlinkSync(toNamespacedPath(join(f.root,f.policy[key])));const r=inspectAdditional(f.root,f.policy);assert.equal(r.status,'unavailable');assert.equal(r.tests_started,0);}
});
test('L09 production pre-spawn wrapper refuses an incomplete copy',async()=>{
 const f=fixture();let calls=0;const r=await startAfterPreparation({root:f.root,start:()=>{calls++;}});assert.notEqual(r.status,'passed');assert.equal(calls,0);assert.equal(r.tests_started,0);assert.equal(r.actual_model_calls,0);
});
for(const item of ['inventory','manifest','seed'])test('L10 modified '+item+' fails exact-byte readiness',()=>{
 const f=fixture(),path=item==='seed'?f.inventory.files[0].path:f.policy[item];fs.appendFileSync(toNamespacedPath(join(f.root,path)),'changed');const r=inspectAdditional(f.root,f.policy);assert.equal(r.status,'failed');assert.equal(r.tests_started,0);
});
test('L10 path escape is rejected even in an authored matching inventory',()=>{
 const f=fixture();f.inventory.files[0].path='../outside.txt';const m=write(f.root,'manifest.json',{files:f.inventory.files});f.inventory.manifest_sha256=m.sha256;f.policy.manifest_sha256=m.sha256;f.policy.inventory_sha256=write(f.root,'inventory.json',f.inventory).sha256;assert.equal(inspectAdditional(f.root,f.policy).status,'failed');
});
test('L10 changed non-location metadata cannot be legitimized by a new hash',()=>{
 const f=fixture(),path='records/copy-completion.json',p=join(f.root,path);const d=JSON.parse(fs.readFileSync(p));d.retained='changed';f.policy.rebinding[path].current_sha256=write(f.root,path,d).sha256;assert.equal(inspectAdditional(f.root,f.policy).status,'failed');
});
test('L10 wrong-root metadata and forged rebinding flag fail',()=>{
 const f=fixture(),path='records/copy-completion.json';f.policy.rebinding[path].current_sha256=write(f.root,path,{target:'different',retained:'same'}).sha256;assert.equal(inspectAdditional(f.root,f.policy).status,'failed');
 const g=fixture();g.inventory.files[0].target_rebinding_allowed=true;g.policy.inventory_sha256=write(g.root,'inventory.json',g.inventory).sha256;assert.equal(inspectAdditional(g.root,g.policy).status,'failed');
});
test('L11 exactly two location changes preserve original and current byte bindings',()=>{
 const f=fixture(),r=inspectAdditional(f.root,f.policy);assert.equal(r.status,'passed');assert.equal(r.rebinding_verified,2);for(const [path,p] of Object.entries(f.policy.rebinding)){assert.notEqual(hash(fs.readFileSync(join(f.root,p.before_ref))),hash(fs.readFileSync(join(f.root,path))));}
});
async function completeFixture(){
 const bindings={run_id:'authored-local',candidate_sha256:'a'.repeat(64),plan_sha256:'b'.repeat(64),test_inventory_sha256:'c'.repeat(64),dependency_inventory_sha256:'d'.repeat(64),runtime_version:process.version,executable_sha256:'e'.repeat(64)};
 const controller=new AbortController();const t01=await runStages({runId:bindings.run_id,bindings,owner:{signal:controller.signal,abort:r=>controller.abort(r),quiesce:async()=>{},poison:()=>{},snapshot:()=>({pid:process.pid,workers:[]})},prepare:()=>1,verify:()=>({worker_jobs:4,behavior_assertions:6})});
 const worker={pid:process.pid,run_id:bindings.run_id,thread_id:99,created_ms:t01.phases.verification.start_ms,exit_ms:t01.phases.cleanup.end_ms};t01.resources.workers=[structuredClone(worker)];
 const counts='tests 7\npass 7\nfail 0\ncancelled 0\nskipped 0\ntodo 0\n',files=['one.test.mjs','two.test.mjs'];
 const fixed={status:'passed',bindings,cases:Array.from({length:10},(_,i)=>({id:'T'+String(i+1).padStart(2,'0'),status:'passed',quiescent:true})),file_concurrency:1,repetitions:1,automatic_retry:false};
 return {provenance:'authored_local_fixture',spec:counts,tap:counts.split('\n').filter(Boolean).map(l=>'# '+l).join('\n'),required_files:files,executed_files:[...files],file_results:[{file:files[0],status:'passed',cases:3},{file:files[1],status:'passed',cases:4}],candidate_before:bindings.candidate_sha256,candidate_after:bindings.candidate_sha256,bindings,bindings_before:structuredClone(bindings),bindings_after:structuredClone(bindings),fixed,preparation_status:'passed',file_concurrency:4,repetitions:1,case_filter:null,automatic_retry:false,profile_changed:false,processes:[{run_id:bindings.run_id,pid:process.pid,parent_pid:process.ppid,closed:true,exit_code:0,signal:null,intervened:false,quiescent:true,owned_tree_observation_complete:true,observed_survivors:[]}],workers:[worker],t01};
}
const mutations={
 'spec-only':r=>delete r.tap,
 'count mismatch':r=>r.tap=r.tap.replace('tests 7','tests 8'),
 'missing file':r=>r.executed_files.pop(),
 'duplicate file':r=>r.executed_files.push(r.executed_files[0]),
 'changed code':r=>r.candidate_after='f'.repeat(64),
 'missing file accounting':r=>delete r.file_results,
 'different run':r=>r.t01.run_id='another-run',
 'duplicate phase boundary':r=>r.t01.events.push({...r.t01.events[0],seq:r.t01.events.length+1}),
 'missing PID':r=>delete r.processes[0].pid,
 'claimed cleanup without tree observation':r=>r.processes[0].owned_tree_observation_complete=false,
 'missing Worker exit':r=>r.workers.push({pid:process.pid,thread_id:99,run_id:r.bindings.run_id,created_ms:1,exit_ms:null}),
 'known failure with missing TAP':r=>{r.spec=r.spec.replace('fail 0','fail 1');delete r.tap;}
};
for(const [name,mutate] of Object.entries(mutations))test('L08/L12 acceptance rejects '+name,async()=>{const r=await completeFixture();mutate(r);const actual=aggregateFull(r);assert.equal(actual.accepted,false);assert.equal(actual.full_proof_issued,false);if(name==='known failure with missing TAP')assert.equal(actual.status,'failed');});
for(const change of ['failed','unquiesced'])test('L13 fixed ten '+change+' starts no full suite and never retries',async()=>{
 const r=await completeFixture();if(change==='failed')r.fixed.cases[2].status='failed';else r.fixed.cases[2].quiescent=false;let starts=0;const out=await startFullIfReady({fixed:r.fixed,bindings:r.bindings,start:()=>{starts++;}});assert.equal(starts,0);assert.equal(out.full_starts,0);assert.equal(out.gate.automatic_retry,false);assert.equal(out.gate.automatic_profile_change,false);
});
test('L14 authored complete evidence exercises acceptance but issues no real proof',async()=>{const r=await completeFixture(),out=aggregateFull(r);assert.equal(validateStages(r.t01).status,'passed');assert.equal(out.status,'passed');assert.equal(out.accepted,true);assert.equal(out.full_proof_issued,false);assert.equal(out.live_08_ready,false);assert.equal(out.provenance,'authored_local_fixture');});
