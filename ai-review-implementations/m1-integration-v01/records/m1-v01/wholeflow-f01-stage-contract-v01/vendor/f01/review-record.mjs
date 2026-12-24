import {assertStageReviewRequest} from '../../stage-policy.mjs';
import assert from 'node:assert/strict';
const clone = value => structuredClone(value);
const text=x=>typeof x==='string'&&x.trim().length>0;
const exact=(o,required,optional=[])=>o&&typeof o==='object'&&!Array.isArray(o)&&required.every(k=>Object.hasOwn(o,k))&&Object.keys(o).every(k=>[...required,...optional].includes(k));
function pointerExists(out,pointer) {
  if(pointer==='raw:entire')return true;
  if(typeof pointer!=='string'||!pointer.startsWith('/')||/~(?![01])/u.test(pointer))return false;
  let v=out;for(const p of pointer.slice(1).split('/').map(p=>p.replaceAll('~1','/').replaceAll('~0','~'))) {if(!v||typeof v!=='object'||!Object.hasOwn(v,p))return false;v=v[p];}return true;
}
export function validateReview(request,response) {
  if(request.phase==='semantic')assertStageReviewRequest(request);
  assert.ok(exact(response,['slot_id','turn_id','event_number','input_sha256','output_sha256','ai_rows'],['routing','ordinal_binding']),'Invalid review response fields');
  for(const k of ['slot_id','turn_id','event_number','input_sha256','output_sha256'])assert.equal(response[k],request[k],`Review ${k} binding mismatch`);
  const rows=response.ai_rows;assert.ok(Array.isArray(rows)&&rows.length===8&&new Set(rows.map(r=>r.criterion_id)).size===8,'Eight distinct M01-M08 review rows required');
  const expected=request.current_checkpoint.mandatory_semantics.map(s=>s.item_id);const covered=new Set();
  for(const r of rows) {
    assert.ok(exact(r,['criterion_id','expected_item_ids','source_refs','output_refs','ai_result','reason','user_final_status']),'Invalid review row fields');
    assert.match(r.criterion_id,/^M0[1-8]$/);assert.ok(['provisionally_aligned','violation','undetermined'].includes(r.ai_result));assert.equal(r.user_final_status,'not_run','AI cannot approve for user');assert.ok(text(r.reason));
    assert.ok(Array.isArray(r.expected_item_ids)&&new Set(r.expected_item_ids).size===r.expected_item_ids.length&&r.expected_item_ids.every(id=>expected.includes(id)),'Unknown semantic expectation');r.expected_item_ids.forEach(id=>covered.add(id));
    assert.ok(Array.isArray(r.source_refs));
    for(const ref of r.source_refs) {
      assert.ok(exact(ref,['source_id','line_start','line_end'])&&Number.isInteger(ref.line_start)&&ref.line_start>0&&Number.isInteger(ref.line_end)&&ref.line_end>=ref.line_start,'Invalid source reference');
      const s=request.input.sources.find(s=>s.id===ref.source_id);assert.ok(s&&s.lines.filter(l=>l.n>=ref.line_start&&l.n<=ref.line_end).length===ref.line_end-ref.line_start+1,'Source reference is not in current output input');
    }
    assert.ok(Array.isArray(r.output_refs)&&r.output_refs.length&&r.output_refs.every(p=>pointerExists(request.output,p)),'Invalid output pointer');
    if(r.ai_result==='provisionally_aligned')assert.ok(r.source_refs.length,'Aligned judgment requires source evidence');
  }
  assert.ok(expected.every(id=>covered.has(id)),'Semantic expectation coverage missing');
  if(request.phase==='routing') {
    const r=response.routing,a=request.routing_answer;
    assert.ok(exact(r,['answer_id','question_ids','reason'])&&a&&r.answer_id===a.answer_id&&text(r.reason),'Required scheduled answer routing missing/invalid');
    assert.ok(Array.isArray(r.question_ids)&&r.question_ids.length&&new Set(r.question_ids).size===r.question_ids.length&&r.question_ids.every(id=>request.output?.questions.some(q=>q.id===id)),'Missing/stale routing question');
    const delivered=request.state.question_log.filter(q=>q.delivery==='sent'&&!q.answer_refs.length).map(q=>q.id);
    assert.deepEqual([...r.question_ids].sort(),delivered.sort(),'Routing must cover exactly all delivered unanswered questions');
    assert.ok(a.requires_answers.every(id=>request.answers_supplied.includes(id))&&!request.answers_supplied.includes(a.answer_id),'Future/repeated answer rejected');
    if(a.topic==='ordinal_goal_choice') {
      const o=response.ordinal_binding;assert.ok(exact(o,['question_id','option_index','option_text','meaning_id','reason'])&&text(o.reason),'Required ordinal binding missing');
      assert.ok(o.option_index===0&&o.meaning_id==='tool_name_to_location'&&r.question_ids.length===1&&r.question_ids[0]===o.question_id,'Wrong ordinal selection meaning/order');
      assert.equal(o.option_text,request.output.questions.find(q=>q.id===o.question_id)?.options[0],'Ordinal text mismatch');
    } else assert.ok(response.ordinal_binding===undefined,'Unexpected ordinal binding');
  } else assert.ok(response.routing===undefined&&response.ordinal_binding===undefined,'Routing is only reviewed against delivered questions');
  return {response:clone(response),ai_result:rows.some(r=>r.ai_result==='violation')?'violation':rows.some(r=>r.ai_result==='undetermined')?'undetermined':'provisionally_aligned'};
}
export function expectedOutput(output,expected) {
  const actual={scope:output?.scope?.status,C03:output?.completion?.find(c=>c.id==='F01-C03')?.result,C04:output?.completion?.find(c=>c.id==='F01-C04')?.result,decision:output?.decision?.status,
    reason_code:output?.decision?.reason_code,next_action:output?.next_action?.type,questions_present:(output?.questions?.length??0)>0,all_completion_met:output?.completion?.length===6&&output.completion.every(c=>c.result==='met')};
  return Object.entries(expected).filter(([k])=>Object.hasOwn(actual,k)).map(([key,value])=>({key,expected:value,actual:actual[key]??null,status:actual[key]===value?'passed':'failed'}));
}
