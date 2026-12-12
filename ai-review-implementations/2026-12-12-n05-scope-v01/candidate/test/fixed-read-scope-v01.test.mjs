import test from 'node:test';
import assert from 'node:assert/strict';
import {memoFixedValue,withFixedReadScope,inspectScopedBatch} from '../controller-v05/fixed-read-scope.mjs';
import {loadAssets} from '../v05/contracts.mjs';
import {EvidenceError} from '../src/artifacts.mjs';
test('fixed scope shares successful loader values only within one read',()=>{
 let calls=0;const loader=()=>{calls++;return {value:4};};
 const r=withFixedReadScope(()=>[memoFixedValue(loader,'x',[],'test'),memoFixedValue(loader,'x',[],'test')]);
 assert.deepEqual(r.value,[{value:4},{value:4}]);assert.equal(r.error,null);assert.deepEqual(r.issues,[]);assert.equal(r.metrics.hits,1);assert.equal(calls,2);
 memoFixedValue(loader,'x',[],'test');assert.equal(calls,3);
 const next=withFixedReadScope(()=>memoFixedValue(loader,'x',[],'test'));assert.equal(next.metrics.hits,0);assert.equal(calls,5);
});
test('fixed scope returned objects cannot mutate its retained snapshot',()=>{
 const loader=()=>({nested:{value:7}});const r=withFixedReadScope(()=>{const a=memoFixedValue(loader,'x',[],'test');a.nested.value=0;return memoFixedValue(loader,'x',[],'test');});
 assert.equal(r.value.nested.value,7);assert.deepEqual(r.issues,[]);
});
test('fixed scope cannot substitute a loader by matching its public label',()=>{
 const fake=()=>({policy:{sha256:'0'.repeat(64)}});const r=withFixedReadScope(()=>{memoFixedValue(fake,'assets',[],'assets');return loadAssets();});
 assert.notEqual(r.value.policy.sha256,'0'.repeat(64));assert.equal(r.error,null);assert.deepEqual(r.issues,[]);
});
test('fixed scope conflicting key arguments fail without a cached substitution',()=>{
 const loader=x=>({x});const r=withFixedReadScope(()=>{memoFixedValue(loader,'x',[1],'test');return memoFixedValue(loader,'x',[2],'test');});
 assert.match(r.error.message,/key\/argument/);assert.equal(r.error.status,'failed');
});
test('fixed scope nested independent read uses a fresh scope and disables parent while rechecking',()=>{
 let calls=0;const loader=()=>{calls++;return 8;};const r=withFixedReadScope(()=>{memoFixedValue(loader,'x',[],'test');const inner=withFixedReadScope(()=>memoFixedValue(loader,'x',[],'test'));assert.equal(inner.metrics.hits,0);return memoFixedValue(loader,'x',[],'test');});
 assert.equal(r.value,8);assert.equal(r.metrics.hits,1);assert.equal(calls,4);assert.deepEqual(r.issues,[]);
});
test('fixed scope preserves thrown exception and clears extent after error',()=>{
 const error=new Error('Authored failure');const r=withFixedReadScope(()=>{throw error;});assert.equal(r.error,error);
 const next=withFixedReadScope(()=>3);assert.equal(next.value,3);assert.equal(next.error,null);
});
test('fixed scope rejects asynchronous bodies and loaders as unavailable',()=>{
 const a=withFixedReadScope(()=>Promise.resolve(3)),b=withFixedReadScope(()=>memoFixedValue(()=>Promise.resolve(3),'x',[],'test'));
 assert.equal(a.error.status,'unavailable');assert.equal(b.error.status,'unavailable');
});
for(const mode of ['changed','missing'])test('fixed scope final '+mode+' source cannot leave completed rows adopted',()=>{
 let value=3;const loader=()=>{if(value===null)throw new EvidenceError('Authored missing','unavailable');return value;};
 const result=inspectScopedBatch(()=>{memoFixedValue(loader,'x',[],'test');value=mode==='missing'?null:4;return {complete:true,errors:[],rows:[{status:'completed',validity:'passed',assessment:{fact:true},scoped_decisions:{approved:true},actual_model_calls:1}],finalization:{status:'passed'}};});
 assert.equal(result.complete,false);assert.equal(result.rows[0].assessment,null);assert.equal(result.rows[0].scoped_decisions,null);assert.equal(result.rows[0].actual_model_calls,1);assert.equal(result.rows[0].validity,mode==='missing'?'unavailable':'failed');assert.equal(result.finalization.status,mode==='missing'?'unavailable':'failed');
});
test('fixed scope unavailable recheck cannot erase already failed evidence',()=>{
 let missing=false;const loader=()=>{if(missing)throw new EvidenceError('Authored missing','unavailable');return 3;};
 const r=inspectScopedBatch(()=>{memoFixedValue(loader,'x',[],'test');missing=true;return {complete:false,errors:[{status:'failed'}],rows:[{status:'failed',validity:'failed',actual_model_calls:1}],finalization:{status:'failed'}};});
 assert.equal(r.rows[0].validity,'failed');assert.equal(r.finalization.status,'failed');assert.equal(r.rows[0].actual_model_calls,1);
});
test('fixed scope failed recheck outranks an unavailable body exception',()=>{
 let value=1;const loader=()=>value;
 assert.throws(()=>inspectScopedBatch(()=>{memoFixedValue(loader,'x',[],'test');value=2;throw new EvidenceError('Authored read loss','unavailable');}),e=>e.status==='failed'&&e.cause.status==='unavailable');
});
