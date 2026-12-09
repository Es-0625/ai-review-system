// QUALITY-01 reproductions use the unmodified production runner and explicit
// authored simulation transport. No real process, model, auth or network call.
import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,api,run,fs,join,ROOT,read,readPath,jsonBytes,syncBuiltinESMExports} from './m07-live18-fixtures.mjs';
function orphan(f,batch){const directory=join(f.directory,'batches',batch);fs.mkdirSync(directory,{recursive:true});fs.writeFileSync(join(directory,'batch-completed.json'),jsonBytes({origin:'synthetic_orphan_history',status:'finished'}));}
async function verifyHistory(f,batch){const {readBatch}=await api('evidence'),{currentBindings}=await api('conditions');const checked=readBatch({directory:f.directory,batch:f.plan.batches.find(b=>b.batch_id===batch),plan:f.plan,binding:currentBindings({...f.options,batchId:batch},f.plan,f.control.candidate_sha256),executionMode:'simulation'});assert.equal(checked.attempted,true);assert.ok(checked.rows.every(r=>r.simulated_model_calls===null));}
for(const scenario of ['lock','predecessor'])test('live18 historical unknown survives early '+scenario+' rejection without false zero rows',async()=>{
 const f=await fixture(),batch=scenario==='lock'?'EP01':'EP02';orphan(f,batch);await verifyHistory(f,batch);
 const lock=join(f.directory,'.live18.lock');let lockRef;if(scenario==='lock'){fs.writeFileSync(lock,jsonBytes({origin:'synthetic_foreign_lock'}));lockRef=readPath(lock,{roots:[ROOT]}).descriptor;}
 const r=await run(f,batch),saved=read(r.artifact);assert.equal(f.calls.length,0);assert.notEqual(r.status,'finished');assert.match(r.errors.join(' '),scenario==='lock'?/EEXIST/:/Predecessor EP01/);
 for(const value of [r,saved]){assert.equal(value.simulated_model_calls,null);assert.equal(value.actual_model_calls,0);assert.ok(value.rows.every(row=>row.status==='unknown'&&row.simulated_model_calls===null&&row.actual_model_calls===0));assert.equal(value.accounting_status,'history_not_rechecked');assert.deepEqual(value.current_invocation,{actual_model_calls:0,simulated_model_calls:0});}
 if(lockRef)assert.deepEqual(readPath(lock,{roots:[ROOT]}).descriptor,lockRef);
});
test('live18 fresh foreign lock preserves known zero and foreign bytes',async()=>{
 const f=await fixture(),lock=join(f.directory,'.live18.lock');fs.writeFileSync(lock,jsonBytes({origin:'synthetic_foreign_lock'}));const before=readPath(lock,{roots:[ROOT]}).descriptor,r=await run(f);assert.notEqual(r.status,'finished');assert.equal(r.simulated_model_calls,0);assert.equal(read(r.artifact).simulated_model_calls,0);assert.equal(f.calls.length,0);assert.ok(r.rows.every(row=>row.status==='not_run'&&row.simulated_model_calls===0));assert.deepEqual(readPath(lock,{roots:[ROOT]}).descriptor,before);
});
test('live18 terminal EIO retains observed first call raw and unknown replay',async()=>{
 const f=await fixture(),write=fs.writeFileSync;let faults=0;fs.writeFileSync=function(path,...args){if(String(path).startsWith(f.directory)&&String(path).endsWith('finished.json')&&faults===0){faults++;throw Object.assign(new Error('Synthetic quality regression EIO'),{code:'EIO'});}return write.call(this,path,...args);};syncBuiltinESMExports();
 let r;try{r=await run(f);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(faults,1);assert.equal(f.calls.length,1);assert.notEqual(r.status,'finished');assert.equal(r.simulated_model_calls,1);const raw=readPath(r.rows[0].evidence.raw_response.record_ref,{roots:[ROOT]}).descriptor;
 const replay=await run(f);assert.equal(f.calls.length,1);assert.notEqual(replay.status,'finished');assert.equal(replay.simulated_model_calls,null);assert.deepEqual(readPath(raw.record_ref,{roots:[ROOT]}).descriptor,raw);assert.equal(fs.existsSync(join(f.directory,'.live18.lock')),false);
});
