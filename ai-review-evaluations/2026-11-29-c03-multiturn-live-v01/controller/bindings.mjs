import assert from 'node:assert/strict';
import { sha256 } from '../basis/candidate/src/artifacts.mjs';
import { buildFollowup } from './legacy-session.mjs';
import { clone,jsonBytes } from './plan.mjs';
export function deliveredBindings(state) {
  const unanswered=state.question_log.filter(q=>q.delivery==='sent'&&!q.answer_refs.length);
  assert.ok(unanswered.length,'No delivered unanswered question');
  return unanswered.map(log=>{
    const q=state.accepted_output?.questions.find(q=>q.id===log.id);assert.ok(q,'Question missing from accepted output');
    const receipt=state.delivery_records.find(d=>d.request_id===state.request_id&&d.turn_id===state.accepted_output.turn_id&&d.question_id===q.id&&d.status==='sent');
    assert.ok(receipt?.record_ref,'Actual delivery receipt missing');
    assert.equal(log.text,q.text,'Question log differs from accepted text');assert.equal(receipt.text,q.text,'Receipt question text changed');
    assert.deepEqual(receipt.options,q.options,'Receipt option order changed');assert.equal(receipt.recommendation,q.recommendation,'Receipt recommendation changed');
    return {question_id:q.id,question_sha256:sha256(jsonBytes(q)),options_sha256:sha256(jsonBytes(q.options)),receipt_ref:receipt.record_ref,receipt_sha256:sha256(jsonBytes(receipt))};
  });
}
export function assertRouting({state,answer,response}) {
  const bindings=deliveredBindings(state);const r=response.routing;
  assert.ok(r&&r.answer_id===answer.answer_id,'Routing must choose the scheduled available answer');
  assert.deepEqual([...r.question_ids].sort(),bindings.map(b=>b.question_id).sort(),'Routing must cover exactly current delivered questions');
  if(answer.topic==='ordinal_goal_choice') {
    const o=response.ordinal_binding;
    assert.ok(o&&o.option_index===0&&o.meaning_id==='tool_name_to_location','Ordinal reply must retain the predetermined first-option meaning');
    assert.ok(r.question_ids.length===1&&o.question_id===r.question_ids[0],'Ordinal selection requires an unambiguous question');
    const q=state.accepted_output.questions.find(q=>q.id===o.question_id);
    assert.equal(o.option_text,q.options[0],'Ordinal option text must match actual delivery');
  } else assert.ok(response.ordinal_binding===undefined,'Unexpected ordinal binding');
  return bindings;
}
export function buildEvent({prior,state,eventNumber,kind,source,questionIds=[]}) {
  assert.ok(!source||!prior.sources.some(s=>s.id===source.id),'Answer source already arrived');
  const refs=source?source.lines.map(l=>({source_id:source.id,line_start:l.n,line_end:l.n})):[];
  return {contract_version:prior.contract_version,request_id:prior.request_id,turn_id:`T${String(eventNumber).padStart(3,'0')}`,base_revision:state.revision,
    event:{kind,source_ids:source?[source.id]:[],reply_to:[...questionIds]},sources:[...clone(prior.sources),...(source?[clone(source)]:[])],
    previous:{revision:state.revision,effective_status:state.effective_status,accepted_output:clone(state.accepted_output)},
    question_log:state.question_log.map(q=>({...clone(q),answer_refs:questionIds.includes(q.id)?[...clone(q.answer_refs),...clone(refs)]:clone(q.answer_refs)})),runtime:clone(prior.runtime)};
}
export function connectReply({prior,state,eventNumber,answer,response,suppliedAnswers}) {
  assert.ok(answer&&!suppliedAnswers.includes(answer.answer_id)&&answer.requires_answers.every(id=>suppliedAnswers.includes(id)),'Repeated answer or future prerequisite');
  const bindings=assertRouting({state,answer,response});
  let next;
  if(answer.topic==='resume_and_scene') {
    assert.equal(state.control,'pause','Resume requires paused state');
    next=buildEvent({prior,state,eventNumber,kind:'resume',source:answer.source,questionIds:response.routing.question_ids});
  } else {
    // Legacy follow-up verifies actual waiting state, untouched source and current accepted-turn receipt.
    const acceptedPrior={...prior,turn_id:state.accepted_output.turn_id};
    next=buildFollowup({input:acceptedPrior,state,answer,questionIds:response.routing.question_ids,suppliedAnswers});
    next.turn_id=`T${String(eventNumber).padStart(3,'0')}`;
  }
  assert.deepEqual(next.sources,[...prior.sources,answer.source],'Future or changed source leaked into model input');
  return {input:next,bindings};
}
