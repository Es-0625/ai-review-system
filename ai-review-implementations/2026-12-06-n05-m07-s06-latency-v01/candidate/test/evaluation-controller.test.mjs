import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,cpSync} from 'node:fs';
import {join,resolve} from 'node:path';
const base=resolve(import.meta.dirname,'../..'),plan=join(base,'plan');
const module=await import('../evaluation/controller.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const preflight=await import('../evaluation/preflight.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
function dir(tag){const p=join(base,'records/controller-tests');mkdirSync(p,{recursive:true});return mkdtempSync(join(p,tag+'-'));}
const slots=[{slot_id:'D01-R1-C',case_id:'D01',repeat:1,arm:'candidate'},{slot_id:'D01-R1-B',case_id:'D01',repeat:1,arm:'baseline'}];
test('local preflight verifies fixed plan but does not certify live environment',async()=>{
 assert.equal(typeof preflight.preflightEvaluation,'function');
 const r=await preflight.preflightEvaluation({planDirectory:plan,executionMode:'simulation',directory:dir('preflight')});
 assert.equal(r.status,'passed');assert.equal(r.live_environment_verified,false);assert.equal(r.actual_model_calls,0);
});

test('aggregate keeps explicit and unresolved dispatch counts unknown',async()=>{
 const {aggregateCounts}=await import('../evaluation/runner.mjs');
 assert.equal(typeof aggregateCounts,'function');
 assert.deepEqual(aggregateCounts([{status:'failed',actual_model_calls:null,simulated_model_calls:0}],'live'),{actual_model_calls:null,simulated_model_calls:0});
 assert.deepEqual(aggregateCounts([{status:'unknown'}],'simulation'),{actual_model_calls:0,simulated_model_calls:null});
 assert.deepEqual(aggregateCounts([{status:'not_run'}],'live'),{actual_model_calls:0,simulated_model_calls:0});
});

test('passing local proof cannot hide a failing or different raw test record',async()=>{
 const {ArtifactStore}=await import('../src/artifacts.mjs');const d=dir('proof'),store=new ArtifactStore(d),h=preflight.candidateSnapshot().sha256;
 const raw=store.append('tests',{exit_code:1,actual_model_calls:0,candidate_sha256:h,test_count:224,failed:1});
 const proof=store.append('proof',{exit_code:0,actual_model_calls:0,candidate_sha256:h,test_count:224,failed:0,raw_test_record:raw});
 const p=await preflight.preflightEvaluation({planDirectory:plan,executionMode:'live',directory:d,localCheckRef:proof});
 assert.equal(p.checks.find(x=>x.id==='LOCAL_CHECK').status,'unavailable');
});
test('live preflight refuses absent permission without invoking executor',async()=>{
 assert.equal(typeof preflight.preflightEvaluation,'function');
 const r=await preflight.preflightEvaluation({planDirectory:plan,executionMode:'live',directory:dir('denied')});
 assert.notEqual(r.status,'passed');assert.equal(r.actual_model_calls,0);
});
test('modified fixed case is detected before evaluation',async()=>{
 assert.equal(typeof preflight.preflightEvaluation,'function');const d=dir('mutation'),p=join(d,'plan');cpSync(plan,p,{recursive:true});writeFileSync(join(p,'cases/D01.sources.json'),'{}');
 const r=await preflight.preflightEvaluation({planDirectory:p,executionMode:'simulation',directory:join(d,'run')});assert.equal(r.status,'failed');
});
test('same fixed slots execute once and failure is retained without retry on resume',async()=>{
 assert.equal(typeof module.runSchedule,'function');let calls=0;const d=dir('schedule'),binding={plan_sha256:'a'.repeat(64),mode:'simulation'};
 const execute=async slot=>{calls++;if(slot.arm==='baseline')throw new Error('fixed synthetic failure');return {status:'completed',actual_model_calls:0};};
 const r=await module.runSchedule({slots,directory:d,binding,execute});
 assert.equal(calls,2);assert.equal(r[1].status,'failed');
 const again=await module.runSchedule({slots,directory:d,binding,execute});assert.equal(calls,2);assert.equal(again[1].status,'failed');
});

test('canary route failure stops remaining slots and stays stopped on resume',async()=>{
 const d=dir('canary');let calls=0;const options={slots,directory:d,binding:{mode:'simulation'},execute:async()=>{calls++;return {status:'failed',halt_remaining:true,halt_reason:'전송 경로 확인 불가',actual_model_calls:0};}};
 const r=await module.runSchedule(options);assert.equal(calls,1);assert.equal(r[1].status,'not_run');
 const again=await module.runSchedule(options);assert.equal(calls,1);assert.equal(again[1].status,'not_run');
});
test('started without finish blocks rerun and records result unknown',async()=>{
 assert.equal(typeof module.runSchedule,'function');let calls=0;const d=dir('unknown'),binding={mode:'simulation'};const sd=join(d,'slots',slots[0].slot_id);mkdirSync(sd,{recursive:true});writeFileSync(join(sd,'started.json'),JSON.stringify({slot:slots[0],binding})+'\n');
 const r=await module.runSchedule({slots:slots.slice(0,1),directory:d,binding,execute:async()=>{calls++;}});
 assert.equal(calls,0);assert.equal(r[0].status,'unknown');assert.equal(r[0].automatic_retry,false);
});
test('changed binding cannot reuse prior results',async()=>{
 assert.equal(typeof module.runSchedule,'function');const d=dir('binding');await module.runSchedule({slots:slots.slice(0,1),directory:d,binding:{v:1},execute:async()=>({status:'completed'})});
 await assert.rejects(module.runSchedule({slots:slots.slice(0,1),directory:d,binding:{v:2},execute:async()=>({status:'completed'})}),/binding|버전/);
});
test('same-condition comparison ignores only run ID and admission descriptor',()=>{
 assert.equal(typeof module.commonContentHash,'function');const x={request_identity:{run_id:'a',request_id:'r'},source_binding:{gate_record:{sha:'x'},f01_output_sha256:'y'},conditions:['keep']},y=structuredClone(x);y.request_identity.run_id='b';y.source_binding.gate_record={sha:'z'};
 assert.equal(module.commonContentHash(x),module.commonContentHash(y));y.conditions=['delete'];assert.notEqual(module.commonContentHash(x),module.commonContentHash(y));
});

