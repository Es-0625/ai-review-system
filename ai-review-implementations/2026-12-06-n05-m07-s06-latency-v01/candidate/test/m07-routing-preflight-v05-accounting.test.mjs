import test from 'node:test';
import assert from 'node:assert/strict';
import {loadControllerPlan} from '../controller-v05/plan.mjs';
import {inspectCurrentEnvironmentProof} from '../controller-v05/preflight.mjs';
import {ROOT,fixture,response,read,fs,jsonBytes,candidateSnapshot} from './m07-routing-preflight-v05-fixtures.mjs';
test('v05 mixed unknown and contrary counts preserve failed precedence',async()=>{
 const f=await fixture();globalThis.__m07V05ProbeStub=async args=>response(args,f.origin);const r=await f.api.probeControllerEnvironment(f.options);assert.equal(r.status,'passed');const config={runDirectory:f.directory,planHash:loadControllerPlan().plan_sha256,codeHash:candidateSnapshot().sha256,roots:[ROOT],full:false};
 for(const changes of [
  {transport:{spawn_count:null,turn_start_dispatch_count:1}},
  {transport:{spawn_count:2},probe:{spawn_count:null}},
  {transport:{spawn_count:'invalid'}},{probe:{spawn_count:-1}},
  {probe:{evaluation_model_calls:0.5}},{transport:{turn_start_dispatch_count:false}}
 ]){const env=read(r.environmentEvidenceRef);for(const [target,fields] of Object.entries(changes))env.observations[target]=f.store.append('mixed-counts',{...read(env.observations[target]),...fields});
  if(changes.transport){const ref=env.observations.transport.record_ref,probe=read(env.observations.probe);env.observations.runtime=f.store.append('rebound-runtime',{...read(env.observations.runtime),transport_record:ref});probe.transport_ref=ref;probe.accounting_evidence.returned_runtime.transport_record=ref;env.observations.probe=f.store.append('rebound-probe',probe);}
  assert.throws(()=>inspectCurrentEnvironmentProof(f.store.append('mixed-environment',env),config),e=>e.status==='failed',JSON.stringify(changes));}
});
test('v05 malformed raw spawn counts fail while reported unknown counts remain null',async()=>{
 for(const count of [-1,'invalid',true,1.5]){const f=await fixture();globalThis.__m07V05ProbeStub=async args=>{const r=response(args,f.origin);r.transport.spawn_count=count;fs.writeFileSync(r.transport.record_ref,jsonBytes(r.transport));return r;};const r=await f.api.probeControllerEnvironment(f.options);assert.equal(r.spawn_count,null);assert.equal(r.actual_model_calls,0);assert.equal(r.status,'failed',JSON.stringify(count));}
});
