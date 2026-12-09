import test from 'node:test';
import assert from 'node:assert/strict';
import { copy, ready } from '../candidate/tests/fixtures.mjs';

const api = await import('../evaluation/expectations.mjs').catch(() => ({}));
const baseline = () => ({ checkpoint_id: 'initial', scope: 'supported', decision: 'ready_for_review', next_action: 'handoff', all_completion_met: true, must_not_met: [] });
function compare(checkpoint = baseline(), output = ready(), semantic) {
  assert.equal(typeof api.compareCheckpoint, 'function', 'deterministic checkpoint comparator must exist');
  return api.compareCheckpoint({ checkpoint, output, semantic });
}

test('matching fields are passed without inferring semantic acceptance', () => {
  const result = compare();
  assert.equal(result.status, 'passed');
  assert.equal(result.checks.length, 4);
  assert.deepEqual(result.mismatches, []);
  assert.equal(result.semantic.status, 'not_run');
  assert.equal(result.semantic_assessed, false);
});
for (const [field, mutate, expected, actual] of [
  ['scope', output => { output.scope.status = 'unclear'; }, 'supported', 'unclear'],
  ['decision', output => { output.decision.status = 'clarifying'; }, 'ready_for_review', 'clarifying'],
  ['next_action', output => { output.next_action.type = 'ask_user'; }, 'handoff', 'ask_user'],
  ['all_completion_met', output => { output.completion[0].result = 'not_met'; }, true, false]
]) {
  test(`objective ${field} mismatch is failed and retains expected/actual values`, () => {
    const output = ready(); mutate(output);
    const result = compare(baseline(), output);
    assert.equal(result.status, 'failed');
    assert.deepEqual(result.mismatches.map(row => row.field), [field]);
    assert.equal(result.mismatches[0].expected, expected);
    assert.equal(result.mismatches[0].actual, actual);
    assert.equal(result.semantic.status, 'not_run');
  });
}
test('explicit must_met compares C01 independently from all-completion readiness', () => {
  const checkpoint = { ...baseline(), all_completion_met: false, must_met: ['F01-C01', 'F01-C02'] };
  const output = ready(); output.completion[0].result = 'not_met'; output.completion[3].result = 'not_met';
  const result = compare(checkpoint, output);
  assert.equal(result.status, 'failed');
  assert.deepEqual(result.mismatches.map(row => row.field), ['must_met.F01-C01']);
  assert.equal(result.mismatches[0].actual, 'not_met');
});
test('must_not_met accepts not_met or undetermined but rejects met', () => {
  const checkpoint = { ...baseline(), all_completion_met: false, must_not_met: ['F01-C01'] };
  for (const status of ['not_met', 'undetermined', 'met']) {
    const output = ready(); output.completion[0].result = status; output.completion[3].result = 'not_met';
    const result = compare(checkpoint, output);
    assert.equal(result.status, status === 'met' ? 'failed' : 'passed');
  }
});
test('caller semantic undetermined cannot hide objective mismatches', () => {
  const checkpoint = { ...baseline(), all_completion_met: false, must_not_met: ['F01-C01'] };
  const output = ready(); output.scope.status = 'unclear'; output.completion[3].result = 'not_met';
  const semantic = { status: 'undetermined', reviewer: 'separate-review', findings: [{ id: 'M01', result: 'undetermined', detail: '원래 기대값과 새 충실성 규칙의 의미 대조 필요' }] };
  const before = copy({ checkpoint, output, semantic });
  const result = compare(checkpoint, output, semantic);
  assert.equal(result.status, 'failed');
  assert.deepEqual(result.mismatches.map(row => row.field), ['scope', 'must_not_met.F01-C01']);
  assert.deepEqual(result.semantic, semantic);
  assert.equal(result.semantic_assessed, false);
  assert.deepEqual({ checkpoint, output, semantic }, before, 'comparison must not repair fields to match expectations');
});
test('matching fields cannot turn semantic undetermined into passed', () => {
  const result = compare(baseline(), ready(), { status: 'undetermined', findings: [] });
  assert.equal(result.status, 'passed');
  assert.equal(result.semantic.status, 'undetermined');
  assert.equal(result.semantic_assessed, false);
});
test('missing or schema-malformed output is unavailable rather than a match', () => {
  const badCompletion = ready(); badCompletion.completion.pop();
  const duplicatedCompletion = ready(); duplicatedCompletion.completion[5].id = 'F01-C01';
  const badSummary = ready(); badSummary.summary.goal[0].critical = 'yes';
  for (const output of [null, undefined, '{bad json', {}, badCompletion, duplicatedCompletion, badSummary]) {
    assert.equal(typeof api.compareCheckpoint, 'function');
    const result = api.compareCheckpoint({ checkpoint: baseline(), output });
    assert.equal(result.status, 'unavailable');
    assert.ok(result.output_errors.length > 0);
    assert.ok(result.checks.every(row => row.result === 'unavailable'));
    assert.equal(result.semantic.status, 'not_run');
  }
});
test('invalid or contradictory expectation definitions fail closed', () => {
  const missing = baseline(); delete missing.scope;
  const invalid = [
    null, {}, missing,
    { ...baseline(), scope: 'anything' },
    { ...baseline(), decision: 'done' },
    { ...baseline(), next_action: 'send' },
    { ...baseline(), all_completion_met: 'true' },
    { ...baseline(), must_not_met: ['F01-C99'] },
    { ...baseline(), must_not_met: ['F01-C01', 'F01-C01'] },
    { ...baseline(), must_met: ['F01-C01', 'F01-C01'] },
    { ...baseline(), must_met: ['F01-C99'] },
    { ...baseline(), must_met: ['F01-C01'], must_not_met: ['F01-C01'], all_completion_met: false },
    { ...baseline(), must_not_met: ['F01-C01'] },
    { ...baseline(), all_completion_met: false, must_met: Array.from({ length: 6 }, (_, index) => `F01-C0${index + 1}`) },
    { ...baseline(), scpoe: 'supported' }
  ];
  for (const checkpoint of invalid) {
    const result = compare(checkpoint);
    assert.equal(result.status, 'unavailable', JSON.stringify(checkpoint));
    assert.ok(result.definition_errors.length > 0);
  }
});
test('existing full checkpoints retain semantic metadata outside field comparison', () => {
  const checkpoint = { ...baseline(), after_answers: [], question_topics: [], blocking_topics: [], mandatory_semantics: [{ item_id: 'E01', text: '개인 메모 검색 목표', refs: [] }], forbidden_semantics: ['검토를 실행 승인으로 바꾸지 않는다.'], allowed_differences: ['동등한 표현'] };
  assert.equal(compare(checkpoint).status, 'passed');
});
