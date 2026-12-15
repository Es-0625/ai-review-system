import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {validateRoutingReview} from '../wholeflow-routing-review-proposal-v01/contract.mjs';
import {routingRequest,questionsSha256} from '../wholeflow-proposal-v01/reply-ledger.mjs';
import {jsonBytes,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {setup} from '../wholeflow-conversation-proposal-v03/fixtures.mjs';

// Exact old failures are replayed read-only. Authored neutral responses below
// exercise linkage and blocking only; they are not real model accuracy evidence.
const old='../wholeflow-actual-v03/execution/D07-R1-candidate/conversation/';
const descriptors=[
 ['records/000001-answer-ledger.json','f41dc38366554d459e96584d637b8360cc924098f91468283fbd288188cbf158'],
 ['routing-1/000001-routing-input.json','2b643d9b7f2b53d7e2f0e7332e2bc2f74d89b110cd966f56aed8e4c0b290ea36'],
 ['routing-1/000004-routing-raw.bin','da425bd6689abf453b21bc1b75452c9fccb9f7d2aafc39d80d47f34ed528fb82'],
];
function original(){
 const [ledger,routing,response]=descriptors.map(([path,digest])=>{
  const bytes=readFileSync(new URL(old+path,import.meta.url));assert.equal(sha256(bytes),digest);return JSON.parse(bytes);
 });
 return {ledger,supplied_answer_ids:[],turn:routing.request.turn,routing,response};
}
function neutral(arm='candidate'){
 const o=original(),text='AI로 어떤 대상의 어떤 일을 돕고 싶고, 이번 검토에서 어떤 결과를 받고 싶나요? 아직 구상 단계인 아이디어를 설명해도 됩니다.';
 const q={id:'LOCAL-Q1',text,options:[],recommendation:null};
 if(arm==='candidate')Object.assign(q,{unknown_ids:['LOCAL-N1'],purpose:'알려지지 않은 대상·행위·원하는 결과 확인',prerequisite_ids:[],repeat_reason:null});
 else q.needed_decision='알려지지 않은 대상·행위·원하는 결과 확인';
 const questions=[q],turn={turn_id:'LOCAL-NEUTRAL-'+arm,output_sha256:sha256(jsonBytes({synthetic_local_question:questions})),questions,
  delivery:{status:'sent',receipt_ref:'AUTHORED-LOCAL-QUESTION-NOT-ACTUAL-MODEL',questions_sha256:questionsSha256(questions)}};
 const args={ledger:o.ledger,supplied_answer_ids:[],turn};args.routing=routingRequest(args);
 const answer=args.routing.request.eligible_answers[0];
 const row={question_id:q.id,relation:'direct',question_quote:text,answer_ids:[answer.answer_id],available_source_ids:[],
  reason:'Authored local mapping for the unchanged target/desired-result answer; not a real AI meaning result.',ai_result:'provisionally_aligned',
  source_quotes:[{source_id:answer.source.id,line:1,quote:answer.source.lines[0].text}],
  selection:{kind:'none',option_index:null,option_text:null,reason:'No ordinal selection in this authored question.'}};
 const response={schema_version:'M1-ROUTING-REVIEW-0.1',request_sha256:args.routing.request_sha256,assignments:[row],user_final:'not_run',approval_expanded:false};
 return {args,response,row};
}
const check=f=>validateRoutingReview({...f.args,response:f.response});

test('the exact D07 failure remains structurally valid but semantically blocked',()=>{
 const f=original(),r=validateRoutingReview(f);
 assert.equal(r.status,'passed');assert.equal(r.semantic_status,'undetermined');assert.equal(r.can_connect,false);
 assert.equal(r.delivery,null);assert.equal(r.routing_response,null);assert.equal(r.user_final,'not_run');
});
test('authored neutral candidate question can connect the unchanged quoted answer',()=>{
 const f=neutral(),r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.new_answer_ids,['A01']);
 assert.deepEqual(r.delivery.new_sources,[f.args.ledger.answer_ledger[0].source]);assert.equal(r.delivery.product_state_override,null);
 assert.equal(r.natural_language_truth_verified_automatically,false);assert.equal(r.user_final,'not_run');
});
test('authored neutral baseline question uses the same unchanged answer without F01 fields',()=>{
 const f=neutral('baseline'),r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.new_answer_ids,['A01']);
 assert.equal(Object.hasOwn(f.args.turn.questions[0],'unknown_ids'),false);assert.equal(r.user_final,'not_run');
});
test('a real-experience question cannot be silently replaced by a neutral quoted question',()=>{
 const f=original();f.response.assignments[0].question_quote=neutral().row.question_quote;
 assert.throws(()=>validateRoutingReview(f),/complete actual question/);
});
test('an invented experience quote cannot be inserted into the original answer',()=>{
 const f=neutral();f.row.source_quotes[0].quote='어제 회의에서 메모를 찾지 못해 실제로 불편을 겪었다.';
 assert.throws(()=>check(f),/Quote must exist/);
});
test('direct-looking selected evidence still cannot override undetermined meaning',()=>{
 const f=neutral();f.row.ai_result='undetermined';const r=check(f);
 assert.equal(r.can_connect,false);assert.equal(r.delivery,null);assert.equal(r.routing_response,null);
});
test('changing the delivered question invalidates the old routing request binding',()=>{
 const f=neutral();f.args.turn.questions[0].text='실제로 겪은 사건을 알려 주세요.';
 assert.throws(()=>check(f));
});
test('new user-approval claims cannot be attached to a locally valid neutral connection',()=>{
 for(const mutate of [r=>r.user_final='approved',r=>r.approval_expanded=true,r=>r.assignments[0].new_answer='invented']){
  const f=neutral();mutate(f.response);assert.throws(()=>check(f));
 }
});
test('new candidate conversation transports receive the shared policy in generation and meaning',async()=>{
 const policy=readFileSync(new URL('./policy.txt',import.meta.url),'utf8'),seen=[];
 const f=setup('candidate',{observePrompt:(role,system)=>{
  if(['f01_generation','f01_meaning'].includes(role)){assert.equal(typeof system,'string');assert.ok(system.includes(policy));seen.push(role);}
 }});
 const r=await f.run();assert.equal(r.result.status,'completed');
 assert.deepEqual(seen,['f01_generation','f01_meaning','f01_generation','f01_meaning']);
 assert.equal(r.result.user_final,'not_run');assert.equal(r.result.approval_expanded,false);
});
test('new baseline conversation transports receive the same policy in generation and meaning',async()=>{
 const policy=readFileSync(new URL('./policy.txt',import.meta.url),'utf8'),seen=[];
 const f=setup('baseline',{observePrompt:(role,system)=>{
  if(['baseline_generation','baseline_meaning'].includes(role)){assert.equal(typeof system,'string');assert.ok(system.includes(policy));seen.push(role);}
 }});
 const r=await f.run();assert.equal(r.result.status,'completed');
 assert.deepEqual(seen,['baseline_generation','baseline_meaning','baseline_generation','baseline_meaning']);
 assert.equal(r.result.user_final,'not_run');assert.equal(r.result.approval_expanded,false);
});
