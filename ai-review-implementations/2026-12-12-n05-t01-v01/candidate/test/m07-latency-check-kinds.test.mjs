import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {once} from 'node:events';
import {VERSION,jobTuple,tupleHash} from '../controller-latency-v01/job.mjs';
import {fixture,api,fs,join,pathToFileURL} from './m07-latency-fixtures.mjs';
import {isolatedLiveFixture} from './m07-latency-isolated-fixtures.mjs';
import {ownWorker,currentSignal,ownedScope,checkActive} from './m07-latency-test-lifecycle.mjs';
import {LIMITS,runStages} from '../acceptance-v01/stages.mjs';
import {randomUUID} from 'node:crypto';
import {resolve} from 'node:path';
test('latency required gate cannot impersonate reserved periodic checkpoint',async()=>{
 const f=fixture(),m=(await api('controller-latency-v01/monitor.mjs')).monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});try{await assert.rejects(m.gate('inflight'),/periodic|reserved/i);}finally{await m.dispose();}
});
test('latency real worker preserves periodic full false and fresh required full true',{timeout:LIMITS.native_case_watchdog},async()=>{
 const runId=process.env.N05_ACCEPTANCE_RUN_ID??'local-'+randomUUID(),root=resolve(import.meta.dirname,'../..');
 const dir=join(root,'records/acceptance-v01','T01-'+process.pid+'-'+randomUUID());fs.mkdirSync(dir,{recursive:true});
 const bindings=process.env.N05_ACCEPTANCE_BINDINGS?JSON.parse(process.env.N05_ACCEPTANCE_BINDINGS):{};
 const record=row=>fs.appendFileSync(join(dir,'events.jsonl'),JSON.stringify(row)+'\n');
 const report=await runStages({owner:ownedScope(),runId,bindings,record,prepare:()=>isolatedLiveFixture(),verify:async f=>{
  checkActive();const worker=ownWorker(phaseMakeWorker(()=>new Worker(pathToFileURL(join(f.copy,'candidate/controller-latency-v01/worker.mjs'))))),tuple=jobTuple(f.options,f.binding);let generation=0,assertions=0;
  const run=async(kind,checkpoint)=>{checkActive();const result=once(worker,'message',{signal:currentSignal()});phaseEvent('direct_worker.issue',{worker_thread_id:worker.threadId,inspection_kind:kind,checkpoint});worker.postMessage({schema_version:VERSION,generation:++generation,checkpoint,inspection_kind:kind,tuple,tuple_sha256:tupleHash(tuple)});return (await result)[0];};
  assert.equal((await run('periodic','inflight')).status,'passed');assertions++;
  fs.appendFileSync(join(f.copy,'records/synthetic-runtime.bin'),'changed external synthetic executable bytes');
  const periodic=await run('periodic','inflight');assert.equal(periodic.status,'passed','Original periodic full=false does not hash the external executable');assertions++;assert.equal(periodic.inspection_kind,'periodic');assertions++;
  const required=await run('required','before_actual_dispatch');assert.notEqual(required.status,'passed');assertions++;assert.match(required.error.message,/environment.*not ready|executable changed/i);assertions++;
  const forged=await run('periodic','before_actual_dispatch');assert.equal(forged.status,'failed');assertions++;
  return {worker_jobs:generation,behavior_assertions:assertions};
 }});
 fs.writeFileSync(join(dir,'summary.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
 assert.equal(report.status,'passed',JSON.stringify({phases:report.phases,errors:report.errors}));
});
