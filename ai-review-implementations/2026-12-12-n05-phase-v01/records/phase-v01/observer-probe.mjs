import assert from 'node:assert/strict';
import fs from 'node:fs';
import {Worker} from 'node:worker_threads';
import {once} from 'node:events';
import {setTimeout as delay} from 'node:timers/promises';
import {pathToFileURL} from 'node:url';
import {phaseContext,phaseSync,phaseAsync,phaseEvent,phaseMakeWorker} from '../../candidate/test/support/phase-observer.mjs';
const mode=process.argv[2];assert.ok(['enabled','disabled','unavailable'].includes(mode));
await phaseContext('U01',async()=>{
 const object={origin:'authored_unit'},failure=new Error('SYNTHETIC_THROW');let calls=0;
 assert.equal(phaseSync('unit.return',()=>{calls++;return object;}),object);
 assert.equal(await phaseAsync('unit.async_return',async()=>{calls++;return object;}),object);
 assert.throws(()=>phaseSync('unit.throw',()=>{throw failure;}),e=>e===failure);
 await assert.rejects(phaseAsync('unit.reject',async()=>{throw failure;}),e=>e===failure);
 assert.equal(calls,2);
 await phaseAsync('unit.outer',async()=>{phaseSync('unit.inner',()=>object);await delay(5);});
 phaseEvent('unit.metadata',{status:'passed',raw_user_text:'SYNTHETIC_SECRET_DO_NOT_LOG',path:'C:/not-real/private'});
 if(mode==='enabled'){
  const copy=process.env.N05_PHASE_TRACE_DIR+'/observer-copy.mjs';
  fs.copyFileSync(new URL('../../candidate/test/support/phase-observer.mjs',import.meta.url),copy);
  const other=await import(pathToFileURL(copy));other.phaseSync('unit.cloned_module',()=>object);
  const worker=phaseMakeWorker(()=>new Worker(new URL('./observer-worker-fixture.mjs',import.meta.url)));
  await once(worker,'exit');
 }
});
console.log(JSON.stringify({status:'probe_assertions_passed',mode,actual_model_calls:0}));
