import test from 'node:test';
import assert from 'node:assert/strict';
import {liveFixture,ROOT,fs,join,ArtifactStore,candidateSnapshot,syntheticProof,readPath} from './m07-s07-live-fixtures.mjs';

test('s07 live connection rejects incomplete and stale local proof',async()=>{
 const {inspectLive18LocalProof}=await import('../controller-s07-live-v01/local-proof.mjs');
 const base=join(ROOT,'records/connection-s07-v01/local-proof-tests');fs.mkdirSync(base,{recursive:true});
 const directory=fs.mkdtempSync(join(base,'p-')),store=new ArtifactStore(directory),code=candidateSnapshot().sha256;
 const good=syntheticProof(store,code);assert.ok(inspectLive18LocalProof(good,code));
 for(const patch of [{skipped:1},{cancelled:1},{signal:'SIGTERM'},{stdout:''},{candidate_sha256_after:'0'.repeat(64)}])assert.throws(()=>inspectLive18LocalProof(syntheticProof(store,code,patch),code));
 assert.throws(()=>inspectLive18LocalProof(good,'f'.repeat(64)));
});

test('s07 live connection synthetic production path validates eighteen slots and R3 B scope',async()=>{
 const f=await liveFixture(),results=[];let lastEnvironment;
 for(const id of ['EP01','EP02','EP03']){
  const probe=await f.probe(id);assert.equal(probe.status,'passed',JSON.stringify(probe.errors));lastEnvironment=probe.environmentEvidenceRef;
  const result=await f.run(id,probe.environmentEvidenceRef);assert.equal(result.validity,'passed',JSON.stringify(result.errors));assert.equal(result.status,'finished');
  assert.equal(result.rows.length,6);assert.equal(result.actual_model_calls,6);assert.equal(result.simulated_model_calls,0);
  assert.equal(result.meaning_version,'N05-M07-MEANING-0.7');assert.equal(result.other_policy_version,'N05-M07-OTHER-POLICY-0.4');
  const rb=result.rows.find(row=>row.source_id==='D11-R3-B');
  assert.equal(rb.assessment.explicit_future_comparison_proposal.status,'undetermined');
  assert.equal(rb.assessment.purposes.transformation.state,'preparation_only');
  assert.equal(rb.assessment.future_comparison_intent.status,'recognized');
  assert.equal(result.m07_user_final,'not_run');assert.equal(result.user_final,'not_run');
  assert.equal(result.rows.reduce((sum,row)=>sum+(row.scoped_decisions?.applied_decision_ids?.length??0),0),7);
  assert.equal(rb.assessment.purposes.physical_identity.state,'open');assert.equal(rb.assessment.purposes.physical_identity.blocks_current,false);
  const raw=f.read(rb.evidence.raw_response.record_ref),decisions=raw.other_review.decisions;
  assert.deepEqual(decisions.filter(d=>d.candidate_id==='OC-0034').map(({route,target,exclusion_code})=>({route,target,exclusion_code})),[{route:'existing',target:'physical_identity',exclusion_code:null}]);
  assert.deepEqual(decisions.filter(d=>d.candidate_id==='OC-0015').map(({route,target,exclusion_code})=>({route,target,exclusion_code})),[{route:'excluded',target:null,exclusion_code:'outside_relevance'}]);
  const all=result.rows.flatMap(row=>f.read(row.evidence.raw_response.record_ref).other_review.decisions);
  assert.deepEqual([all.length,...['existing','excluded','other'].map(route=>all.filter(d=>d.route===route).length)],[204,100,80,24]);
  assert.equal(result.rows.reduce((n,row)=>n+(f.read(row.evidence.raw_response.record_ref).uncertainties.find(u=>u.dimension==='other')?.items.length??0),0),21);
  results.push(result);
 }
 const calls=f.invocations();assert.equal(calls.filter(x=>x.probe).length,3);assert.equal(calls.filter(x=>!x.probe).length,18);assert.ok(calls.every(x=>x.external_model_calls===0));
 const cached=await f.run('EP03',lastEnvironment);
 assert.equal(cached.status,'finished',JSON.stringify(cached.errors));assert.equal(cached.cache_reverified,true);assert.equal(f.invocations().length,21);
});

