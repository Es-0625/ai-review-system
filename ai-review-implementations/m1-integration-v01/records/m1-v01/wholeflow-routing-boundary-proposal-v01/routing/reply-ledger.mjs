// Evaluation-only routing. These annotations are not new user utterances or product-state decisions.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const copy=value=>structuredClone(value);
const hash=value=>createHash('sha256').update(JSON.stringify(value)).digest('hex');
const text=value=>typeof value==='string'&&value.trim().length>0;
const unique=values=>new Set(values).size===values.length;
const exact=(value,keys)=>value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===[...keys].sort().join('|');
const responseStatuses=['provided_value','explicit_unable_now','not_addressed','scope_uncertain','conflicting','not_applicable'];
const answered=unit=>unit.activation==='active'&&['provided_value','explicit_unable_now'].includes(unit.response_status);
const resolved=unit=>unit.activation==='active'?unit.response_status==='provided_value':unit.activation==='not_applicable'&&unit.response_status==='not_applicable';
const priority=['none','semantic_scope','ambiguous_selection','conflicting_constraints'];
export const SEMANTIC_LIMITATIONS=Object.freeze([
 'Exact quotes prove source and line integrity only; they do not prove that a quote supplies the requested value, that a prerequisite is inactive, or that question decomposition is complete.',
 'All natural-language interpretations remain provisional. A prior prohibition is not revoked without explicit source evidence; original product readiness checks still apply.'
]);

function source(value){
 assert.ok(value&&text(value.id)&&value.kind==='user_message'&&value.synthetic===true,'Synthetic user source required');
 assert.ok(Array.isArray(value.lines)&&value.lines.length>0&&unique(value.lines.map(line=>line.n)),'Source line IDs must be unique');
 for(const line of value.lines)assert.ok(Number.isSafeInteger(line.n)&&line.n>0&&text(line.text),'Invalid source line');
}
export function checkLedger(ledger){
 assert.equal(ledger.schema_version,'M1-ANSWER-LEDGER-0.1');
 assert.ok(text(ledger.case_id)&&Array.isArray(ledger.initial_sources)&&ledger.initial_sources.length>0);
 assert.ok(Array.isArray(ledger.answer_ledger));
 const allIds=ledger.initial_sources.map(s=>s.id),answerIds=ledger.answer_ledger.map(a=>a.answer_id);
 assert.ok(unique(answerIds)&&answerIds.every(text),'Duplicate or empty answer ID');
 for(const answer of ledger.answer_ledger){
  source(answer.source);allIds.push(answer.source.id);
  assert.ok(text(answer.topic)&&Array.isArray(answer.requires_answers)&&unique(answer.requires_answers));
  assert.ok(answer.requires_answers.every(id=>id!==answer.answer_id&&answerIds.includes(id)),'Unknown or self prerequisite');
 }
 assert.ok(unique(allIds),'Sources must have disjoint IDs');
 const visiting=new Set(),visited=new Set(),byId=new Map(ledger.answer_ledger.map(a=>[a.answer_id,a]));
 function visit(id){assert.ok(!visiting.has(id),'Cyclic answer prerequisite');if(visited.has(id))return;visiting.add(id);for(const prior of byId.get(id).requires_answers)visit(prior);visiting.delete(id);visited.add(id);}
 for(const id of answerIds)visit(id);
 return {ledger_sha256:hash(ledger),answer_count:answerIds.length};
}
function history(ledger,supplied){
 assert.ok(Array.isArray(supplied)&&unique(supplied),'Repeated answer history');
 const seen=[];
 for(const id of supplied){const answer=ledger.answer_ledger.find(a=>a.answer_id===id);assert.ok(answer&&answer.requires_answers.every(p=>seen.includes(p)),'Invalid answer history or missing predecessor');seen.push(id);}
}
function delivered(turn){
 assert.ok(text(turn.turn_id)&&/^[a-f0-9]{64}$/.test(turn.output_sha256));
 assert.ok(Array.isArray(turn.questions)&&turn.questions.length>0&&unique(turn.questions.map(q=>q.id)));
 for(const q of turn.questions){assert.ok(text(q.id)&&text(q.text)&&Array.isArray(q.options)&&q.options.every(text));assert.ok(q.recommendation===null||text(q.recommendation));}
 assert.equal(turn.delivery?.status,'sent','Actual evaluation delivery receipt required');
 assert.ok(text(turn.delivery.receipt_ref));
 assert.equal(turn.delivery.questions_sha256,hash(turn.questions),'Question text/options/order changed after delivery');
}
export const questionsSha256=hash;
export function routingRequest({ledger,supplied_answer_ids,turn}){
 const checked=checkLedger(ledger);history(ledger,supplied_answer_ids);delivered(turn);
 const eligible=ledger.answer_ledger.filter(a=>!supplied_answer_ids.includes(a.answer_id)&&a.requires_answers.every(id=>supplied_answer_ids.includes(id)));
 const request={schema_version:'M1-ANSWER-ROUTING-0.1',ledger_sha256:checked.ledger_sha256,
  turn:copy(turn),supplied_answer_ids:[...supplied_answer_ids],
  already_available_sources:[...copy(ledger.initial_sources),...supplied_answer_ids.map(id=>copy(ledger.answer_ledger.find(a=>a.answer_id===id).source))],
  eligible_answers:copy(eligible),authority:'evaluation_routing_only_not_user_approval'};
 return {request,request_sha256:hash(request)};
}
function quotes(quotes,sources){
 assert.ok(Array.isArray(quotes),'Evidence quotes must be an array');
 for(const q of quotes){
  assert.ok(exact(q,['source_id','line','quote'])&&text(q.source_id)&&Number.isSafeInteger(q.line)&&q.line>0&&text(q.quote),'Invalid exact evidence quote');
  const s=sources.get(q.source_id),line=s?.lines.find(l=>l.n===q.line);
  assert.ok(line&&line.text.includes(q.quote),'Quote must exist in the eligible or already arrived source and line');
 }
}
function sameIds(actual,expected,message){
 assert.ok(Array.isArray(actual)&&actual.every(text)&&unique(actual),message);
 assert.deepEqual([...actual].sort(),[...expected].sort(),message);
}

