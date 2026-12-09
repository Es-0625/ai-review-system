import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../basis/candidate/src/artifacts.mjs';
export const clone = v => structuredClone(v);
export const jsonBytes = v => Buffer.from(JSON.stringify(v,null,2)+'\n');
export const parse = b => JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
export function under(root,relative) {
  assert.equal(typeof relative,'string');
  const full=path.resolve(root,relative), rel=path.relative(path.resolve(root),full);
  assert.ok(rel && !rel.startsWith('..') && !path.isAbsolute(rel),'Unsafe relative file path');
  return full;
}
export function validatePlan(plan) {
  assert.ok(Array.isArray(plan.cases)&&plan.cases.length>0&&Array.isArray(plan.schedule),'Cases and schedule required');
  assert.equal(new Set(plan.cases.map(c=>c.case_id)).size,plan.cases.length,'Duplicate case');
  assert.equal(new Set(plan.schedule.map(s=>s.slot_id)).size,plan.schedule.length,'Duplicate slot');
  const counts={conversations:plan.schedule.length,model_checkpoints:0,control_checkpoints:0,total_events:0};
  for(const c of plan.cases) {
    assert.ok(c.events.length>0&&c.events[0].kind==='model_checkpoint','Initial model event required');
    assert.equal(new Set(c.answer_ledger.map(a=>a.answer_id)).size,c.answer_ledger.length);
    assert.equal(new Set(c.answer_ledger.map(a=>a.source.id)).size,c.answer_ledger.length);
    let arrived=[];
    for(const [i,e] of c.events.entries()) {
      assert.equal(e.event_number,i+1);assert.ok(['model_checkpoint','control_checkpoint'].includes(e.kind));
      assert.ok(Array.isArray(e.after_answers)&&new Set(e.after_answers).size===e.after_answers.length);
      assert.ok(arrived.every((id,j)=>e.after_answers[j]===id),'Answer arrival order cannot rewrite history');
      const fresh=e.after_answers.slice(arrived.length);
      assert.ok(i===0?fresh.length===0:fresh.length<=1,'At most one declared answer source per event');
      for(const id of fresh) {
        const a=c.answer_ledger.find(a=>a.answer_id===id);
        assert.ok(a&&a.requires_answers.every(id=>arrived.includes(id)),'Missing answer or future prerequisite');
        assert.ok(a.source.kind==='user_message'&&a.source.synthetic===true&&a.source.lines.length>0);
      }
      arrived=[...e.after_answers];
    }
  }
  for(const s of plan.schedule) {
    assert.match(s.slot_id,/^[A-Za-z0-9-]+$/);const c=plan.cases.find(c=>c.case_id===s.case_id);assert.ok(c);
    const n=c.events.filter(e=>e.kind==='model_checkpoint').length;
    assert.equal(s.planned_model_checkpoints,n,'Slot model count mismatch');assert.equal(s.planned_events,c.events.length,'Slot event count mismatch');
    counts.model_checkpoints+=n;counts.control_checkpoints+=c.events.length-n;counts.total_events+=c.events.length;
  }
  assert.equal(counts.conversations,plan.counts.planned_live_conversations,'Conversation denominator mismatch');
  assert.equal(counts.model_checkpoints,plan.counts.planned_normal_model_checkpoints,'Model denominator mismatch');
  assert.equal(counts.control_checkpoints,plan.counts.planned_control_checkpoints,'Control denominator mismatch');
  assert.equal(counts.total_events,plan.counts.planned_total_events,'Total denominator mismatch');
  assert.equal(plan.counts.case_types,plan.cases.length);assert.equal(plan.schedule.length,plan.cases.length*plan.counts.repetitions);
  for(const c of plan.cases) assert.deepEqual(plan.schedule.filter(s=>s.case_id===c.case_id).map(s=>s.repetition).sort(),Array.from({length:plan.counts.repetitions},(_,i)=>i+1));
  return counts;
}
export async function loadPlan(rootDirectory) {
  const root=path.resolve(rootDirectory);const planBytes=await readFile(under(root,'data/multiturn-plan.json'));const plan=parse(planBytes);
  const counts=validatePlan(plan);const initialInputs=new Map();
  for(const slot of plan.schedule) {
    const bytes=await readFile(under(root,slot.initial_input_ref));const input=parse(bytes);
    assert.ok(input.previous===null&&input.base_revision===0&&input.event.kind==='new_request'&&input.question_log.length===0,'First input must be fresh');
    initialInputs.set(slot.slot_id,bytes);
  }
  for(const c of plan.cases) {
    const hashes=plan.schedule.filter(s=>s.case_id===c.case_id).map(s=>sha256(initialInputs.get(s.slot_id)));
    assert.equal(new Set(hashes).size,1,'Repeated initial input bytes differ');
  }
  const prompt=await readFile(under(root,'basis/candidate/basis/f01-contract-v03/prompts.md'),'utf8');
  const match=prompt.match(/```text\r?\n([\s\S]*?)\r?\n```/);assert.ok(match,'First frozen prompt block missing');
  const reviewRef='basis/semantic-review-rules-v04.raw.txt',reviewBytes=await readFile(under(root,reviewRef));
  const reviewRules={source_ref:reviewRef,sha256:sha256(reviewBytes),text:reviewBytes.toString('utf8'),scope:'Preserved M01-M08 meanings and shared behavior. Use the current F01-MULTITURN-CONTROLLER-0.1 response format; legacy replay_id output examples are not the controller wire format.'};
  return {root,plan,counts,initialInputs,instructions:match[1],reviewRules,plan_sha256:sha256(planBytes)};
}
