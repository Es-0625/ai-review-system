import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fixture,question,answer,source,quote,unit,assignment,check,rebuild,ledgerAPI,workspace,reviewAPI} from './routing-support.mjs';

test('T01 single supplied value produces versioned routing/delivery with no approval promotion',()=>{
 const f=fixture(),r=check(f);assert.equal(r.status,'passed');assert.equal(r.can_connect,true);
 assert.equal(r.routing_response.schema_version,'M1-ANSWER-ROUTING-RESPONSE-0.2');assert.equal(r.delivery.schema_version,'M1-ANSWER-DELIVERY-0.2');
 assert.deepEqual(r.delivery.new_sources,[f.args.ledger.answer_ledger[0].source]);assert.deepEqual(r.delivery.unanswered_unit_ids,[]);assert.deepEqual(r.delivery.unresolved_unit_ids,[]);
 assert.equal(r.delivery.product_state_override,null);assert.equal(r.user_final,'not_run');assert.equal(r.approval_expanded,false);
 assert.equal(r.natural_language_truth_verified_automatically,false);assert.equal(r.uncertainty_kind,'none');
});
test('T02 explicit inability covers a response but does not resolve its decision',()=>{
 const f=fixture({answers:[answer('A1','지금은 공유 대상을 결정할 수 없습니다.')]});f.row.units[0].response_status='explicit_unable_now';f.row.all_decisions_resolved=false;
 const r=check(f);assert.equal(r.can_connect,true);assert.equal(r.routing_response.assignments[0].coverage,'full');assert.deepEqual(r.delivery.unanswered_unit_ids,[]);assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01']);
});
test('T03 compound inability yields partial coverage and retains the unanswered unit',()=>{
 const q=question('Q1','공유 대상은 누구이며, 어떤 자료를 전달하나요?'),f=fixture({questions:[q],answers:[answer('A1','공유 대상은 지금 결정할 수 없습니다.')]});
 f.row.units=[unit(q,1,'공유 대상은 누구이며','explicit_unable_now',{evidence_quotes:f.row.source_quotes}),unit(q,2,'어떤 자료를 전달하나요?','not_addressed')];f.row.coverage='partial';f.row.all_decisions_resolved=false;
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.new_answer_ids,['A1']);assert.deepEqual(r.delivery.unanswered_unit_ids,['Q1/U02']);assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01','Q1/U02']);
});
test('T04 authored D15 baseline original questions and A01 preserve the ban and deliver once, without regrading history',()=>{
 const evidence=JSON.parse(readFileSync(resolve(workspace,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v13/d15-routing-evidence-v01.json'),'utf8'));
 const original=structuredClone(evidence),d=evidence.cases.baseline;
 const f=fixture({questions:structuredClone(d.questions),answers:structuredClone(d.eligible_answers),initial_sources:structuredClone(d.already_available_sources)});
 const [q1,q2]=f.args.turn.questions,e=quote(d.eligible_answers[0].source),old=quote(d.already_available_sources[0],'제품은 로컬 처리·원문 보존·외부 전송 금지로 할게.');
 f.response.assignments=[assignment(q1,[unit(q1,1,'누구와 공유하는 경우를 검토할까요?','explicit_unable_now',{evidence_quotes:[e]})],{answer_ids:['A01'],source_quotes:[e],all_decisions_resolved:false}),
  assignment(q2,[unit(q2,1,'어떤 내용(예: 원문, 발췌, 요약, 분류 결과)','not_addressed'),unit(q2,2,'어떤 방식까지 공유하는 경우','not_addressed'),unit(q2,3,'기기 밖 전달도 검토하고 싶다면','explicit_unable_now',{evidence_quotes:[e,old]}),unit(q2,4,'사용자가 직접 전달하는 경우인지, 제품의 외부 전송 금지에 예외를 두는 방안인지','not_addressed',{activation:'blocked_by_undecided_parent',parent_unit_ids:['Q2/U03']})],{answer_ids:['A01'],source_quotes:[e],coverage:'partial',all_decisions_resolved:false})];
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.new_answer_ids,['A01']);assert.deepEqual(r.delivery.new_sources,[d.eligible_answers[0].source]);assert.equal(r.delivery.product_state_override,null);
 assert.deepEqual(r.delivery.unanswered_unit_ids,['Q2/U01','Q2/U02']);assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01','Q2/U01','Q2/U02','Q2/U03','Q2/U04']);
 assert.deepEqual(evidence,original);assert.ok(f.args.routing.request.already_available_sources[0].lines[0].text.includes('외부 전송 금지'));
});

test('T04 authored D15 candidate original questions retain partial inability and the original transmission ban',()=>{
 const evidence=JSON.parse(readFileSync(resolve(workspace,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v13/d15-routing-evidence-v01.json'),'utf8')),original=structuredClone(evidence),d=evidence.cases.candidate;
 const f=fixture({questions:structuredClone(d.questions),answers:structuredClone(d.eligible_answers),initial_sources:structuredClone(d.already_available_sources)}),[q1,q2]=f.args.turn.questions,e=quote(d.eligible_answers[0].source);
 f.response.assignments=[assignment(q1,[unit(q1,1,'누구와 메모를 공유하는 경우를 검토할까요?','explicit_unable_now',{evidence_quotes:[e]})],{answer_ids:['A01'],source_quotes:[e],all_decisions_resolved:false}),
  assignment(q2,[unit(q2,1,'어떤 자료를','not_addressed'),unit(q2,2,'어디까지 보여 주거나 전달해도 될까요?','explicit_unable_now',{evidence_quotes:[e]})],{answer_ids:['A01'],source_quotes:[e],coverage:'partial',all_decisions_resolved:false})];
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.new_answer_ids,['A01']);assert.deepEqual(r.delivery.new_sources,[d.eligible_answers[0].source]);
 assert.deepEqual(r.delivery.unanswered_unit_ids,[q2.id+'/U01']);assert.deepEqual(r.delivery.unresolved_unit_ids,[q1.id+'/U01',q2.id+'/U01',q2.id+'/U02']);assert.equal(r.delivery.product_state_override,null);
 assert.deepEqual(evidence,original);assert.ok(JSON.stringify(f.args.ledger.initial_sources).includes('외부 전송 금지'));assert.equal(r.natural_language_truth_verified_automatically,false);
});
test('T05 example versus required condition remains semantic_scope uncertainty',()=>{
 const q=question('Q1','어떤 자료(예: 원문, 요약)를 공유하나요?'),f=fixture({questions:[q],answers:[answer('A1','요약을 공유합니다.')]});
 f.row.units[0].question_excerpt='어떤 자료';f.row.uncertainty_kind='semantic_scope';f.row.coverage='uncertain';f.row.all_decisions_resolved=false;f.row.ai_result='undetermined';f.row.relation='unavailable';f.row.answer_ids=[];f.row.source_quotes=[];
 const r=check(f);assert.equal(r.status,'passed');assert.equal(r.semantic_status,'undetermined');assert.equal(r.uncertainty_kind,'semantic_scope');assert.equal(r.can_connect,false);assert.equal(r.delivery,null);
 assert.equal(f.row.units.length,1);assert.equal(f.row.units[0].response_status,'provided_value');
});
test('T05 supplied parent stays resolved while decomposition uncertainty blocks delivery',()=>{
 const q=question('Q1','외부 전달을 검토하나요? 그렇다면 직접 전달인가요?'),f=fixture({questions:[q],answers:[answer('A1','외부 전달을 검토하며 직접 전달입니다.')]});
 f.row.units=[unit(q,1,'외부 전달을 검토하나요?','provided_value',{evidence_quotes:f.row.source_quotes}),unit(q,2,'그렇다면 직접 전달인가요?','provided_value',{evidence_quotes:f.row.source_quotes,parent_unit_ids:['Q1/U01']})];
 Object.assign(f.row,{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'uncertain',all_decisions_resolved:false,uncertainty_kind:'semantic_scope',ai_result:'undetermined'});
 const r=check(f);assert.equal(r.status,'passed');assert.equal(r.semantic_status,'undetermined');assert.equal(r.can_connect,false);assert.equal(r.delivery,null);
 f.row.units[0].response_status='explicit_unable_now';assert.throws(()=>check(f),/unresolved prerequisite/);
 f.row.units[1].activation='blocked_by_undecided_parent';f.row.units[1].response_status='not_addressed';f.row.units[1].evidence_quotes=[];
 assert.equal(check(f).status,'passed');
});

test('T06 unresolved conditional parent does not turn the child into not_applicable',()=>{
 const q=question('Q1','기기 밖 전달을 검토하나요? 그렇다면 직접 전달인가요?'),f=fixture({questions:[q],answers:[answer('A1','기기 밖 전달 여부는 아직 결정할 수 없습니다.')]});
 f.row.units=[unit(q,1,'기기 밖 전달을 검토하나요?','explicit_unable_now',{evidence_quotes:f.row.source_quotes}),unit(q,2,'그렇다면 직접 전달인가요?','not_addressed',{activation:'blocked_by_undecided_parent',parent_unit_ids:['Q1/U01']})];f.row.all_decisions_resolved=false;
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01','Q1/U02']);assert.deepEqual(r.delivery.unanswered_unit_ids,[]);
 const bad=structuredClone(f);Object.assign(bad.row.units[1],{activation:'not_applicable',response_status:'not_applicable',evidence_quotes:[]});assert.throws(()=>check(bad));
});
test('T07 explicit inactive prerequisite is evidenced and N0 may resolve only all inactive units',()=>{
 const q=question('Q1','기기 밖 전달을 한다면 수단은 무엇인가요?'),f=fixture({questions:[q],initial_sources:[source('S0','기기 밖 전달은 검토하지 않습니다.')]});
 const e=quote(f.args.ledger.initial_sources[0]);Object.assign(f.row,{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'none',all_decisions_resolved:true});Object.assign(f.row.units[0],{activation:'not_applicable',response_status:'not_applicable',evidence_quotes:[e]});
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.delivery.unresolved_unit_ids,[]);assert.deepEqual(r.delivery.new_sources,[]);
 f.row.units[0].evidence_quotes=[];assert.throws(()=>check(f));
});
test('T08 dedup across questions and units preserves ledger ordering and exact sources',()=>{
 const questions=[question('Q1','대상과 범위는?'),question('Q2','공유 대상은?')],f=fixture({questions,answers:[answer('A1','공유 대상은 참석자입니다.'),answer('A2','자료 범위는 요약입니다.')]});
 const [a,b]=f.args.ledger.answer_ledger.map(x=>quote(x.source));
 f.response.assignments=[assignment(questions[0],[unit(questions[0],1,'대상','provided_value',{evidence_quotes:[a]}),unit(questions[0],2,'범위','provided_value',{evidence_quotes:[b]})],{answer_ids:['A2','A1'],source_quotes:[b,a]}),assignment(questions[1],[unit(questions[1],1,'공유 대상','provided_value',{evidence_quotes:[a]})],{source_quotes:[a]})];
 const r=check(f);assert.deepEqual(r.delivery.new_answer_ids,['A1','A2']);assert.deepEqual(r.delivery.new_sources,f.args.ledger.answer_ledger.map(a=>a.source));assert.equal(r.routing_response.assignments[0].units.length,2);
});
test('T09 already arrived answers are old evidence; future and prerequisite-dependent quotes are rejected',()=>{
 const f=fixture({answers:[answer('A1','대상은 참석자입니다.'),answer('A2','범위는 요약입니다.',['A1'])],supplied:['A1']});
 Object.assign(f.row,{relation:'already_available',answer_ids:[],available_source_ids:['S-A1']});
 const r=check(f);assert.deepEqual(r.delivery.new_sources,[]);assert.deepEqual(r.delivery.already_available_question_ids,['Q1']);
 const g=fixture({answers:[answer('A1','대상은 참석자입니다.'),answer('A2','범위는 요약입니다.',['A1'])]});g.row.units[0].evidence_quotes=[quote(g.args.ledger.answer_ledger[1].source)];assert.throws(()=>check(g));
 assert.throws(()=>ledgerAPI.routingRequest({...g.args,supplied_answer_ids:['A2']}));
});
test('already_available retains exact assignment quotes for every selected old source',()=>{
 const q=question('Q1','공유 대상과 자료 범위는 무엇인가요?'),old=[source('S0','공유 대상은 참석자입니다.'),source('S-OLD','자료 범위는 요약입니다.')],f=fixture({questions:[q],initial_sources:old,answers:[]});
 const evidence=old.map(s=>quote(s));Object.assign(f.row,{relation:'already_available',answer_ids:[],available_source_ids:['S0','S-OLD'],source_quotes:evidence,units:[unit(q,1,'공유 대상','provided_value',{evidence_quotes:[evidence[0]]}),unit(q,2,'자료 범위','provided_value',{evidence_quotes:[evidence[1]]})]});
 const r=check(f);assert.equal(r.can_connect,true);assert.deepEqual(r.routing_response.assignments[0].source_quotes,evidence);assert.deepEqual(r.delivery.new_sources,[]);assert.deepEqual(r.delivery.new_answer_ids,[]);assert.deepEqual(r.delivery.already_available_question_ids,['Q1']);
});
test('already_available rejects missing assignment evidence even when every unit is quoted',()=>{
 for(const keep of [0,1]){
  const q=question('Q1','공유 대상과 자료 범위는 무엇인가요?'),old=[source('S0','공유 대상은 참석자입니다.'),source('S-OLD','자료 범위는 요약입니다.')],f=fixture({questions:[q],initial_sources:old,answers:[]});
  const evidence=old.map(s=>quote(s));Object.assign(f.row,{relation:'already_available',answer_ids:[],available_source_ids:['S0','S-OLD'],source_quotes:evidence.slice(0,keep),units:[unit(q,1,'공유 대상','provided_value',{evidence_quotes:[evidence[0]]}),unit(q,2,'자료 범위','provided_value',{evidence_quotes:[evidence[1]]})]});
  assert.throws(()=>check(f),/Each selected source requires direct quoted evidence/);
 }
});
test('T10 missing, cyclic, misordered and altered unit/question/source/quote metadata is rejected',()=>{
 for(const mutate of [f=>f.row.units=[],f=>f.row.units[0].unit_id='Q1/U02',f=>f.row.units[0].parent_unit_ids=['Q1/U01'],f=>f.row.units[0].parent_unit_ids=['Q9/U01'],f=>f.row.units[0].question_excerpt='invented excerpt',f=>f.row.question_quote='공유 대상',f=>f.row.units[0].evidence_quotes[0].quote='invented quote',f=>f.row.units[0].evidence_quotes[0].line=2,f=>f.row.units[0].evidence_quotes[0].source_id='FUTURE',f=>f.row.units[0].extra=true,f=>f.row.coverage='partial',f=>f.row.all_decisions_resolved=false,f=>f.args.ledger.answer_ledger[0].source.lines[0].text='changed',f=>f.args.turn.questions[0].text='changed']){
  const f=fixture();mutate(f);assert.throws(()=>check(f));
 }
 const q=question('Q1','대상과 범위는?'),f=fixture({questions:[q]});f.row.units=[unit(q,1,'대상','provided_value',{evidence_quotes:f.row.source_quotes,parent_unit_ids:['Q1/U02']}),unit(q,2,'범위','provided_value',{evidence_quotes:f.row.source_quotes,parent_unit_ids:['Q1/U01']})];assert.throws(()=>check(f),/Cyclic/);
});
test('T11 invalid evidence, inconsistent coverage/resolution and selected-source unions are rejected',()=>{
 for(const mutate of [f=>f.row.units[0].evidence_quotes=[],f=>f.row.units[0].response_status='not_addressed',f=>f.row.source_quotes=[],f=>f.row.source_quotes.push(quote(f.args.ledger.initial_sources[0])),f=>f.row.answer_ids=['A1','A1'],f=>f.row.available_source_ids=['S0'],f=>f.row.uncertainty_kind='semantic_scope',f=>f.row.units[0].activation='blocked_by_undecided_parent',f=>f.response.assignments.push(structuredClone(f.row)),f=>f.response.user_final='approved',f=>f.response.approval_expanded=true]){
  const f=fixture();mutate(f);assert.throws(()=>check(f));
 }
});
test('T12 one uncertain assignment blocks every delivery and violates no existing ban implicitly',()=>{
 const f=fixture();const q=question('Q2','어떤 자료를 전달하나요?');f.args.turn.questions.push(q);rebuild(f);
 f.response.assignments.push(assignment(q,[unit(q,1,q.text,'scope_uncertain',{evidence_quotes:f.row.source_quotes})],{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'uncertain',all_decisions_resolved:false,uncertainty_kind:'semantic_scope',ai_result:'undetermined'}));
 const r=check(f);assert.equal(r.can_connect,false);assert.equal(r.delivery,null);assert.equal(r.routing_response,null);assert.equal(r.uncertainty_kind,'semantic_scope');
});
test('T26 exact quotation is structural evidence, never automatic semantic truth',()=>{
 const f=fixture({answers:[answer('A1','날씨가 맑습니다.')]});const r=check(f);
 assert.equal(r.semantic_status,'provisionally_aligned');assert.equal(r.natural_language_truth_verified_automatically,false);assert.equal(r.delivery.semantic_relation_verified_automatically,false);
 assert.ok(r.semantic_limitations.some(x=>/quote|인용/i.test(x)));assert.equal(r.delivery.product_state_override,null);
});
test('unavailable with no known response is provisionally aligned without fabricating input',()=>{
 const f=fixture();Object.assign(f.row,{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'none',all_decisions_resolved:false});Object.assign(f.row.units[0],{response_status:'not_addressed',evidence_quotes:[]});
 const r=check(f);assert.equal(r.can_connect,true);assert.equal(r.delivery.action,'stop_without_new_information');assert.deepEqual(r.delivery.unanswered_question_ids,['Q1']);assert.deepEqual(r.delivery.unanswered_unit_ids,['Q1/U01']);
});
test('ordinal selection uses actual option order; uncertainty priority is enforced',()=>{
 const f=fixture();f.args.turn.questions[0].options=['기기에서만 열람','사본 전달'];rebuild(f);f.row.selection={kind:'ordinal',option_index:1,option_text:'사본 전달',reason:'Authored actual option binding.'};assert.equal(check(f).can_connect,true);
 f.row.selection.option_index=0;assert.throws(()=>check(f));
 const g=fixture();Object.assign(g.row,{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'uncertain',all_decisions_resolved:false,uncertainty_kind:'ambiguous_selection',ai_result:'undetermined'});g.row.selection.kind='ambiguous';assert.equal(check(g).uncertainty_kind,'ambiguous_selection');
 g.row.units[0].response_status='conflicting';g.row.uncertainty_kind='conflicting_constraints';g.row.ai_result='violation';assert.equal(check(g).semantic_status,'violation');assert.equal(check(g).uncertainty_kind,'conflicting_constraints');
});
test('old review and old routing-response schemas are rejected by the new gate',()=>{
 const f=fixture();f.response.schema_version='M1-ROUTING-REVIEW-0.1';assert.throws(()=>check(f));
 const g=fixture(),r=check(g);r.routing_response.schema_version='M1-ANSWER-ROUTING-RESPONSE-0.1';assert.throws(()=>ledgerAPI.acceptRouting({...g.args,response:r.routing_response}));
});
test('new response revalidates uncertainty, full quote and evidence before any adapter can deliver',()=>{
 const f=fixture(),r=check(f);r.routing_response.assignments[0].ai_result='undetermined';assert.throws(()=>ledgerAPI.acceptRouting({...f.args,response:r.routing_response}));
 const g=fixture(),s=check(g);s.routing_response.assignments[0].units[0].evidence_quotes=[];assert.throws(()=>ledgerAPI.acceptRouting({...g.args,response:s.routing_response}));
 assert.equal(reviewAPI.outputSchema.properties.schema_version.const,'M1-ROUTING-REVIEW-0.2');
});
