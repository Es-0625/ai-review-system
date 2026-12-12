import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {randomUUID} from 'node:crypto';
import {factsFromCollected,assessTimeAxes} from '../time-v01/assess.mjs';
import {POLICY,REQUIRED_PHASES} from '../time-v01/policy.mjs';
import {summarizeTrace} from '../time-v01/trace.mjs';
import {ownedRun,hash} from '../acceptance-v02/owned-run.mjs';
import {collectShard} from '../acceptance-v02/collect.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),BASE=join(ROOT,'records/time-v01/local-controls');
const counts={test_count:1,passed:1,failed:0,cancelled:0,skipped:0,todo:0};
const job={quiescent:true,owned_tree_observation_complete:true,active_processes:0,interventions:[]};
const facts=(patch={})=>({record_integrity:'passed',native_passed:true,assertion_failed:false,native_timeout:false,native_error:null,duration_ms:75000,job:structuredClone(job),...patch});
const assess=(f=facts(),opts={})=>assessTimeAxes(f,{observation:{status:'passed'},...opts});
const requirement=limit=>({...POLICY,performance_requirement:{limit,unit:'ms',source_ref:'authored-local-performance-requirement'}});
const collected=()=>({bindings:{run_id:'authored',candidate_sha256:'authored'},counts:{...counts},tap_counts:{...counts},files:[{cases:[{status:'passed',details:{duration_ms:75000}}]}],job:structuredClone(job),errors:[]});
test('TIME01 completed assertions beyond legacy cutoff remain functionally passed with no speed requirement',()=>{const r=assess();assert.equal(r.functional.status,'passed');assert.equal(r.performance.status,'not_assessed');assert.equal(r.legacy_comparison.observed_over,true);assert.equal(r.diagnostic_completed,true);assert.equal(r.full_acceptance_proof_issued,false);assert.equal(r.normal_duration_calibrated,false);});
test('TIME02 explicit performance failure does not rewrite functional success',()=>{const r=assess(facts(),{policy:requirement(60000)});assert.equal(r.functional.status,'passed');assert.equal(r.performance.status,'failed');assert.equal(r.diagnostic_completed,false);});
test('TIME03 sourced performance requirement can pass independently',()=>assert.equal(assess(facts(),{policy:requirement(80000)}).performance.status,'passed'));
test('TIME04 absent source cannot create a speed requirement',()=>{const p=requirement(60000);p.performance_requirement.source_ref='';assert.equal(assess(facts(),{policy:p}).record_integrity,'failed');});
test('TIME05 wrong time unit is rejected rather than silently converted',()=>{const p=requirement(60);p.performance_requirement.unit='seconds';assert.equal(assess(facts(),{policy:p}).record_integrity,'failed');});
test('TIME06 native timeout is incomplete functionality rather than a wrong answer',()=>{const r=assess(facts({native_passed:false,native_timeout:true}));assert.equal(r.functional.status,'not_completed');assert.equal(r.safety.status,'settled');assert.equal(r.diagnostic_completed,false);});
test('TIME07 an explicit assertion failure retains priority over interruption',()=>assert.equal(assess(facts({native_passed:false,native_timeout:true,assertion_failed:true})).functional.status,'failed'));
test('TIME08 containment intervention never produces a completed diagnostic',()=>{const r=assess(facts({native_passed:false,job:{...job,interventions:['AUTHORED_LOCAL_CONTAINMENT']}}));assert.equal(r.functional.status,'not_completed');assert.equal(r.safety.status,'forced_stop');assert.equal(r.diagnostic_completed,false);});
test('TIME09 completed assertions with unconfirmed cleanup stay blocked',()=>{const r=assess(facts({job:{...job,quiescent:false,active_processes:1}}));assert.equal(r.functional.status,'passed');assert.equal(r.safety.status,'unavailable');assert.equal(r.diagnostic_completed,false);});
test('TIME10 a partial trace does not rewrite functional evidence or calibrate normal time',()=>{const r=assess(facts(),{observation:{status:'partial'}});assert.equal(r.functional.status,'passed');assert.equal(r.diagnostic_completed,false);assert.equal(r.normal_duration_calibrated,false);});
test('TIME11 an unknown execution error cannot be labelled an assertion failure',()=>assert.equal(assess(facts({native_passed:false,native_error:{code:'EIO'}})).functional.status,'not_completed'));
test('TIME12 contradictory native outcomes fail validation',()=>assert.equal(assess(facts({native_timeout:true})).record_integrity,'failed'));
test('TIME13 invalid duration is rejected',()=>assert.equal(assess(facts({duration_ms:-1})).record_integrity,'failed'));
test('TIME14 a legacy cutoff boundary is descriptive only',()=>{const r=assess(facts({duration_ms:60000}));assert.equal(r.legacy_comparison.observed_over,false);assert.equal(r.performance.status,'not_assessed');});
test('TIME15 no source-record verification means no trusted functional pass',()=>assert.equal(assess(factsFromCollected(collected())).functional.status,'unverified'));
test('TIME16 mismatched TAP totals block trust',()=>{const c=collected();c.tap_counts.passed=0;assert.equal(factsFromCollected(c,{rawHashesVerified:true}).record_integrity,'unavailable');});
test('TIME17 an ownership or binding error cannot be excused as a timeout',()=>{const c=collected();c.errors=[{code:'INPUT_BINDING'}];assert.equal(factsFromCollected(c,{rawHashesVerified:true}).record_integrity,'unavailable');});
test('TIME18 skipped output is not completed functionality',()=>{const c=collected();c.counts.passed=c.tap_counts.passed=0;c.counts.skipped=c.tap_counts.skipped=1;const r=assess(factsFromCollected(c,{rawHashesVerified:true}));assert.equal(r.functional.status,'not_completed');});
test('TIME19 native timeout source remains trusted as an interruption, not a pass',()=>{const c=collected();c.counts.passed=c.tap_counts.passed=0;c.counts.cancelled=c.tap_counts.cancelled=1;c.files[0].cases[0]={status:'failed',details:{duration_ms:60001,error:{failureType:'testTimeoutFailure'}}};c.errors=[{code:'KNOWN_NATIVE_FAILURE'},{code:'NATIVE_TOTALS'},{code:'CASE_FILE_FAILURE'},{code:'PROCESS_FAILURE'}];const r=assess(factsFromCollected(c,{rawHashesVerified:true}));assert.equal(r.record_integrity,'passed');assert.equal(r.functional.status,'not_completed');});
test('TIME20 an unfinished case does not get a performance pass',()=>assert.equal(assess(facts({native_passed:false,native_timeout:true}),{policy:requirement(90000)}).performance.status,'not_assessed'));
test('TIME21 duplicate or absent native cases are not trusted',()=>{const c=collected();c.files[0].cases.push(c.files[0].cases[0]);assert.equal(factsFromCollected(c,{rawHashesVerified:true}).record_integrity,'unavailable');});

