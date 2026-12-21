import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {join,resolve} from 'node:path';
import {readPath,jsonBytes} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {runPairSchedule} from '../controller/runner.mjs';
import {saveWholeflowReport} from '../controller/report.mjs';
import {inspectFinalReport} from '../entrypoint/final-report.mjs';
import {rejectedRoutingHoldEvidence} from '../observation/routing-hold-evidence.mjs';
import {routingHoldDecision} from '../controller/routing-hold-policy.mjs';

// One explicitly authored local controller fixture is shared by these report-only checks.
// No live transport, environment probe or network capability is used.
if(!process.env.M1_OBSERVATION_PROOF){
 const proof=resolve(import.meta.dirname,'../proof');fs.mkdirSync(proof,{recursive:true});
 process.env.M1_OBSERVATION_PROOF=fs.mkdtempSync(join(proof,'report-integrity-'));
}
const {prepared}=await import('./controller-fixture.mjs');

test('report preservation, publication barrier, and authenticated failure-counter replay',async t=>{
 const p=prepared({hold:s=>s.slot_id==='LOCAL-R2-candidate',failure:ctx=>['LOCAL-R1-candidate','LOCAL-R2-baseline'].includes(ctx.slot.slot_id)&&ctx.role.endsWith('_generation')?{}:null});
 const evaluation=await runPairSchedule(p.args);
 assert.deepEqual(evaluation.result.rows.map(r=>r.status),['unavailable','valid','unavailable','unavailable','valid','valid']);
 const prior=evaluation.result.rows[1],failed=evaluation.result.rows[2],held=evaluation.result.rows[3];
 assert.equal(prior.observation.quality_status,'provisionally_aligned');assert.equal(failed.scheduling_decision.consecutive_failures,1);
 const holdEvidence=p.read(held.routing_hold.evidence_ref),context=p.read(holdEvidence.context_ref),conversation=p.read(context.conversation);
 const outcome=p.read(conversation.turns.at(-1).outcome_ref);
 const nested=readPath(outcome.state.delivery_records[0].record_ref,{roots:p.roots}).descriptor;
 const priorConversation=p.read(prior.conversation),priorOutcome=p.read(priorConversation.turns.at(-1).outcome_ref),priorRaw=priorOutcome.raw_output_ref;
 const save=(name,ref=evaluation.artifact)=>saveWholeflowReport({evaluationRef:ref,roots:p.roots,directory:join(p.f.dir,name)});
 const initial=await save('report-integrity-original');

 await t.test('all verified nested dependencies are persisted beyond the asynchronous report builder',()=>{
  assert.ok(initial.report.evidence.some(ref=>ref.record_ref===nested.record_ref&&ref.sha256===nested.sha256),'Nested delivered-question receipt must be in the saved dependency closure');
  assert.equal(initial.report.report_integrity.evidence_count,initial.report.evidence.length);
  assert.ok(initial.report.report_integrity.dependencies.some(item=>item.ref.record_ref===nested.record_ref&&item.slots.includes(held.slot_id)));
  assert.equal(inspectFinalReport({args:p.args,evaluation,saved:initial}).status,'passed');
 });
 await t.test('nested delivered-question evidence changed after save is rejected by the final synchronous inspector',()=>{
  const bytes=fs.readFileSync(nested.record_ref);
  try{
   fs.writeFileSync(nested.record_ref,jsonBytes({authored_mutation:'changed after report save'}));
   assert.throws(()=>inspectFinalReport({args:p.args,evaluation,saved:initial}),/mismatch|integrity|changed|dependency/i);
  }finally{fs.writeFileSync(nested.record_ref,bytes);}
 });
 await t.test('omitting a normal-row nested source from both report closure lists cannot conceal its mutation',()=>{
  const last=evaluation.result.rows.at(-1),c=p.read(last.conversation),out=p.read(c.turns.at(-1).outcome_ref),raw=out.raw_output_ref;
  const forged=structuredClone(initial.report),before=forged.evidence.length;
  forged.evidence=forged.evidence.filter(ref=>ref.record_ref!==raw.record_ref);
  forged.report_integrity.dependencies=forged.report_integrity.dependencies.filter(item=>item.ref.record_ref!==raw.record_ref);
  forged.report_integrity.evidence_count=forged.report_integrity.dependencies.length;
  assert.equal(forged.evidence.length,before-1,'The omitted source must actually have been captured');
  const saved={...initial,report:forged,json:p.store.append('report-omitted-normal-dependency',forged)},bytes=fs.readFileSync(raw.record_ref);
  try{
   fs.writeFileSync(raw.record_ref,Buffer.from('authored mutation concealed by a shortened closure'));
   assert.throws(()=>inspectFinalReport({args:p.args,evaluation,saved}),/Verified dependency missing from saved report/);
  }finally{fs.writeFileSync(raw.record_ref,bytes);}
 });
 await t.test('a publication barrier demotes current quality while preserving its recorded historical value',async()=>{
  const bytes=fs.readFileSync(priorRaw.record_ref),readOriginal=fs.readFileSync,trigger=evaluation.result.rows[4].conversation.record_ref;let mutated=false;
  // Test-only mutation at a later independent row read, after the prior row has
  // been observed. Production uses ordinary artifact readers without hooks.
  fs.readFileSync=function(path,...args){const result=readOriginal.call(this,path,...args);if(!mutated&&typeof path==='string'&&resolve(path)===resolve(trigger)){mutated=true;fs.writeFileSync(priorRaw.record_ref,Buffer.from('authored late raw mutation'));}return result;};
  syncBuiltinESMExports();
  try{
   const saved=await save('report-integrity-late-mutation'),row=saved.report.rows[1];
   assert.equal(mutated,true);assert.equal(row.status,'unavailable');assert.equal(row.quality_status,'not_run');assert.equal(row.recorded_quality_status,'provisionally_aligned');
   assert.equal(saved.report.quality_counts.provisionally_aligned,2,'Only the two remaining trustworthy final reviews count as aligned');
   assert.equal(saved.report.expectation_coverage.compared_conversations,2);
   assert.equal(saved.report.rows[2].execution_continuation.verification_status,'unavailable','Failure scheduling cannot rely on a stale reset');
   assert.equal(saved.report.rows[3].execution_continuation.verification_status,'unavailable','Hold scheduling cannot rely on a stale reset');
   assert.equal(saved.report.rows[2].execution_continuation.recorded.consecutive_failures,1,'The original historical decision remains visible');
  }finally{fs.readFileSync=readOriginal;syncBuiltinESMExports();fs.writeFileSync(priorRaw.record_ref,bytes);}
 });
 await t.test('a reset row tampered before replay cannot authenticate a downstream failure decision',async()=>{
  // A derived local finite-prefix fixture preserves the original first three
  // rows and marks remaining planned positions not_run. It is not a real trial.
  const prefix=structuredClone(evaluation.result);prefix.status='incomplete';prefix.stop_reason='authored_report_prefix';
  prefix.rows=prefix.rows.map((row,i)=>i<3?row:{...p.plan.schedule[i],status:'not_run',reason:'Authored report-only finite prefix',actual_model_calls:0,simulated_model_calls:0});
  const prefixRef=p.store.append('report-prefix-evaluation',prefix),bytes=fs.readFileSync(priorRaw.record_ref);
  try{
   fs.writeFileSync(priorRaw.record_ref,Buffer.from('authored pre-replay raw mutation'));
   const saved=await save('report-integrity-counter-prefix',prefixRef),row=saved.report.rows[2];
   assert.equal(saved.report.rows[1].status,'unavailable');assert.equal(saved.report.rows[1].quality_status,'not_run');
   assert.equal(row.execution_continuation.verification_status,'unavailable');
   assert.deepEqual(row.execution_continuation.counter_dependency_slots,[evaluation.result.rows[0].slot_id,prior.slot_id]);
   assert.equal(row.execution_continuation.recorded.consecutive_failures,1);assert.equal(row.next_independent_case.allowed,false);
   assert.equal(saved.report.scheduling_integrity.status,'unavailable');assert.equal(saved.report.counts.valid,0);
  }finally{fs.writeFileSync(priorRaw.record_ref,bytes);}
 });
 await t.test('an unmodified report retains recorded quality separately and excludes the hold from quality success',()=>{
  assert.equal(initial.report.rows[1].recorded_quality_status,'provisionally_aligned');assert.equal(initial.report.rows[1].quality_status,'provisionally_aligned');
  assert.equal(initial.report.rows[3].quality_status,'not_run');assert.equal(initial.report.rows[3].status,'unavailable');
  assert.equal(initial.report.quality_counts.provisionally_aligned,3);assert.equal(initial.report.quality_counts.not_run,3);
  assert.equal(initial.report.scheduling_integrity.status,'passed');assert.equal(evaluation.result.actual_model_calls,0);
 });
 await t.test('authored derived rejected holds retain invalid or unavailable status through report publication',async()=>{
  for(const status of ['invalid','unavailable']){
   const error=Object.assign(new Error('Authored derived rejection for report-only verification'),{code:status==='invalid'?'AUTHORED_INTEGRITY_REJECTION':'EVIDENCE_UNAVAILABLE',status});
   const evidence=rejectedRoutingHoldEvidence({args:p.args,contextRef:holdEvidence.context_ref,context,error});
   assert.equal(evidence.observation_status,status);
   const evidenceRef=p.store.append('report-authored-rejected-evidence',evidence),decision=routingHoldDecision({evidenceRef,evidence,slotId:held.slot_id,nextSlot:p.plan.schedule[4],consecutiveFailures:1});
   const decisionRef=p.store.append('report-authored-rejected-decision',decision),derived=structuredClone(evaluation.result);
   derived.status='incomplete';derived.stop_reason='authored_report_rejected_hold_prefix';
   derived.rows=derived.rows.map((row,i)=>i<3?row:i===3?{...row,status,observation:{...row.observation,observation_status:status,quality_status:'not_run',next_independent_case:{allowed:false,reason:'routing_hold_evidence_rejected'}},routing_hold:{evidence_ref:evidenceRef,decision_ref:decisionRef,decision}}:{...p.plan.schedule[i],status:'not_run',reason:'Authored rejection closes the finite prefix',actual_model_calls:0,simulated_model_calls:0});
   const artifact=p.store.append('report-authored-rejected-prefix',derived),saved=await save('report-rejected-'+status,artifact);
   const row=saved.report.rows[3];assert.equal(row.status,status);assert.equal(row.recorded_status,status);assert.equal(row.quality_status,'not_run');
   assert.equal(row.execution_continuation.verification_status,'verified_routing_hold_rejection');assert.equal(row.execution_continuation.recorded.action,'stop');assert.equal(row.execution_continuation.recorded.next_slot_id,null);
   assert.equal(row.next_independent_case.allowed,false);assert.ok(saved.report.rows.slice(4).every(r=>r.status==='not_run'));
   const checked=inspectFinalReport({args:p.args,evaluation:{result:derived,artifact},saved});assert.equal(checked.status,'passed');assert.equal(checked.observations_completed,false);
  }
 });
});
