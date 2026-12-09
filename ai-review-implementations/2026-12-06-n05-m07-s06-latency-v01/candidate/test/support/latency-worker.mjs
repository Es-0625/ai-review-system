// Test-owned worker: actual pure checker runs before deliberately delayed or
// malformed replies. Delay/protocol fault injection is never operational input.
import {parentPort,workerData} from 'node:worker_threads';
import {performJob} from '../../controller-latency-v01/heavy-check.mjs';
const state=workerData.state?new Int32Array(workerData.state):null;
parentPort.on('message',async job=>{
 if(state)Atomics.add(state,0,1);
 if(workerData.mode==='throw')throw new Error('Synthetic worker failure');
 if(workerData.mode==='exit')process.exit(0);
 const result=performJob(job);
 if(state)Atomics.add(state,1,1);
 if(workerData.mode==='held')while(!Atomics.load(state,2))await new Promise(resolve=>setTimeout(resolve,5));
 if(workerData.mode==='stuck')await new Promise(()=>{});
 if(workerData.mode==='slow')await new Promise(r=>setTimeout(r,200));
 if(workerData.mode==='stale')result.generation++;
 if(workerData.mode==='mixed')result.tuple.request={...result.tuple.request,sha256:'0'.repeat(64)};
 if(workerData.mode==='infinite_timing'){result.timing.end_ms=Infinity;result.timing.elapsed_ms=Infinity;}
 if(workerData.mode==='malformed')delete result.status;
 parentPort.postMessage(result);
 if(state)Atomics.add(state,3,1);
});
