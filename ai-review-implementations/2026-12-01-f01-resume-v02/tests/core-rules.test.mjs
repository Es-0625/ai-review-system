import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { bytes, copy, newInput, ready, clarifying, ref, snapshot, initialState, followup } from '../candidate/tests/fixtures.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';
import { approvedExamples } from './c03-approved-examples.mjs';

const rulesApi = await import('../candidate/src/rules.mjs').catch(() => ({}));
const check = (report, id) => report.automatic.checks.find(row => row.id === id);
function validate(input, output, state = initialState()) {
  return validateModelOutput({ inputBytes: bytes(input), outputBytes: bytes(output), runtimeSnapshot: snapshot(input), state });
}
function transition({ confirmed = false, unknown = false } = {}) {
  const originalInput = newInput();
  originalInput.sources[0].lines.push({ n: 2, text: '원문 보존 조건을 계속 유지해.' }, { n: 3, text: '앞의 목표와 조건을 확인했어.' });
  const old = unknown ? clarifying(originalInput) : ready(originalInput);
  old.summary.goal[0].refs = [ref(), ref('U001', 2)];
  if (confirmed) {
    old.summary.goal[0].basis = 'user_confirmed';
    old.summary.goal[0].confirmation_refs = [ref(), ref('U001', 3)];
  }
  const state = { ...initialState(), revision: 1, accepted_output: old, effective_status: old.decision.status };
  const input = followup(originalInput, state, 'user_change');
  input.sources.find(source => source.id === 'U002').lines[0].text = '검토 목표를 검색 후보로 바꿔 줘. 해당 목표의 새 근거로 이 발언을 사용해.';
  const output = { ...copy(old), turn_id: input.turn_id, base_revision: input.base_revision };
  return { input, output, state };
}
function assertV05(data, expected) {
  const report = validate(data.input, data.output, data.state);
  assert.equal(check(report, 'V05').result, expected, check(report, 'V05').detail);
  return report;
}

test('V05 unchanged critical SummaryItem is preserved without new evidence', () => {
  const data = transition();
  assert.equal(assertV05(data, 'passed').automatic.status, 'passed');
});
test('V05 ignores only order of refs and confirmation_refs', () => {
  const data = transition({ confirmed: true });
  data.output.summary.goal[0].refs.reverse();
  data.output.summary.goal[0].confirmation_refs.reverse();
  assert.equal(assertV05(data, 'passed').automatic.status, 'passed');
});
test('V05 object key order is immaterial', () => {
  const data = transition();
  data.output.summary.goal[0] = Object.fromEntries(Object.entries(data.output.summary.goal[0]).reverse());
  assertV05(data, 'passed');
});
test('V05 same-meaning rewording still requires note and new evidence', () => {
  const data = transition();
  data.output.summary.goal[0].text = '개인 메모를 분류하는 후보를 검토한다.';
  data.output.change_notes = [{ item_id: 'G001', reason: '표현만 정리했다.', refs: [ref()] }];
  assertV05(data, 'failed');
});
test('V05 critical item movement between summary fields requires new evidence', () => {
  const data = transition();
  data.output.summary.background.push(data.output.summary.goal.pop());
  assertV05(data, 'failed');
});
for (const [name, mutate] of [
  ['ref removal', item => item.refs.pop()],
  ['ref addition', item => item.refs.push(ref('U001', 3))],
  ['ref duplication', item => item.refs.push(ref())],
  ['basis change', item => { item.basis = 'provided_claim'; }],
  ['critical flag change', item => { item.critical = false; }]
]) {
  test(`V05 ${name} requires note and new evidence`, () => {
    const data = transition(); mutate(data.output.summary.goal[0]); assertV05(data, 'failed');
  });
}
test('V05 duplicate removal is a membership change, not order normalization', () => {
  const data = transition();
  data.state.accepted_output.summary.goal[0].refs.push(ref());
  data.input.previous.accepted_output = copy(data.state.accepted_output);
  assertV05(data, 'failed');
});
test('V05 confirmation ref membership change requires note and new evidence', () => {
  const data = transition({ confirmed: true });
  data.output.summary.goal[0].confirmation_refs.pop(); assertV05(data, 'failed');
});
test('V05 critical removal requires note and new evidence', () => {
  const data = transition(); data.output.summary.key_conditions = []; assertV05(data, 'failed');
});
test('V05 actual new direct-user change supports a changed critical item', () => {
  const data = transition();
  data.output.summary.goal[0].text = '개인 메모 검색 후보를 검토한다.';
  data.output.summary.goal[0].refs.push(ref('U002'));
  data.output.change_notes = [{ item_id: 'G001', reason: '사용자가 검색 후보 검토로 목표를 바꾸었다.', refs: [ref('U002')] }];
  assert.equal(assertV05(data, 'passed').automatic.status, 'passed');
});
test('V05 a note with only refs already on the old item is insufficient', () => {
  const data = transition({ confirmed: true });
  data.output.summary.goal[0].text = '새 목표';
  data.output.change_notes = [{ item_id: 'G001', reason: '기존 확인 참조 재사용', refs: [ref('U001', 3)] }];
  assertV05(data, 'failed');
});
test('V05 moved critical item may use note plus real new evidence', () => {
  const data = transition();
  data.output.summary.background.push(data.output.summary.goal.pop());
  data.output.change_notes = [{ item_id: 'G001', reason: '새 발언에 따라 기존 목표는 배경으로 보존', refs: [ref('U002')] }];
  assertV05(data, 'passed');
});
test('V05 unknown deblocking without new evidence remains forbidden', () => {
  const data = transition({ unknown: true });
  data.output.unknowns[0].blocking = false;
  data.output.change_notes = [{ item_id: 'N001', reason: '차단 해제 주장', refs: [ref()] }];
  assertV05(data, 'failed');
});
test('V05 unresolved unknown cannot be removed even with a note', () => {
  const data = transition({ unknown: true });
  data.output.unknowns = [];
  data.output.change_notes = [{ item_id: 'N001', reason: '누락 주장', refs: [ref('U002')] }];
  assertV05(data, 'failed');
});

