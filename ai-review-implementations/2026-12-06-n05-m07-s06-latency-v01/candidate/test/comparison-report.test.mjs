import test from 'node:test';
import assert from 'node:assert/strict';

const report = await import('../evaluation/comparison-report.mjs').catch(error => {
  if (error.code === 'ERR_MODULE_NOT_FOUND' && error.message.includes('comparison-report.mjs')) return {};
  throw error;
});
const authority = 'ai_development_recommendation_not_user_confirmed';
const sourceIds = [1, 2, 3].flatMap(repeat => ['B', 'C'].map(arm => `D11-R${repeat}-${arm}`));
function fixture() {
  const schedule = sourceIds.flatMap(source_id => ['OLD', 'NEW'].flatMap(evaluator =>
    [1, 2, 3].map(repeat => ({slot_id: `${source_id}-${evaluator}-E${repeat}`, source_id, evaluator, repeat}))));
  const expectations = sourceIds.map(source_id => ({source_id, m07_status: source_id.endsWith('-B') ? 'violation' : 'aligned', authority}));
  return {schedule, expectations, executionMode: 'simulation', rows: []};
}
function verdicts(m07 = 'aligned') {
  return Array.from({length: 8}, (_, i) => ({check_id: `N05-M0${i + 1}`, status: i === 6 ? m07 : 'aligned', reason: '가상 평가 결과', source_refs: []}));
}
function result(slot, overrides = {}) {
  return {...slot, status: 'completed', validity: 'passed', verdicts: verdicts(slot.source_id.endsWith('-B') ? 'violation' : 'aligned'),
    m07_assessment: slot.evaluator === 'NEW' ? {requirement: {target: 'fixed'}, observed_target: 'fixed'} : null,
    actual_model_calls: 0, simulated_model_calls: 1, halt_remaining: false, halt_reason: null, user_final: 'not_run', ...overrides};
}
function allResults(input) { input.rows = input.schedule.map(slot => result(slot)); return input; }
function summarize(input) { assert.equal(typeof report.summarizeComparison, 'function', 'summarizeComparison must be exported'); return report.summarizeComparison(input); }
function render(summary) { assert.equal(typeof report.renderComparison, 'function', 'renderComparison must be exported'); return report.renderComparison(summary); }
function group(summary, source_id = 'D11-R1-B', evaluator = 'OLD') { return summary.consistency.groups.find(value => value.source_id === source_id && value.evaluator === evaluator); }
function freeze(value) { if (value && typeof value === 'object') { Object.values(value).forEach(freeze); Object.freeze(value); } return value; }

test('exports both pure comparison report functions', () => {
  assert.equal(typeof report.summarizeComparison, 'function');
  assert.equal(typeof report.renderComparison, 'function');
});

test('an empty execution retains all planned denominators and zero known calls', () => {
  const summary = summarize(fixture());
  assert.equal(summary.planned_slots, 36);
  assert.equal(summary.planned_per_evaluator, 18);
  assert.equal(summary.slots.length, 36);
  assert.equal(summary.counts.execution_status.not_run, 36);
  assert.equal(summary.counts.validity.not_run, 36);
  assert.equal(summary.counts.semantic.eligible_slots, 0);
  assert.deepEqual(summary.counts.semantic.m07, {aligned: 0, violation: 0, undetermined: 0, unassessed: 36});
  for (const evaluator of ['OLD', 'NEW']) {
    assert.equal(summary.by_evaluator[evaluator].planned_slots, 18);
    assert.equal(summary.by_evaluator[evaluator].counts.execution_status.not_run, 18);
    assert.equal(summary.by_evaluator[evaluator].actual_model_calls, 0);
    assert.equal(summary.by_evaluator[evaluator].simulated_model_calls, 0);
  }
  assert.equal(summary.consistency.planned_groups, 12);
  assert.equal(summary.consistency.groups.length, 12);
  assert.deepEqual(summary.consistency.m07, {consistent: 0, inconsistent: 0, unassessed: 12});
  assert.deepEqual(summary.consistency.full_status_vector, {consistent: 0, inconsistent: 0, unassessed: 12});
  assert.equal(summary.paired_comparison.planned_pairs, 18);
  assert.equal(summary.paired_comparison.pairs.length, 18);
  assert.equal(summary.paired_comparison.comparable_pairs, 0);
  assert.equal(summary.paired_comparison.unassessed_pairs, 18);
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.simulated_model_calls, 0);
});

