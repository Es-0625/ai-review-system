import test,{ownWorker,currentSignal} from '../../candidate/test/m07-latency-test-lifecycle.mjs';
import {phaseMakeWorker} from '../../candidate/test/support/phase-observer.mjs';
import {Worker} from 'node:worker_threads';
import {setTimeout as delay} from 'node:timers/promises';
test('observer.managed.timeout',{timeout:100},async()=>{
 ownWorker(phaseMakeWorker(()=>new Worker(new URL('./observer-worker-fixture.mjs',import.meta.url),{workerData:{hold:true}})));
 await delay(10000,undefined,{signal:currentSignal()});
});
