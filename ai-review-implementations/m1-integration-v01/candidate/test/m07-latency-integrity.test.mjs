import test from './m07-latency-test-lifecycle.mjs';
import {sha256} from '../src/artifacts.mjs';
import assert from 'node:assert/strict';
import {fs,join,delay} from './m07-latency-fixtures.mjs';
import {isolatedLiveFixture} from './m07-latency-isolated-fixtures.mjs';
for(const kind of ['code','plan','request','permission','local_proof','environment','environment_missing'])test('latency real worker retains '+kind+' guard over isolated bytes during active transport',{timeout:30000},async()=>{
 const f=await isolatedLiveFixture(),m=await f.monitor();
 try{
  await m.gate('initial_preparation');
  const files={code:join(f.copy,'candidate/v06/report.mjs'),plan:join(f.copy,'controller-plan-v06/plan.json'),request:f.options.requestRef.record_ref,permission:f.options.authorizationRef.record_ref,local_proof:f.options.localCheckRef.record_ref,environment:f.options.environmentEvidenceRef.record_ref,environment_missing:f.options.environmentEvidenceRef.record_ref};
  const target=files[kind],original=fs.readFileSync(target);f.store.append('mutation-target',{kind,target,original_bytes:original.length,worker_uses_own_fs:true,parent_mock:false});
  const settledResponse={origin:'authored abort-resolved fixture, not a model response',outputBytes:Buffer.from('preserved local fixture bytes')},expectedStatus=['code','environment_missing'].includes(kind)?'unavailable':'failed';
  const active=m.track(()=>new Promise(resolve=>{const finish=()=>resolve(settledResponse);if(m.signal.aborted)finish();else m.signal.addEventListener('abort',finish,{once:true});}));
  if(kind==='environment_missing')fs.renameSync(target,target+'.preserved-missing-test');else fs.appendFileSync(target,' ');
  f.store.append('mutation-bytes',{kind,before_sha256:sha256(original),after_sha256:kind==='environment_missing'?null:sha256(fs.readFileSync(target)),missing:kind==='environment_missing',restore_purpose:'test latched halt only; never resume'});
  let tracked;await assert.rejects(active,error=>{tracked=error;assert.equal(error.name,'TrackVerificationError');assert.equal(error.status,expectedStatus);assert.equal(error.verification_error.status,expectedStatus);assert.equal(error.operation_outcome,'fulfilled');assert.equal(error.operation_error,null);assert.equal(error.response,settledResponse);return true;});
  assert.equal(m.signal.aborted,true);await assert.rejects(m.gate('after_mutation'),error=>{assert.equal(error.status,expectedStatus);return true;});assert.equal(m.audit().status,expectedStatus);
  fs.writeFileSync(target,original);await assert.rejects(m.gate('after_restore'),error=>{assert.equal(error.status,expectedStatus);return true;});assert.ok(m.interrupted);assert.equal(m.audit().status,expectedStatus);f.store.append('mutation-outcome',{kind,status:m.audit().status,expected_status:expectedStatus,track_error:tracked.name,verification_status:tracked.verification_error.status,settled_response_preserved:tracked.response===settledResponse,settled_bytes_sha256:sha256(settledResponse.outputBytes),signal_aborted:m.signal.aborted,after_mutation_blocked:true,after_restore_blocked:true,actual_model_calls:0});
 }finally{await m.dispose();}
});
