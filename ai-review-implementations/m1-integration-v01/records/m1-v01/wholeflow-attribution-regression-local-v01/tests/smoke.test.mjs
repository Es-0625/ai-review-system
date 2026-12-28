import test from 'node:test';
import assert from 'node:assert/strict';
let api={};
try { api=await import('../index.mjs'); } catch(e) { if(e.code!=='ERR_MODULE_NOT_FOUND')throw e; }
test('dedicated local regression entrypoint exists',()=>assert.equal(typeof api.runRegression,'function','Dedicated connector is missing'));
test('live rejects before any callback',async()=>{
 assert.equal(typeof api.runRegression,'function','Dedicated connector is missing');
 let calls=0;
 await assert.rejects(()=>api.runRegression({executionMode:'live',readControl:()=>calls++,transportFactory:()=>calls++,assess:()=>calls++}),/local_simulation/);
 assert.equal(calls,0);
});
