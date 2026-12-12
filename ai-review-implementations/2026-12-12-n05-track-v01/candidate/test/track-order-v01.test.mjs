import test,{observe,currentSignal} from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {heldMonitor,periodicReady} from './support/track-fixture-v01.mjs';
import {fixture,ROOT,fs,join,delay} from './m07-latency-fixtures.mjs';

test('track order early periodic check passes gates before reply hold is armed',{timeout:15000},async()=>{
 const f=fixture(),h=await heldMonitor(f,'valid',{armed:false}),m=h.monitor,response={authored:true};let operationDone=false,settled=false;
 try{
  await m.gate('before_track');const pending=m.track(async()=>{
   await observe(()=>Atomics.load(h.state,3)>0,{label:'real early unarmed periodic checker'});assert.equal(Atomics.load(h.state,0),0);
   await m.gate('before_actual_dispatch');await m.gate('transport_event');h.arm();await periodicReady(h.state);operationDone=true;return response;
  });pending.then(()=>{settled=true;},()=>{settled=true;});await observe(()=>operationDone||settled,{label:'transport settlement boundary'});await delay(20);
  assert.equal(operationDone,true);assert.equal(settled,false);h.release();assert.equal(await pending,response);
  const checks=m.audit().generations;assert.ok(checks.some(r=>r.checkpoint==='before_actual_dispatch'&&r.status==='passed'));assert.ok(checks.some(r=>r.checkpoint==='transport_event'&&r.status==='passed'));
  f.store.append('track-order-unarmed-then-armed',{required_checks_passed:true,pending_drain_retained:true,actual_model_calls:0});
 }finally{h.release();await m.dispose();}assert.equal(h.worker.threadId,-1);
});

test('track order early armed reply keeps required gate blocked until explicit cancellation',{timeout:15000},async()=>{
 const f=fixture(),ac=new AbortController();f.options.signal=AbortSignal.any([currentSignal(),ac.signal]);const h=await heldMonitor(f,'valid'),m=h.monitor;let entered=false,settled=false,dispatches=0,pending;
 try{
  await m.gate('before_track');pending=m.track(async()=>{await periodicReady(h.state);entered=true;await m.gate('before_actual_dispatch');dispatches++;});pending.then(()=>{settled=true;},()=>{settled=true;});
  await observe(()=>entered,{label:'required gate behind held reply'});await delay(20);assert.equal(settled,false);assert.equal(dispatches,0);ac.abort('Authored explicit cancellation');await assert.rejects(pending);assert.equal(m.signal.aborted,true);assert.equal(dispatches,0);
  f.store.append('track-order-original-risk-retained',{gate_blocked:true,dispatches,actual_model_calls:0});
 }finally{h.release();await m.dispose();}assert.equal(h.worker.threadId,-1);
});

test('track order native timeout owns held Worker and quiesces before next test',{timeout:20000},()=>{
 const f=fixture(),directory=join(f.directory,'owned-timeout-child');fs.mkdirSync(directory);
 const run=spawnSync(process.execPath,[join(ROOT,'candidate/test/support/track-timeout-fixture-v01.mjs'),directory],{encoding:'utf8',timeout:15000,maxBuffer:1024*1024});
 f.store.writeBytes('owned-timeout-stdout',run.stdout??'','txt');f.store.writeBytes('owned-timeout-stderr',run.stderr??'','txt');f.store.append('owned-timeout-exit',{exit_code:run.status,signal:run.signal,error:run.error?.message??null,intentional_child_timeout:true});
 assert.equal(run.status,1);assert.equal(run.signal,null);assert.equal(run.error,undefined);const row=JSON.parse(fs.readFileSync(join(directory,'observations.json')));
 assert.equal(row.worker_thread_id,-1);assert.equal(row.monitor_aborted,true);assert.equal(row.dispatches,0);assert.ok(row.events.indexOf('body_finally')<row.events.indexOf('next_test_started'));assert.ok(row.events.includes('held_reply_then_required_gate'));assert.match(run.stdout,/next test observes owned resources already quiesced/);
});