async function nativeControl(name,id,body){
 fs.mkdirSync(BASE,{recursive:true});const dir=join(BASE,'run-'+randomUUID()),file=join(BASE,'fixture-'+randomUUID()+'.test.mjs');
 const support=pathToFileURL(join(ROOT,'candidate/test/support/phase-observer.mjs')).href;
 fs.writeFileSync(file,`import test from 'node:test';import assert from 'node:assert/strict';import {setTimeout as delay} from 'node:timers/promises';import {phaseContext,phaseAsync,phaseEvent} from ${JSON.stringify(support)};\n${body}`,{flag:'wx'});
 const bindings={run_id:randomUUID(),candidate_sha256:'authored-local-boundary-fixture'},pattern='^'+name+'$';
 await ownedRun({root:ROOT,directory:dir,files:[file],bindings,shardId:id,pattern,diagnosticTraceCases:{[name]:id},localContainmentMs:15000});
 const c=collectShard(dir,{expectedBindings:bindings,expectedFiles:[file],expectedPattern:pattern,expectedConcurrency:1});
 const verified=c.raw?.every(r=>hash(fs.readFileSync(join(dir,r.path)))===r.sha256)===true;
 return {c,dir,f: factsFromCollected(c,{rawHashesVerified:verified})};
}
test('TIME22 real native completion with trace remains valid after an observational one-millisecond threshold',{timeout:20000},async()=>{
 const name='authored slow success';const body=`test('${name}',async()=>phaseContext('U01',async()=>{for(const stage of ${JSON.stringify(REQUIRED_PHASES)})await phaseAsync(stage,()=>delay(5));assert.equal(2+2,4);phaseEvent('diagnostic.assertions_complete',{status:'passed'});}));`;
 const {c,dir,f}=await nativeControl(name,'U01',body);assert.equal(c.status,'passed');
 const observation=summarizeTrace(join(dir,'phase'),{caseId:'U01',collected:c});const r=assess(f,{policy:{...POLICY,legacy_comparison_ms:1},observation});assert.equal(r.functional.status,'passed');assert.equal(r.legacy_comparison.observed_over,true);assert.equal(r.diagnostic_completed,true);
 const forged=structuredClone(c);forged.files[0].host_pid=0;assert.equal(summarizeTrace(join(dir,'phase'),{caseId:'U01',collected:forged}).status,'failed');
});
test('TIME23 real native timeout preserves cancelled output and cleanup',{timeout:20000},async()=>{
 const {c,f}=await nativeControl('authored native timeout','U02',"test('authored native timeout',{timeout:40},async()=>phaseContext('U02',async()=>new Promise(()=>{})));\n");
 assert.equal(c.counts.cancelled,1);assert.equal(c.job.quiescent,true);const r=assess(f);assert.equal(r.functional.status,'not_completed');assert.equal(r.diagnostic_completed,false);
});
test('TIME24 real native assertion failure stays a functional failure',{timeout:20000},async()=>{
 const {c,f}=await nativeControl('authored assertion failure','U03',"test('authored assertion failure',()=>phaseContext('U03',()=>assert.equal(1,2)));\n");
 assert.equal(c.counts.failed,1);assert.equal(assess(f).functional.status,'failed');assert.equal(c.job.quiescent,true);
});
test('TIME25 unavailable trace cannot claim measured phases',()=>{const r=summarizeTrace(join(BASE,'not-created-'+randomUUID()),{caseId:'U01',collected:{files:[],job:{processes:[]},workers:[]}});assert.equal(r.status,'unavailable');assert.equal(r.phases.length,0);});