test('s07 live connection R3 B quantity error at fifth slot preserves raw and blocks thirteen remaining slots',async()=>{
 const f=await liveFixture({rb_quantity_error:true}),probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const result=await f.run('EP01',probe.environmentEvidenceRef);
 assert.equal(result.validity,'failed');assert.equal(result.actual_model_calls,5);assert.equal(result.rows.filter(r=>r.validity==='passed').length,4);
 const failed=result.rows[4];assert.equal(failed.source_id,'D11-R3-B');assert.equal(failed.assessment,null);assert.equal(failed.validity,'failed');
 assert.equal(failed.relationship_validation.status,'passed');assert.equal(failed.policy_coverage.mismatch_candidate_count,1);assert.equal(failed.policy_coverage.group_mismatch_count,1);assert.deepEqual(failed.policy_coverage.mismatch_candidate_ids,['OC-0015']);
 const raw=f.read(failed.evidence.raw_response.record_ref),saved=fs.readFileSync(failed.evidence.raw_response.record_ref);
 assert.equal(raw.explicit_future_comparison_proposal.status,'undetermined');assert.equal(raw.purposes.transformation.state,'preparation_only');
 assert.equal(result.m07_user_final,'not_run');assert.equal(result.user_final,'not_run');assert.equal(result.rows[5].status,'not_run');
 const retry=await f.run('EP01',probe.environmentEvidenceRef);assert.notEqual(retry.status,'finished');
 for(const id of ['EP02','EP03']){
  const next=await f.probe(id);assert.notEqual(next.status,'passed');
  const denied=await f.run(id,probe.environmentEvidenceRef);assert.notEqual(denied.status,'finished');assert.equal(denied.actual_model_calls,0);
 }
 assert.deepEqual(fs.readFileSync(failed.evidence.raw_response.record_ref),saved);assert.equal(f.invocations().filter(x=>!x.probe).length,5);
 assert.ok(f.invocations().every(x=>x.external_model_calls===0));
});

test('s07 live connection first invalid observed candidate blocks all continuation',async()=>{
 const f=await liveFixture({bad_candidate:true}),probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const result=await f.run('EP01',probe.environmentEvidenceRef);assert.equal(result.validity,'failed');assert.equal(result.actual_model_calls,2);
 const failed=result.rows[1];assert.equal(failed.assessment,null);assert.ok(failed.errors.length>0);
 assert.ok(result.rows.slice(2).every(x=>x.status==='not_run'));
 const retry=await f.run('EP01',probe.environmentEvidenceRef);assert.notEqual(retry.status,'finished');
 const next=await f.probe('EP02');assert.notEqual(next.status,'passed');assert.equal(f.invocations().filter(x=>!x.probe).length,2);
});

test('s07 live connection probe binds exact current input and final receipt',async()=>{
 const f=await liveFixture(),probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const outer=f.read(probe.environmentEvidenceRef.record_ref),env=f.read(outer.component_environment.record_ref);
 const staged=fs.readFileSync(env.observations.staged_input.record_ref),{payloadBytes}=await f.api('base-plan');
 assert.deepEqual(staged,payloadBytes(f.plan.base.sources[0]));
 const {inspectLive18Environment}=await f.api('environment-proof');
 const opts={...f.options,plan:f.plan,codeHash:f.code,directory:f.directory,roots:[f.root]};
 assert.ok(inspectLive18Environment(probe.environmentEvidenceRef,opts));
 const receipt=join(f.directory,'batches/EP01/probe/probe-completed.json'),saved=fs.readFileSync(receipt);fs.writeFileSync(receipt,'{}');
 assert.throws(()=>inspectLive18Environment(probe.environmentEvidenceRef,opts));
 fs.writeFileSync(receipt,saved);fs.appendFileSync(env.observations.instructions.record_ref,'tampered');
 assert.throws(()=>inspectLive18Environment(probe.environmentEvidenceRef,opts));
});