// Validates exact metadata and arithmetic, not the truth of natural-language judgments.
// Callers must separately bind routing to the current ledger/turn with routingRequest().
export function validateRoutingAssignments({routing,turn,assignments}){
 assert.ok(Array.isArray(assignments));
 sameIds(assignments.map(a=>a?.question_id),turn.questions.map(q=>q.id),'Each delivered question needs exactly one routing decision');
 const oldSources=new Map(routing.request.already_available_sources.map(s=>[s.id,s]));
 const newBySource=new Map(routing.request.eligible_answers.map(a=>[a.source.id,a]));
 const sources=new Map([...oldSources,...routing.request.eligible_answers.map(a=>[a.source.id,a.source])]);
 const units=new Map(),owners=new Map();
 for(const row of assignments){
  assert.ok(exact(row,['question_id','relation','question_quote','answer_ids','available_source_ids','reason','ai_result','source_quotes','selection','units','coverage','all_decisions_resolved','uncertainty_kind']),'Unexpected assignment fields');
  const q=turn.questions.find(q=>q.id===row.question_id);
  assert.equal(row.question_quote,q.text,'The complete actual question must be retained');assert.ok(text(row.reason));
  assert.ok(['provisionally_aligned','violation','undetermined'].includes(row.ai_result));
  assert.ok(priority.includes(row.uncertainty_kind));assert.equal(typeof row.all_decisions_resolved,'boolean');
  assert.ok(exact(row.selection,['kind','option_index','option_text','reason'])&&text(row.selection.reason));
  if(row.selection.kind==='ordinal'){
   const i=row.selection.option_index;assert.ok(Number.isSafeInteger(i)&&i>=0&&i<q.options.length);
   assert.equal(row.selection.option_text,q.options[i],'Ordinal interpretation uses the actual option order');assert.equal(row.relation,'direct');
  }else{
   assert.ok(['none','ambiguous'].includes(row.selection.kind));assert.equal(row.selection.option_index,null);assert.equal(row.selection.option_text,null);
  }
  assert.ok(Array.isArray(row.units)&&row.units.length>0,'Every question requires nonempty units');
  let priorOffset=0;
  for(const [i,u] of row.units.entries()){
   assert.ok(exact(u,['unit_id','question_excerpt','activation','parent_unit_ids','response_status','evidence_quotes','reason']),'Unexpected unit fields');
   assert.equal(u.unit_id,q.id+'/U'+String(i+1).padStart(2,'0'),'Unit IDs must follow source order');assert.ok(!units.has(u.unit_id),'Duplicate unit ID');
   assert.ok(text(u.question_excerpt)&&text(u.reason));
   const offset=q.text.indexOf(u.question_excerpt,priorOffset);assert.ok(offset>=0,'Unit excerpt must occur in the complete question in source order');priorOffset=offset;
   assert.ok(['active','blocked_by_undecided_parent','not_applicable'].includes(u.activation));assert.ok(responseStatuses.includes(u.response_status));
   assert.ok(Array.isArray(u.parent_unit_ids)&&unique(u.parent_unit_ids)&&u.parent_unit_ids.every(text));quotes(u.evidence_quotes,sources);
   if(['provided_value','explicit_unable_now'].includes(u.response_status)){assert.equal(u.activation,'active');assert.ok(u.evidence_quotes.length>0,'A supplied response needs quoted evidence');}
   if(u.response_status==='not_addressed')assert.equal(u.evidence_quotes.length,0,'Unaddressed units cannot claim evidence of a response');
   if(u.activation==='not_applicable'){
    assert.equal(u.response_status,'not_applicable');assert.ok(u.evidence_quotes.length>0,'Inactive prerequisite needs explicit quoted evidence');
   }else assert.notEqual(u.response_status,'not_applicable','Unknown prerequisite is not false');
   if(u.activation==='blocked_by_undecided_parent'){
    assert.ok(['not_addressed','scope_uncertain'].includes(u.response_status));assert.ok(u.parent_unit_ids.length>0,'Blocked unit needs an unresolved parent');
   }
   units.set(u.unit_id,u);owners.set(u.unit_id,row);
  }
 }
 const visiting=new Set(),visited=new Set();
 function visit(id){
  assert.ok(!visiting.has(id),'Cyclic unit prerequisites');if(visited.has(id))return;visiting.add(id);
  for(const p of units.get(id).parent_unit_ids){assert.ok(units.has(p),'Unknown unit prerequisite');visit(p);}
  visiting.delete(id);visited.add(id);
 }
 for(const id of units.keys())visit(id);
 // Decomposition uncertainty blocks the assignment, but does not erase an
 // explicitly supplied parent-unit response. Activation is checked per unit.
 const parentUnresolved=id=>!resolved(units.get(id));
 for(const u of units.values()){
  const hasUnresolved=u.parent_unit_ids.some(parentUnresolved);
  if(u.activation==='blocked_by_undecided_parent')assert.ok(hasUnresolved,'Blocked activation needs a real unresolved parent');
  else assert.equal(hasUnresolved,false,'An unresolved prerequisite cannot be assumed active or inactive');
 }
 let aggregate='none';
 for(const row of assignments){
  const kind=row.units.some(u=>u.response_status==='conflicting')?'conflicting_constraints':row.selection.kind==='ambiguous'?'ambiguous_selection':row.units.some(u=>u.response_status==='scope_uncertain')||row.uncertainty_kind==='semantic_scope'?'semantic_scope':'none';
  assert.equal(row.uncertainty_kind,kind,'Uncertainty must preserve decomposition uncertainty and its priority');
  if(priority.indexOf(kind)>priority.indexOf(aggregate))aggregate=kind;
  const active=row.units.filter(u=>u.activation==='active'),responded=active.filter(answered);
  const coverage=kind!=='none'?'uncertain':active.length===0||responded.length===0?'none':responded.length===active.length?'full':'partial';
  assert.equal(row.coverage,coverage,'Coverage must match active unit responses and uncertainty');
  assert.equal(row.all_decisions_resolved,kind==='none'&&row.units.every(resolved)&&row.units.every(u=>!u.parent_unit_ids.some(parentUnresolved)),'Decision resolution is distinct from response coverage');
  if(kind!=='none')assert.ok(['undetermined','violation'].includes(row.ai_result),'Uncertainty cannot authorize a reply');
  const grounded=responded.flatMap(u=>u.evidence_quotes);
  const newIds=new Set(grounded.filter(q=>newBySource.has(q.source_id)).map(q=>newBySource.get(q.source_id).answer_id));
  const oldIds=new Set(grounded.filter(q=>oldSources.has(q.source_id)).map(q=>q.source_id));
  const usable=['full','partial'].includes(coverage);
  const relation=usable&&newIds.size?'direct':usable&&oldIds.size?'already_available':'unavailable';
  assert.equal(row.relation,relation,'Relation must follow grounded active responses and coverage');
  sameIds(row.answer_ids,relation==='direct'?[...newIds]:[],'Selected new answers must exactly match linked eligible unit evidence');
  sameIds(row.available_source_ids,relation==='already_available'?[...oldIds]:[],'Selected old sources must exactly match arrived unit evidence');
  const selectedSources=new Map(relation==='direct'?routing.request.eligible_answers.filter(a=>newIds.has(a.answer_id)).map(a=>[a.source.id,a.source]):relation==='already_available'?[...oldSources].filter(([id])=>oldIds.has(id)):[]);
  quotes(row.source_quotes,selectedSources);
  assert.ok([...selectedSources.keys()].every(id=>row.source_quotes.some(q=>q.source_id===id)),'Each selected source requires direct quoted evidence');
 }
 const semantic_status=assignments.some(r=>r.ai_result==='violation')?'violation':assignments.some(r=>r.ai_result==='undetermined')?'undetermined':'provisionally_aligned';
 return {semantic_status,uncertainty_kind:aggregate,can_connect:semantic_status==='provisionally_aligned'};
}

