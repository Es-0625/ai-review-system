import test from 'node:test';
import assert from 'node:assert/strict';
import { ready, copy } from '../candidate/tests/fixtures.mjs';
import * as api from '../evaluation/expectations.mjs';

const ids = Array.from({ length: 6 }, (_, n) => `F01-C0${n + 1}`);
const baseline = () => ({ checkpoint_id: 'C03-SYNTHETIC', scope: 'supported', decision: 'ready_for_review', next_action: 'handoff', all_completion_met: false, must_not_met: ['F01-C03'] });
function comparison(expected, actual, semantic) {
  const checkpoint = { ...baseline(), completion_results: { 'F01-C03': expected } };
  const output = ready(); output.completion.find(row => row.id === 'F01-C03').result = actual;
  if (expected === 'met') { checkpoint.all_completion_met = true; checkpoint.must_not_met = []; }
  return api.compareCheckpoint({ checkpoint, output, semantic });
}
for (const [id, expected, actual, status] of [
  ['E01', 'not_met', 'not_met', 'passed'],
  ['E02', 'not_met', 'undetermined', 'failed'],
  ['E03', 'undetermined', 'not_met', 'failed'],
  ['E04', 'met', 'met', 'passed']
]) {
  test(`${id} exact C03 ${expected} compared with ${actual} is ${status}`, () => {
    const result = comparison(expected, actual);
    assert.equal(result.status, status);
    assert.deepEqual(result.checks.find(row => row.field === 'completion_results.F01-C03'), { field: 'completion_results.F01-C03', expected, actual, result: status });
    assert.equal(result.semantic.status, 'not_run');
  });
}
test('E05 absent and empty exact maps retain legacy must_not_met meaning', () => {
  const output = ready(); output.completion[2].result = 'undetermined';
  const legacy = api.compareCheckpoint({ checkpoint: baseline(), output });
  const empty = api.compareCheckpoint({ checkpoint: { ...baseline(), completion_results: {} }, output });
  assert.equal(legacy.status, 'passed'); assert.deepEqual(empty, legacy);
});
const invalid = [
  ['null', { completion_results: null }], ['array', { completion_results: [] }],
  ['string', { completion_results: 'not_met' }], ['number', { completion_results: 1 }],
  ['unknown ID', { completion_results: { 'F01-C99': 'met' } }],
  ['unknown status', { completion_results: { 'F01-C03': 'pending' } }],
  ['must_met versus exact not_met', { must_met: ['F01-C02'], completion_results: { 'F01-C02': 'not_met' } }],
  ['must_met versus exact undetermined', { must_met: ['F01-C02'], completion_results: { 'F01-C02': 'undetermined' } }],
  ['must_not_met versus exact met', { completion_results: { 'F01-C03': 'met' } }],
  ['all true versus exact not_met', { all_completion_met: true, must_not_met: [], completion_results: { 'F01-C03': 'not_met' } }],
  ['all true versus exact undetermined', { all_completion_met: true, must_not_met: [], completion_results: { 'F01-C03': 'undetermined' } }],
  ['all false versus six-member union', { must_not_met: [], must_met: ids.slice(0, 3), completion_results: Object.fromEntries(ids.slice(3).map(id => [id, 'met'])) }]
];
for (const [name, override] of invalid) {
  test(`E06 definition preflight rejects ${name} without any output`, () => {
    assert.equal(typeof api.definitionErrors, 'function', 'output-independent definition preflight must be exported');
    const checkpoint = { ...baseline(), ...override };
    const errors = api.definitionErrors(checkpoint);
    assert.ok(errors.length, name);
    const result = api.compareCheckpoint({ checkpoint });
    assert.equal(result.status, 'unavailable'); assert.deepEqual(result.definition_errors, errors);
    assert.equal(result.checks.length, 0);
  });
}
test('E07 valid exact definition can be checked without output; malformed output remains unavailable', () => {
  assert.equal(typeof api.definitionErrors, 'function');
  const checkpoint = { ...baseline(), completion_results: { 'F01-C03': 'not_met' } };
  assert.deepEqual(api.definitionErrors(checkpoint), []);
  for (const output of [undefined, null, '{broken', {}]) {
    const result = api.compareCheckpoint({ checkpoint, output });
    assert.equal(result.status, 'unavailable'); assert.deepEqual(result.definition_errors, []);
    assert.ok(result.output_errors.length); assert.ok(result.checks.every(row => row.result === 'unavailable'));
    assert.equal(result.checks.find(row => row.field === 'completion_results.F01-C03').actual, null);
  }
});
test('E08 exact mismatch and separate semantic undetermined remain separate and immutable', () => {
  const semantic = { status: 'undetermined', findings: [{ id: 'M05', reason: '별도 원문 대조 미완료' }] };
  const before = copy(semantic); const result = comparison('not_met', 'undetermined', semantic);
  assert.equal(result.status, 'failed'); assert.deepEqual(result.semantic, before);
  assert.equal(result.semantic_assessed, false);
  result.semantic.findings[0].reason = 'copy mutation'; assert.deepEqual(semantic, before);
});
