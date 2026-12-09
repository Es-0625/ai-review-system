import {liveFixture} from './m07-live18-live-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {api,fixture,run,fs,join,dir,ROOT,resolve,jsonBytes,read,readPath,syncBuiltinESMExports} from './m07-live18-fixtures.mjs';
test('live18 rejects output aliases before any evidence write',async()=>{
 const f=await fixture(),outside=join(ROOT,'records'),alias=join(f.directory,'alias');fs.symlinkSync(outside,alias,'junction');
 try{await assert.rejects(()=>run({...f,options:{...f.options,directory:join(alias,'forbidden-write')}}),/alias|symlink|junction|resolve/i);}finally{fs.writeFileSync(join(f.directory,'alias-fixture.json'),jsonBytes({origin:'synthetic_alias_test_only',alias,target:outside,removed_link_only:true}));fs.unlinkSync(alias);}
});
test('live18 orphaned slot bytes without markers block redispatch',async()=>{
 const f=await fixture(),slotDir=join(f.directory,'batches/EP01/slots',f.plan.batches[0].schedule[0].slot_id);fs.mkdirSync(slotDir,{recursive:true});fs.writeFileSync(join(slotDir,'preserved-raw.bin'),'prior raw bytes');
 const r=await run(f);assert.notEqual(r.status,'finished');assert.equal(f.calls.length,0);assert.equal(r.simulated_model_calls,null);
});
test('live18 environment wrapper has a future path but current request cannot invoke a probe',async()=>{
 const f=await fixture(),m=await api('environment');const r=await m.probeLive18Environment({...f.options,executionMode:'live',transportFactory:undefined});assert.notEqual(r.status,'passed');assert.equal(r.actual_model_calls,0);assert.equal(r.spawn_count,0);assert.ok(r.artifact);
});
test('live18 permission accepts exact captured quote without requiring a fixed language phrase',async()=>{
 const f=await liveFixture(),m=f.conditions,store=new (await import('../src/artifacts.mjs')).ArtifactStore(f.directory),message=store.writeBytes('synthetic-message-fixture','가상 자료를 사용한 고정 18건의 실제 모델 평가와 필요한 연결 검사를 승인합니다.','md');
 const control={...f.control,request:message};fs.writeFileSync(f.controlFile,jsonBytes(control));
 const options={...f.options,requestRef:message,localCheckRef:store.append('synthetic-proof-placeholder',{test_only:true})};
 const auth={schema_version:'N05-M07-LIVE18-PERMISSION-0.6',source_kind:'explicit_user_message',user_message:message,authorization_quote:'가상 자료를 사용한 고정 18건의 실제 모델 평가와 필요한 연결 검사를 승인합니다.',live_evaluation:true,environment_probe:true,planned:18,generation_calls:0,batch_ids:['EP01','EP02','EP03'],automatic_next_batch:false,automatic_retries:0,scope:f.plan.manifest.scope,plan_sha256:f.plan.plan_sha256,base_plan_sha256:f.plan.base.plan_sha256,candidate_sha256:f.control.candidate_sha256,directory:f.directory,control:readPath(f.controlFile,{roots:[ROOT]}).descriptor,local_check:options.localCheckRef};
 assert.equal(m.inspectPermission({...options,authorizationRef:store.append('synthetic-permission-fixture',auth),plan:f.plan,codeHash:f.control.candidate_sha256}).planned,18);
});

test('live18 lost slot markers after a recorded batch attempt remain unknown',async()=>{
 const f=await fixture(),c=await api('conditions'),binding=c.currentBindings(f.options,f.plan,f.control.candidate_sha256),batchDirectory=join(f.directory,'batches/EP01');fs.mkdirSync(batchDirectory,{recursive:true});
 fs.writeFileSync(join(batchDirectory,'attempt-start.json'),jsonBytes({binding,batch_id:'EP01',conditions:null}));const r=await run(f);assert.notEqual(r.status,'finished');assert.equal(f.calls.length,0);assert.equal(r.simulated_model_calls,null);
 fs.renameSync(f.controlFile,f.controlFile+'.preserved');const denied=await run(f);assert.equal(denied.simulated_model_calls,null);
});
test('live18 late batch publication change latches hold after all raw results are preserved',async()=>{
 const f=await fixture(),write=fs.writeFileSync;let changed=false,lockObserved=false;fs.writeFileSync=function(path,...args){const value=write.call(this,path,...args);if(!changed&&String(path).endsWith('-live18-batch-result.json')){changed=true;lockObserved=fs.existsSync(join(f.directory,'.live18.lock'));write(f.controlFile,jsonBytes({...f.control,action:'change'}));}return value;};syncBuiltinESMExports();
 try{const r=await run(f);assert.equal(changed,true);assert.equal(lockObserved,true,'Batch lock must cover final publication');assert.notEqual(r.status,'finished');assert.equal(f.calls.length,6);assert.ok(r.rows.every(r=>r.evidence.raw_response));}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 fs.writeFileSync(f.controlFile,jsonBytes(f.control));assert.notEqual((await run(f,'EP02')).status,'finished');assert.equal(f.calls.length,6);
});

test('live18 operational entry rejects synthetic authority and proof artifacts',async()=>{
 const f=await liveFixture(),c=await api('conditions');assert.throws(()=>c.inspectPermission({...f.options,plan:f.plan,codeHash:f.control.candidate_sha256}),/provenance|fixture|synthetic|reserved/i);
 const r=await c.inspectLive18(f.options);assert.notEqual(r.record.status,'passed');assert.match(r.record.errors.join(' '),/provenance|fixture|synthetic|reserved/i);assert.equal(r.record.actual_model_calls,0);
});

test('live18 known local and historical requests cannot be relabelled as real authority',async()=>{
 const f=await liveFixture(),c=f.conditions;for(const relative of ['records/live-connection-v01/current-user-request.md','records/routing-preflight-v01/current-user-request.md','records/current-user-request.md']){
  const requestRef=readPath(join(ROOT,relative),{roots:[ROOT]}).descriptor,control={...f.control,request:requestRef};fs.writeFileSync(f.controlFile,jsonBytes(control));
  const original=read(f.options.authorizationRef),store=new (await import('../src/artifacts.mjs')).ArtifactStore(f.directory),authorizationRef=store.append('synthetic-relabelled-permission',{...original,user_message:requestRef,authorization_quote:fs.readFileSync(requestRef.record_ref,'utf8').trim(),control:readPath(f.controlFile,{roots:[ROOT]}).descriptor});
  assert.throws(()=>c.inspectPermission({...f.options,requestRef,authorizationRef,plan:f.plan,codeHash:f.control.candidate_sha256}),/local.only|historical/i);
 }
});