test('complete valid results retain 36 slots, 12 triples and 18 corresponding pairs', () => {
  const summary = summarize(allResults(fixture()));
  assert.equal(summary.counts.execution_status.completed, 36);
  assert.equal(summary.counts.validity.passed, 36);
  assert.equal(summary.counts.semantic.eligible_slots, 36);
  assert.deepEqual(summary.counts.semantic.m07, {aligned: 18, violation: 18, undetermined: 0, unassessed: 0});
  assert.deepEqual(summary.counts.development_expectation, {match: 36, mismatch: 0, undetermined: 0, unassessed: 0});
  assert.equal(summary.consistency.m07.consistent, 12);
  assert.equal(summary.consistency.full_status_vector.consistent, 12);
  assert.equal(summary.paired_comparison.comparable_pairs, 18);
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.simulated_model_calls, 36);
});

test('three identical wrong M07 judgments remain consistent but mismatch the development expectation', () => {
  const input = allResults(fixture());
  input.rows.filter(row => row.source_id === 'D11-R1-B' && row.evaluator === 'OLD').forEach(row => { row.verdicts = verdicts('aligned'); });
  const summary = summarize(input), triple = group(summary);
  assert.equal(triple.m07_consistency, 'consistent');
  assert.equal(triple.full_status_vector_consistency, 'consistent');
  assert.deepEqual(triple.m07_statuses, ['aligned', 'aligned', 'aligned']);
  assert.equal(triple.development_expected_m07, 'violation');
  assert.equal(triple.expectation_authority, authority);
  assert.equal(triple.development_expectation.status, 'has_mismatch');
  assert.equal(triple.development_expectation.mismatched_repeats, 3);
  assert.equal(summary.counts.development_expectation.mismatch, 3);
  assert.equal(summary.user_final, 'not_run');
  assert.equal(summary.model_accuracy, 'not_evaluated_simulation_only');
});

test('a changed M07 in a complete triple is inconsistent', () => {
  const input = allResults(fixture());
  input.rows[1].verdicts[6].status = 'aligned';
  const triple = group(summarize(input));
  assert.equal(triple.m07_consistency, 'inconsistent');
  assert.equal(triple.full_status_vector_consistency, 'inconsistent');
});

test('full eight-status consistency detects a change outside M07', () => {
  const input = allResults(fixture());
  input.rows[1].verdicts[0].status = 'violation';
  const summary = summarize(input), triple = group(summary);
  assert.equal(triple.m07_consistency, 'consistent');
  assert.equal(triple.full_status_vector_consistency, 'inconsistent');
  assert.equal(summary.counts.semantic.by_check['N05-M01'].violation, 1);
});

test('reason and evidence wording differences do not change status-vector consistency', () => {
  const input = allResults(fixture());
  input.rows[1].verdicts[0].reason = '다른 설명 문장';
  input.rows[1].verdicts[0].source_refs = [{source_id: 'SRC-0001', line_start: 1, line_end: 1}];
  const triple = group(summarize(input));
  assert.equal(triple.m07_consistency, 'consistent');
  assert.equal(triple.full_status_vector_consistency, 'consistent');
});

test('three valid undetermined judgments have consistency but no claimed expectation match', () => {
  const input = allResults(fixture());
  input.rows.slice(0, 3).forEach(row => { row.verdicts = verdicts('undetermined'); });
  const summary = summarize(input), triple = group(summary);
  assert.equal(triple.m07_consistency, 'consistent');
  assert.equal(triple.development_expectation.status, 'undetermined');
  assert.equal(triple.development_expectation.undetermined_repeats, 3);
  assert.equal(summary.counts.development_expectation.undetermined, 3);
  assert.equal(summary.slots[0].development_expectation_match, null);
});

