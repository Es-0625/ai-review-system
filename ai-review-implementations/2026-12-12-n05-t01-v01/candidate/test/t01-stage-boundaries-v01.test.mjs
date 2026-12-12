import nodeTest from 'node:test';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {once} from 'node:events';
import {setTimeout as pause} from 'node:timers/promises';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import fs from 'node:fs';
import test,{ownedScope,ownWorker} from './m07-latency-test-lifecycle.mjs';
import {runStages,LIMITS} from '../acceptance-v01/stages.mjs';
import {supervise} from '../acceptance-v01/supervisor.mjs';
import {validateStages} from '../acceptance-v01/aggregate.mjs';
const limits={preparation:200,verification:300,cleanup:300},metrics={worker_jobs:4,behavior_assertions:6};
const busy=ms=>{const end=performance.now()+ms;while(performance.now()<end){}};
function harness(){const controller=new AbortController();let poisoned=false;return {signal:controller.signal,abort:r=>controller.abort(r),quiesce:async()=>{},poison:()=>{poisoned=true;},snapshot:()=>({pid:process.pid,resources:0,workers:[]}),get poisoned(){return poisoned;}};}
nodeTest('L01 production budgets remain 30/20/5/60/70 seconds',()=>{assert.deepEqual(LIMITS,{preparation:30000,verification:20000,cleanup:5000,native_case_watchdog:60000,external_case_containment:70000});});
test('L01 normal phases share native owner and wait for real Worker exit',async()=>{
 let worker;const r=await runStages({owner:ownedScope(),runId:'normal',limits,prepare:async()=>{await pause(1);return 42;},verify:async v=>{assert.equal(v,42);worker=ownWorker(new Worker("const {parentPort}=require('node:worker_threads');parentPort.on('message',x=>parentPort.postMessage(x));",{eval:true}));for(let i=0;i<4;i++){const next=once(worker,'message');worker.postMessage(i);assert.equal((await next)[0],i);}return metrics;}});
 assert.equal(r.status,'passed');assert.equal(worker.threadId,-1);assert.equal(validateStages(r).status,'passed');assert.equal(r.resources.workers.length,1);
});
for(const [label,make] of [['missing',()=>Object.assign(new Error('seed absent'),{status:'unavailable',code:'ENOENT'})],['error',()=>new Error('invalid seed')]])nodeTest('L02 preparation '+label+' prevents verification',async()=>{
 let starts=0;const r=await runStages({owner:harness(),runId:label,limits,prepare:()=>{throw make();},verify:()=>{starts++;}});assert.equal(starts,0);assert.equal(r.phases.verification.status,'not_run');assert.equal(r.status,label==='missing'?'unavailable':'failed');
});
nodeTest('L02 preparation deadline waits for late body and prevents next dispatch',async()=>{
 const o=harness();let ended=false,starts=0;const r=await runStages({owner:o,runId:'prep-timeout',limits:{...limits,preparation:10},prepare:async()=>{await pause(40);ended=true;return 1;},verify:()=>{starts++;}});assert.equal(r.status,'failed');assert.equal(r.phases.verification.status,'not_run');assert.equal(starts,0);assert.equal(ended,true);assert.equal(r.phases.cleanup.status,'passed');
});
nodeTest('L03 verification timeout rejects late success and retains observed elapsed',async()=>{
 let late=0;const r=await runStages({owner:harness(),runId:'verify-timeout',limits:{...limits,verification:10},prepare:()=>1,verify:async()=>{await pause(40);late++;return metrics;}});assert.equal(late,1);assert.equal(r.status,'failed');assert.equal(r.phases.verification.status,'failed');assert.ok(r.phases.verification.elapsed_ms>10);assert.equal(r.verification_observed,null);assert.equal(r.native_result,'not_collected_here');
});
for(const phase of ['preparation','verification'])nodeTest('L04 blocked event loop late return fails '+phase,async()=>{
 const r=await runStages({owner:harness(),runId:'blocked-'+phase,limits:{...limits,[phase]:5},prepare:()=>{if(phase==='preparation')busy(25);return 1;},verify:()=>{if(phase==='verification')busy(25);return metrics;}});assert.equal(r.status,'failed');assert.equal(r.phases[phase].errors[0].code,'ELAPSED_OVER_LIMIT');assert.ok(r.phases[phase].elapsed_ms>5);
});
for(const phase of ['preparation','verification'])test('L05 cancellation during '+phase+' quiesces owned Worker',async()=>{
 const owner=ownedScope();let worker,lateDispatch=0;const work=async()=>{worker=ownWorker(new Worker('setInterval(()=>{},1000)',{eval:true}));setTimeout(()=>owner.abort(new Error('authored user stop')),10);await assert.rejects(pause(100,undefined,{signal:owner.signal}),{name:'AbortError'});if(!owner.signal.aborted)lateDispatch++;};
 const r=await runStages({owner,runId:'cancel-'+phase,limits,prepare:phase==='preparation'?work:()=>1,verify:phase==='verification'?work:()=>{lateDispatch++;}});assert.equal(r.status,'failed');assert.equal(r.phases.cleanup.status,'passed');assert.equal(lateDispatch,0);assert.equal(worker.threadId,-1);
});
nodeTest('L06 known body failure wins over unavailable cleanup and poisons admission',async()=>{
 const owner=harness();owner.quiesce=()=>new Promise(()=>{});const r=await runStages({owner,runId:'bad-cleanup',limits:{...limits,cleanup:10},prepare:()=>1,verify:()=>{throw new Error('original assertion failure');}});assert.equal(r.status,'failed');assert.equal(r.phases.verification.errors[0].message,'original assertion failure');assert.equal(r.phases.cleanup.status,'unavailable');assert.equal(r.phases.cleanup.end_ms,null);assert.equal(owner.poisoned,true);
});
nodeTest('L06 late cleanup completion over its limit cannot pass',async()=>{
 const owner=harness();owner.quiesce=async()=>busy(15);const r=await runStages({owner,runId:'late-cleanup',limits:{...limits,cleanup:5},prepare:()=>1,verify:()=>metrics});assert.equal(r.status,'failed');assert.equal(r.phases.cleanup.status,'failed');assert.equal(owner.poisoned,true);
});
for(const mode of ['native-timeout','sync-stall'])nodeTest('L07 external owned containment '+mode,{timeout:15000},async()=>{
 const r=await supervise({args:['--test-reporter=tap',fileURLToPath(new URL('./support/t01-owned-child-v01.mjs',import.meta.url)),mode],cwd:resolve(import.meta.dirname,'../..'),containmentMs:1200,exitGraceMs:3000});
 const dir=resolve(import.meta.dirname,'../../records/t01-v01/child-boundary-results');fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(resolve(dir,mode+'-'+process.pid+'.json'),JSON.stringify(r,null,2),{flag:'wx'});
 assert.equal(r.intervened,true);assert.equal(r.status,'failed');assert.equal(r.closed,true);assert.equal(r.quiescent,true);assert.equal(r.declared_descendants.length,1);assert.deepEqual(r.observed_survivors,[]);assert.equal(r.full_proof_eligible,false);
 // The intentionally retained child prevents final TAP completion. Preserve
 // its native timeout event; do not invent a terminal cancelled summary.
 if(mode==='native-timeout'){assert.match(r.stdout,/failureType: 'testTimeoutFailure'/);assert.match(r.stdout,/test timed out after 30ms/);assert.doesNotMatch(r.stdout,/^# tests /m);}
 const next=await supervise({args:['-e','process.stdout.write("next after quiescence")'],cwd:resolve(import.meta.dirname,'../..'),containmentMs:1000,exitGraceMs:1000});assert.equal(next.status,'passed');
});
nodeTest('L08 cleanup without required Worker observations blocks acceptance',async()=>{
 const owner=harness();owner.snapshot=()=>({pid:process.pid,workers:[{thread_id:5,created_ms:1,exit_ms:null}]});const r=await runStages({owner,runId:'missing-exit',limits,prepare:()=>1,verify:()=>metrics});assert.equal(r.status,'unavailable');assert.equal(r.accepted,false);assert.equal(owner.poisoned,true);
});
nodeTest('L08 record write failure cannot issue a passing stage record',async()=>{
 const r=await runStages({owner:harness(),runId:'record-failure',limits,prepare:()=>1,verify:()=>metrics,record:()=>{throw new Error('disk unavailable');}});assert.equal(r.status,'unavailable');assert.equal(r.accepted,false);assert.ok(r.errors.length>0);
});
