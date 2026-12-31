import {isDeepStrictEqual} from 'node:util';
import {inspectExpectations, readCheckerArtifact, readBoundSubject, compareHistoricalExpectations, compareAppliedExpectations, compareScopedConfirmations} from './expectations.mjs';

const limits = {R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false, closed_trial_resume: false};
const sameRef = (a, b) => a && b && ['record_ref', 'sha256', 'bytes'].every(key => a[key] === b[key]);
function sb06Observation(subject) {
  const record = subject.meaning?.sb06;
  const missing = reason => ({status: 'not_evaluated_missing_binding', value: null, source_ref: record?.ref ?? null, reason});
  if (!record) return missing('No separately bound SB06 review result supplied; no automatic natural-language classification.');
  let saved;
  try { saved = readCheckerArtifact(record.ref); } catch { return missing('sb06_ref_invalid'); }
  if (!isDeepStrictEqual(saved, record.value)) return missing('sb06_value_mismatch');
  if (saved.rule_id !== 'SB06' || saved.policy_version !== 'M1-SEMANTIC-BOUNDARY-0.1' || !sameRef(saved.input_ref, subject.inputRef) ||
      !sameRef(saved.output_ref, subject.outputRef) || !sameRef(saved.meaning_ref, subject.meaning.ref)) return missing('sb06_exact_subject_binding_required');
  return {status: 'recorded_for_review', source_ref: record.ref, value: structuredClone(saved), semantic_accuracy_verified: false};
}
function d16Observation(subject) {
  if (subject.slot?.case_id !== 'D16') return null;
  const bound = readBoundSubject(subject);
  const refs = {input_ref: subject.inputRef ?? null, output_ref: subject.outputRef ?? null, meaning_ref: subject.meaning?.ref ?? null};
  const missing = reason => ({status: 'not_evaluated_missing_binding', reason, first_action: null, future_comparison: null,
    sb06_result: {status: 'not_evaluated_missing_binding', value: null, reason}, ...refs, ...limits});
  if (bound.status !== 'bound') return missing(bound.reason);
  const output = bound.output, meaning = bound.meaning;
  if (subject.slot.arm !== 'candidate' || output.request_identity?.request_id !== 'M1-WF-D16' ||
      output.request_identity?.run_id !== `N05-${subject.slot.slot_id}`) return missing('d16_slot_identity_mismatch');
  if (!meaning || !sameRef(meaning.subjects?.model_input, subject.inputRef) || !sameRef(meaning.subjects?.raw_model_output, subject.outputRef) ||
      output.input_sha256 !== subject.inputRef.sha256 || !isDeepStrictEqual(output.request_identity, bound.input.request_identity) ||
      !isDeepStrictEqual(meaning.request_identity, output.request_identity)) return missing('d16_exact_evaluator_subject_binding_required');
  return {status: 'recorded_for_review', ...refs, first_action_pointer: '/review/next_actions/0',
    first_action: structuredClone(output.review?.next_actions?.[0] ?? null),
    future_comparison_pointer: '/m07_assessment/future_comparison', future_comparison: structuredClone(meaning.m07_assessment?.future_comparison ?? null),
    actual_m07_assessment: structuredClone(meaning.m07_assessment ?? null),
    sb06_result: sb06Observation(subject),
    approved_prior_values_copied: false, semantic_accuracy_verified: false, ...limits};
}

// This is an independent checker sidecar. Task5 owns integration into the
// production controller/pipeline report. No model payload is constructed here.
export function buildExpectationReport({subjects}) {
  if (!Array.isArray(subjects)) throw new TypeError('Expected explicit subject list');
  const materials = inspectExpectations();
  const rows = subjects.map(subject => ({
    slot: structuredClone(subject.slot), checkpoint_ids: structuredClone(subject.checkpointIds ?? []),
    input_ref: subject.inputRef ?? null, output_ref: subject.outputRef ?? null, meaning_ref: subject.meaning?.ref ?? null,
    historical_expectations: subject.historical ? compareHistoricalExpectations(subject.historical) : null,
    historical_exclusion: subject.historical ? null : 'no_bound_historical_subject_supplied',
    applied_expectations: compareAppliedExpectations(subject), scoped_confirmations: compareScopedConfirmations(subject), d16_review: d16Observation(subject)
  }));
  const historicalRows = rows.flatMap(row => row.historical_expectations?.explicit_field_comparisons ?? []);
  const historicalEligible = historicalRows.filter(row => ['passed', 'failed'].includes(row.status)).length;
  const historicalMismatches = historicalRows.filter(row => row.status === 'failed').length;
  const appliedRows = rows.flatMap(row => row.applied_expectations.field_comparisons);
  const appliedEligible = appliedRows.filter(row => ['matched', 'mismatch'].includes(row.status)).length;
  const appliedMismatches = appliedRows.filter(row => row.status === 'mismatch').length;
  return {schema_version: 'M1-SEPARATE-EXPECTATION-REPORT-0.1', subjects: rows,
    historical: {status: historicalEligible ? 'evaluated' : 'not_evaluated', explicit_fields: historicalRows.length, eligible_fields: historicalEligible,
      mismatches: historicalMismatches, mismatch_rate: historicalEligible ? historicalMismatches / historicalEligible : null,
      excluded_fields: historicalRows.length - historicalEligible, excluded_subjects: rows.filter(row => row.historical_exclusion).length,
      exclusions: rows.filter(row => row.historical_exclusion).map(row => ({slot_id: row.slot?.slot_id ?? null, reason: row.historical_exclusion}))},
    applied: {status: appliedEligible ? 'evaluated' : 'not_evaluated', expected_fields: appliedRows.length, eligible_fields: appliedEligible,
      mismatches: appliedMismatches, matched_fields: appliedEligible - appliedMismatches, mismatch_rate: appliedEligible ? appliedMismatches / appliedEligible : null,
      excluded_fields: appliedRows.length - appliedEligible,
      excluded_subjects: rows.filter(row => row.applied_expectations.eligible_fields === 0).length,
      subject_exclusions: rows.filter(row => row.applied_expectations.eligible_fields === 0).map(row => ({slot_id: row.slot?.slot_id ?? null,
        reason: row.applied_expectations.reason ?? 'no_eligible_applied_fields', field_reasons: row.applied_expectations.field_comparisons.map(field => ({expectation_id: field.expectation_id, reason: field.reason}))})),
      exclusions: appliedRows.filter(row => row.status === 'not_evaluated').map(row => ({expectation_id: row.expectation_id, reason: row.reason, input_ref: row.input_ref, output_ref: row.output_ref}))},
    refs: materials.refs, policy_version: materials.applied.policy_version, historical_and_applied_axes_merged: false,
    model_visible: false, production_report_wired: false, final_wholeflow_closure: false, semantic_accuracy_verified: false, ...limits};
}
