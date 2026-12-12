import {parentPort,workerData} from 'node:worker_threads';
import {phaseSync} from '../../candidate/test/support/phase-observer.mjs';
phaseSync('unit.worker',()=>42);
parentPort.postMessage({origin:'authored_observer_unit',actual_model_calls:0});
if(workerData?.hold)parentPort.on('message',()=>{});
else parentPort.close();
