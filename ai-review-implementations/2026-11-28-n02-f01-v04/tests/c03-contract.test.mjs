import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, copy, newInput, ready, clarifying, unknown, ref, snapshot, initialState, followup } from '../candidate/tests/fixtures.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';

const criterion = output => output.completion.find(row => row.id === 'F01-C03');
const check = (report, id) => report.automatic.checks.find(row => row.id === id);
const validate = (input, output, state = initialState()) => validateModelOutput({ inputBytes: bytes(input), outputBytes: bytes(output), runtimeSnapshot: snapshot(input), state });

for (const [id, field] of [['S01', 'expected_result'], ['S02', 'done_criteria']]) {
  test(`${id} C03 met requires ${field} before ready; V06 is a distinct check`, () => {
    const input = newInput(); const output = clarifying(input); output.summary[field] = [];
    const report = validate(input, output);
    assert.equal(check(report, 'V06').result, 'failed');
    assert.match(check(report, 'V06').detail, new RegExp(`F01-C03=met requires nonempty ${field}`));
    assert.equal(check(report, 'V07').result, 'not_applicable');
    assert.equal(report.automatic.status, 'failed');
    assert.equal(report.semantic.status, 'not_run');
  });
}
test('S03 C03 met rejects its own referenced open blocking requirement', () => {
  const input = newInput(); const output = clarifying(input);
  output.unknowns[0].affects = ['done_criteria']; output.unknowns[0].summary_ids = ['D001'];
  criterion(output).unknown_ids = ['N001'];
  const report = validate(input, output);
  assert.equal(check(report, 'V06').result, 'failed');
  assert.match(check(report, 'V06').detail, /F01-C03=met cannot reference its own unresolved blocking requirement/);
});
test('S04 independent unresolved goal choice permits C03 met with C04 not_met', () => {
  const input = newInput(); const output = clarifying(input);
  output.unknowns[0].affects = ['goal']; output.unknowns[0].summary_ids = ['G001'];
  const report = validate(input, output);
  assert.equal(criterion(output).result, 'met');
  assert.equal(output.completion.find(row => row.id === 'F01-C04').result, 'not_met');
  assert.equal(check(report, 'V06').result, 'passed');
  assert.equal(report.automatic.status, 'passed');
});
test('S05 resolved C03 unknown requires actual refs and V05 transition evidence independently', () => {
  const original = newInput(); const old = clarifying(original);
  criterion(old).result = 'not_met'; criterion(old).unknown_ids = ['N001'];
  old.unknowns[0].affects = ['done_criteria']; old.unknowns[0].summary_ids = ['D001'];
  const state = { ...initialState(), revision: 1, effective_status: 'clarifying', accepted_output: old };
  const input = followup(original, state, 'user_change');
  input.sources.at(-1).lines[0].text = '앞서 명시한 완료 기준으로 확정할게.';
  const output = ready(input);
  output.unknowns = [copy(old.unknowns[0])];
  output.unknowns[0].status = 'resolved'; output.unknowns[0].resolved_by = [ref('U002')];
  criterion(output).unknown_ids = ['N001'];
  output.change_notes = [{ item_id: 'N001', reason: '사용자가 기존 완료 기준을 확정함', refs: [ref('U002')] }];
  const report = validate(input, output, state);
  assert.equal(check(report, 'V06').result, 'passed');
  assert.equal(report.automatic.status, 'passed', JSON.stringify(report.automatic));
  const missingEvidence = copy(output); missingEvidence.unknowns[0].resolved_by = [];
  assert.equal(check(validate(input, missingEvidence, state), 'V02').result, 'failed');
  const missingNote = copy(output); missingNote.change_notes = [];
  assert.equal(check(validate(input, missingNote, state), 'V05').result, 'failed');
  assert.equal(check(validate(input, missingNote, state), 'V06').result, 'passed');
});
test('S06 nonblocking fact check does not forbid C03 met', () => {
  const input = newInput(); const output = ready(input); const fact = unknown();
  fact.kind = 'fact_check'; fact.blocking = false; fact.resolution = { method: 'research_later', detail: '다음 검증에서 측정' };
  output.unknowns = [fact]; criterion(output).unknown_ids = [fact.id];
  assert.equal(validate(input, output).automatic.status, 'passed');
});
for (const status of ['not_met', 'undetermined']) {
  test(`S07 C03 ${status} can structurally retain missing criteria and continue clarifying`, () => {
    const input = newInput(); const output = clarifying(input);
    criterion(output).result = status; criterion(output).unknown_ids = ['N001'];
    output.summary.expected_result = []; output.summary.done_criteria = [];
    const report = validate(input, output);
    assert.equal(check(report, 'V06').result, 'passed');
    assert.equal(report.automatic.status, 'passed');
    assert.equal(output.decision.status, 'clarifying');
  });
}
test('S08 nonexistent C03 unknown fails V02 independently of V06', () => {
  const input = newInput(); const output = clarifying(input); criterion(output).unknown_ids = ['N999'];
  const report = validate(input, output);
  assert.equal(check(report, 'V02').result, 'failed');
  assert.equal(check(report, 'V06').result, 'passed');
  assert.equal(report.automatic.status, 'failed');
});
for (const kind of ['provided_document', 'assistant_message']) {
  test(`S09 mixed user_explicit and ${kind} evidence still fails V03`, () => {
    const input = newInput(); input.sources.push({ id: 'D001', kind, synthetic: true, locator: 'synthetic mixed evidence', lines: [{ n: 1, text: '문서 또는 AI의 조건' }] });
    const output = ready(input); output.summary.done_criteria[0].refs.push(ref('D001'));
    const report = validate(input, output);
    assert.equal(check(report, 'V03').result, 'failed');
    assert.equal(check(report, 'V06').result, 'passed');
  });
}
for (const mutate of [output => output.completion.pop(), output => { output.completion.at(-1).id = 'F01-C03'; }]) {
  test('S10 missing or duplicate completion ID still fails V06', () => {
    const input = newInput(); const output = ready(input); mutate(output);
    assert.equal(check(validate(input, output), 'V06').result, 'failed');
  });
}
