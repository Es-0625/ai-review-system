import test from 'node:test';
import assert from 'node:assert/strict';
import {liveFixture,probeResponse,ORIGIN} from './m07-live18-live-fixtures.mjs';
import {api,fs,join,ROOT,read,readPath,jsonBytes,syncBuiltinESMExports,resolve} from './m07-live18-fixtures.mjs';
test('live18 synthetic production path reaches default transport and binds separate batch probes',async()=>{
 const f=await liveFixture(),early=await f.probe.probeLive18Environment({...f.options,batchId:'EP02'});assert.notEqual(early.status,'passed');assert.equal(f.probeCalls.length,0);
 const env=await f.probe.probeLive18Environment(f.options);assert.equal(env.status,'passed',JSON.stringify(env.errors));assert.equal(f.probeCalls.length,1);assert.equal(env.actual_model_calls,0);
 const r=await f.runner.runLive18Batch({...f.options,environmentEvidenceRef:env.environmentEvidenceRef});assert.equal(r.status,'finished',JSON.stringify({errors:r.errors,rows:r.rows.map(x=>x.error)}));assert.equal(f.liveCalls.length,6);assert.equal(r.actual_model_calls,6,'Only synthetic live-mode accounting, never real calls');
 const later=await f.probe.probeLive18Environment({...f.options,batchId:'EP02'});assert.equal(later.status,'passed',JSON.stringify(later.errors));assert.equal(f.probeCalls.length,2);
 const proof=f.proof;assert.throws(()=>proof.inspectLive18Environment(env.environmentEvidenceRef,{...f.options,batchId:'EP02',plan:f.plan,codeHash:f.control.candidate_sha256}));
 const next=await f.runner.runLive18Batch({...f.options,batchId:'EP02',environmentEvidenceRef:later.environmentEvidenceRef});assert.equal(next.status,'finished',JSON.stringify(next.errors));assert.equal(f.liveCalls.length,12);
 const valid=proof.inspectLive18Environment(later.environmentEvidenceRef,{...f.options,batchId:'EP02',plan:f.plan,codeHash:f.control.candidate_sha256});assert.equal(valid.outer.batch_id,'EP02');
 const finalProbe=await f.probe.probeLive18Environment({...f.options,batchId:'EP03'});assert.equal(finalProbe.status,'passed',JSON.stringify(finalProbe.errors));assert.equal(f.probeCalls.length,3);
 const finalBatch=await f.runner.runLive18Batch({...f.options,batchId:'EP03',environmentEvidenceRef:finalProbe.environmentEvidenceRef});assert.equal(finalBatch.status,'finished',JSON.stringify(finalBatch.errors));assert.equal(f.liveCalls.length,18);
 fs.writeFileSync(join(f.directory,'real-call-ledger.json'),jsonBytes({origin:ORIGIN,actual_model_calls:0,actual_runtime_processes:0,synthetic_probe_invocations:3,synthetic_live_mode_dispatches:18}));
});


test('live18 synthetic runtime bytes keep the fresh full hash check without inference',async()=>{
 const f=await liveFixture(),ref=f.runtimeByteRef,before=fs.readFileSync(ref.record_ref);
 assert.ok(ref.bytes>0&&ref.bytes<1024);
 const env=await f.probe.probeLive18Environment(f.options);assert.equal(env.status,'passed',JSON.stringify(env.errors));
 const options={...f.options,plan:f.plan,codeHash:f.control.candidate_sha256};
 assert.ok(f.proof.inspectLive18Environment(env.environmentEvidenceRef,options));
 try{
  fs.appendFileSync(ref.record_ref,' changed authored bytes');
  assert.throws(()=>f.proof.inspectLive18Environment(env.environmentEvidenceRef,options),/executable changed|environment.*ready/i);
 }finally{fs.writeFileSync(ref.record_ref,before);}
 assert.ok(f.proof.inspectLive18Environment(env.environmentEvidenceRef,options));
 assert.equal(f.liveCalls.length,0);assert.equal(f.probeCalls.length,1);
});