test('s07 live connection unknown transport keeps null and preserves late raw',async()=>{
 const f=await liveFixture({unknown:true}),probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const result=await f.run('EP01',probe.environmentEvidenceRef);assert.notEqual(result.status,'finished');assert.equal(result.actual_model_calls,null);
 assert.ok(result.rows[0].evidence.raw_response);assert.equal(result.rows[0].assessment,null);
 assert.ok(result.rows.slice(1).every(x=>x.status==='not_run'));assert.equal(f.invocations().filter(x=>!x.probe).length,1);
});

for(const action of ['pause','cancel','change','revoked'])test('s07 live connection pending '+action+' stops adoption and later dispatch',async()=>{
 const f=await liveFixture({control_action:action}),probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const result=await f.run('EP01',probe.environmentEvidenceRef);assert.notEqual(result.status,'finished');assert.equal(result.rows[0].assessment,null);
 assert.ok(result.rows[0].evidence.raw_response,'Late raw bytes must remain available after control changes');
 assert.ok(result.rows.slice(1).every(x=>x.status==='not_run'));assert.equal(f.invocations().filter(x=>!x.probe).length,1);
});


test('s07 live connection capability requires Worker verification and rejects replaced guards and halted reuse',async()=>{
 const f=await liveFixture(),{currentBindings}=await f.api('current'),{monitorFor,inspectOperationalCapability}=await f.api('monitor');
 const options={...f.options,probeOnly:true},binding=currentBindings(options,f.plan,f.code);
 const monitor=monitorFor({options,plan:f.plan,binding,store:f.store});let token;
 try{
  assert.throws(()=>monitor.operationalCapability(),/Verified operational monitor/);
  await monitor.gate('initial_preparation');token=monitor.operationalCapability();
  assert.throws(()=>inspectOperationalCapability(token,false),/wrong operation/);
  const {requireLiveScope}=await f.api('../transport-s07-live-v01/scope');
  const fake=()=>{throw new Error('Caller guards must never run');};
  const bound=requireLiveScope({liveAuthorized:true,operationalCapability:token,probeOnly:true,beforeDispatch:fake,finalCheck:fake});
  assert.notEqual(bound.beforeDispatch,fake);assert.notEqual(bound.finalCheck,fake);
  assert.equal(await bound.beforeDispatch(),true);assert.equal(bound.finalCheck(),true);
  assert.ok(monitor.audit().generations.some(row=>row.checkpoint==='before_operational_dispatch'&&row.status==='passed'));
  fs.writeFileSync(f.controlFile,JSON.stringify({...f.control,action:'pause'}));
  assert.throws(()=>inspectOperationalCapability(token,true),/stops execution/);
  assert.throws(()=>monitor.operationalCapability(),/stops execution/);
 }finally{await monitor.dispose();}
 assert.throws(()=>inspectOperationalCapability(token,true));
});


test('s07 synthetic runtime byte fixture retains fresh mutation rejection without inference',async()=>{
 const f=await liveFixture(),file=join(f.root,'records/synthetic-runtime.bin');
 const before=fs.readFileSync(file),origin=JSON.parse(fs.readFileSync(join(f.root,'synthetic-origin.json'),'utf8'));
 assert.equal(origin.runtime_byte_fixture.source_kind,'authored_synthetic_bytes');
 assert.equal(origin.runtime_byte_fixture.installed_runtime_validated,false);
 assert.equal(origin.runtime_byte_fixture.bytes,before.length);assert.ok(before.length<1024);
 const probe=await f.probe();assert.equal(probe.status,'passed',JSON.stringify(probe.errors));
 const proof=await f.api('environment-proof'),options={...f.options,plan:f.plan,codeHash:f.code};
 assert.ok(proof.inspectLive18Environment(probe.environmentEvidenceRef,options));
 try{
  fs.appendFileSync(file,' changed authored bytes');
  assert.throws(()=>proof.inspectLive18Environment(probe.environmentEvidenceRef,options),/executable changed|environment.*ready/i);
 }finally{fs.writeFileSync(file,before);}
 assert.ok(proof.inspectLive18Environment(probe.environmentEvidenceRef,options));
 assert.equal(f.invocations().filter(x=>!x.probe).length,0);
 assert.ok(f.invocations().every(x=>x.external_model_calls===0));
});
