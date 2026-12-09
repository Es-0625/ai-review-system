import {Worker} from 'node:worker_threads';
export const newVerifier=()=>new Worker(new URL('./worker.mjs',import.meta.url));
