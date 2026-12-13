import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {Worker} from 'node:worker_threads';
export const newVerifier=()=>phaseMakeWorker(()=>new Worker(new URL('./worker.mjs',import.meta.url)));
