// Fixed, synchronous, read-only checker prerequisite. No runtime/model source selection.
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectCheckerAlignment, validateCaseDerivation as priorThreeFieldDerivation}
  from '../wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs';
import {here, roots, desc, decoded} from './dependencies.mjs';

const metadataHash = '242af315f5085f44dc43fe60f60785c954db35e032e339c459e362e1795ab2fe';
const ids = ['D10','D13','P03'];
const limits = {R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
const description = 'Checker-only initial scope alignment for D10/D13/P03, exactly three declared values each; P03 expression-confirmation continuity only. Current v04 and its D02/P02 derivation remain the explicit parent. No new user confirmation or model output approval.';

export function validateCaseDerivation(original,next) {
  assert.ok(ids.includes(original.case_id));
  const checkpoint=original.provenance.original_checkpoints[0];
  assert.equal(checkpoint.decision,'on_hold');assert.equal(checkpoint.new_questions,0);
  assert.equal(checkpoint.reason_code,original.case_id==='D13'?'no_information_gain':'required_answer_unknown');
  return priorThreeFieldDerivation(original,next);
}

export function validateConfirmationContinuity(original,continuity,originalRef,item) {
  assert.equal(originalRef.sha256,'6ec40ccc19178a2129eaf52c306a5f05a591bb38f77af4b04424781efa057fe7');
  assert.equal(originalRef.bytes,863);
  assert.equal(original.status,'confirmed');assert.equal(original.scope,'expression_equivalence');
  assert.equal(original.source_kind,'explicit_user_message');assert.deepEqual(original.approved_case_ids,['P03']);
  assert.equal(original.base_case,'D10');assert.equal(original.case_sha256,item.original.sha256);
  assert.equal(original.model_output_approval,false);assert.equal(original.confirmation_quote,'네 쌍의 표현 동등성만 확인');
  assert.equal(original.user_message.sha256,'3ca467b6d4b26e6428203547d212cc61c79ce3d97bed6742ba7430b1b9b8696d');
  assert.equal(original.user_message.bytes,890);
  for(const [k,v] of Object.entries(limits)) assert.equal(original[k],v);
  assert.deepEqual(continuity,{...original,case_sha256:item.next.sha256,binding_kind:'checker_only_derivation',
    original_confirmation:originalRef,original_case:item.original,new_case:item.next,permitted_changes:item.permitted_changes,
    no_new_user_confirmation:true},'Expression continuity cannot change original terms or add approval');
}

export function validatePlanDerivation(oldPlan,nextPlan,m) {
  assert.deepEqual(Object.keys(m.cases),ids);
  const expected=structuredClone(oldPlan);
  for(const id of ids) {
    assert.deepEqual(oldPlan.cases.find(c=>c.case_id===id).data,m.cases[id].original);
    expected.cases.find(c=>c.case_id===id).data=m.cases[id].next;
  }
  expected.cases.find(c=>c.case_id==='P03').equivalence_confirmation=m.P03_continuity;
  assert.deepEqual(nextPlan,expected,'Only three case descriptors and P03 continuity may change');
  assert.equal(nextPlan.cases.length,26);assert.equal(nextPlan.schedule.length,156);
  assert.equal(oldPlan.cases.filter(c=>!ids.includes(c.case_id)).length,23);
  assert.equal(nextPlan.preparation_only,true);assert.equal(nextPlan.execution_authority,false);
  // v04 has no M1_complete field; exact derivation preserves its absence rather than adding fields.
  for(const [k,v] of Object.entries(limits).filter(([k])=>k!=='M1_complete')) assert.equal(nextPlan[k],v);
  assert.notEqual(nextPlan.M1_complete,true);
}

export function summaryDerivation(oldSummary,m) {
  return {source_summary:m.old_input_summary,source_plan:m.old_plan,parent_derivation:oldSummary.derivation,
    parent_alignment:m.parent_alignment,validation:m.plan_validation,description,
    original_confirmation_refs:m.original_confirmations,current_confirmation_refs:m.base_confirmations,
    no_new_user_confirmation:true,model_output_approval:false,historical_trial_regraded_as_pass:false};
}

export function validateSummaryDerivation(oldSummary,nextSummary,m) {
  assert.deepEqual(nextSummary,{...oldSummary,input_contract_candidate:m.next_plan,derivation:summaryDerivation(oldSummary,m)},
    'Summary must retain the exact v04 parent and earlier D02/P02 derivation');
}

export function validateMetadataBoundaries(m) {
  assert.equal(m.schema_version,'M1-SCOPE-EXPECTATION-ALIGNMENT-0.1');assert.equal(m.scope,'next_run_checker_revision_only');
  for(const [k,v] of Object.entries(limits)) assert.equal(m[k],v);
  for(const k of ['future_outputs_confirmed','D13_outputs_confirmed','P03_outputs_confirmed','model_output_approval',
    'semantic_accuracy_verified','historical_trial_regraded_as_pass','execution_authority','model_visible','real_prepare']) assert.equal(m[k],false);
  assert.equal(m.preparation_only,true);assert.equal(m.no_new_user_confirmation,true);
  assert.equal(m.historical_mismatch_preserved,true);assert.equal(m.historical_trial_closed,true);
  assert.equal(m.actual_model_calls,0);assert.equal(m.actual_probe_calls,0);
  assert.equal(m.old_plan.sha256,'2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9');
  assert.deepEqual(Object.keys(m.cases),ids);
}

export function inspectScopeExpectationAlignment() {
  // Required existing gate is called unchanged first, never replaced by a plan-field check.
  const parent=inspectCheckerAlignment();
  const prerequisiteRef=desc(join(here,'alignment-metadata.json'));
  assert.equal(prerequisiteRef.sha256,metadataHash,'Pinned scope alignment prerequisite changed');
  const m=decoded(prerequisiteRef);validateMetadataBoundaries(m);
  assert.deepEqual(parent.prerequisiteRef,m.parent_alignment.metadata);
  assert.deepEqual(parent.boundaryRef,m.parent_alignment.boundary);
  assert.deepEqual(parent.planRef,m.old_plan);assert.deepEqual(parent.summaryRef,m.old_input_summary);
  for(const item of Object.values(m.cases)) assert.deepEqual(item.permitted_changes,validateCaseDerivation(decoded(item.original),decoded(item.next)));
  const oldPlan=decoded(m.old_plan),nextPlan=decoded(m.next_plan);
  validatePlanDerivation(oldPlan,nextPlan,m);
  for(const c of [...oldPlan.cases,...nextPlan.cases]) readArtifact(c.data,{roots});
  const baseConfirmations=oldPlan.cases.filter(c=>c.kind==='equivalent_expression').map(c=>({case_id:c.case_id,confirmation:c.equivalence_confirmation}));
  assert.deepEqual(m.base_confirmations,baseConfirmations);assert.equal(baseConfirmations.length,4);
  const oldSummary=decoded(m.old_input_summary);
  assert.deepEqual(m.original_confirmations,oldSummary.derivation.original_confirmation_refs);
  assert.equal(m.original_confirmations.length,4);
  for(const {case_id,confirmation:ref} of [...m.original_confirmations,...baseConfirmations]) {
    const c=decoded(ref);assert.equal(c.status,'confirmed');assert.equal(c.scope,'expression_equivalence');
    assert.equal(c.source_kind,'explicit_user_message');assert.deepEqual(c.approved_case_ids,[case_id]);
    assert.equal(c.model_output_approval,false);
    for(const [k,v] of Object.entries(limits)) assert.equal(c[k],v);
    assert.ok(readArtifact(c.user_message,{roots}).toString('utf8').includes(c.confirmation_quote));
  }
  for(const {case_id,confirmation:ref} of baseConfirmations) assert.equal(decoded(ref).case_sha256,oldPlan.cases.find(c=>c.case_id===case_id).data.sha256);
  const originalRef=m.original_confirmations.find(c=>c.case_id==='P03').confirmation;
  assert.deepEqual(baseConfirmations.find(c=>c.case_id==='P03').confirmation,originalRef);
  validateConfirmationContinuity(decoded(originalRef),decoded(m.P03_continuity),originalRef,m.cases.P03);
  validateSummaryDerivation(oldSummary,decoded(m.input_summary),m);
  const validation=decoded(m.plan_validation);assert.equal(validation.status,'passed');assert.deepEqual(validation.plan,m.next_plan);
  assert.equal(validation.real_prepare,false);assert.equal(validation.execution_authority,false);readArtifact(validation.inspector,{roots});
  const rules=decoded(m.rules);assert.equal(rules.rules_version,'F01-RULES-0.7');assert.deepEqual(m.rule_evidence.text,rules.scope_rules);
  for(const ref of [m.plan_amendment,m.wiring_context,m.current_session,m.current_meaning_validator,m.generation_prompt,
    m.historical_driver_summary,m.historical_report,m.historical_raw_output]) readArtifact(ref,{roots});
  for(const id of ids) assert.deepEqual(decoded(m.comparison_schedules[id]),decoded(m.cases[id].next).schedule);
  const approval=decoded(m.historical_scoped_confirmation);
  assert.equal(approval.confirmation_id,'WBC03-D10-SCOPE-U01');assert.equal(approval.status,'confirmed_by_user');
  assert.equal(approval.trial,'wholeflow-baseline-contract-actual-v03');assert.equal(approval.slot_id,'D10-R1-candidate');assert.equal(approval.turn_id,'T001');
  assert.deepEqual(approval.fields,[{json_pointer:'/scope/status',confirmed_value:'unclear'}]);assert.equal(approval.confirmed_field_count,1);
  assert.equal(approval.historical_trial_regraded,false);assert.equal(approval.future_outputs_confirmed,false);assert.equal(approval.whole_report_confirmed,false);
  for(const [k,v] of Object.entries(limits)) assert.equal(approval[k],v);
  assert.equal(approval.original_output.sha256,m.historical_raw_output.sha256);
  assert.equal(m.historical_raw_output.sha256,'ba5cff5d8223980eb7da8fafa8d4bc3ac3164804f3b0d5699afed33cb254da68');
  assert.equal(decoded(m.historical_raw_output).scope.status,'unclear');
  const historical=decoded(m.historical_driver_summary);
  assert.equal(historical.planned_conversations,156);assert.deepEqual(historical.counts,{valid:21,invalid:1,unavailable:0,not_run:134,missing_record:0});
  assert.equal(historical.actual_model_calls,102);assert.equal(historical.automatic_retries,0);assert.equal(historical.execution_completed,false);
  assert.deepEqual(historical.report.json,m.historical_report);
  return {status:'passed',parent,prerequisiteRef,boundaryRef:desc(import.meta.filename),planRef:m.next_plan,
    summaryRef:m.input_summary,continuityRef:m.P03_continuity,no_new_user_confirmation:true,
    model_visible:false,preparation_only:true,execution_authority:false,...limits};
}
