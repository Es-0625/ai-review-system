import test from 'node:test';
import assert from 'node:assert/strict';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {setup} from './conversation-fixtures.mjs';
test('candidate connects fresh F01 two-turn meaning and routed answer to checked N05 report',async()=>{
 const seen=[],f=setup('candidate',{observe:(role,input)=>seen.push({role,input})}),r=await f.run();assert.equal(r.result.status,'completed',JSON.stringify(r.result));assert.equal(r.result.turns.length,2);assert.equal(r.result.routes.length,1);assert.deepEqual(r.result.supplied_answer_ids,['A1']);
 const connected=JSON.parse(readArtifact(r.result.final_review,{roots:[f.dir]}));assert.equal(connected.run.result.rendering_validation.status,'passed');assert.equal(connected.run.result.semantic_review.user_final.status,'not_run');assert.equal(connected.run.result.upstream_review.ai.status,'provisionally_aligned');
 assert.deepEqual(f.calls,['f01_generation','f01_meaning','answer_routing','f01_generation','f01_meaning','n05_generation','n05_meaning']);
 assert.ok(seen.filter(v=>v.role==='f01_meaning').every(v=>v.input.current_checkpoint.mandatory_semantics.length===0));
 const semantic=seen.find(v=>v.role==='n05_meaning').input;assert.equal(semantic.development_expectation,undefined);assert.equal(semantic.oracle,undefined);assert.equal(semantic.expectation_is_user_confirmation,undefined);
 const generated=seen.find(v=>v.role==='n05_generation').input;assert.deepEqual(semantic.sources,generated.sources);
 const original=JSON.parse(readArtifact(connected.run.result.provenance.model_input,{roots:[f.dir]}));
 assert.deepEqual(original.accepted_request,generated.accepted_request);
 assert.equal(original.accepted_request.request_id,generated.request_identity.request_id);
 assert.equal(original.accepted_request.turn_id,generated.request_identity.turn_id);
 const expected=structuredClone(original.accepted_request);delete expected.request_id;delete expected.turn_id;
 assert.deepEqual(semantic.n05_input.accepted_request,expected);
 assert.equal(semantic.n05_input.accepted_request.request_id,undefined);assert.equal(semantic.n05_input.accepted_request.turn_id,undefined);
});
test('baseline receives the same initial sources and fixed answer without receiving F01 summary',async()=>{
 const seen=[],f=setup('baseline',{observe:(role,input)=>seen.push({role,input})}),r=await f.run();assert.equal(r.result.status,'completed',JSON.stringify(r.result));assert.equal(r.result.turns.length,2);assert.deepEqual(r.result.supplied_answer_ids,['A1']);
 const first=JSON.parse(readArtifact(r.result.turns[0].outcome_ref,{roots:[f.dir]})),input=JSON.parse(readArtifact(first.input_ref,{roots:[f.dir]}));assert.deepEqual(input.sources,f.options.ledger.initial_sources);assert.equal(input.accepted_request,undefined);assert.equal(first.f01_evidence_created,false);
 assert.deepEqual(f.calls,['baseline_generation','baseline_meaning','answer_routing','baseline_generation','baseline_meaning']);
 const semantics=seen.filter(v=>v.role==='baseline_meaning').map(v=>v.input);assert.ok(semantics.every(v=>v.development_expectations===undefined&&v.expectations_are_user_confirmation===undefined&&v.baseline_input.accepted_request===undefined));
 assert.deepEqual(semantics[0].baseline_input.sources,input.sources);assert.deepEqual(semantics[0].baseline_input.operating_context,input.operating_context);
});
test('missing answer stops each arm without fabricated reply or extra generation',async()=>{
 for(const arm of ['candidate','baseline']){const f=setup(arm,{noAnswer:true}),r=await f.run();assert.equal(r.result.status,'waiting_user',JSON.stringify(r.result));assert.equal(r.result.terminal_reason,'no_new_answer_in_fixed_ledger');assert.equal(r.result.turns.length,1);assert.deepEqual(r.result.supplied_answer_ids,[]);assert.equal(f.calls.length,3);}
});
test('uncertain routing is preserved as on-hold rather than supplied as user confirmation',async()=>{
 for(const arm of ['candidate','baseline']){const f=setup(arm,{uncertain:true}),r=await f.run();assert.equal(r.result.status,'on_hold');assert.equal(r.result.terminal_reason,'routing_passed_undetermined');assert.equal(r.result.turns.length,1);assert.deepEqual(r.result.supplied_answer_ids,[]);assert.equal(r.result.user_final,'not_run');}
});
test('late routing response after current pause cannot prepare another product turn',async()=>{
 for(const arm of ['candidate','baseline']){const f=setup(arm,{stopRouting:true}),r=await f.run();assert.equal(r.result.status,'on_hold');assert.equal(r.result.turns.length,1);assert.deepEqual(r.result.supplied_answer_ids,[]);assert.equal(f.calls.length,3);}
});
test('changed saved answer ledger blocks the next turn on both arms',async()=>{
 for(const arm of ['candidate','baseline']){const f=setup(arm,{tamperLedger:true}),r=await f.run();assert.equal(r.result.status,'on_hold');assert.equal(r.result.terminal_reason,'protocol_or_control_unavailable');assert.match(r.result.protocol_error.message,/SHA-256/);assert.equal(r.result.turns.length,1);assert.equal(f.calls.length,3);}
});
test('four sequential required answers are not cut off by the former three-question limit',async()=>{
 const f=setup('baseline',{four:true}),r=await f.run();assert.equal(r.result.status,'completed',JSON.stringify(r.result));assert.equal(r.result.turns.length,5);assert.equal(r.result.routes.length,4);assert.deepEqual(r.result.supplied_answer_ids,['A1','A2','A3','A4']);assert.equal(f.calls.length,14);
});
test('N05 meaning violation blocks its final report while keeping all earlier F01 records',async()=>{
 const f=setup('candidate',{n05Violation:true}),r=await f.run();assert.notEqual(r.result.status,'completed');assert.equal(r.result.turns.length,2);assert.equal(f.calls.length,7);
 const connected=JSON.parse(readArtifact(r.result.final_review,{roots:[f.dir]}));assert.equal(connected.run.result.published_report,null);assert.equal(connected.run.result.semantic_review.ai.status,'violation');assert.equal(connected.run.result.semantic_review.user_final.status,'not_run');
});
