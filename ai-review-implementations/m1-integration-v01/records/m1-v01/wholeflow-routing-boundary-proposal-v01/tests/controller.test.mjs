import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {watch,readFileSync,writeFileSync} from 'node:fs';
import {prepared} from './controller-fixture.mjs';
import {runPairSchedule} from '../controller/runner.mjs';
import {saveWholeflowReport} from '../controller/report.mjs';
import {inspectFinalReport} from '../entrypoint/final-report.mjs';

test('T13 T20 T21: semantic routing hold stays unavailable and next independent slot executes',async()=>{
 const p=prepared({hold:s=>s.slot_id==='LOCAL-R1-candidate'}),evaluation=await runPairSchedule(p.args);
 assert.deepEqual(evaluation.result.rows.map(r=>r.status),['unavailable','valid','valid','valid','valid','valid']);
 const first=evaluation.result.rows[0];assert.equal(first.observation.quality_status,'not_run');assert.equal(first.observation.next_independent_case.allowed,false);
 assert.equal(first.observation.product_terminal_state,'waiting_user');assert.equal(first.observation.wrapper_terminal_state,'on_hold');
 assert.equal(first.routing_hold.decision.action,'continue');assert.equal(first.routing_hold.decision.next_slot_id,'LOCAL-R1-baseline');
 assert.deepEqual(p.read(first.conversation).supplied_answer_ids,[]);
 assert.deepEqual(p.calls.filter(c=>c.slot_id===first.slot_id).map(c=>c.role),['f01_generation','f01_meaning','answer_routing']);
 const next=p.inputs.find(x=>x.slot_id==='LOCAL-R1-baseline'&&x.role==='baseline_generation').value;assert.deepEqual(next.prior_turns,[]);
 const saved=await saveWholeflowReport({evaluationRef:evaluation.artifact,roots:p.roots,directory:join(p.f.dir,'new-report')});
 const checked=inspectFinalReport({args:p.args,evaluation,saved});assert.equal(checked.status,'passed');assert.equal(checked.observations_completed,false);
 assert.equal(saved.report.rows[0].execution_continuation.verification_status,'verified_routing_hold_decision');
 assert.equal(saved.report.rows[0].quality_status,'not_run');assert.equal(saved.report.rows[0].status,'unavailable');
 assert.equal(saved.report.rows[0].product_terminal_state,'waiting_user');assert.equal(saved.report.rows[0].wrapper_terminal_state,'on_hold');
 assert.equal(evaluation.result.actual_model_calls,0);assert.equal(evaluation.result.automatic_retries,0);
});

test('T14: last-slot baseline routing hold ends without retry or completing observation',async()=>{
 const p=prepared({hold:s=>s.slot_id==='LOCAL-R3-baseline'}),r=await runPairSchedule(p.args),last=r.result.rows.at(-1);
 assert.equal(last.status,'unavailable');assert.equal(last.routing_hold.decision.action,'end');assert.equal(last.routing_hold.decision.next_slot_id,null);
 assert.equal(p.read(last.conversation).terminal_reason,'routing_passed_undetermined');assert.equal(r.result.status,'incomplete');
 assert.equal(last.observation.product_terminal_state,'waiting_user');assert.equal(last.observation.last_product_output_status,'clarifying');
 assert.deepEqual(p.calls.filter(c=>c.slot_id===last.slot_id).map(c=>c.role),['baseline_generation','baseline_meaning','answer_routing']);
});

test('T17 T24: changed saved hold history during the next Worker await blocks further dispatch',async()=>{
 const p=prepared({hold:s=>s.slot_id==='LOCAL-R1-candidate'});let mutated=false,error=null;
 const watcher=watch(p.f.dir,{recursive:true},(_event,name)=>{
  if(mutated||!name?.endsWith('-routing-hold-continuation.json'))return;
  try{
   const decision=JSON.parse(readFileSync(join(p.f.dir,name),'utf8'));if(decision.action!=='continue')return;
   const evidence=p.read(decision.evidence_ref),context=p.read(evidence.context_ref);
   writeFileSync(context.history_ref.record_ref,JSON.stringify({authored_test_mutation:'changed during awaited inspection'}));mutated=true;
  }catch(e){error=e;}
 });
 let result;try{result=await runPairSchedule(p.args);}finally{watcher.close();}
 assert.equal(error,null);assert.equal(mutated,true,'Test must actually cross the saved-decision await boundary');
 assert.ok(p.calls.every(c=>c.slot_id==='LOCAL-R1-candidate'),'No later local model role may dispatch from a stale saved hold');
 assert.ok(result.result.rows.slice(1).every(r=>r.status==='not_run'||r.actual_model_calls===0));assert.notEqual(result.result.stop_reason,null);
});

