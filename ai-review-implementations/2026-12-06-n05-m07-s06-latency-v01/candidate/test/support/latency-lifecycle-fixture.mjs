// A deliberately timed-out LOCAL node:test child. Its nonzero exit is expected.
import test,{currentSignal,ownWorker,fsFault} from '../m07-latency-test-lifecycle.mjs';
import {after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join} from 'node:path';
import {Worker} from 'node:worker_threads';
const directory=process.argv[2],events=[],workers=[],base=fs.writeFileSync,A=join(directory,'A'),B=join(directory,'B');fs.mkdirSync(A);fs.mkdirSync(B);let restoreA;
const worker=()=>{const w=ownWorker(new Worker('setInterval(()=>{},1000)',{eval:true}));workers.push(w);return w;};
test('intentional local timeout releases old fault and workers',{timeout:30},async()=>{
 worker();restoreA=fsFault(A,{writeFileSync:(write,p,...args)=>write(p,...args)});events.push('A installed');
 try{await new Promise(resolve=>currentSignal().addEventListener('abort',resolve,{once:true}));events.push('A observed abort');assert.throws(()=>fsFault(A,{writeFileSync:()=>{}},{signal:new AbortController().signal}));events.push('late fault refused');worker();events.push('late worker owned');await new Promise(setImmediate);}
 finally{restoreA();events.push('A finally completed');}
});
test('next test starts only after old body and resources quiesce',()=>{
 events.push('B started');assert.ok(events.includes('A finally completed'));assert.ok(workers.every(w=>w.threadId===-1));let hits=0;
 const restoreB=fsFault(B,{writeFileSync:(write,p,...args)=>{hits++;return write(p,...args);}});
 try{restoreA();fs.writeFileSync(join(A,'finalized.json'),'A');fs.writeFileSync(join(B,'finalized.json'),'B');assert.equal(hits,1);events.push('B isolated hit 1');}finally{restoreB();}
});
after(()=>base(join(directory,'observations.json'),JSON.stringify({events,worker_thread_ids:workers.map(w=>w.threadId),actual_model_calls:0},null,2)+'\n',{flag:'wx'}));
