import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join, resolve} from 'node:path';
import {readPath, readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {compareCheckpointExpectations} from '../wholeflow-report-proposal-v04/expectations.mjs';
import {inspectCheckerAlignment, validateCaseDerivation, validateConfirmationContinuity} from './alignment-boundary.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), roots = [resolve(r, '../../../..')];
const read = file => JSON.parse(fs.readFileSync(file));
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const descriptor = file => readPath(file, {roots}).descriptor;
const metadata = read(join(here, 'alignment-metadata.json'));
const oldPlan = decoded(metadata.old_plan), nextPlan = decoded(metadata.next_plan);
const oldApprovalRef = metadata.original_confirmations.find(c => c.case_id === 'P02').confirmation;
const oldApproval = decoded(oldApprovalRef), continuity = decoded(metadata.P02_continuity);
const raw = decoded(metadata.historical_raw_output);
function compare(caseData, checkpoint, output, caseRef) {
  return compareCheckpointExpectations({arm: 'candidate', caseData, checkpointIds: [checkpoint],
    input: {sources: caseData.initial_sources}, output, aiRows: [], caseRef,
    inputRef: null, outputRef: metadata.historical_raw_output, meaningRef: null});
}

test('both copied cases change exactly three checker values and preserve every other byte and later checkpoint', () => {
  for (const item of Object.values(metadata.cases)) {
    const oldText = readArtifact(item.original, {roots}).toString('utf8');
    const newText = readArtifact(item.next, {roots}).toString('utf8');
    const position = oldText.indexOf('"original_checkpoints": [');
    const oldDescription = decoded(item.original).mandatory_semantics[1].description;
    const newDescription = oldDescription.replace('이 단계의 기존 개발 기획 기대: ', '이 단계의 현재 검사 기대: ')
      .replace('"scope": "supported"', '"scope": "unclear"');
    const expected = (oldText.slice(0, position) + oldText.slice(position).replace('"scope": "supported"', '"scope": "unclear"'))
      .replaceAll(JSON.stringify(oldDescription), JSON.stringify(newDescription));
    assert.equal(newText, expected);
    const original = JSON.parse(oldText), next = JSON.parse(newText);
    assert.deepEqual(validateCaseDerivation(original, next), item.permitted_changes);
    assert.deepEqual(item.permitted_changes.map(c => c.json_pointer), ['/provenance/original_checkpoints/0/scope',
      '/schedule/checkpoints/0/mandatory_semantics/1/description', '/mandatory_semantics/1/description']);
    assert.deepEqual(next.mandatory_semantics[0], original.mandatory_semantics[0]);
    assert.deepEqual(next.schedule.checkpoints[0].mandatory_semantics[0], original.schedule.checkpoints[0].mandatory_semantics[0]);
    assert.deepEqual(next.provenance.original_checkpoints.slice(1), original.provenance.original_checkpoints.slice(1));
    assert.ok(next.provenance.original_checkpoints.slice(1).every(c => c.scope === 'supported'));
    for (const key of ['initial_sources', 'ledger', 'baseline_expectations', 'n05_expectations']) assert.deepEqual(next[key], original[key]);
  }
});
test('real comparator preserves historical mismatches and unchanged later scope comparisons without new output approval', () => {
  for (const item of Object.values(metadata.cases)) {
    const original = decoded(item.original), next = decoded(item.next);
    const old = compare(original, 'initial', raw, item.original), revised = compare(next, 'initial', raw, item.next);
    assert.equal(old.explicit_field_comparisons.find(row => row.key === 'scope').status, 'failed');
    assert.equal(revised.explicit_field_comparisons.find(row => row.key === 'scope').status, 'passed');
    assert.equal(revised.status, 'pending_source_comparison');
    assert.deepEqual(old.explicit_field_comparisons.filter(row => row.key !== 'scope').map(({expectation_source, ...row}) => row),
      revised.explicit_field_comparisons.filter(row => row.key !== 'scope').map(({expectation_source, ...row}) => row));
    for (const checkpoint of next.provenance.original_checkpoints.slice(1)) {
      // Explicit synthetic output solely for comparison mechanics; never a P02 model observation.
      const later = {...structuredClone(raw), scope: {...raw.scope, status: 'supported'}};
      const oldScope = compare(original, checkpoint.checkpoint_id, later, item.original).explicit_field_comparisons.find(row => row.key === 'scope');
      const newScope = compare(next, checkpoint.checkpoint_id, later, item.next).explicit_field_comparisons.find(row => row.key === 'scope');
      assert.equal(newScope.expected, 'supported'); assert.equal(newScope.status, 'passed');
      assert.deepEqual({...oldScope, expectation_source: null}, {...newScope, expectation_source: null});
    }
    assert.equal(revised.user_final, 'not_run'); assert.equal(revised.approval_expanded, false);
    assert.equal(revised.semantic_accuracy_verified, false); assert.equal(revised.M1_complete, false);
  }
});
test('real unchanged inspectPlan accepts exact v03 with all 26 cases and 156 positions and original expression terms', () => {
  assert.deepEqual(inspectPlan(metadata.next_plan, roots), nextPlan);
  const expected = structuredClone(oldPlan);
  for (const id of ['D02', 'P02']) expected.cases.find(c => c.case_id === id).data = metadata.cases[id].next;
  expected.cases.find(c => c.case_id === 'P02').equivalence_confirmation = metadata.P02_continuity;
  assert.deepEqual(nextPlan, expected);
  assert.equal(nextPlan.cases.length, 26); assert.equal(nextPlan.schedule.length, 156);
  assert.deepEqual(nextPlan.schedule, oldPlan.schedule);
  assert.equal(nextPlan.preparation_only, true); assert.equal(nextPlan.execution_authority, false);
  const rules = decoded(metadata.rules);
  assert.equal(rules.rules_version, 'F01-RULES-0.7'); assert.deepEqual(metadata.rule_evidence.text, rules.scope_rules);
  assert.match(decoded(metadata.cases.D02.original).initial_sources[0].lines[0].text, /업무부터 정해야/);
  assert.match(decoded(metadata.cases.P02.original).initial_sources[0].lines[0].text, /업무도 아직 못 골랐어/);
});
test('real checker boundary accepts the pinned derivation while keeping scoped approval isolated', () => {
  const result = inspectCheckerAlignment();
  assert.equal(result.status, 'passed'); assert.deepEqual(result.planRef, metadata.next_plan);
  assert.equal(result.model_visible, false); assert.equal(result.no_new_user_confirmation, true);
  assert.equal(result.user_final, 'not_run'); assert.equal(result.approval_expanded, false);
  const approval = decoded(metadata.historical_scoped_confirmation);
  assert.deepEqual(approval.fields, [{json_pointer: '/scope/status', confirmed_value: 'unclear'}]);
  assert.equal(approval.P02_outputs_confirmed, false); assert.equal(approval.future_outputs_confirmed, false);
});
test('case derivation rejects changed input text ledger and schedule', () => {
  const original = decoded(metadata.cases.P02.original), next = decoded(metadata.cases.P02.next);
  for (const key of ['initial_sources', 'ledger', 'schedule']) {
    const changed = structuredClone(next); changed[key] = null;
    assert.throws(() => validateCaseDerivation(original, changed), /Only the three declared initial checker/);
  }
});
test('case derivation rejects extra metadata changes and changed later scope', () => {
  const original = decoded(metadata.cases.P02.original), next = decoded(metadata.cases.P02.next);
  const extra = structuredClone(next); extra.provenance.user_final = 'approved';
  assert.throws(() => validateCaseDerivation(original, extra), /Only the three declared initial checker/);
  const later = structuredClone(next); later.provenance.original_checkpoints[1].scope = 'unclear';
  assert.throws(() => validateCaseDerivation(original, later), /Only the three declared initial checker/);
});
test('confirmation continuity rejects a wrong original case digest or pending original confirmation', () => {
  for (const changed of [{...oldApproval, case_sha256: '0'.repeat(64)}, {...oldApproval, status: 'pending'}]) {
    assert.throws(() => validateConfirmationContinuity(changed, continuity, oldApprovalRef, metadata.cases.P02));
  }
});
test('confirmation continuity rejects extra approvals altered quote and false output approval', () => {
  for (const changed of [{...continuity, approved_case_ids: ['P02', 'D02']}, {...continuity, model_output_approval: true},
    {...continuity, confirmation_quote: 'new approval'}, {...continuity, no_new_user_confirmation: false}, {...continuity, other_outputs_confirmed: true}]) {
    assert.throws(() => validateConfirmationContinuity(oldApproval, changed, oldApprovalRef, metadata.cases.P02), /cannot add approval/);
  }
});
test('confirmation continuity rejects missing record and wrong original confirmation binding', () => {
  assert.throws(() => validateConfirmationContinuity(oldApproval, null, oldApprovalRef, metadata.cases.P02), /cannot add approval/);
  assert.throws(() => validateConfirmationContinuity(oldApproval, {...continuity, original_confirmation: metadata.historical_scoped_confirmation}, oldApprovalRef, metadata.cases.P02), /cannot add approval/);
});
test('bounded historical preservation and unchanged runtime manifest exclude checker approval material', () => {
  const before = read(join(here, 'preservation-before.json'));
  for (const ref of before.files) assert.deepEqual(descriptor(ref.record_ref), ref);
  for (const directory of before.new_actual_directories_absent) assert.equal(fs.existsSync(directory), false);
  const manifest = read(join(r, 'wholeflow-baseline-contract-source-v01/manifest.json'));
  assert.equal(manifest.files.length, 132);
  assert.ok(manifest.files.every(ref => !ref.record_ref.includes('wholeflow-d02-expectation-alignment-v02')));
  const historical = decoded(metadata.historical_driver_summary);
  assert.deepEqual(historical.counts, {valid: 17, invalid: 1, unavailable: 0, not_run: 138, missing_record: 0});
  assert.equal(historical.actual_model_calls, 85); assert.equal(historical.execution_completed, false);
});