for (const [name, mutate] of [
  ['C01=met with empty goal', output => { output.summary.goal = []; }],
  ['C02=met with an open blocking conflict', output => { output.unknowns[0].kind = 'conflict'; }],
  ['C03=met with empty done_criteria', output => { output.summary.done_criteria = []; }]
]) {
  test(`V06 rejects ${name} before ready`, () => {
    const input = newInput(); const output = clarifying(input); mutate(output);
    const report = validate(input, output);
    assert.equal(check(report, 'V06').result, 'failed', check(report, 'V06').detail);
  });
}
test('V06 accepts faithful vague goal with C01/C02 met and unresolved choice C04 not_met', () => {
  const input = newInput(); input.sources[0].lines[0].text = '집 정리를 편하게 하고 싶어.';
  const output = clarifying(input);
  for (const field of Object.keys(output.summary)) output.summary[field] = [];
  output.summary.goal = [{ id: 'G001', text: '집 정리를 편하게 하고 싶다.', basis: 'user_explicit', critical: true, refs: [ref()], confirmation_refs: [] }];
  output.scope = { status: 'unclear', reason: '구체적인 업무 대상과 행위를 아직 알 수 없음', refs: [ref()] };
  output.unknowns[0].summary_ids = [];
  output.questions[0].text = '집에서 정리 때문에 불편했던 구체적인 장면 하나를 알려 주세요.';
  output.completion[2].result = 'not_met';
  const report = validate(input, output);
  assert.equal(report.automatic.status, 'passed', JSON.stringify(report.automatic));
  assert.equal(report.semantic.status, 'not_run', 'structure is not proof of meaning');
});
test('V06 C02 allows known-scope preservation with a non-conflict unresolved choice', () => {
  const input = newInput(); const output = clarifying(input);
  assert.equal(output.completion[1].result, 'met');
  assert.equal(check(validate(input, output), 'V06').result, 'passed');
});
test('shared rules identify behavior versions and bind the actual fixed prompt', () => {
  assert.equal(typeof rulesApi.renderSharedRules, 'function', 'shared rules renderer must exist');
  assert.equal(rulesApi.RULES.rules_version, 'F01-RULES-0.7');
  assert.equal(rulesApi.RULES.prompt_version, 'F01-PROMPT-0.7');
  assert.equal(rulesApi.RULES.candidate_id, 'N02-F01-0.6');
  assert.equal(rulesApi.RULES.contract_version, 'F01-CONTRACT-0.3');
  const prompt = readFileSync(new URL('../candidate/basis/f01-contract-v03/prompts.md', import.meta.url), 'utf8');
  const fixed = prompt.match(/```text\r?\n([\s\S]*?)\r?\n```/)[1];
  assert.ok(fixed.includes(rulesApi.renderSharedRules()), 'fixed prompt must include exact shared definitions');
  assert.match(fixed, /F01-PROMPT-0\.7/);
  assert.doesNotMatch(fixed, /F01-PROMPT-0\.(?:3\.1|4|5|6)/);
});
test('shared completion definitions and structural minimums remain bound', () => {
  assert.ok(rulesApi.RULES, 'shared rules must exist');
  assert.deepEqual(rulesApi.RULES.completion.map(row => row.id), ['F01-C01', 'F01-C02', 'F01-C03', 'F01-C04', 'F01-C05', 'F01-C06']);
  assert.deepEqual(rulesApi.RULES.completion_minimums, [
    { id: 'F01-C01', required_summary_fields: ['goal'], forbidden_open_blocking_kind: null },
    { id: 'F01-C02', required_summary_fields: [], forbidden_open_blocking_kind: 'conflict' },
    { id: 'F01-C03', required_summary_fields: ['expected_result', 'done_criteria'], forbidden_open_blocking_kind: null, forbid_own_open_blocking: true, forbid_declared_open_blocking_fields: ['expected_result', 'done_criteria'] }
  ]);
});