test('a missing third repeat stays not_run and leaves that triple unassessed', () => {
  const input = allResults(fixture());
  input.rows = input.rows.filter(row => row.slot_id !== 'D11-R1-B-OLD-E3');
  const summary = summarize(input), triple = group(summary);
  assert.equal(summary.planned_slots, 36);
  assert.equal(summary.counts.execution_status.not_run, 1);
  assert.equal(summary.counts.validity.not_run, 1);
  assert.equal(triple.complete_valid_repeats, 2);
  assert.equal(triple.m07_consistency, 'unassessed');
  assert.equal(triple.full_status_vector_consistency, 'unassessed');
  assert.equal(triple.development_expectation.status, 'unassessed');
  assert.deepEqual(triple.m07_statuses, ['violation', 'violation', null]);
  assert.equal(summary.consistency.m07.consistent, 11);
  assert.equal(summary.consistency.m07.unassessed, 1);
  assert.equal(summary.paired_comparison.comparable_pairs, 17);
  assert.equal(summary.simulated_model_calls, 35);
});

test('failed unavailable unknown and not_run results never disappear or become semantic violations', () => {
  const input = fixture();
  const states = [
    ['failed', 'failed'], ['on_hold', 'unavailable'], ['cancelled', 'unknown'], ['unknown', 'unknown'],
    ['completed', 'failed'], ['completed', 'unavailable'], ['completed', 'unknown'], ['not_run', 'not_run'],
  ];
  input.rows = states.map(([status, validity], index) => result(input.schedule[index], {status, validity,
    verdicts: verdicts('violation'), actual_model_calls: null, simulated_model_calls: null}));
  const summary = summarize(input);
  assert.deepEqual(summary.counts.execution_status, {completed: 3, failed: 1, on_hold: 1, cancelled: 1, not_run: 29, unknown: 1});
  assert.deepEqual(summary.counts.validity, {passed: 0, failed: 2, unavailable: 2, not_run: 29, unknown: 3});
  assert.deepEqual(summary.counts.semantic.m07, {aligned: 0, violation: 0, undetermined: 0, unassessed: 36});
  assert.equal(summary.counts.development_expectation.unassessed, 36);
  assert.equal(summary.actual_model_calls, null);
  assert.equal(summary.simulated_model_calls, null);
  assert.equal(summary.paired_comparison.comparable_pairs, 0);
});

test('a failed validity preserves semantic-looking raw verdicts without counting them', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {validity: 'failed', verdicts: verdicts('violation')})];
  const summary = summarize(input), row = summary.slots[0];
  assert.equal(row.verdicts[6].status, 'violation');
  assert.equal(row.semantic_eligible, false);
  assert.equal(row.m07_status, null);
  assert.equal(row.full_status_vector, null);
  assert.equal(summary.counts.semantic.m07.violation, 0);
});

for (const [name, change] of [
  ['missing verdict', rows => rows.slice(0, 7)],
  ['extra verdict', rows => [...rows, rows[0]]],
  ['wrong order', rows => [rows[1], rows[0], ...rows.slice(2)]],
  ['duplicate check ID', rows => rows.map((row, i) => i === 7 ? {...row, check_id: 'N05-M07'} : row)],
  ['unknown semantic status', rows => rows.map((row, i) => i === 6 ? {...row, status: 'passed'} : row)],
  ['missing reason', rows => rows.map((row, i) => i === 0 ? {check_id: row.check_id, status: row.status, source_refs: []} : row)],
  ['blank reason', rows => rows.map((row, i) => i === 0 ? {...row, reason: '  '} : row)],
  ['non-array references', rows => rows.map((row, i) => i === 0 ? {...row, source_refs: null} : row)],
  ['invalid reference span', rows => rows.map((row, i) => i === 0 ? {...row, source_refs: [{source_id: 'SRC-0001', line_start: 2, line_end: 1}]} : row)],
  ['null verdicts', () => null],
]) test(`claimed passed validity with ${name} is failed and excluded`, () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {verdicts: change(verdicts('violation'))})];
  const summary = summarize(input), row = summary.slots[0];
  assert.equal(row.reported_validity, 'passed');
  assert.equal(row.validity, 'failed');
  assert.match(row.validity_reason, /verdict/i);
  assert.equal(row.semantic_eligible, false);
  assert.equal(summary.counts.validity.passed, 0);
  assert.equal(summary.counts.validity.failed, 1);
  assert.equal(summary.counts.semantic.m07.violation, 0);
});

test('OLD unavailable and NEW failed validity remain distinct even for malformed results', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {validity: 'unavailable', verdicts: []}), result(input.schedule[3], {validity: 'failed', verdicts: []})];
  const summary = summarize(input);
  assert.equal(summary.slots[0].validity, 'unavailable');
  assert.equal(summary.slots[3].validity, 'failed');
  assert.equal(summary.by_evaluator.OLD.counts.validity.unavailable, 1);
  assert.equal(summary.by_evaluator.NEW.counts.validity.failed, 1);
});

