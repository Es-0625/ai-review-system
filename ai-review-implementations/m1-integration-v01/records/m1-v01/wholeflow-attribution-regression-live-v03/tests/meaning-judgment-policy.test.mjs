import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {loadMaterials,plannedRows} from '../materials.mjs';
import {ROOT,bytes,descriptor,read,hash} from '../core.mjs';
import {sourceClosure} from '../authority.mjs';
import {HOST_INSTRUCTIONS,inspectAssessmentRequest,submitAssessment} from '../host-assessment.mjs';
import {MEANING_POLICY_VERSION,meaningPolicyEnvelope,renderMeaningPolicy,attachMeaningPolicy,stripMeaningPolicy,validateMeaningPolicyRequest,checkMeaningPolicyDocument} from '../meaning-judgment-policy.mjs';
import {runReplay} from '../index.mjs';
import {replayOptions,runner,respond,draftFor,newRun} from './fixtures.mjs';

const material=await loadMaterials();
const planned=material.schedule.dispatches.find(d=>d.dispatch_id==='AC08-R1-meaning');
const originalBytes=material.readBytes(planned.request_path),original=JSON.parse(originalBytes);
const augmented=attachMeaningPolicy(original);

test('judgment scope envelope roundtrip preserves all original request fields and bytes',()=>{
 assert.equal(original.meaning_judgment_policy,undefined);
 assert.deepEqual(augmented.meaning_judgment_policy,meaningPolicyEnvelope());
 assert.deepEqual(bytes(stripMeaningPolicy(augmented)),originalBytes);
 assert.equal(augmented.input_sha256,original.input_sha256);assert.equal(augmented.output_sha256,original.output_sha256);
});
test('judgment scope actual meaning request builder attaches current shared policy',()=>{
 const q=material.makeReviewRequest({inputBytes:Buffer.from(original.input_bytes_base64,'base64'),outputBytes:Buffer.from(original.output_bytes_base64,'base64'),automaticReport:original.automatic_report,state:original.state},{slot_id:original.slot_id,event_number:original.event_number},material.bundle);
 assert.deepEqual(q,augmented);
 material.validateReviewResponse(q,{slot_id:q.slot_id,turn_id:q.turn_id,event_number:q.event_number,input_sha256:q.input_sha256,output_sha256:q.output_sha256,ai_rows:Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:'U101',line_start:1,line_end:1}],output_refs:['/summary/background/0/text'],ai_result:'provisionally_aligned',reason:'Synthetic response shape only.',user_final_status:'not_run'}))});
});
test('judgment scope meaning transport system and host receive identical canonical rules',()=>{
 const p=material.prepare('f01_meaning',bytes(augmented));
 const base=material.readBytes('materials/meaning-system.txt').toString('utf8');
 assert.equal(p.system,base+'\n\n'+renderMeaningPolicy());
 assert.ok(HOST_INSTRUCTIONS.endsWith(renderMeaningPolicy()));
 assert.deepEqual(p.outputSchema,JSON.parse(material.readBytes('materials/meaning-schema.json')));
});
test('judgment scope generation system and schema remain byte identical to frozen base',()=>{
 const input=Buffer.from(original.input_bytes_base64,'base64'),p=material.prepare('f01_generation',input);
 assert.equal(p.system,material.readBytes('materials/generation-system.txt').toString('utf8'));
 assert.deepEqual(bytes(p.outputSchema),material.readBytes('materials/generation-schema.json'));
});
for(const [name,change] of [
 ['missing',q=>delete q.meaning_judgment_policy],['old version',q=>q.meaning_judgment_policy.version='old'],
 ['wrong digest',q=>q.meaning_judgment_policy.sha256='0'.repeat(64)],['changed text',q=>q.meaning_judgment_policy.text+=' altered'],
 ['extra answer map',q=>q.meaning_judgment_policy.expected={AC08:'provisionally_aligned'}]
])test('judgment scope rejects '+name+' before dispatch',()=>{
 const q=structuredClone(augmented);change(q);
 assert.throws(()=>validateMeaningPolicyRequest(q),e=>e.code==='MEANING_POLICY_BINDING_INVALID');
 assert.throws(()=>material.prepare('f01_meaning',bytes(q)),e=>e.code==='MEANING_POLICY_BINDING_INVALID');
});
test('judgment scope never attaches a second policy or repairs a malformed envelope',()=>{
 assert.throws(()=>attachMeaningPolicy(augmented),/already/);
 const q=structuredClone(augmented);q.meaning_judgment_policy.version='old';const before=bytes(q);
 assert.throws(()=>stripMeaningPolicy(q));assert.deepEqual(bytes(q),before);
});
test('judgment scope model visible policy contains no case expectations or approvals',()=>{
 assert.deepEqual(Object.keys(meaningPolicyEnvelope()).sort(),['sha256','text','version']);
 assert.deepEqual(augmented.current_checkpoint,{mandatory_semantics:[]});
 assert.equal(augmented.user_final_status,'not_run');
 assert.equal(/AC0[1-9]|AG0[1-9]|checker.expect|expected_M06/u.test(renderMeaningPolicy()),false);
});
test('judgment scope canonical document matches and policy files are source pinned',()=>{
 assert.equal(checkMeaningPolicyDocument(),true);
 const files=sourceClosure().map(p=>p.record_ref);
 for(const n of ['meaning-judgment-policy.json','meaning-judgment-policy.mjs','MEANING-JUDGMENT.md'])assert.ok(files.includes(path.join(ROOT,n)));
});
let captured;
test('judgment scope preserves unknown facts through actual local inbox with aligned synthetic verdict',async()=>{
 const opts=replayOptions('judgment-unknown-preserved',{assessmentResponder:ref=>{
  const c=inspectAssessmentRequest(ref);assert.equal(c.q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.3');
  assert.deepEqual(c.q.meaning_judgment_policy,meaningPolicyEnvelope());
  const q=JSON.parse(c.raw.meaning_request);assert.deepEqual(q.meaning_judgment_policy,meaningPolicyEnvelope());
  if(c.q.binding.case_id==='AC08'){
   captured=ref;assert.deepEqual(bytes(c.input),Buffer.from(original.input_bytes_base64,'base64'));
   assert.deepEqual(bytes(c.output),Buffer.from(original.output_bytes_base64,'base64'));
   assert.equal(c.output.summary.background[0].text,original.output.summary.background[0].text);
  }
  return respond(ref);
 },readControl:c=>({state:c.checkpoint==='before_factory'&&c.identity?.observation_id==='AC09-R1'?'paused':'run',authorization:'local_simulation'})});
 const r=await runReplay(opts);assert.equal(r.rows.find(x=>x.observation_id==='AC08-R1').status,'valid');
 assert.equal(r.accounting.actual_model_calls,0);assert.equal(r.accounting.simulated_dispatch_count,8);
 assert.equal(r.user_final,'not_run');assert.equal(r.M1_complete,false);
});
test('judgment scope host rejects policy omission or mismatched shared policy metadata',()=>{
 assert.ok(captured);
 for(const field of ['missing','version']){
  const q=read(captured.record_ref),dir=newRun('judgment-host-'+field);fs.mkdirSync(dir);
  q.inbox=path.join(dir,'host-submission.json');q.producer_path=path.join(dir,'host-producer.json');
  if(field==='missing')delete q.meaning_judgment_policy;else q.meaning_judgment_policy.version='old';
  const file=path.join(dir,'assessment-request.json');fs.writeFileSync(file,bytes(q));
  assert.throws(()=>inspectAssessmentRequest(descriptor(file)));
 }
});
test('judgment scope genuine evaluator undetermined remains held without normalization',async()=>{
 const r=await runReplay(replayOptions('judgment-undetermined',{runner:async req=>{
  const result=await runner(req),response=JSON.parse(result.outputBytes);
  response.ai_rows[5].ai_result='undetermined';response.ai_rows[5].reason='Synthetic evaluator: required source-to-output relation cannot be judged from supplied evidence.';
  return {...result,outputBytes:bytes(response)};
 }}));
 assert.equal(r.status,'held');assert.equal(r.rows[0].status,'failed');
 assert.equal(r.rows[0].raw_meaning_rows[5].ai_result,'undetermined');
 assert.equal(r.accounting.simulated_dispatch_count,1);assert.equal(r.accounting.actual_model_calls,0);
 assert.equal(r.rows[0].adoption.accepted,false);
});
test('judgment scope host focal disagreement remains rejected with original submission',async()=>{
 const r=await runReplay(replayOptions('judgment-host-disagreement',{assessmentResponder:ref=>{
  const draft=draftFor(ref);draft.meaningRows[5].status='disagreement';draft.meaningRows[5].public_reason='Synthetic focal disagreement; preserve and hold.';
  return submitAssessment({requestRef:ref,...draft});
 }}));
 assert.equal(r.status,'held');assert.match(r.stop.message,/disputed focal/);
 const req=read(r.rows[0].refs.assessment_request.record_ref);assert.equal(read(req.inbox).meaning_rows[5].status,'disagreement');
 assert.equal(r.accounting.actual_model_calls,0);
});
test('judgment scope replays original AC08-R2 failure unchanged and does not infer a repair',async()=>{
 const W=path.resolve(ROOT,'../../../../..');
 const prior=path.join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v36/execution-result-v01.json');
 const report=read(read(prior).report.record_ref),old=report.rows.find(r=>r.observation_id==='AC08-R2');
 const raw=fs.readFileSync(old.refs.meaning_response.record_ref),before=hash(raw);let seen=0;
 const r=await runReplay(replayOptions('judgment-real-failure-replay',{runner:async req=>{
  const body=JSON.parse(req.inputBytes.subarray(req.inputBytes.indexOf(Buffer.from('\n\n'))+2));
  const result=await runner(req);
  if(body.slot_id==='AC08'&&++seen===2)return {...result,outputBytes:Buffer.from(raw)};
  return result;
 }}));
 assert.equal(seen,2);assert.equal(r.status,'held');const failed=r.rows.find(x=>x.observation_id==='AC08-R2');
 assert.equal(failed.status,'failed');assert.equal(failed.raw_meaning_rows[5].ai_result,'undetermined');
 assert.deepEqual(fs.readFileSync(failed.refs.meaning_response.record_ref),raw);
 assert.equal(hash(fs.readFileSync(old.refs.meaning_response.record_ref)),before);
 assert.equal(r.rows.filter(x=>x.status==='not_run').length,39);assert.equal(r.accounting.actual_model_calls,0);
});
test.after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
