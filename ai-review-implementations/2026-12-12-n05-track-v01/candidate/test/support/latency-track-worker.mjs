// Test-only scheduling/protocol boundary. Every job first runs the unchanged
// production pure checker; only a periodic reply is held or deliberately stale.
import {parentPort,workerData} from 'node:worker_threads';
import {performJob} from '../../controller-latency-v01/heavy-check.mjs';
const state=new Int32Array(workerData.state);
parentPort.on('message',async job=>{
 const result=performJob(job);
 if(job.inspection_kind==='periodic')Atomics.add(state,3,1);
 if(job.inspection_kind==='periodic'&&Atomics.load(state,2)){
  Atomics.store(state,0,1);
  while(!Atomics.load(state,1))await new Promise(resolve=>setTimeout(resolve,5));
  if(workerData.mode==='invalid')result.generation++;
 }
 parentPort.postMessage(result);
});
