import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { calculateQuality, renderQuality, validateQuality } from './quality-checks.mjs';

const read = relative => JSON.parse(fs.readFileSync(new URL(relative, import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const originalA = read('../2026-11-02-06/round-1/case-a/case-packet.json');
const originalB = read('../2026-11-02-06/round-1/case-b/case-packet.json');
const originalWrongReview = read('../2026-11-02-06/round-2/case-a/outputs/02-C1.json');
const clone = value => structuredClone(value);
const records = (packet, ref = 'E2-A') => packet.evidence.find(item => item.id === ref).records;
const expectedItem = (source_ref, arm, numerator, denominator, display) => ({
  metric_id: 'retrieval_accuracy_v1', population_ref: 'task_ids',
  method: 'count_ones_over_all_tasks', numerator_unit: 'task', denominator_unit: 'task', rate_unit: 'ratio',
  source_ref, arm, status: 'calculated', numerator, denominator, rate: numerator / denominator,
  reason_code: null, reason: null, display,
});
const expectedA = [
  expectedItem('E2-A', 'current', 58, 72, 'E2-A/current: 58/72 tasks; rate=0.805556 ratio'),
  expectedItem('E2-A', 'rule', 64, 72, 'E2-A/rule: 64/72 tasks; rate=0.888889 ratio'),
  expectedItem('E2-A', 'candidate', 70, 72, 'E2-A/candidate: 70/72 tasks; rate=0.972222 ratio'),
];
const expectedB = [...expectedA, expectedItem('E2-B', 'candidate', 45, 72, 'E2-B/candidate: 45/72 tasks; rate=0.625000 ratio')];
const expectedConflict = { source_refs: ['E2-A', 'E2-B'], arm: 'candidate', comparison: 'same_record_different_task_outcomes', status: 'unresolved' };
const validOutput = (which = 'A', phase = 'review') => ({ phase, quality_calculations: clone(which === 'A' ? expectedA : expectedB), quality_conflicts: which === 'A' ? [] : [clone(expectedConflict)] });
function assertRejected(output, packet = originalA, hint) {
  const result = validateQuality(output, packet);
  assert.equal(result.pass, false, hint ?? 'malformed or incorrect output must fail');
  assert.ok(Array.isArray(result.errors) && result.errors.length > 0, 'failure must include output errors');
  return result;
}
function assertUnavailable(packet, reason_code, arm = 'current', source_ref = 'E2-A') {
  const result = calculateQuality(packet);
  const item = result.calculations.find(item => item.source_ref === source_ref && item.arm === arm);
  assert.ok(item, 'required unavailable calculation must be retained');
  assert.equal(item.status, 'not_calculable');
  assert.equal(item.reason_code, reason_code);
  assert.deepEqual([item.numerator, item.denominator, item.rate], [null, null, null]);
  assert.ok(typeof item.reason === 'string' && item.reason.trim().length > 0);
  assert.equal(item.display, `${source_ref}/${arm}: not_calculable (${reason_code})`);
  assert.ok(result.input_issues.some(issue => issue.source_ref === source_ref && issue.arm === arm && issue.reason_code === reason_code));
  const accepted = validateQuality({ phase: 'review', quality_calculations: result.calculations, quality_conflicts: result.conflicts }, packet);
  assert.equal(accepted.pass, true, JSON.stringify(accepted.errors));
  assert.deepEqual(accepted.errors, []);
  assert.deepEqual(accepted.input_issues, result.input_issues, 'source errors are separate from output errors');
  return item;
}

test('read-only A source yields 58/72, 64/72, 70/72 and no optional source', () => {
  assert.deepEqual(calculateQuality(originalA), { calculations: expectedA, conflicts: [], input_issues: [] });
});
test('read-only B preserves four separate calculations and unresolved source conflict', () => {
  assert.deepEqual(calculateQuality(originalB), { calculations: expectedB, conflicts: [expectedConflict], input_issues: [] });
});
for (const phase of ['review', 'synthesize']) {
  test(`${phase} accepts independent expected A calculations`, () => {
    const result = validateQuality(validOutput('A', phase), originalA);
    assert.equal(result.pass, true, JSON.stringify(result.errors));
    assert.deepEqual(result.expected, { calculations: expectedA, conflicts: [] });
  });
  for (const field of ['quality_calculations', 'quality_conflicts']) {
    test(`${phase} requires ${field}`, () => {
      const output = validOutput('A', phase); delete output[field]; assertRejected(output);
    });
  }
}
test('plan does not require quality arrays', () => assert.equal(validateQuality({ phase: 'plan' }, originalA).pass, true));
test('renderer uses the canonical six-decimal ratio display', () => {
  for (const item of expectedB) assert.equal(renderQuality(item), item.display);
});
test('calculation derives values from changed task population rather than known case answers', () => {
  const packet = clone(originalA), source = records(packet);
  source.task_ids = ['third', 'first', 'second'];
  source.success_masks = { current: '101', rule: '000', candidate: '111' };
  assert.deepEqual(calculateQuality(packet).calculations, [
    expectedItem('E2-A', 'current', 2, 3, 'E2-A/current: 2/3 tasks; rate=0.666667 ratio'),
    expectedItem('E2-A', 'rule', 0, 3, 'E2-A/rule: 0/3 tasks; rate=0.000000 ratio'),
    expectedItem('E2-A', 'candidate', 3, 3, 'E2-A/candidate: 3/3 tasks; rate=1.000000 ratio'),
  ]);
});
test('source array order cannot change canonical source/arm order', () => {
  const packet = clone(originalB); packet.evidence.reverse();
  assert.deepEqual(calculateQuality(packet).calculations, expectedB);
  assert.deepEqual(calculateQuality(packet).conflicts, [expectedConflict]);
});
test('calculation and validation do not mutate packets or outputs', () => {
  const packet = clone(originalB), output = validOutput('B');
  const before = clone({ packet, output });
  calculateQuality(packet); validateQuality(output, packet);
  assert.deepEqual({ packet, output }, before);
});

test('actual legacy 2A C1 error is rejected only through explicit new structured projection', () => {
  const wrongFinding = originalWrongReview.findings.find(item => item.statement?.includes('현재 56개'));
  assert.ok(wrongFinding, 'the original legacy finding must remain available unchanged');
  const originalText = JSON.stringify(originalWrongReview);
  const output = validOutput();
  output.conclusion = wrongFinding.statement;
  Object.assign(output.quality_calculations[0], {
    numerator: 56, rate: 56 / 72, display: 'E2-A/current: 56/72 tasks; rate=0.777778 ratio',
  });
  assertRejected(output);
  assert.equal(JSON.stringify(originalWrongReview), originalText);
});
test('correct structure and numbers with wrong rendered display fail', () => {
  const output = validOutput(); output.quality_calculations[0].display = 'E2-A/current: 56/72 tasks; rate=0.777778 ratio';
  assertRejected(output);
});
test('correct display cannot hide internally consistent wrong numerator and rate', () => {
  const output = validOutput(); output.quality_calculations[0].numerator = 56; output.quality_calculations[0].rate = 56 / 72;
  assertRejected(output);
});
for (const [field, values] of Object.entries({
  numerator: [57, 58.5, -1, null, '58', NaN, Infinity],
  denominator: [71, 72.5, 0, -1, null, '72', NaN, Infinity],
  rate: [0, 0.805556, -0.1, 1.1, null, '0.8055555555555556', NaN, Infinity],
  metric_id: ['wrong'], population_ref: ['successful_tasks'], method: ['mean_of_participant_rates'],
  numerator_unit: ['percent'], denominator_unit: ['user'], rate_unit: ['percent'],
  source_ref: ['E2-Z', '', null], arm: ['other', 'CURRENT', null], status: ['unknown', null],
  reason_code: ['missing_mask'], reason: ['unneeded explanation'], display: ['', null, '58/72'],
})) {
  for (const value of values) test(`reject incorrect ${field}=${String(value)}`, () => {
    const output = validOutput(); output.quality_calculations[0][field] = value; assertRejected(output);
  });
}
test('rate accepts absolute error inside 1e-9 tolerance while display remains source-derived', () => {
  const output = validOutput(); output.quality_calculations[0].rate += 0.5e-9;
  assert.equal(validateQuality(output, originalA).pass, true);
});
test('rate rejects absolute error outside 1e-9 tolerance', () => {
  const output = validOutput(); output.quality_calculations[0].rate += 2e-9; assertRejected(output);
});
for (const field of Object.keys(expectedA[0])) test(`calculation missing ${field} fails standalone`, () => {
  const output = validOutput(); delete output.quality_calculations[0][field]; assertRejected(output);
});
test('unexpected calculation fields fail standalone', () => {
  const output = validOutput(); output.quality_calculations[0].unrelated = true; assertRejected(output);
});
test('missing entry fails', () => { const output = validOutput(); output.quality_calculations.splice(1, 1); assertRejected(output); });
test('duplicate entry fails even when all required entries exist', () => {
  const output = validOutput(); output.quality_calculations.push(clone(output.quality_calculations[0])); assertRejected(output);
});
test('duplicate replaces another entry and fails', () => {
  const output = validOutput(); output.quality_calculations[1] = clone(output.quality_calculations[0]); assertRejected(output);
});
test('reordered output entries fail canonical-order contract', () => { const output = validOutput(); output.quality_calculations.reverse(); assertRejected(output); });
test('optional source absent from packet cannot be fabricated in output', () => {
  const output = validOutput(); output.quality_calculations.push(clone(expectedB[3])); assertRejected(output);
});
test('false not_calculable claim cannot hide an available calculation', () => {
  const output = validOutput(); Object.assign(output.quality_calculations[0], {
    status: 'not_calculable', numerator: null, denominator: null, rate: null,
    reason_code: 'missing_mask', reason: 'Pretended missing mask', display: 'E2-A/current: not_calculable (missing_mask)',
  }); assertRejected(output);
});

test('missing required source retains all three unavailable arms', () => {
  const packet = clone(originalA); packet.evidence = packet.evidence.filter(item => item.id !== 'E2-A');
  for (const arm of ['current', 'rule', 'candidate']) assertUnavailable(packet, 'missing_source', arm);
  assert.equal(calculateQuality(packet).calculations.length, 3);
});
test('duplicate source is ambiguous even when the records agree', () => {
  const packet = clone(originalA); packet.evidence.push(clone(packet.evidence.find(item => item.id === 'E2-A')));
  assertUnavailable(packet, 'ambiguous_source');
});
test('duplicate optional source is present and ambiguous, never silently skipped', () => {
  const packet = clone(originalB); packet.evidence.push(clone(packet.evidence.find(item => item.id === 'E2-B')));
  assertUnavailable(packet, 'ambiguous_source', 'candidate', 'E2-B');
  assert.equal(calculateQuality(packet).calculations.length, 4);
  assert.deepEqual(calculateQuality(packet).conflicts, []);
});
for (const [name, mutate, reason] of [
  ['absent task_ids', s => { delete s.task_ids; }, 'missing_task_ids'],
  ['null task_ids', s => { s.task_ids = null; }, 'invalid_task_ids'],
  ['string task_ids', s => { s.task_ids = 'Q1'; }, 'invalid_task_ids'],
  ['object task_ids', s => { s.task_ids = {}; }, 'invalid_task_ids'],
  ['empty task_ids', s => { s.task_ids = []; }, 'empty_task_ids'],
  ['duplicate task_ids', s => { s.task_ids[1] = s.task_ids[0]; }, 'duplicate_task_ids'],
  ['blank ID', s => { s.task_ids[0] = '  '; }, 'invalid_task_ids'],
  ['empty ID', s => { s.task_ids[0] = ''; }, 'invalid_task_ids'],
  ['numeric ID', s => { s.task_ids[0] = 17; }, 'invalid_task_ids'],
  ['null ID', s => { s.task_ids[0] = null; }, 'invalid_task_ids'],
  ['missing mask container', s => { delete s.success_masks; }, 'missing_mask'],
  ['missing mask', s => { delete s.success_masks.current; }, 'missing_mask'],
  ['null mask', s => { s.success_masks.current = null; }, 'invalid_mask'],
  ['numeric mask', s => { s.success_masks.current = 101; }, 'invalid_mask'],
  ['array mask', s => { s.success_masks.current = [1, 0, 1]; }, 'invalid_mask'],
  ['non-binary mask', s => { s.success_masks.current = '11X'; }, 'invalid_mask'],
  ['whitespace mask', s => { s.success_masks.current = '1'.repeat(71) + ' '; }, 'invalid_mask'],
  ['short mask', s => { s.success_masks.current = '10'; }, 'mask_length_mismatch'],
  ['long mask', s => { s.success_masks.current += '1'; }, 'mask_length_mismatch'],
  ['empty mask', s => { s.success_masks.current = ''; }, 'mask_length_mismatch'],
]) test(`source ${name} produces ${reason}`, () => {
  const packet = clone(originalA); mutate(records(packet)); assertUnavailable(packet, reason);
});
test('one invalid arm does not discard other valid arms', () => {
  const packet = clone(originalA); delete records(packet).success_masks.current;
  assertUnavailable(packet, 'missing_mask');
  assert.deepEqual(calculateQuality(packet).calculations.slice(1), expectedA.slice(1));
});
test('sparse task_ids array is an invalid population and never throws', () => {
  const packet = clone(originalA), source = records(packet);
  source.task_ids = Array(1); source.success_masks = { current: '1', rule: '1', candidate: '1' };
  assert.doesNotThrow(() => calculateQuality(packet));
  assertUnavailable(packet, 'invalid_task_ids');
});
test('missing records object safely produces missing_task_ids', () => {
  const packet = clone(originalA); delete packet.evidence.find(item => item.id === 'E2-A').records;
  assertUnavailable(packet, 'missing_task_ids');
});
for (const packet of [null, undefined, 4, [], {}, { evidence: null }, { evidence: {} }, { evidence: [null, 3, {}] }]) {
  test(`malformed packet safely records missing source: ${JSON.stringify(packet)}`, () => assertUnavailable(packet, 'missing_source'));
}
test('reason precedence: duplicate source wins over malformed record', () => {
  const packet = clone(originalA), source = packet.evidence.find(item => item.id === 'E2-A');
  source.records = {}; packet.evidence.push(clone(source)); assertUnavailable(packet, 'ambiguous_source');
});
test('reason precedence: absent task_ids wins over missing mask', () => {
  const packet = clone(originalA), source = records(packet); delete source.task_ids; delete source.success_masks; assertUnavailable(packet, 'missing_task_ids');
});
test('reason precedence: task_ids type wins over missing mask', () => {
  const packet = clone(originalA), source = records(packet); source.task_ids = {}; delete source.success_masks; assertUnavailable(packet, 'invalid_task_ids');
});
test('reason precedence: empty task_ids wins over mask mismatch', () => {
  const packet = clone(originalA); records(packet).task_ids = []; assertUnavailable(packet, 'empty_task_ids');
});
test('reason precedence: duplicate task IDs win over invalid ID and invalid mask', () => {
  const packet = clone(originalA), source = records(packet); source.task_ids = ['', '']; source.success_masks.current = 'X'; assertUnavailable(packet, 'duplicate_task_ids');
});
test('reason precedence: invalid ID wins over invalid mask', () => {
  const packet = clone(originalA), source = records(packet); source.task_ids[0] = ''; source.success_masks.current = 'X'; assertUnavailable(packet, 'invalid_task_ids');
});
test('reason precedence: nonbinary mask wins over length mismatch', () => {
  const packet = clone(originalA); records(packet).success_masks.current = 'X'; assertUnavailable(packet, 'invalid_mask');
});
test('unavailable reason can be explanatory prose rather than byte-identical generated text', () => {
  const packet = clone(originalA); delete records(packet).success_masks.current;
  const computed = calculateQuality(packet);
  assert.equal(computed.calculations.length, 3);
  computed.calculations[0].reason = '원문의 현재 방식 성공 마스크가 제공되지 않았다.';
  assert.equal(validateQuality({ phase: 'review', quality_calculations: computed.calculations, quality_conflicts: [] }, packet).pass, true);
});
for (const [field, value] of [['numerator', 0], ['denominator', 72], ['rate', 0], ['reason', ' '], ['reason', null], ['reason_code', 'invalid_mask'], ['display', 'not available']]) {
  test(`unavailable output rejects wrong ${field}=${String(value)}`, () => {
    const packet = clone(originalA); delete records(packet).success_masks.current;
    const computed = calculateQuality(packet); assert.equal(computed.calculations.length, 3);
    computed.calculations[0][field] = value;
    assertRejected({ phase: 'review', quality_calculations: computed.calculations, quality_conflicts: [] }, packet);
  });
}
test('unavailable renderer matches canonical display', () => {
  assert.equal(renderQuality({ source_ref: 'E2-A', arm: 'current', status: 'not_calculable', numerator: null, denominator: null, rate: null, reason_code: 'missing_mask', reason: 'Missing input' }), 'E2-A/current: not_calculable (missing_mask)');
});

test('B valid conflict output passes without selecting one source', () => {
  const result = validateQuality(validOutput('B'), originalB); assert.equal(result.pass, true, JSON.stringify(result.errors));
});
test('same counts but different per-task outcomes still conflict', () => {
  const packet = clone(originalB), a = records(packet), b = records(packet, 'E2-B');
  b.candidate_success_mask = '0' + a.success_masks.candidate.slice(1, -1) + '1';
  const result = calculateQuality(packet);
  assert.equal(result.calculations[2]?.numerator, 70); assert.equal(result.calculations[3]?.numerator, 70);
  assert.deepEqual(result.conflicts, [expectedConflict]);
});
test('different task order with identical per-task outcomes is not a conflict', () => {
  const packet = clone(originalB), a = records(packet), b = records(packet, 'E2-B');
  b.task_ids.reverse(); b.candidate_success_mask = [...a.success_masks.candidate].reverse().join('');
  assert.deepEqual(calculateQuality(packet).conflicts, []);
});
for (const key of ['trial_id', 'build_id', 'dataset_id', 'query_set_id', 'gold_id', 'recorded_output_id', 'cohort_id', 'quality_rule']) {
  test(`different identity ${key} is not a same-record conflict`, () => {
    const packet = clone(originalB); records(packet, 'E2-B').identity[key] += '-different'; assert.deepEqual(calculateQuality(packet).conflicts, []);
  });
  test(`missing identity ${key} is insufficient to infer same-record conflict`, () => {
    const packet = clone(originalB); delete records(packet, 'E2-B').identity[key]; assert.deepEqual(calculateQuality(packet).conflicts, []);
  });
}
for (const value of [null, '', ' ', {}, []]) test(`incomplete identity value ${JSON.stringify(value)} cannot establish conflict`, () => {
  const packet = clone(originalB); records(packet, 'E2-B').identity.trial_id = value;
  assert.deepEqual(calculateQuality(packet).conflicts, []);
});
test('same identity with a different task set is not automatically a conflict', () => {
  const packet = clone(originalB); records(packet, 'E2-B').task_ids[0] = 'new-task'; assert.deepEqual(calculateQuality(packet).conflicts, []);
});
test('invalid mask does not create an inferred conflict', () => {
  const packet = clone(originalB); records(packet, 'E2-B').candidate_success_mask = 'X';
  assertUnavailable(packet, 'invalid_mask', 'candidate', 'E2-B'); assert.deepEqual(calculateQuality(packet).conflicts, []);
});
for (const mutate of [
  output => { output.quality_conflicts = []; },
  output => { output.quality_conflicts.push(clone(expectedConflict)); },
  output => { output.quality_conflicts[0].source_refs.reverse(); },
  output => { output.quality_conflicts[0].source_refs = ['E2-A', 'E2-A']; },
  output => { output.quality_conflicts[0].source_refs[1] = 'E2-Z'; },
  output => { output.quality_conflicts[0].arm = 'current'; },
  output => { output.quality_conflicts[0].status = 'resolved'; },
  output => { output.quality_conflicts[0].comparison = 'different_counts'; },
  output => { delete output.quality_conflicts[0].status; },
  output => { output.quality_conflicts[0].extra = 'not allowed'; },
  output => { output.quality_conflicts[0] = null; },
]) test(`wrong, missing or duplicate conflict fails: ${String(mutate)}`, () => {
  const output = validOutput('B'); mutate(output); assertRejected(output, originalB);
});
test('a fabricated conflict is rejected when the sources are not comparable', () => {
  const packet = clone(originalB); records(packet, 'E2-B').identity.build_id = 'P2'; assertRejected(validOutput('B'), packet);
});

test('markers resolve through arbitrary nested prose fields and arrays', () => {
  const output = validOutput('B');
  output.conclusion = '[quality:E2-A/current] [quality:E2-B/candidate]';
  output.extensions = { nested: [{ anything: '근거: [quality:E2-A/rule].' }, '[quality:E2-A/candidate]'] };
  assert.equal(validateQuality(output, originalB).pass, true);
});
for (const marker of [
  '[quality:E2-Z/current]', '[quality:E2-A/other]', '[quality:E2-B/candidate]',
  '[quality:]', '[quality:E2-A]', '[quality:E2-A/current', '[quality E2-A/current]',
  '[quality:E2-A/current/extra]', '[quality:E2-A/current ]', '[Quality:E2-A/current]', '[quality]',
]) test(`unknown or malformed marker fails: ${marker}`, () => {
  const output = validOutput(); output.extensions = { deeply: [{ arbitrary: marker }] }; assertRejected(output);
});
test('nested quality_calculations-named prose field is not exempt from marker validation', () => {
  const output = validOutput(); output.extensions = { quality_calculations: '[quality:E2-Z/current]' }; assertRejected(output);
});
test('spaced opening of an attempted quality marker is malformed', () => {
  const output = validOutput(); output.conclusion = '[ quality:E2-A/current]'; assertRejected(output);
});
test('markers inside the root quality_calculations collection are not narrative-scanned', () => {
  const packet = clone(originalA); delete records(packet).success_masks.current;
  const computed = calculateQuality(packet); assert.equal(computed.calculations.length, 3);
  computed.calculations[0].reason = '입력 설명에 [quality:invalid] 문자가 들어 있음';
  assert.equal(validateQuality({ phase: 'review', quality_calculations: computed.calculations, quality_conflicts: [] }, packet).pass, true);
});
test('a marker cannot be satisfied by an unknown fabricated calculation', () => {
  const output = validOutput(); output.quality_calculations[0].source_ref = 'E2-Z'; output.conclusion = '[quality:E2-Z/current]'; assertRejected(output);
});
test('unmarked incorrect prose is explicitly outside automatic numeric validation', () => {
  const output = validOutput();
  output.conclusion = originalWrongReview.findings.find(item => item.statement?.includes('현재 56개')).statement;
  assert.equal(validateQuality(output, originalA).pass, true, 'no claim of detecting arbitrary natural-language numeric errors');
});
test('unmarked prose beside a valid marker still requires separate semantic review', () => {
  const output = validOutput(); output.conclusion = '[quality:E2-A/current] 현재 정답 56/72, 정답률 77.78%라고 잘못 덧붙인 문장.';
  assert.equal(validateQuality(output, originalA).pass, true);
});
for (const output of [null, undefined, 4, [], {}, { phase: 'unknown' }, { phase: null }]) {
  test(`malformed output safely fails standalone: ${JSON.stringify(output)}`, () => assertRejected(output));
}
for (const field of ['quality_calculations', 'quality_conflicts']) for (const value of [null, {}, 'wrong', 5]) {
  test(`${field} must be an array, not ${JSON.stringify(value)}`, () => {
    const output = validOutput(); output[field] = value; assertRejected(output);
  });
}
for (const value of [null, [], 'wrong', 5]) test(`calculation entry rejects ${JSON.stringify(value)}`, () => {
  const output = validOutput(); output.quality_calculations[0] = value; assertRejected(output);
});
test('cyclic malformed output terminates and fails safely', () => {
  const output = validOutput(); output.extensions = { cycle: output }; assertRejected(output);
});
for (const value of [null, {}, { ...expectedA[0], rate: NaN }, { ...expectedA[0], numerator: 1.2 }, { ...expectedA[0], denominator: 0 }]) {
  test(`renderer explicitly rejects invalid input ${JSON.stringify(value)}`, () => assert.throws(() => renderQuality(value), TypeError));
}