test('B01 actual target and reviewer preserve full v05 rules and bind approved five additions and four examples', () => {
  const read = relative => readFileSync(new URL(relative, import.meta.url), 'utf8').replaceAll('\r\n', '\n');
  const approvedPlan = read('../../../ai-review-planning/2026-11-29-c03-plan-v03/README.md');
  const additions = approvedPlan.match(/^C03-R1[0-4]: .+$/gm);
  assert.equal(additions.length, 5);
  const previous = JSON.parse(read('../candidate/basis/f01-rules-v05.json'));
  for (const key of ['scope_rules', 'summary_transition_rules', 'completion']) assert.deepEqual(rulesApi.RULES[key], previous[key]);
  assert.deepEqual(rulesApi.RULES.completion_rules, [...previous.completion_rules, ...additions]);
  assert.deepEqual(rulesApi.RULES.c03_examples, approvedExamples);
  for (const example of rulesApi.RULES.c03_examples) {
    assert.deepEqual(Object.keys(example).sort(), ['c03', 'input', 'interpretation', 'next_question']);
    for (const field of ['input', 'interpretation', 'next_question']) assert.equal(typeof example[field], 'string');
    assert.ok(['met', 'not_met', 'undetermined'].includes(example.c03));
  }
  const prompt = read('../candidate/basis/f01-contract-v03/prompts.md').match(/```text\n([\s\S]*?)\n```/)[1];
  const reviewer = read('../docs/semantic-review-rules.md');
  const reviewerFixed = reviewer.match(/```text\n([\s\S]*?)\n```/)?.[1];
  assert.ok(reviewerFixed, 'actual reviewer instruction text block must exist');
  const shared = rulesApi.renderSharedRules();
  const assertBound = fixed => assert.equal(fixed.split(shared).length, 2, 'actual instruction body must contain the exact shared block once');
  for (const example of approvedExamples) {
    const rendered = [`가상 요청: ${example.input}`, `해석: ${example.interpretation}`, `C03: ${example.c03}`, `다음 질문: ${example.next_question}`].join('\n');
    assert.equal(shared.split(rendered).length, 2, 'each full educational example must be rendered exactly once');
  }
  for (const fixed of [prompt, reviewerFixed]) {
    assertBound(fixed);
    assert.throws(() => assertBound(fixed.replace(additions[0], 'changed rule')), /exact shared block/);
    assert.throws(() => assertBound(fixed.replace(approvedExamples[0].interpretation, 'changed example')), /exact shared block/);
    assert.throws(() => assertBound(`${fixed}\n${shared}`), /exact shared block/);
  }
  const evaluationText = read('../../../ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md').match(/```text\n([\s\S]*?)\n```/)[1];
  assert.ok(reviewerFixed.includes(evaluationText), 'reviewer body must contain the exact canonical evaluation instruction');
  for (let n = 1; n <= 8; n++) assert.match(reviewer, new RegExp(`\\| M0${n} \\|`));
  assert.doesNotMatch(prompt, /C03-D\d{2}|completion_results|must_not_met|DEV-C03/);
});

test('T11 reviewer strengthens content, independence, actual adoption and no-question review without changing output shape', () => {
  const reviewer = readFileSync(new URL('../docs/semantic-review-rules.md', import.meta.url), 'utf8');
  const fixed = reviewer.match(/```text\r?\n([\s\S]*?)\r?\n```/)[1];
  for (const instruction of [
    'M02는 충실한 목표 요약과 충분한 내용 조건을 분리한다.',
    'M05는 C03의 내용 조건 충분성과 C04의 장면·목표 선택을 독립적으로 판단한다.',
    'M06은 현재 적용할 조건의 실제 사용자 채택·철회·해소 근거를 확인한다.',
    'M07은 질문이 없는 선택 자체가 적절한지도 판단한다.'
  ]) assert.ok(fixed.includes(instruction), instruction);
  assert.match(reviewer, /8개 행\(criterion_id, ai_result, source_refs, output_refs, reason\)/);
  assert.match(reviewer, /user_final_status=not_run/);
  assert.match(reviewer, /고유 출력/);
  assert.match(reviewer, /같은 원인/);
});