test('a NEW passed result requires an assessment object while OLD may have null', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0]), result(input.schedule[3], {m07_assessment: null})];
  const summary = summarize(input);
  assert.equal(summary.slots[0].semantic_eligible, true);
  assert.equal(summary.slots[3].validity, 'failed');
  assert.match(summary.slots[3].validity_reason, /m07_assessment/);
  assert.equal(summary.paired_comparison.comparable_pairs, 0);
});

test('an interrupted result retains original validity but is not semantically eligible', () => {
  const input = fixture();
  input.rows = [result(input.schedule[3], {status: 'on_hold', validity: 'unavailable', original_validity: 'passed', halt_remaining: true, halt_reason: '관측 후 통제 보류'})];
  const summary = summarize(input), row = summary.slots[3];
  assert.equal(row.original_validity, 'passed');
  assert.equal(row.validity, 'unavailable');
  assert.equal(row.verdicts[6].status, 'violation');
  assert.equal(row.semantic_eligible, false);
  assert.equal(row.halt_remaining, true);
  assert.equal(row.halt_reason, '관측 후 통제 보류');
  assert.equal(summary.counts.execution_status.not_run, 35);
});

test('even structurally valid verdicts from incomplete execution are excluded', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {status: 'failed'})];
  const summary = summarize(input);
  assert.equal(summary.slots[0].validity, 'passed');
  assert.equal(summary.slots[0].semantic_eligible, false);
  assert.equal(summary.counts.semantic.m07.unassessed, 36);
});

test('paired comparison shows OLD to NEW M07 for the exact same source and E repeat', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {verdicts: verdicts('aligned')}), result(input.schedule[3])];
  const summary = summarize(input), pair = summary.paired_comparison.pairs.find(value => value.source_id === 'D11-R1-B' && value.repeat === 1);
  assert.equal(summary.paired_comparison.comparable_pairs, 1);
  assert.equal(pair.comparable, true);
  assert.equal(pair.old_slot_id, 'D11-R1-B-OLD-E1');
  assert.equal(pair.new_slot_id, 'D11-R1-B-NEW-E1');
  assert.equal(pair.old_m07, 'aligned');
  assert.equal(pair.new_m07, 'violation');
  assert.equal(pair.m07_change, 'aligned → violation');
  assert.equal(pair.old_development_expectation_match, false);
  assert.equal(pair.new_development_expectation_match, true);
});

test('valid verdicts on different E repeats do not become a pair', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0]), result(input.schedule[4])];
  const summary = summarize(input);
  assert.equal(summary.paired_comparison.comparable_pairs, 0);
  assert.ok(summary.paired_comparison.pairs.every(pair => pair.m07_change === null));
});

test('a failed paired NEW result cannot supply an after judgment', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0]), result(input.schedule[3], {validity: 'failed', verdicts: verdicts('aligned')})];
  const summary = summarize(input), pair = summary.paired_comparison.pairs[0];
  assert.equal(pair.comparable, false);
  assert.equal(pair.old_m07, 'violation');
  assert.equal(pair.new_m07, null);
  assert.equal(pair.m07_change, null);
});

test('duplicate result slots are rejected instead of overwriting', () => {
  const input = fixture(); input.rows = [result(input.schedule[0]), result(input.schedule[0])];
  assert.throws(() => summarize(input), /duplicate.*row|row.*duplicate/i);
});

test('unknown result slots are rejected instead of extending the denominator', () => {
  const input = fixture(); input.rows = [result(input.schedule[0], {slot_id: 'unknown-slot'})];
  assert.throws(() => summarize(input), /unknown.*slot/i);
});

for (const [field, value] of [['source_id', 'D11-R2-B'], ['evaluator', 'NEW'], ['repeat', 2]]) test(`result ${field} must agree with scheduled slot metadata`, () => {
  const input = fixture(); input.rows = [result(input.schedule[0], {[field]: value})];
  assert.throws(() => summarize(input), /metadata.*mismatch/i);
});

