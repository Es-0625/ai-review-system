// Checker-side prerequisite only. This module is absent from the runtime/model source closure.
import assert from 'node:assert/strict';
import {join, resolve} from 'node:path';
import {readPath, readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), roots = [resolve(r, '../../../..')];
const metadataPath = join(here, 'alignment-metadata.json');
const metadataHash = 'a1cf08ce59d14fe090d5964dc0e944e02f35571b5094dba804ac9206dfcd1c10';
const descriptor = file => readPath(file, {roots}).descriptor;
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const scopeChange = {json_pointer: '/provenance/original_checkpoints/0/scope', old: 'supported', new: 'unclear'};
const limits = {M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false};

// Pure comparison, also exercised directly by negative local tests.
export function validateCaseDerivation(original, next) {
  assert.equal(original.provenance.original_checkpoints[0].checkpoint_id, 'initial');
  assert.equal(original.provenance.original_checkpoints[0].scope, 'supported');
  assert.equal(original.provenance.not_a_model_input, true);
  const expected = structuredClone(original);
  expected.provenance.original_checkpoints[0].scope = 'unclear';
  assert.equal(original.mandatory_semantics[1].item_id, original.case_id + '-initial-STATE');
  assert.equal(original.schedule.checkpoints[0].mandatory_semantics[1].item_id, original.case_id + '-initial-STATE');
  const oldDescription = original.mandatory_semantics[1].description;
  assert.equal(original.schedule.checkpoints[0].mandatory_semantics[1].description, oldDescription);
  assert.ok(oldDescription.startsWith('이 단계의 기존 개발 기획 기대: '));
  assert.equal(oldDescription.split('"scope": "supported"').length, 2);
  const newDescription = oldDescription.replace('이 단계의 기존 개발 기획 기대: ', '이 단계의 현재 검사 기대: ')
    .replace('"scope": "supported"', '"scope": "unclear"');
  expected.schedule.checkpoints[0].mandatory_semantics[1].description = newDescription;
  expected.mandatory_semantics[1].description = newDescription;
  assert.deepEqual(next, expected, 'Only the three declared initial checker representations may change');
  return [scopeChange,
    {json_pointer: '/schedule/checkpoints/0/mandatory_semantics/1/description', old: oldDescription, new: newDescription},
    {json_pointer: '/mandatory_semantics/1/description', old: oldDescription, new: newDescription}];
}

export function validateConfirmationContinuity(original, continuity, originalRef, cases) {
  assert.equal(original.status, 'confirmed');
  assert.equal(original.scope, 'expression_equivalence');
  assert.equal(original.source_kind, 'explicit_user_message');
  assert.deepEqual(original.approved_case_ids, ['P02']);
  assert.equal(original.base_case, 'D02');
  assert.equal(original.case_sha256, cases.original.sha256);
  assert.equal(original.model_output_approval, false);
  for (const [key, value] of Object.entries(limits)) assert.equal(original[key], value);
  const expected = {...original, case_sha256: cases.next.sha256,
    binding_kind: 'checker_only_derivation', original_confirmation: originalRef,
    original_case: cases.original, new_case: cases.next, permitted_changes: cases.permitted_changes,
    no_new_user_confirmation: true};
  assert.deepEqual(continuity, expected, 'Expression confirmation continuity cannot add approval or alter original terms');
}

