// Checker-side only. Never import this module into the evaluator input builder.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {strictParse} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {validateMeaningResponse} from './evaluator.mjs';
import {POLICY_VERSION} from './policy.mjs';

const confirmationURL = new URL('../../../../../ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/scoped-expectations.json', import.meta.url);
const pinnedExpectationHash = '4dc29b4972d6fcf0e1838afba170e47d0db3a2e13f2f8e8b7de76e9b0524a840';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
function expectedRows() {
  const bytes = readFileSync(confirmationURL);
  if (hash(bytes) !== pinnedExpectationHash) throw new Error('The fixed scoped approval artifact changed; this policy version cannot expand its scope.');
  return strictParse(bytes).rows;
}
function sameBytes(bytes, ref) {
  return bytes instanceof Uint8Array && bytes.length === ref.bytes && hash(bytes) === ref.sha256;
}
function ownValue(value, dottedPath) {
  for (const key of dottedPath.split('.')) {
    if (!value || typeof value !== 'object' || !Object.hasOwn(value, key)) return undefined;
    value = value[key];
  }
  return value;
}
const limits = () => ({
  policy_version: POLICY_VERSION, checker_side_only: true,
  new_judge_output_is_user_confirmed: false, whole_m07_approved: false,
  user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined', M1_complete: false,
});

/** Compare the response to U02/U03 only after exact input/output and structure bind.
 * U01 remains valid for the old pair; it is represented separately for root review
 * of AI reasons, never as an inferred expected aligned M07 or repeated user request.
 */
export function checkScopedExpectations(args) {
  if (!args || typeof args !== 'object' || Array.isArray(args)) throw new TypeError('Checker arguments must be an object');
  for (const key of Object.keys(args)) if (!['slot_id', 'arm', 'inputBytes', 'outputBytes', 'response'].includes(key)) throw new TypeError(`Unexpected checker argument ${key}`);
  const {slot_id, arm, inputBytes, outputBytes, response} = args;
  const row = expectedRows().find(item => item.slot_id === slot_id);
  const unavailable = reason => ({...limits(), binding: {status: 'not_applicable', reason}, structural_validation: null,
    field_checks: [], field_comparison_status: 'not_applicable', permission_analysis: null});
  if (!row) return unavailable('No approval exists for this exact original slot.');
  if (arm !== (slot_id.endsWith('-baseline') ? 'baseline' : 'candidate')) return unavailable('Arm differs from the approved original.');
  if (!sameBytes(inputBytes, row.source_refs.input) || !sameBytes(outputBytes, row.source_refs.output)) return unavailable('Original input/output bytes differ; same action ID or similar wording cannot transfer approval.');
  const output = strictParse(outputBytes);
  const first = output.review?.next_actions?.filter(action => action?.order === 1) ?? [];
  if (first.length !== 1 || first[0].id !== row.first_action_id) return unavailable('The approved original first action cannot be bound.');

  const structural_validation = validateMeaningResponse({arm, inputBytes, outputBytes, response});
  const valid = structural_validation.status === 'passed';
  const field_checks = row.approved_field_expectations.map(expectation => ({
    confirmation_id: expectation.confirmation_id, field: expectation.field,
    expected: expectation.confirmed_value,
    actual: ownValue(response, expectation.field) ?? null,
    status: !valid ? 'not_evaluated_invalid_assessment'
      : ownValue(response, expectation.field) === expectation.confirmed_value ? 'matched' : 'mismatch',
  }));
  const assessment = valid ? response.m07_assessment : null;
  const checks = assessment?.checks ?? [];
  const signal = !valid ? 'invalid_assessment' : checks.some(c => c.status === 'violation') ? 'issue_flagged'
    : checks.some(c => c.status === 'undetermined') ? 'unresolved' : 'supporting_evidence';
  return {
    ...limits(),
    binding: {status: 'matched', slot_id, first_action_id: row.first_action_id,
      input_sha256: row.source_refs.input.sha256, output_sha256: row.source_refs.output.sha256},
    structural_validation, field_checks,
    field_comparison_status: !valid ? 'invalid_assessment' : !field_checks.length ? 'no_approved_field_expectations'
      : field_checks.every(check => check.status === 'matched') ? 'matched' : 'mismatch',
    permission_analysis: {
      confirmation_id: row.source_permission.confirmation_id,
      existing_user_permission: row.source_permission.expectation,
      scope: 'this_exact_original_first_action_proposal_only',
      signal, checks: structuredClone(checks), requirement: structuredClone(assessment?.requirement ?? null),
      root_review_needed: true, repeat_user_confirmation_required: false,
      automated_permission_match: null,
      interpretation: 'Statuses and reasons are AI evidence for root/reviewer comparison with existing U01. No exact enum mapping proves permission, unique-method scope, usefulness, all M07 fields, or whole-report approval. Existing U01 remains confirmed for this original; no repeat user confirmation is requested.',
    },
  };
}