test('T22: recoverable failure, routing hold, recoverable failure preserves streak and pauses',async()=>{
 const p=prepared({hold:s=>s.slot_id==='LOCAL-R1-baseline',failure:ctx=>['LOCAL-R1-candidate','LOCAL-R2-baseline'].includes(ctx.slot.slot_id)&&ctx.role.endsWith('_generation')?{}:null});
 const r=await runPairSchedule(p.args);
 assert.deepEqual(r.result.rows.map(x=>x.status),['unavailable','unavailable','unavailable','not_run','not_run','not_run']);
 assert.equal(r.result.rows[0].scheduling_decision.consecutive_failures,1);assert.equal(p.read(p.read(r.result.rows[1].routing_hold.evidence_ref).context_ref).consecutive_failures,1);
 assert.equal(r.result.rows[2].scheduling_decision.consecutive_failures,2);assert.equal(r.result.stop_reason,'consecutive_recoverable_failures');
});

test('T23 T27: a normal valid observation resets recoverable failures',async()=>{
 const p=prepared({failure:ctx=>['LOCAL-R1-candidate','LOCAL-R2-baseline'].includes(ctx.slot.slot_id)&&ctx.role.endsWith('_generation')?{}:null}),r=await runPairSchedule(p.args);
 assert.deepEqual(r.result.rows.map(x=>x.status),['unavailable','valid','unavailable','valid','valid','valid']);assert.equal(r.result.rows[2].scheduling_decision.consecutive_failures,1);
});

test('T27: final quality violations continue while adoption stays blocked',async()=>{
 const p=prepared({candidateQuality:'violation',baselineQuality:'undetermined'}),r=await runPairSchedule(p.args);
 assert.ok(r.result.rows.every(x=>x.status==='valid'&&x.observation.product_adoption==='blocked'));assert.equal(r.result.M1_complete,false);
});

test('T27: normal product hold remains valid with no routing exception or fabricated final review',async()=>{
 const p=prepared({transform:(role,v)=>{if(role==='baseline_generation'){v.status='on_hold';v.questions=[];v.review=null;v.resume_conditions=['사용자가 업무 장면을 결정한 뒤 재개합니다.'];}return v;}}),r=await runPairSchedule(p.args);
 assert.ok(r.result.rows.every(x=>x.status==='valid'));
 for(const row of r.result.rows.filter(x=>x.arm==='baseline')){assert.equal(row.routing_hold,undefined);assert.equal(row.observation.quality_status,'not_run');assert.equal(row.observation.product_terminal_state,'on_hold');assert.equal(p.read(row.conversation).final_review,null);}
});

for(const [label,options] of [
 ['actual pause',{afterRole:({context,control,saveControl})=>{if(context.role==='answer_routing'){control.action='pause';saveControl();}}}],
 ['actual cancel',{afterRole:({context,control,saveControl})=>{if(context.role==='answer_routing'){control.action='cancel';saveControl();}}}],
 ['authorization revoked',{afterRole:({context,control,saveControl})=>{if(context.role==='answer_routing'){control.authorized=false;saveControl();}}}],
 ['malformed routing',{badFormat:'answer_routing'}],
 ['intermediate meaning violation',{intermediateCandidate:true}],
 ['conflicting constraints',{transform:(role,value)=>{if(role==='answer_routing'){for(const a of value.assignments){a.uncertainty_kind='conflicting_constraints';a.units[0].response_status='conflicting';}}return value;}}],
 ['ambiguous selection',{transform:(role,value)=>{if(role==='answer_routing'){for(const a of value.assignments){a.uncertainty_kind='ambiguous_selection';a.selection.kind='ambiguous';}}return value;}}],
 ['explicit violation',{transform:(role,value)=>{if(role==='answer_routing')for(const a of value.assignments)a.ai_result='violation';return value;}}]
])test('T16 T17: '+label+' blocks all later slots',async()=>{
 const p=prepared({hold:()=>true,...options}),r=await runPairSchedule(p.args);
 assert.notEqual(r.result.rows[0].status,'valid');assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));
 if(r.result.rows[0].routing_hold){const h=r.result.rows[0].routing_hold;assert.equal(h.decision.action,'stop');assert.equal(p.read(h.evidence_ref).outcome,'rejected');}
});