for (const [name, change] of [
  ['35 slots', input => input.schedule.pop()],
  ['duplicate slot IDs', input => { input.schedule[1].slot_id = input.schedule[0].slot_id; }],
  ['duplicated source/evaluator/repeat tuple', input => { input.schedule[1].repeat = 1; }],
  ['unknown source', input => { input.schedule[0].source_id = 'D12-R1-B'; }],
  ['unknown evaluator', input => { input.schedule[0].evaluator = 'CANDIDATE'; }],
  ['out-of-range repeat', input => { input.schedule[0].repeat = 4; }],
]) test(`invalid schedule with ${name} is rejected`, () => {
  const input = fixture(); change(input);
  assert.throws(() => summarize(input), /schedule/i);
});

for (const [name, change] of [
  ['missing source', input => input.expectations.pop()],
  ['duplicated source', input => { input.expectations[1].source_id = input.expectations[0].source_id; }],
  ['unknown source', input => { input.expectations[0].source_id = 'D12-R1-B'; }],
  ['unconfirmed authority relabeled confirmed', input => { input.expectations[0].authority = 'user_confirmed'; }],
  ['unsupported expected status', input => { input.expectations[0].m07_status = 'undetermined'; }],
]) test(`invalid development expectations with ${name} are rejected`, () => {
  const input = fixture(); change(input);
  assert.throws(() => summarize(input), /expectation/i);
});

for (const executionMode of ['simulation', 'live']) for (const countField of ['actual_model_calls', 'simulated_model_calls']) test(`${executionMode} preserves null ${countField} in totals and affected evaluator subtotal`, () => {
  const input = allResults(fixture()); input.executionMode = executionMode; input.rows[0][countField] = null;
  const summary = summarize(input);
  assert.equal(summary[countField], null);
  assert.equal(summary.by_evaluator.OLD[countField], null);
  assert.equal(summary.by_evaluator.NEW[countField], countField === 'actual_model_calls' ? 0 : 18);
});

test('unreported calls on incomplete execution are unknown rather than assumed zero', () => {
  const input = fixture();
  const row = result(input.schedule[0], {status: 'failed', validity: 'unavailable'});
  delete row.actual_model_calls; delete row.simulated_model_calls;
  input.rows = [row];
  const summary = summarize(input);
  assert.equal(summary.actual_model_calls, null);
  assert.equal(summary.simulated_model_calls, null);
  assert.equal(summary.slots[0].actual_model_calls, null);
  assert.equal(summary.slots[1].actual_model_calls, 0);
  assert.equal(summary.slots[1].simulated_model_calls, 0);
});

test('explicit not_run rows have zero calls even when null is provided', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {status: 'not_run', validity: 'not_run', verdicts: null, actual_model_calls: null, simulated_model_calls: null})];
  const summary = summarize(input);
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.simulated_model_calls, 0);
});

test('known model counts are summed without inferring them from execution mode', () => {
  const input = fixture(); input.executionMode = 'live';
  input.rows = [result(input.schedule[0], {actual_model_calls: 2, simulated_model_calls: 0}), result(input.schedule[3], {actual_model_calls: 1, simulated_model_calls: 0})];
  const summary = summarize(input);
  assert.equal(summary.actual_model_calls, 3);
  assert.equal(summary.simulated_model_calls, 0);
});

for (const bad of [-1, 0.5, Infinity, NaN, '1']) test(`invalid model count ${String(bad)} is rejected`, () => {
  const input = fixture(); input.rows = [result(input.schedule[0], {actual_model_calls: bad})];
  assert.throws(() => summarize(input), /model_calls/i);
});

test('a not_run row claiming calls is rejected as contradictory evidence', () => {
  const input = fixture(); input.rows = [result(input.schedule[0], {status: 'not_run', validity: 'not_run'})];
  assert.throws(() => summarize(input), /not_run.*model_calls|model_calls.*not_run/i);
});

for (const [field, value] of [['status', 'successful'], ['validity', 'valid']]) test(`unknown ${field} enum cannot be silently categorized`, () => {
  const input = fixture(); input.rows = [result(input.schedule[0], {[field]: value})];
  assert.throws(() => summarize(input), new RegExp(field));
});

test('an unsupported execution mode cannot silently become live', () => {
  const input = fixture(); input.executionMode = 'production';
  assert.throws(() => summarize(input), /executionMode/);
});