/** Fixed synchronous, read-only gate. No override or runtime selection is exposed. */
export function inspectCheckerAlignment() {
  const prerequisiteRef = descriptor(metadataPath);
  assert.equal(prerequisiteRef.sha256, metadataHash, 'Checker alignment prerequisite changed');
  const m = decoded(prerequisiteRef);
  assert.equal(m.schema_version, 'M1-CHECKER-EXPECTATION-ALIGNMENT-0.2');
  assert.equal(m.scope, 'next_run_checker_revision_only');
  for (const [key, value] of Object.entries(limits)) assert.equal(m[key], value);
  for (const key of ['P02_outputs_confirmed', 'future_outputs_confirmed', 'historical_trial_regraded_as_pass', 'execution_authority', 'model_visible']) assert.equal(m[key], false);
  assert.equal(m.no_new_user_confirmation, true); assert.equal(m.preparation_only, true);
  assert.equal(m.historical_expectation, 'supported'); assert.equal(m.historical_mismatch_preserved, true);
  assert.deepEqual(Object.keys(m.cases), ['D02', 'P02']);
  for (const item of Object.values(m.cases)) {
    assert.deepEqual(item.permitted_changes, validateCaseDerivation(decoded(item.original), decoded(item.next)));
  }
  readArtifact(m.plan_amendment, {roots});
  for (const ref of [m.previous_version.result, m.previous_version.focused_proof, m.previous_version.original_red_proof,
    ...Object.values(m.previous_version.cases)]) readArtifact(ref, {roots});
  const oldPlan = decoded(m.old_plan), nextPlan = decoded(m.next_plan);
  const originalConfirmations = oldPlan.cases.filter(c => c.kind === 'equivalent_expression')
    .map(c => ({case_id: c.case_id, confirmation: c.equivalence_confirmation}));
  assert.deepEqual(m.original_confirmations, originalConfirmations);
  assert.equal(originalConfirmations.length, 4);
  for (const entry of originalConfirmations) {
    const confirmation = decoded(entry.confirmation);
    const originalCase = oldPlan.cases.find(c => c.case_id === entry.case_id);
    assert.equal(confirmation.case_sha256, originalCase.data.sha256);
    assert.equal(confirmation.status, 'confirmed'); assert.equal(confirmation.scope, 'expression_equivalence');
    assert.equal(confirmation.source_kind, 'explicit_user_message');
    assert.equal(confirmation.model_output_approval, false);
    assert.equal(confirmation.approval_expanded, false);
    assert.deepEqual(confirmation.approved_case_ids, [entry.case_id]);
    assert.ok(confirmation.confirmation_quote.trim());
    assert.ok(readArtifact(confirmation.user_message, {roots}).toString('utf8').includes(confirmation.confirmation_quote));
  }
  const oldConfirmationRef = originalConfirmations.find(c => c.case_id === 'P02').confirmation;
  validateConfirmationContinuity(decoded(oldConfirmationRef), decoded(m.P02_continuity), oldConfirmationRef, m.cases.P02);
  const expected = structuredClone(oldPlan);
  for (const id of ['D02', 'P02']) {
    assert.deepEqual(oldPlan.cases.find(c => c.case_id === id).data, m.cases[id].original);
    expected.cases.find(c => c.case_id === id).data = m.cases[id].next;
  }
  expected.cases.find(c => c.case_id === 'P02').equivalence_confirmation = m.P02_continuity;
  assert.deepEqual(nextPlan, expected, 'Only D02/P02 checker data and P02 continuity binding may change in the next plan');
  assert.equal(nextPlan.cases.length, 26); assert.equal(nextPlan.schedule.length, 156);
  assert.equal(nextPlan.preparation_only, true); assert.equal(nextPlan.execution_authority, false);
  const summary = decoded(m.input_summary), oldSummary = decoded(m.old_input_summary);
  const {derivation, ...summaryCore} = summary;
  assert.deepEqual(summaryCore, {...oldSummary, input_contract_candidate: m.next_plan});
  assert.deepEqual(derivation.source_summary, m.old_input_summary); assert.deepEqual(derivation.source_plan, m.old_plan);
  assert.deepEqual(derivation.original_confirmation_refs, originalConfirmations);
  assert.equal(derivation.no_new_user_confirmation, true); assert.equal(derivation.model_output_approval, false);
  assert.equal(derivation.historical_trial_regraded_as_pass, false);
  const validation = decoded(derivation.validation);
  assert.equal(validation.status, 'passed'); assert.deepEqual(validation.plan, m.next_plan);
  readArtifact(validation.inspector, {roots});
  const rules = decoded(m.rules);
  assert.equal(rules.rules_version, 'F01-RULES-0.7');
  assert.deepEqual(m.rule_evidence.text, rules.scope_rules);
  const confirmation = decoded(m.historical_scoped_confirmation);
  assert.equal(confirmation.confirmation_id, 'WHOLE05-D02-U01'); assert.equal(confirmation.status, 'confirmed_by_user');
  assert.equal(confirmation.original_trial, 'wholeflow-policy05-actual-v01');
  assert.equal(confirmation.slot_id, 'D02-R1-candidate'); assert.equal(confirmation.turn_id, 'T001');
  assert.deepEqual(confirmation.fields, [{json_pointer: '/scope/status', confirmed_value: 'unclear'}]);
  assert.equal(confirmation.confirmed_field_count, 1);
  for (const key of ['other_fields_or_turns_confirmed', 'P02_outputs_confirmed', 'future_outputs_confirmed', 'whole_report_confirmed', 'new_execution_authorized_by_this_reply', 'historical_trial_regraded_as_pass']) assert.equal(confirmation[key], false);
  for (const [key, value] of Object.entries(limits)) assert.equal(confirmation[key], value);
  assert.equal(confirmation.source_refs.original_output.sha256, m.historical_raw_output.sha256);
  assert.equal(m.historical_raw_output.sha256, 'a4bde2e211b41abbd2525903ecd2eb0462b223bd3c4c799dd420e67911fe227e');
  assert.equal(decoded(m.historical_raw_output).scope.status, 'unclear');
  const historical = decoded(m.historical_driver_summary);
  assert.equal(historical.execution_completed, false);
  assert.deepEqual(historical.counts, {valid: 17, invalid: 1, unavailable: 0, not_run: 138, missing_record: 0});
  assert.equal(historical.actual_model_calls, 85);
  assert.deepEqual(historical.report.json, m.historical_report); readArtifact(m.historical_report, {roots});
  return {status: 'passed', prerequisiteRef, boundaryRef: descriptor(import.meta.filename),
    planRef: m.next_plan, summaryRef: m.input_summary, continuityRef: m.P02_continuity,
    no_new_user_confirmation: true, model_visible: false, ...limits};
}
