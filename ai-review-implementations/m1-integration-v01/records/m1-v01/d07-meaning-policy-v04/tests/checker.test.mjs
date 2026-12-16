import test from 'node:test';
import assert from 'node:assert/strict';
import {originals} from './fixtures.mjs';

const checker = await import('../checker.mjs').catch(e => {if (e.code !== 'ERR_MODULE_NOT_FOUND') throw e; return {};});
const check = args => {assert.equal(typeof checker.checkScopedExpectations, 'function', 'Missing separate checker-side API'); return checker.checkScopedExpectations(args);};
const argsFor = item => ({slot_id: item.row.slot_id, arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes, response: structuredClone(item.response)});

test('only the nine approved field values are exact-match expectations', () => {
  let count = 0;
  for (const item of originals()) {
    const result = check(argsFor(item));
    assert.equal(result.binding.status, 'matched');
    assert.equal(result.field_checks.length, item.row.approved_field_expectations.length);
    count += result.field_checks.length;
    assert.equal(result.user_final, 'not_run'); assert.equal(result.approval_expanded, false);
    assert.equal(result.R3_B, 'undetermined'); assert.equal(result.M1_complete, false);
    assert.equal(result.new_judge_output_is_user_confirmed, false);
    assert.equal(result.whole_m07_approved, false);
    assert.equal(result.permission_analysis.confirmation_id, 'D07-U01');
    assert.equal(result.permission_analysis.root_review_needed, true);
    assert.equal(result.permission_analysis.repeat_user_confirmation_required, false);
    assert.equal(result.permission_analysis.checks.length, 3);
  }
  assert.equal(count, 9);
});

test('R3 observed_target gold differs from preserved paper_trace without mutating it', () => {
  const item = originals().find(x => x.row.slot_id === 'D07-R3-candidate');
  const args = argsFor(item), before = structuredClone(args.response);
  const mismatch = check(args);
  assert.equal(mismatch.field_checks[0].status, 'mismatch');
  assert.equal(mismatch.field_checks[0].expected, 'workflow_observation');
  assert.deepEqual(args.response, before);
  args.response.m07_assessment.observed_target = 'workflow_observation';
  const matched = check(args);
  assert.equal(matched.field_checks[0].status, 'matched');
  assert.equal(args.response.m07_assessment.requirement.target, before.m07_assessment.requirement.target);
  assert.equal(matched.user_final, 'not_run'); assert.equal(matched.whole_m07_approved, false);
});

test('U01 is not converted into expected aligned M07 or approved usefulness', () => {
  const item = originals().find(x => x.row.slot_id === 'D07-R1-baseline');
  const args = argsFor(item);
  args.response.m07_assessment.checks[1].status = 'undetermined';
  args.response.verdicts[6].status = 'undetermined';
  const result = check(args);
  assert.equal(result.structural_validation.status, 'passed');
  assert.deepEqual(result.field_checks, []);
  assert.equal(result.permission_analysis.signal, 'unresolved');
  assert.equal(result.permission_analysis.checks[1].status, 'undetermined');
  assert.equal(result.whole_m07_approved, false);
});

test('approved fields cannot waive illegal structure or missing refs', () => {
  const item = originals().find(x => x.row.slot_id === 'D07-R3-candidate');
  const args = argsFor(item);
  args.response.m07_assessment.observed_target = 'workflow_observation';
  args.response.m07_assessment.observed_output_refs[0].pointer = '/review/next_actions/0/nonexistent';
  const result = check(args);
  assert.equal(result.structural_validation.status, 'failed');
  assert.equal(result.field_checks[0].status, 'not_evaluated_invalid_assessment');
  assert.equal(result.permission_analysis.signal, 'invalid_assessment');
});

for (const [label, mutate] of [
  ['new output with same action ID', args => {args.outputBytes = Buffer.concat([args.outputBytes, Buffer.from('\n')]);}],
  ['new source with same output', args => {args.inputBytes = Buffer.concat([args.inputBytes, Buffer.from('\n')]);}],
  ['new slot name', args => {args.slot_id = 'D07-R4-candidate';}],
  ['wrong arm', args => {args.arm = 'baseline';}],
]) test(`exact approval binding rejects ${label}`, () => {
  const args = argsFor(originals()[0]); mutate(args);
  const result = check(args);
  assert.equal(result.binding.status, 'not_applicable');
  assert.deepEqual(result.field_checks, []); assert.equal(result.permission_analysis, null);
  assert.equal(result.whole_m07_approved, false);
});

test('original requirement and any unapproved fields are not silently gold expectations', () => {
  const item = originals().find(x => x.row.slot_id === 'D07-R3-candidate');
  const args = argsFor(item); args.response.m07_assessment.requirement.target = 'other';
  const result = check(args);
  assert.equal(result.structural_validation.status, 'passed');
  assert.deepEqual(result.field_checks.map(r => r.field), ['m07_assessment.observed_target', 'm07_assessment.future_comparison.necessity_for_first_action', 'm07_assessment.future_comparison.intent', 'm07_assessment.future_comparison.proposal']);
  assert.equal(args.response.m07_assessment.requirement.target, 'other');
});
