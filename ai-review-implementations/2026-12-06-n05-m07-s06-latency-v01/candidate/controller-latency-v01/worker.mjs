import {parentPort} from 'node:worker_threads';
import {performJob} from './heavy-check.mjs';
// No data-selected module, evaluation, process, auth or network entry exists.
parentPort.on('message',job=>parentPort.postMessage(performJob(job)));
