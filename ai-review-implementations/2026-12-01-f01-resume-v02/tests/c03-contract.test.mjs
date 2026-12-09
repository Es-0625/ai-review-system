import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, copy, newInput, ready, clarifying, unknown, ref, snapshot, initialState, followup } from '../candidate/tests/fixtures.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';

const criterion = output => output.completion.find(row => row.id === 'F01-C03');
const check = (report, id) => report.automatic.checks.find(row => row.id === id);
const validate = (input, output, state = initialState()) => validateModelOutput({ inputBytes: bytes(input), outputBytes: bytes(output), runtimeSnapshot: snapshot(input), state });

for (const [id, affects, summary_ids] of [
  ['T01', ['done_criteria'], []],
  ['T02', ['expected_result'], []],
  ['T03', ['scope_in'], ['D001']]
]) {
  test(`${id} C03 met rejects a declared completion blocker even when own unknown_ids is omitted`, () => {
    const input = newInput(); const output = clarifying(input);
    Object.assign(output.unknowns[0], { affects, summary_ids });
    criterion(output).unknown_ids = [];
    const report = validate(input, output);
    assert.equal(check(report, 'V06').result, 'failed');
    assert.match(check(report, 'V06').detail, /F01-C03=met contradicts declared open blocking requirement N001/);
    assert.equal(check(report, 'V02').result, 'passed');
    assert.equal(check(report, 'V03').result, 'passed');
    assert.equal(check(report, 'V07').result, 'not_applicable');
    assert.equal(report.semantic.status, 'not_run');
  });
}

test('T03b a declared expected-result summary ID also rejects omitted C03 linkage', () => {
  const input = newInput(); const output = clarifying(input);
  Object.assign(output.unknowns[0], { affects: ['scope_in'], summary_ids: ['R001'] });
  assert.equal(check(validate(input, output), 'V06').result, 'failed');
});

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
  const fakeEvidence = copy(output); fakeEvidence.unknowns[0].resolved_by = [ref('U999')];
  assert.equal(check(validate(input, fakeEvidence, state), 'V02').result, 'failed');
  assert.equal(check(validate(input, fakeEvidence, state), 'V06').result, 'passed');
  const missingNote = copy(output); missingNote.change_notes = [];
  assert.equal(check(validate(input, missingNote, state), 'V05').result, 'failed');
  assert.equal(check(validate(input, missingNote, state), 'V06').result, 'passed');
});
test('S06 nonblocking fact check does not forbid C03 met', () => {
  const input = newInput(); const output = ready(input); const fact = unknown();
  fact.kind = 'fact_check'; fact.blocking = false; fact.resolution = { method: 'research_later', detail: '다음 검증에서 측정' };
  fact.affects = ['expected_result', 'done_criteria']; fact.summary_ids = ['R001', 'D001'];
  output.unknowns = [fact]; criterion(output).unknown_ids = [fact.id];
  output.completion.find(row => row.id === 'F01-C05').unknown_ids = [fact.id];
  assert.equal(validate(input, output).automatic.status, 'passed');
});

test('T04 a goal/scope-only blocker remains independent of C03', () => {
  const input = newInput(); const output = clarifying(input);
  Object.assign(output.unknowns[0], { affects: ['goal', 'scope_in'], summary_ids: ['G001', 'I001'] });
  const report = validate(input, output);
  assert.equal(check(report, 'V06').result, 'passed');
  assert.equal(report.automatic.status, 'passed');
  assert.equal(output.completion.find(row => row.id === 'F01-C04').result, 'not_met');
});

test('T04b V06 does not infer completion blockers through indirect depends_on', () => {
  const input = newInput(); const output = clarifying(input);
  const fact = unknown('N002', ['N001']);
  Object.assign(fact, { kind: 'fact_check', blocking: false, affects: ['done_criteria'], summary_ids: ['D001'], resolution: { method: 'research_later', detail: '비차단 사실은 나중에 확인한다.' } });
  output.unknowns.push(fact);
  output.completion.find(row => row.id === 'F01-C05').unknown_ids = [fact.id];
  assert.equal(check(validate(input, output), 'V06').result, 'passed');
});

test('T15 short qualitative criteria need no completion keyword or numeric threshold structurally', () => {
  const input = newInput();
  input.sources[0].lines[0].text = '독서 기록 제목을 가나다순으로 정렬하는 생각을 같은 제목 처리 규칙 중심으로 검토해 줘. 원본은 읽기만 해.';
  const output = ready(input);
  output.summary.goal[0].text = '독서 기록 제목 정렬 아이디어를 검토한다.';
  output.summary.expected_result[0].text = '제목 정렬 아이디어 검토';
  output.summary.scope_in[0].text = '가나다순 제목 정렬과 같은 제목 처리 규칙';
  output.summary.key_conditions[0].text = '원본은 읽기만 한다.';
  output.summary.done_criteria[0].text = '같은 제목 처리 규칙 중심';
  criterion(output).reason = '제목 정렬 검토와 같은 제목 처리 규칙이 원문에 있다.';
  const report = validate(input, output);
  assert.equal(report.automatic.status, 'passed');
  assert.equal(report.semantic.status, 'not_run', 'this fixture checks structural acceptance only, not model language accuracy');
});

test('T15b short receipt-alert criteria outside the educational example vocabulary are structurally accepted', () => {
  // Synthetic local structure fixture only: not independent evaluation data or evidence of semantic improvement.
  const input = newInput('REQ-SYN-RECEIPT-001');
  input.sources[0].lines[0].text = '개인 영수증 중복 알림 아이디어를 상호가 달라도 같은 거래인지 구별할 조건 중심으로 검토해 줘.';
  const output = ready(input);
  output.scope.reason = '개인 영수증 중복 알림 자동화 아이디어 검토';
  output.summary.goal[0].text = '개인 영수증 중복 알림 아이디어를 검토한다.';
  output.summary.expected_result[0].text = '영수증 중복 알림 아이디어 검토';
  output.summary.scope_in[0].text = '상호가 달라도 같은 거래인지 구별할 조건';
  output.summary.key_conditions = [];
  output.summary.done_criteria[0].text = '상호가 달라도 같은 거래인지 구별할 조건 중심';
  criterion(output).reason = '영수증 중복 알림 검토와 상호가 다른 동일 거래의 구별 조건이 원문에 있다.';
  const report = validate(input, output);
  assert.equal(output.decision.status, 'ready_for_review');
  assert.equal(check(report, 'V06').result, 'passed');
  assert.equal(report.automatic.status, 'passed');
  assert.equal(report.semantic.status, 'not_run', 'structural acceptance does not assess model meaning or create independent evaluation evidence');
});

for (const status of ['not_met', 'undetermined']) {
  test(`S07 C03 ${status} can structurally retain missing criteria and continue clarifying`, () => {
    const input = newInput(); const output = clarifying(input);
    criterion(output).result = status; criterion(output).unknown_ids = ['N001'];
    output.unknowns[0].affects = ['expected_result', 'done_criteria']; output.unknowns[0].summary_ids = [];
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
