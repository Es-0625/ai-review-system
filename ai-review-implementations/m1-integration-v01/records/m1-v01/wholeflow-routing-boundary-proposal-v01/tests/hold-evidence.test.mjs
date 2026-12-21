import test from 'node:test';
import assert from 'node:assert/strict';
import {join,dirname} from 'node:path';
import {ArtifactStore} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {prepared} from './controller-fixture.mjs';
import {runPairSchedule} from '../controller/runner.mjs';
import {inspectSavedRoutingHold,rejectedRoutingHoldEvidence,inspectRejectedRoutingHold} from '../observation/routing-hold-evidence.mjs';
import {routingHoldDecision,CHECK_IDS} from '../controller/routing-hold-policy.mjs';
import {saveWholeflowReport} from '../controller/report.mjs';
import {inspectFinalReport} from '../entrypoint/final-report.mjs';
import {checkLedger} from '../routing/reply-ledger.mjs';

test('T15 T18 T19 T24 T25 T28: held source replay and tamper boundaries',async t=>{
 const p=prepared({hold:()=>true}),evaluation=await runPairSchedule(p.args);
 assert.ok(evaluation.result.rows.every(r=>r.status==='unavailable'&&r.routing_hold));
 const row=evaluation.result.rows[0],h=row.routing_hold,evidence=p.read(h.evidence_ref),context=p.read(evidence.context_ref);
 const owned=new ArtifactStore(join(dirname(context.conversation.record_ref),'test-mutations'));
 const verify=(evidenceRef=h.evidence_ref,decisionRef=h.decision_ref,consecutiveFailures=0)=>inspectSavedRoutingHold({args:p.args,evidenceRef,decisionRef,slot:p.plan.schedule[0],consecutiveFailures,executionDirectory:p.args.directory});
 await t.test('unaltered original receipt replays',async()=>{assert.equal((await verify()).evidence.outcome,'verified_routing_hold');});
 for(const id of CHECK_IDS)for(const change of ['missing','failed','unknown'])await t.test(id+' '+change+' never becomes permission',async()=>{
  const changed=structuredClone(evidence);
  if(change==='missing')changed.checks=changed.checks.filter(c=>c.id!==id);else changed.checks.find(c=>c.id===id).status=change;
  const bad=p.store.append('bad-'+id.toLowerCase()+'-'+change,changed);
  assert.throws(()=>routingHoldDecision({evidenceRef:bad,evidence:changed,slotId:row.slot_id,nextSlot:p.plan.schedule[1],consecutiveFailures:0}));
  await assert.rejects(verify(bad));
  const rejected=rejectedRoutingHoldEvidence({args:p.args,contextRef:evidence.context_ref,context,error:new Error(id+' '+change+' is not certified')}),rejectedRef=p.store.append('rejected-check',rejected);
  const stop=routingHoldDecision({evidenceRef:rejectedRef,evidence:rejected,slotId:row.slot_id,nextSlot:p.plan.schedule[1],consecutiveFailures:0}),stopRef=p.store.append('stop-check',stop);
  assert.equal(stop.action,'stop');assert.equal(stop.next_slot_id,null);assert.equal(inspectRejectedRoutingHold({args:p.args,evidenceRef:rejectedRef,decisionRef:stopRef,slot:p.plan.schedule[0],executionDirectory:p.args.directory}).evidence.outcome,'rejected');
 });
 for(const [name,mutate] of [
  ['wrong next slot',x=>x.next_slot=p.plan.schedule[2]],
  ['wrong source manifest',x=>x.source_manifest=p.code],
  ['closed trial resume',x=>x.closed_trial_resume=true],
  ['failure streak reached',x=>x.consecutive_failures=2],
  ['stale inspection',x=>x.inspection=p.store.append('bad-worker',{...p.read(x.inspection),exit_observed:false})],
  ['inspection from another slot',x=>{const value=p.read(x.inspection);value.binding.subject.slot=p.plan.schedule[1];x.inspection=p.store.append('foreign-worker',value);}],
  ['omitted history',x=>x.history_ref=null],
  ['invented failure count',x=>x.consecutive_failures=1],
  ['cancelled control',x=>x.control=p.store.append('bad-control',{...p.read(x.control),action:'cancel'})],
  ['late supplied answer',x=>x.conversation=owned.append('bad-conversation',{...p.read(x.conversation),supplied_answer_ids:['A1']})],
  ['pending event',x=>x.conversation=owned.append('bad-conversation',{...p.read(x.conversation),pending_scripted_events:['E999']})],
  ['orphan route',x=>{const c=p.read(x.conversation);x.conversation=owned.append('bad-conversation',{...c,routes:[...c.routes,c.routes.at(-1)]});}],
  ['final report substituted',x=>x.conversation=owned.append('bad-conversation',{...p.read(x.conversation),final_review:p.code})],
  ['substituted fixed answer ledger',x=>{const c=p.read(x.conversation),ledger=p.read(c.ledger_ref);ledger.answer_ledger[0].topic+=' altered';const ledgerRef=owned.append('other-ledger',ledger);x.conversation=owned.append('self-consistent-ledger',{...c,ledger_ref:ledgerRef,ledger_sha256:checkLedger(ledger).ledger_sha256});}],
  ['substituted fixed schedule',x=>{const c=p.read(x.conversation),schedule=p.read(c.schedule_ref);schedule.checkpoints.push({id:'initial',mandatory_semantics:[],baseline_expectations:[],n05_expectations:{}});x.conversation=owned.append('other-schedule',{...c,schedule_ref:owned.append('schedule',schedule)});}],
  ['wrong schedule identity',x=>x.slot={...x.slot,slot_id:p.plan.schedule[1].slot_id}],
 ])await t.test(name+' rejected from raw context',async()=>{
  const changed=structuredClone(context);mutate(changed);const contextRef=p.store.append('mutated-hold-context',changed),bad=p.store.append('mutated-hold-evidence',{...evidence,context_ref:contextRef});
  await assert.rejects(verify(bad));
 });
 await t.test('rejection distinguishes unavailable originals from contradictory integrity',()=>{
  for(const [error,status] of [[Object.assign(new Error('missing file'),{code:'EVIDENCE_UNAVAILABLE'}),'unavailable'],[Object.assign(new Error('wrong bytes'),{code:'EVIDENCE_INVALID'}),'invalid']]){
   const value=rejectedRoutingHoldEvidence({args:p.args,contextRef:evidence.context_ref,context,error});assert.equal(value.observation_status,status);assert.equal(value.quality_status,'not_run');
  }
 });
 await t.test('next-slot decision cannot be retargeted',async()=>{
  const bad=p.store.append('wrong-next',{...h.decision,next_slot_id:p.plan.schedule[2].slot_id});await assert.rejects(verify(h.evidence_ref,bad));
 });
 await t.test('unavailable row cannot be promoted in saved report',async()=>{
  const saved=await saveWholeflowReport({evaluationRef:evaluation.artifact,roots:p.roots,directory:join(p.f.dir,'held-report')});
  const checked=inspectFinalReport({args:p.args,evaluation,saved});assert.equal(checked.observations_completed,false);
  const altered=structuredClone(saved.report);altered.rows[0].status='valid';altered.rows[0].quality_status='provisionally_aligned';
  const json=p.store.append('forged-report',altered);assert.throws(()=>inspectFinalReport({args:p.args,evaluation,saved:{...saved,report:altered,json}}));
 });
 for(const field of ['R3_B','user_final','approval_expanded','M1_complete'])await t.test('scope field '+field+' not promoted',async()=>{
  const changed={...evaluation.result,[field]:field==='R3_B'?'resolved':field==='user_final'?'confirmed':true};
  const ref=p.store.append('promoted-evaluation',changed);await assert.rejects(saveWholeflowReport({evaluationRef:ref,roots:p.roots,directory:join(p.f.dir,'invalid-'+field)}));
 });
});
