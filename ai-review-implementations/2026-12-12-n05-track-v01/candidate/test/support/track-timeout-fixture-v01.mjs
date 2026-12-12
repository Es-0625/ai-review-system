import test from '../m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {heldMonitor,periodicReady} from './track-fixture-v01.mjs';
import {fixture,fs,join} from '../m07-latency-fixtures.mjs';
const directory=process.argv[2],events=[];let h,dispatches=0;
test('intentional timeout while real periodic reply is held',{timeout:3000},async()=>{
 const f=fixture();h=await heldMonitor(f,'valid');await h.monitor.gate('before_track');
 try{return await h.monitor.track(async()=>{await periodicReady(h.state);events.push('held_reply_then_required_gate');await h.monitor.gate('before_actual_dispatch');dispatches++;});}
 finally{events.push('body_finally');}
});
test('next test observes owned resources already quiesced',()=>{
 events.push('next_test_started');assert.equal(h.worker.threadId,-1);assert.equal(h.monitor.signal.aborted,true);assert.equal(dispatches,0);
 fs.writeFileSync(join(directory,'observations.json'),JSON.stringify({worker_thread_id:h.worker.threadId,monitor_aborted:h.monitor.signal.aborted,dispatches,events,actual_model_calls:0},null,2)+'\n',{flag:'wx'});
});