export function acceptRouting({ledger,supplied_answer_ids,turn,routing,response}){
 assert.deepEqual(routing,routingRequest({ledger,supplied_answer_ids,turn}),'Stale or modified routing request');
 assert.ok(exact(response,['schema_version','request_sha256','assignments']),'Unexpected routing authority or fields');
 assert.equal(response.schema_version,'M1-ANSWER-ROUTING-RESPONSE-0.2');assert.equal(response.request_sha256,routing.request_sha256,'Different routed question/output/ledger');
 const checked=validateRoutingAssignments({routing,turn,assignments:response.assignments});assert.equal(checked.can_connect,true,'Uncertainty or violation blocks the entire delivery');
 const selected=new Set(response.assignments.flatMap(r=>r.answer_ids));
 const answers=ledger.answer_ledger.filter(a=>selected.has(a.answer_id));
 const rows=turn.questions.map(q=>response.assignments.find(r=>r.question_id===q.id));
 const result={schema_version:'M1-ANSWER-DELIVERY-0.2',ledger_sha256:routing.request.ledger_sha256,request_sha256:routing.request_sha256,
  action:answers.length?'deliver_known_answers':'stop_without_new_information',
  new_answer_ids:answers.map(a=>a.answer_id),new_sources:answers.map(a=>copy(a.source)),reply_to:rows.filter(r=>r.relation==='direct').map(r=>r.question_id),
  unanswered_question_ids:rows.filter(r=>r.relation==='unavailable').map(r=>r.question_id),already_available_question_ids:rows.filter(r=>r.relation==='already_available').map(r=>r.question_id),
  unanswered_unit_ids:rows.flatMap(r=>r.units.filter(u=>u.activation==='active'&&u.response_status==='not_addressed').map(u=>u.unit_id)),
  unresolved_unit_ids:rows.flatMap(r=>r.units.filter(u=>!resolved(u)||r.uncertainty_kind!=='none').map(u=>u.unit_id)),
  next_supplied_answer_ids:[...supplied_answer_ids,...answers.map(a=>a.answer_id)],
  product_state_override:null,user_final:'not_run',semantic_relation_verified_automatically:false};
 assert.deepEqual(result.new_sources,result.new_answer_ids.map(id=>ledger.answer_ledger.find(a=>a.answer_id===id).source));
 return result;
}
