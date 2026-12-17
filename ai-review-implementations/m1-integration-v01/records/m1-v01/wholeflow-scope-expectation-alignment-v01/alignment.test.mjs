import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join} from 'node:path';
import {here, r, roots, desc, decoded, read} from './dependencies.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {compareCheckpointExpectations} from '../wholeflow-report-proposal-v04/expectations.mjs';
import {makeRequest, meaningSchema} from '../wholeflow-f01-meaning-proposal-v03/validator.mjs';
import {inspectScopeExpectationAlignment, validateCaseDerivation, validateConfirmationContinuity,
  validatePlanDerivation, validateSummaryDerivation, validateMetadataBoundaries} from './alignment-boundary.mjs';

const m = read(join(here, 'alignment-metadata.json'));
const oldPlan = decoded(m.old_plan), nextPlan = decoded(m.next_plan);
const originalApproval = decoded(m.original_confirmations.find(c => c.case_id === 'P03').confirmation);
const originalApprovalRef = m.original_confirmations.find(c => c.case_id === 'P03').confirmation;
const continuity = decoded(m.P03_continuity), raw = decoded(m.historical_raw_output);
const limits = {R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false};
const pointers = ['/provenance/original_checkpoints/0/scope', '/schedule/checkpoints/0/mandatory_semantics/1/description', '/mandatory_semantics/1/description'];
function setAt(value, pointer, newValue) {
  const keys = pointer.slice(1).split('/'), last = keys.pop(); keys.reduce((o,k) => o[k], value)[last] = newValue;
}
function compare(c, ref, schedule, scheduleRef) {
  return compareCheckpointExpectations({arm:'candidate',caseData:c,checkpointIds:['initial'],
    input:{sources:c.initial_sources},output:raw,aiRows:[],caseRef:ref,schedule,scheduleRef,
    inputRef:null,outputRef:m.historical_raw_output,meaningRef:null});
}
for(const id of ['D10','D13','P03']) {
  test(id + ' exact three-value byte patch preserves source ledger answers events and other semantics', () => {
    const item=m.cases[id], original=decoded(item.original), next=decoded(item.next);
    assert.deepEqual(validateCaseDerivation(original,next),item.permitted_changes);
    assert.deepEqual(item.permitted_changes.map(c=>c.json_pointer),pointers);
    const before=fs.readFileSync(item.original.record_ref,'utf8'), after=fs.readFileSync(item.next.record_ref,'utf8');
    const marker=before.indexOf('"original_checkpoints": [');
    let expected=before.slice(0,marker)+before.slice(marker).replace('"scope": "supported"','"scope": "unclear"');
    expected=expected.replaceAll(JSON.stringify(item.permitted_changes[1].old),JSON.stringify(item.permitted_changes[1].new));
    assert.equal(after,expected);
    for(const key of ['initial_sources','ledger','baseline_expectations','n05_expectations']) assert.deepEqual(next[key],original[key]);
    assert.deepEqual(next.schedule.events,original.schedule.events);
    for(const semantics of ['mandatory_semantics']) {
      assert.deepEqual(next[semantics][0],original[semantics][0]); assert.deepEqual(next[semantics].slice(2),original[semantics].slice(2));
      assert.deepEqual(next.schedule.checkpoints[0][semantics][0],original.schedule.checkpoints[0][semantics][0]);
      assert.deepEqual(next.schedule.checkpoints[0][semantics].slice(2),original.schedule.checkpoints[0][semantics].slice(2));
    }
  });
  test(id + ' scheduled and fallback STATE rows resolve to the same current unclear expectation', () => {
    const item=m.cases[id], next=decoded(item.next), scheduleRef=m.comparison_schedules[id], schedule=decoded(scheduleRef);
    assert.deepEqual(schedule,next.schedule);
    for(const scheduled of [true,false]) {
      const result=compare(next,item.next,scheduled?schedule:undefined,scheduled?scheduleRef:null);
      const row=result.rows.find(row=>row.item_id===id+'-initial-STATE');
      const pointed=read(row.expectation_source.record_ref);
      assert.deepEqual(row.expectation_pointer.slice(1).split('/').reduce((o,k)=>o[k],pointed),row.expectation);
      assert.match(row.expectation.description,/^이 단계의 현재 검사 기대:/);
      assert.ok(row.expectation.description.includes('"scope": "unclear"'));
      assert.ok(!row.expectation.description.includes('"scope": "supported"'));
      assert.equal(row.model_received_this_expectation,false); assert.equal(result.semantic_accuracy_verified,false);
      for(const [k,v] of Object.entries(limits)) assert.equal(result[k],v);
    }
  });
  test(id + ' holds and zero questions remain expectations independent of the scope-only fixture', () => {
    const item=m.cases[id], original=decoded(item.original), next=decoded(item.next);
    const before=original.provenance.original_checkpoints[0], after=next.provenance.original_checkpoints[0];
    assert.equal(after.decision,'on_hold'); assert.equal(after.new_questions,0);
    assert.equal(after.reason_code,id==='D13'?'no_information_gain':'required_answer_unknown');
    assert.deepEqual(after,{...before,scope:'unclear'});
    const oldResult=compare(original,item.original), newResult=compare(next,item.next);
    assert.equal(oldResult.explicit_field_comparisons.find(row=>row.key==='scope').status,'failed');
    assert.equal(newResult.explicit_field_comparisons.find(row=>row.key==='scope').status,'passed');
    const strip=rows=>rows.filter(row=>row.key!=='scope').map(({expectation_source,...row})=>row);
    assert.deepEqual(strip(oldResult.explicit_field_comparisons),strip(newResult.explicit_field_comparisons));
    if(id==='D13') assert.ok(newResult.explicit_field_comparisons.some(row=>row.key==='reason_code'&&row.status==='failed'),
      'The D10 fixture must not turn D13 into a fully correct observation');
    assert.equal(newResult.semantic_accuracy_verified,false); assert.equal(newResult.user_final,'not_run');
  });
  for(const pointer of pointers) test(id+' missing required patch rejected: '+pointer,()=>{
    const item=m.cases[id], next=decoded(item.next), change=item.permitted_changes.find(c=>c.json_pointer===pointer);
    setAt(next,pointer,change.old); assert.throws(()=>validateCaseDerivation(decoded(item.original),next));
  });
  test(id+' unintended source ledger STATE and approval mutations rejected',()=>{
    const original=decoded(m.cases[id].original), next=decoded(m.cases[id].next);
    for(const mutation of [c=>c.initial_sources[0].lines[0].text+=' changed',c=>c.ledger.answer_ledger.push({fake:true}),
      c=>c.schedule.events.push({fake:true}),c=>c.mandatory_semantics[0].description='changed',
      c=>c.provenance.original_checkpoints[0].reason_code='other',c=>c.provenance.original_checkpoints[0].new_questions=1,
      c=>c.n05_expectations.user_final='approved',c=>c.baseline_expectations.push('extra'),c=>c.approval_expanded=true]) {
      const bad=structuredClone(next);mutation(bad);assert.throws(()=>validateCaseDerivation(original,bad));
    }
  });
  test(id+' real current makeRequest produces identical old and new model-visible requests',()=>{
    const original=decoded(m.cases[id].original), next=decoded(m.cases[id].next);
    // Authored local call arguments, never a live session or claimed D13/P03 execution.
    const args={inputBytes:Buffer.from(JSON.stringify({turn_id:'T001',sources:original.initial_sources})),
      outputBytes:fs.readFileSync(m.historical_raw_output.record_ref),automaticReport:{fixture:'isolated no-oracle comparison'},
      state:{fixture:'same local initial state',turn:0}};
    for(const scheduled of [true,false]) {
      const oldContext={slot_id:id+'-LOCAL-COUNTERFACTUAL',event_number:1,
        mandatory_semantics:scheduled?original.schedule.checkpoints[0].mandatory_semantics:original.mandatory_semantics};
      const newContext={...oldContext,mandatory_semantics:scheduled?next.schedule.checkpoints[0].mandatory_semantics:next.mandatory_semantics};
      assert.notDeepEqual(oldContext.mandatory_semantics,newContext.mandatory_semantics);
      const before=makeRequest(args,oldContext), after=makeRequest(args,newContext);
      assert.deepEqual(after,before);assert.equal(JSON.stringify(after),JSON.stringify(before));
      assert.deepEqual(after.current_checkpoint.mandatory_semantics,[]);
      assert.ok(!JSON.stringify(after).includes('-initial-STATE'));
      assert.equal(after.user_final_status,'not_run');assert.equal(after.actual_user_delivery,false);
    }
  });
}
test('current session really imports v03 makeRequest and expected-item schema has maxItems zero',()=>{
  const text=fs.readFileSync(m.current_session.record_ref,'utf8');
  assert.match(text,/import \{createF01SemanticValidator\} from '\.\.\/wholeflow-f01-meaning-proposal-v03\/validator\.mjs'/);
  assert.equal(meaningSchema.properties.ai_rows.items.properties.expected_item_ids.maxItems,0);
  const args={inputBytes:Buffer.from('{"turn_id":"T001"}'),outputBytes:Buffer.from('{}'),automaticReport:{},state:{}};
  assert.throws(()=>makeRequest(args,{slot_id:'local',event_number:1,mandatory_semantics:[{item_id:'bad'}]}));
  assert.throws(()=>makeRequest(args,{slot_id:'local',event_number:1,mandatory_semantics:[{item_id:'x',description:'a'},{item_id:'x',description:'b'}]}));
  assert.deepEqual(desc(m.generation_prompt.record_ref),m.generation_prompt);
});
test('exact new plan passes unchanged inspectPlan and preserves all 23 other cases and 156 ordered slots',()=>{
  assert.deepEqual(inspectPlan(m.next_plan,roots),nextPlan); validatePlanDerivation(oldPlan,nextPlan,m);
  assert.equal(nextPlan.cases.length,26);assert.equal(nextPlan.schedule.length,156);assert.deepEqual(nextPlan.schedule,oldPlan.schedule);
  const unchanged=oldPlan.cases.filter(c=>!Object.hasOwn(m.cases,c.case_id));assert.equal(unchanged.length,23);
  for(const c of unchanged) assert.deepEqual(nextPlan.cases.find(n=>n.case_id===c.case_id),c);
  assert.equal(nextPlan.preparation_only,true);assert.equal(nextPlan.execution_authority,false);
});
test('plan rejects missing replacement unrelated case order flags and P02 continuity changes',()=>{
  for(const mutate of [p=>p.cases.find(c=>c.case_id==='D10').data=m.cases.D10.original,
    p=>p.cases[0].case_id='other',p=>p.schedule.reverse(),p=>p.execution_authority=true,p=>p.preparation_only=false,
    p=>p.cases.find(c=>c.case_id==='P02').equivalence_confirmation=originalApprovalRef,p=>p.M1_complete=true]) {
    const changed=structuredClone(nextPlan);mutate(changed);assert.throws(()=>validatePlanDerivation(oldPlan,changed,m));
  }
});
test('P03 continuity retains exact original four-pair quote source excluded approval and base D10',()=>{
  validateConfirmationContinuity(originalApproval,continuity,originalApprovalRef,m.cases.P03);
  assert.equal(originalApprovalRef.sha256,'6ec40ccc19178a2129eaf52c306a5f05a591bb38f77af4b04424781efa057fe7');
  assert.equal(originalApprovalRef.bytes,863);assert.equal(continuity.confirmation_quote,'네 쌍의 표현 동등성만 확인');
  assert.equal(continuity.user_message.sha256,'3ca467b6d4b26e6428203547d212cc61c79ce3d97bed6742ba7430b1b9b8696d');
  assert.equal(continuity.user_message.bytes,890);assert.equal(continuity.base_case,'D10');
  assert.deepEqual(continuity.approved_case_ids,['P03']);assert.equal(continuity.no_new_user_confirmation,true);
  assert.equal(continuity.model_output_approval,false); assert.equal(m.original_confirmations.length,4);
  for(const id of ['P01','P02','P04']) assert.deepEqual(nextPlan.cases.find(c=>c.case_id===id).equivalence_confirmation,
    oldPlan.cases.find(c=>c.case_id===id).equivalence_confirmation);
});
test('continuity rejects quote source hash approval expansion new confirmation and undeclared changes',()=>{
  for(const mutate of [c=>c.confirmation_quote='expanded',c=>c.user_message.sha256='0'.repeat(64),
    c=>c.case_sha256=m.cases.P03.original.sha256,c=>c.original_case=m.cases.D10.original,
    c=>c.new_case=m.cases.D10.next,c=>c.original_confirmation=m.historical_scoped_confirmation,
    c=>c.approved_case_ids.push('D13'),c=>c.model_output_approval=true,c=>c.no_new_user_confirmation=false,
    c=>c.permitted_changes.pop(),c=>c.base_case='D13',c=>c.future_outputs_confirmed=true]) {
    const bad=structuredClone(continuity);mutate(bad);assert.throws(()=>validateConfirmationContinuity(originalApproval,bad,originalApprovalRef,m.cases.P03));
  }
  for(const mutate of [c=>c.status='pending',c=>c.scope='model_output',c=>c.case_sha256='0'.repeat(64),c=>c.user_final='approved']) {
    const bad=structuredClone(originalApproval);mutate(bad);assert.throws(()=>validateConfirmationContinuity(bad,continuity,originalApprovalRef,m.cases.P03));
  }
});
test('summary retains exact v04 parent derivation and rejects erased D02 history or changed old fields',()=>{
  const old=decoded(m.old_input_summary), next=decoded(m.input_summary);validateSummaryDerivation(old,next,m);
  assert.deepEqual(next.derivation.parent_derivation,old.derivation);
  assert.deepEqual(next.derivation.source_summary,m.old_input_summary);assert.deepEqual(next.derivation.source_plan,m.old_plan);
  for(const mutate of [s=>delete s.derivation.parent_derivation,s=>s.derivation.parent_derivation.description='changed',
    s=>s.definition_count=99,s=>s.derivation.model_output_approval=true,s=>s.derivation.source_plan=m.next_plan]) {
    const bad=structuredClone(next);mutate(bad);assert.throws(()=>validateSummaryDerivation(old,bad,m));
  }
});
test('metadata rejects expanded approvals semantic success historical regrading and execution authority',()=>{
  validateMetadataBoundaries(m);
  for(const key of ['approval_expanded','M1_complete','future_outputs_confirmed','D13_outputs_confirmed','P03_outputs_confirmed',
    'model_output_approval','semantic_accuracy_verified','historical_trial_regraded_as_pass','execution_authority','model_visible']) {
    assert.throws(()=>validateMetadataBoundaries({...m,[key]:true}));
  }
  assert.throws(()=>validateMetadataBoundaries({...m,user_final:'approved'}));
  assert.throws(()=>validateMetadataBoundaries({...m,R3_B:'passed'}));
});
test('fixed read-only gate calls original D02 gate and binds v04 to v05 without expanding scoped approval',()=>{
  const result=inspectScopeExpectationAlignment();assert.equal(result.status,'passed');
  assert.deepEqual(result.planRef,m.next_plan);assert.deepEqual(result.parent.planRef,m.old_plan);
  assert.deepEqual(result.parent.prerequisiteRef,m.parent_alignment.metadata);
  for(const [k,v] of Object.entries(limits)) assert.equal(result[k],v);
  assert.equal(result.model_visible,false);assert.equal(result.execution_authority,false);
  const approval=decoded(m.historical_scoped_confirmation);
  assert.equal(approval.slot_id,'D10-R1-candidate');assert.equal(approval.turn_id,'T001');
  assert.deepEqual(approval.fields,[{json_pointer:'/scope/status',confirmed_value:'unclear'}]);
  assert.equal(approval.confirmed_field_count,1);assert.equal(approval.historical_trial_regraded,false);
});
test('all bounded originals remain unchanged and closed historical run counts remain 21 1 134 and 102 calls',()=>{
  const snapshot=read(join(here,'preservation-before.json'));
  assert.equal(snapshot.files.length,snapshot.file_count);for(const ref of snapshot.files) assert.deepEqual(desc(ref.record_ref),ref);
  const driver=decoded(m.historical_driver_summary);assert.deepEqual(driver.counts,{valid:21,invalid:1,unavailable:0,not_run:134,missing_record:0});
  assert.equal(driver.actual_model_calls,102);assert.equal(driver.automatic_retries,0);assert.equal(driver.execution_completed,false);
  assert.equal(m.actual_model_calls,0);assert.equal(m.actual_probe_calls,0);assert.equal(m.real_prepare,false);
});