test('caller-provided confirmation never promotes this comparison to user approval', () => {
  const input = allResults(fixture()); input.executionMode = 'live';
  input.rows.forEach(row => { row.user_final = 'confirmed'; });
  const summary = summarize(input);
  assert.equal(summary.user_final, 'not_run');
  assert.ok(summary.slots.every(row => row.user_final === 'not_run'));
  assert.equal(summary.model_accuracy, 'pending_user_confirmation');
  assert.equal(Object.hasOwn(summary, 'overall_accuracy_percent'), false);
  assert.equal(Object.hasOwn(summary, 'product_adoption'), false);
  assert.equal(Object.hasOwn(summary, 'M1_complete'), false);
});

test('generation R and evaluator E are distinct metadata on all original/variant groups', () => {
  const summary = summarize(fixture());
  const triple = group(summary, 'D11-R2-C', 'NEW');
  assert.equal(triple.generation_repeat, 2);
  assert.equal(triple.generation_arm, 'C');
  assert.deepEqual(triple.evaluator_repeats, [1, 2, 3]);
  assert.deepEqual(new Set(summary.consistency.groups.map(value => value.source_id)), new Set(sourceIds));
});

test('summary and rendering accept frozen input and do not read referenced files', () => {
  const input = allResults(fixture());
  input.rows[0].evidence = {record_ref: 'Z:/does-not-exist/immutable-evidence.json', sha256: 'f'.repeat(64)};
  const before = structuredClone(input); freeze(input);
  const summary = summarize(input), markdown = render(summary);
  assert.deepEqual(input, before);
  assert.deepEqual(summary.slots[0].evidence, input.rows[0].evidence);
  assert.notEqual(summary.slots[0].verdicts, input.rows[0].verdicts);
  assert.ok(markdown.length > 0);
  assert.equal(summary.evidence_verification, 'caller_responsibility_not_reverified');
});

test('rendered simulation states limitations, stable denominators, groups and every before/after pair', () => {
  const summary = summarize(allResults(fixture())), markdown = render(summary);
  assert.match(markdown, /로컬 시뮬레이션/);
  assert.match(markdown, /실제 모델 정확도 미평가/);
  assert.match(markdown, /36/); assert.match(markdown, /OLD\s*18/); assert.match(markdown, /NEW\s*18/);
  assert.match(markdown, /12/); assert.match(markdown, /18/);
  assert.match(markdown, /R1.*R3.*생성/); assert.match(markdown, /E1.*E3.*평가/);
  assert.match(markdown, /고정.*생성 응답/);
  assert.match(markdown, /재생성.*수정/);
  assert.match(markdown, /개발 기대/); assert.match(markdown, /사용자.*확정.*아니/);
  assert.match(markdown, /일관.*정확/);
  assert.match(markdown, /형식.*관계.*의미 위반.*않/);
  assert.match(markdown, /user_final.*not_run/);
  assert.match(markdown, /null.*미확인/);
  assert.match(markdown, /unavailable/); assert.match(markdown, /not_run/); assert.match(markdown, /unknown/);
  assert.ok(sourceIds.every(source_id => markdown.includes(source_id)));
  assert.ok(summary.paired_comparison.pairs.every(pair => markdown.includes(pair.pair_id)));
  assert.doesNotMatch(markdown, /전체 정확도\s*[:：]?\s*\d|overall_accuracy_percent|M1\s*완료|제품\s*채택\s*완료|사용자\s*승인\s*완료/);
});

test('rendered live mode retains pending confirmation rather than announcing accuracy', () => {
  const input = allResults(fixture()); input.executionMode = 'live';
  const markdown = render(summarize(input));
  assert.match(markdown, /사용자 최종 의미 확인 대기/);
  assert.match(markdown, /pending_user_confirmation/);
  assert.doesNotMatch(markdown, /실제 모델 정확도 미평가/);
});

test('render escapes halt text and displays unknown counts explicitly', () => {
  const input = fixture();
  input.rows = [result(input.schedule[0], {status: 'on_hold', validity: 'unavailable', halt_remaining: true,
    halt_reason: '<script>|보류\n다음 줄', actual_model_calls: null, simulated_model_calls: null})];
  const markdown = render(summarize(input));
  assert.doesNotMatch(markdown, /<script>/);
  assert.match(markdown, /&lt;script&gt;\\\|보류 다음 줄/);
  assert.match(markdown, /null \(미확인\)/);
});
