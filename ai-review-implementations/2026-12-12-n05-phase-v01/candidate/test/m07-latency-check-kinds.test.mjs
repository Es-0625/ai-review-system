import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {once} from 'node:events';
import {VERSION,jobTuple,tupleHash} from '../controller-latency-v01/job.mjs';
import {fixture,api,fs,join,pathToFileURL} from './m07-latency-fixtures.mjs';
import {isolatedLiveFixture} from './m07-latency-isolated-fixtures.mjs';
import {ownWorker,currentSignal} from './m07-latency-test-lifecycle.mjs';
test('latency required gate cannot impersonate reserved periodic checkpoint',async()=>{
 const f=fixture(),m=(await api('controller-latency-v01/monitor.mjs')).monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});try{await assert.rejects(m.gate('inflight'),/periodic|reserved/i);}finally{await m.dispose();}
});
test('latency real worker preserves periodic full false and fresh required full true',{timeout:20000},async()=>{
 const f=await isolatedLiveFixture(),worker=ownWorker(phaseMakeWorker(()=>new Worker(pathToFileURL(join(f.copy,'candidate/controller-latency-v01/worker.mjs'))))),tuple=jobTuple(f.options,f.binding);let generation=0;
 const run=async(kind,checkpoint)=>{const result=once(worker,'message',{signal:currentSignal()});phaseEvent('direct_worker.issue',{worker_thread_id:worker.threadId,inspection_kind:kind,checkpoint});worker.postMessage({schema_version:VERSION,generation:++generation,checkpoint,inspection_kind:kind,tuple,tuple_sha256:tupleHash(tuple)});return (await result)[0];};
 try{
  assert.equal((await run('periodic','inflight')).status,'passed');
  fs.appendFileSync(join(f.copy,'records/synthetic-runtime.bin'),'changed external synthetic executable bytes');
  const periodic=await run('periodic','inflight');assert.equal(periodic.status,'passed','Original periodic full=false does not hash the external executable');assert.equal(periodic.inspection_kind,'periodic');
  const required=await run('required','before_actual_dispatch');assert.notEqual(required.status,'passed');assert.match(required.error.message,/environment.*not ready|executable changed/i);
  const forged=await run('periodic','before_actual_dispatch');assert.equal(forged.status,'failed');
 }finally{await phaseAsync('worker.terminate',()=>worker.terminate());}
});
