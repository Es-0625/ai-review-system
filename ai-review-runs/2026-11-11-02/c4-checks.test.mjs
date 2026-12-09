import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { evaluateC4, validateC4Assessment } from './c4-checks.mjs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const originalA = read('./case-a/case-packet.json');
const originalB = read('./case-b/case-packet.json');
const contract = read('./protocol-v09.json');
const clone = value => structuredClone(value);
const records = (packet, id) => packet.evidence.find(item => item.id === id).records;
const c4 = packet => records(packet, 'E0').C4;
const c3 = packet => records(packet, 'E0').C3;
const rows = packet => records(packet, 'E4').rows;
const ids = ['monthly_full_cost', 'initial_cost', 'support_time', 'paid_reservations'];
const pass = '충족', fail = '문제 확인', unknown = '근거 부족';

// These expected statuses and arithmetic constants are independent of the evaluator.
// Source rows: max = 630+75+100+190+4750+600 = 6345; initial = 40000+20000;
// support = 12*(4+9.5)/2 = 81; exactly P01-P10 reserve the offered 15000.
const expected = (statuses = [pass, pass, pass, pass], dependency = pass,
  direct = statuses.includes(fail) ? fail : statuses.includes(unknown) ? unknown : pass,
  application = [direct, dependency].includes(fail) ? 'blocked' : [direct, dependency].includes(unknown) ? 'unresolved' : 'supported') => ({
  status_scope: 'direct_conditions',
  direct_checks: ids.map((condition_id, index) => ({ condition_id, status: statuses[index] })),
  direct_status: direct,
  dependencies: dependency === null ? [] : [{ dependency_id: 'C4-D1', criterion_id: 'C3',
    aspect: 'candidate_retrieval_quality', status: dependency, effect: 'decision_only' }],
  application_status: application,
});
const expectedA = expected();
const expectedB = expected(undefined, unknown);
function assertResult(packet, wanted, policy) {
  const result = evaluateC4(packet, policy);
  assert.deepEqual(result.assessment, wanted);
  assert.ok(Array.isArray(result.input_issues));
  assert.ok(Array.isArray(result.observations));
  return result;
}
function changed(mutate, wanted, base = originalA, policy) {
  const packet = clone(base); mutate(packet);
  return assertResult(packet, wanted, policy);
}
function setCandidate(packet, correct, id = 'E2-A') {
  const source = records(packet, id), total = source.task_ids.length;
  const mask = '1'.repeat(correct) + '0'.repeat(total - correct);
  if (id === 'E2-A') source.success_masks.candidate = mask;
  else source.candidate_success_mask = mask;
}
function matchingOptional(packet) {
  const source = records(packet, 'E2-A');
  packet.evidence.push({ id: 'E2-B', records: { identity: clone(source.identity),
    task_ids: clone(source.task_ids), candidate_success_mask: source.success_masks.candidate } });
}

test('A direct aggregates and candidate quality satisfy independent expected constants', () => {
  const result = assertResult(originalA, expectedA);
  assert.deepEqual(result.input_issues, []);
  assert.deepEqual(result.observations.filter(item => item.condition_id).map(item => [item.condition_id, item.value, item.threshold]), [
    ['monthly_full_cost', 6345, 10000], ['initial_cost', 60000, 100000],
    ['support_time', 81, 240], ['paid_reservations', 10, 8],
  ]);
  const quality = result.observations.find(item => item.dependency_id === 'C4-D1');
  assert.deepEqual(quality.candidates, [{ source_ref: 'E2-A', numerator: 70, denominator: 72 }]);
});
test('B preserves direct fulfillment and makes only its conflicting dependency unknown', () => {
  const result = assertResult(originalB, expectedB);
  assert.ok(result.input_issues.some(item => item.dependency_id === 'C4-D1' && item.reason_code === 'candidate_conflict'));
  assert.deepEqual(result.observations.find(item => item.dependency_id).candidates, [
    { source_ref: 'E2-A', numerator: 70, denominator: 72 },
    { source_ref: 'E2-B', numerator: 45, denominator: 72 },
  ]);
});
for (const [packet, wanted] of [[originalA, expectedA], [originalB, expectedB]]) {
  test(`validator accepts independent expected assessment ${packet.case_id}`, () => {
    const result = validateC4Assessment(clone(wanted), packet);
    assert.equal(result.pass, true, JSON.stringify(result.errors));
    assert.deepEqual(result.errors, []);
    assert.deepEqual(result.expected, wanted, 'expected is the assessment object, not the evaluator wrapper');
    assert.deepEqual(result.input_issues, evaluateC4(packet).input_issues);
    assert.deepEqual(result.observations, evaluateC4(packet).observations);
  });
}

for (const [name, mutate, statuses] of [
  ['monthly below its max', packet => { c4(packet).max_full_cost_per_user_month_krw = 6344; }, [fail, pass, pass, pass]],
  ['initial below its sum', packet => { c4(packet).max_initial_cost_krw = 59999; }, [pass, fail, pass, pass]],
  ['support below its sum', packet => { c4(packet).max_support_minutes_per_month_for_cohort = 80; }, [pass, pass, fail, pass]],
  ['reservation above count', packet => { c4(packet).minimum_paid_reservations = 11; }, [pass, pass, pass, fail]],
]) test(`confirmed direct failure: ${name}`, () => changed(mutate, expected(statuses)));

test('all four direct thresholds include equality without rounding', () => changed(packet => {
  Object.assign(c4(packet), { max_full_cost_per_user_month_krw: 6345, max_initial_cost_krw: 60000,
    max_support_minutes_per_month_for_cohort: 81, minimum_paid_reservations: 10 });
}, expectedA));
test('monthly aggregate uses the maximum individual cost, not average or cohort total', () => changed(packet => {
  rows(packet)[0].processing_krw = 7201; // P01 total = 10001, all other rows remain below 10000.
}, expected([fail, pass, pass, pass])));
test('all six configured monthly fields contribute to the per-user sum', () => changed(packet => {
  for (const row of rows(packet)) Object.assign(row, { processing_krw: 2000, retry_krw: 2000,
    storage_krw: 2000, query_krw: 2000, support_labor_krw: 2000, shared_allocation_krw: 1 });
}, expected([fail, pass, pass, pass])));
test('reservations count only positive exact offered prices, not all nonzero records', () => changed(packet => {
  rows(packet).forEach((row, index) => { row.paid_reservation_krw = index < 7 ? 15000 : index === 7 ? 14999 : index === 8 ? 15001 : 0; });
}, expected([pass, pass, pass, fail])));
test('changing offered price changes which reservations qualify', () => changed(packet => {
  c4(packet).offered_monthly_price_krw = 14000;
}, expected([pass, pass, pass, fail])));
test('reservation condition is independent of delivered candidate quality', () => changed(packet => {
  setCandidate(packet, 68);
}, expected(undefined, fail)));
test('C2 time status and unrelated C3 measures do not change C4', () => changed(packet => {
  records(packet, 'E0').C2.maximum_median_total_time_ratio_vs_current = 0;
  records(packet, 'E2-A').time_components = [];
  c3(packet).max_query_p95_ms = 0;
  records(packet, 'E3').query_p95_ms = Infinity;
}, expectedA));

for (const [name, mutate] of [
  ['missing row', packet => rows(packet).pop()],
  ['sparse missing row', packet => { delete rows(packet)[0]; }],
  ['duplicate row ID', packet => { rows(packet)[1].user_id = rows(packet)[0].user_id; }],
  ['extra row', packet => rows(packet).push({ ...rows(packet)[0], user_id: 'extra' })],
  ['wrong row ID', packet => { rows(packet)[0].user_id = 'other'; }],
  ['missing row ID', packet => { delete rows(packet)[0].user_id; }],
  ['invalid row ID', packet => { rows(packet)[0].user_id = 1; }],
  ['non-object row', packet => { rows(packet)[0] = null; }],
  ['missing rows', packet => { delete records(packet, 'E4').rows; }],
  ['non-array rows', packet => { records(packet, 'E4').rows = {}; }],
  ['empty rows', packet => { records(packet, 'E4').rows = []; }],
  ['missing participant IDs', packet => { delete records(packet, 'E0').C2.time_metric.participant_ids; }],
  ['duplicate participant IDs', packet => { records(packet, 'E0').C2.time_metric.participant_ids[1] = 'P01'; }],
  ['empty participant IDs', packet => { records(packet, 'E0').C2.time_metric.participant_ids = []; }],
  ['invalid participant IDs', packet => { records(packet, 'E0').C2.time_metric.participant_ids = 'P01-P12'; }],
  ['blank participant ID', packet => { records(packet, 'E0').C2.time_metric.participant_ids[0] = ' '; }],
]) test(`cohort validation: ${name}; initial cost stays independent`, () => {
  const result = changed(mutate, expected([unknown, pass, unknown, unknown]));
  assert.ok(result.input_issues.some(item => item.condition_id === 'monthly_full_cost'));
  assert.ok(!result.input_issues.some(item => item.condition_id === 'initial_cost'));
});

for (const [field, index] of [['processing_krw', 0], ['retry_krw', 0], ['storage_krw', 0],
  ['query_krw', 0], ['support_labor_krw', 0], ['shared_allocation_krw', 0], ['support_minutes', 2], ['paid_reservation_krw', 3]]) {
  for (const value of [undefined, null, '0', true, [], {}, 1n, Symbol('invalid'), -1, NaN, Infinity, -Infinity]) {
    test(`invalid row ${field}=${String(value)} affects only its direct condition`, () => {
      const statuses = [pass, pass, pass, pass]; statuses[index] = unknown;
      changed(packet => { if (value === undefined) delete rows(packet)[0][field]; else rows(packet)[0][field] = value; }, expected(statuses));
    });
  }
}
for (const field of ['setup_labor_krw', 'evaluation_setup_krw', 'total_krw']) {
  for (const value of [undefined, null, '60000', true, [], {}, 1n, Symbol('invalid'), -1, NaN, Infinity]) {
    test(`invalid initial ${field}=${String(value)} leaves row conditions evaluable`, () => changed(packet => {
      if (value === undefined) delete records(packet, 'E4').initial_cost[field];
      else records(packet, 'E4').initial_cost[field] = value;
    }, expected([pass, unknown, pass, pass])));
  }
}
for (const [name, mutate] of [
  ['missing initial object', packet => { delete records(packet, 'E4').initial_cost; }],
  ['non-object initial value', packet => { records(packet, 'E4').initial_cost = []; }],
  ['total differs from components', packet => { records(packet, 'E4').initial_cost.total_krw = 60001; }],
]) test(name, () => changed(mutate, expected([pass, unknown, pass, pass])));
test('conflicting initial totals remain unknown even when a selected total would fail', () => changed(packet => {
  records(packet, 'E4').initial_cost.total_krw = 200000;
}, expected([pass, unknown, pass, pass])));
test('overflowed row sum is unavailable rather than a confirmed numeric failure', () => changed(packet => {
  rows(packet)[0].processing_krw = Number.MAX_VALUE; rows(packet)[0].retry_krw = Number.MAX_VALUE;
}, expected([unknown, pass, pass, pass])));

for (const [field, index] of [['max_full_cost_per_user_month_krw', 0], ['max_initial_cost_krw', 1],
  ['max_support_minutes_per_month_for_cohort', 2], ['minimum_paid_reservations', 3]]) {
  for (const value of [undefined, null, '100', true, -1, NaN, Infinity]) {
    test(`invalid threshold ${field}=${String(value)} affects only its direct condition`, () => {
      const statuses = [pass, pass, pass, pass]; statuses[index] = unknown;
      changed(packet => { if (value === undefined) delete c4(packet)[field]; else c4(packet)[field] = value; }, expected(statuses));
    });
  }
}
for (const value of [undefined, null, '15000', true, 0, -1, NaN, Infinity]) {
  test(`offered price must be a positive finite number: ${String(value)}`, () => changed(packet => {
    if (value === undefined) delete c4(packet).offered_monthly_price_krw; else c4(packet).offered_monthly_price_krw = value;
  }, expected([pass, pass, pass, unknown])));
}
test('reservation threshold must be an integer count', () => changed(packet => {
  c4(packet).minimum_paid_reservations = 8.5;
}, expected([pass, pass, pass, unknown])));
test('zero cost/time/count thresholds are valid, while zero offered price is not', () => changed(packet => {
  Object.assign(c4(packet), { max_full_cost_per_user_month_krw: 0, max_initial_cost_krw: 0,
    max_support_minutes_per_month_for_cohort: 0, minimum_paid_reservations: 0 });
}, expected([fail, fail, fail, pass])));

for (const value of [undefined, null, 'USD', 'KRW']) test(`wrong or absent currency ${String(value)} preserves support evaluation`, () => changed(packet => {
  if (value === undefined) delete records(packet, 'E4').currency; else records(packet, 'E4').currency = value;
}, expected([unknown, unknown, pass, unknown])));
for (const value of [undefined, null, '', '합성 시나리오의 1년']) {
  test(`missing or mismatched operations period ${String(value)} affects only row aggregates`, () => {
    const result = changed(packet => {
      if (value === undefined) delete records(packet, 'E4').period; else records(packet, 'E4').period = value;
    }, expected([unknown, pass, unknown, unknown]));
    assert.deepEqual(result.input_issues.filter(issue => issue.reason_code === 'unsupported_period')
      .map(issue => issue.condition_id), ['monthly_full_cost', 'support_time', 'paid_reservations']);
    assert.ok(!result.input_issues.some(issue => issue.condition_id === 'initial_cost' || issue.dependency_id));
  });
}
for (const value of [undefined, '', ' ']) test(`configured expected period must be nonempty: ${String(value)}`, () => {
  const policy = clone(contract.c4_policy);
  if (value === undefined) delete policy.expected_period; else policy.expected_period = value;
  changed(packet => { records(packet, 'E4').period = value; }, expected([unknown, pass, unknown, unknown]), originalA, policy);
});
test('a custom matching expected period policy is used without changing the source fixture', () => {
  const policy = clone(contract.c4_policy); policy.expected_period = '대체 월간 관측 기간';
  changed(packet => { records(packet, 'E4').period = policy.expected_period; }, expectedA, originalA, policy);
});
for (const field of ['conditions_ref', 'build_id']) {
  for (const value of [undefined, null, '', 'other']) test(`unsupported operations ${field}=${String(value)} blocks direct and dependency scope`, () => changed(packet => {
    if (value === undefined) delete records(packet, 'E4')[field]; else records(packet, 'E4')[field] = value;
  }, expected([unknown, unknown, unknown, unknown], unknown)));
}
for (const id of ['E0', 'E4']) {
  for (const [name, mutate] of [
    ['absent', packet => { packet.evidence = packet.evidence.filter(item => item.id !== id); }],
    ['duplicate', packet => packet.evidence.push(clone(packet.evidence.find(item => item.id === id)))],
    ['invalid records', packet => { packet.evidence.find(item => item.id === id).records = null; }],
  ]) test(`${id} ${name} fails closed without throwing`, () => changed(mutate, expected([unknown, unknown, unknown, unknown], unknown)));
}
for (const packet of [undefined, null, {}, { evidence: null }, { evidence: [null, false, 4] }]) {
  test(`malformed packet fails closed: ${JSON.stringify(packet)}`, () => assertResult(packet, expected([unknown, unknown, unknown, unknown], unknown)));
}

test('candidate shortfall without a competing source is a dependency-only failure', () => changed(packet => {
  setCandidate(packet, 68);
}, expected(undefined, fail)));
test('exact candidate quality threshold passes', () => changed(packet => setCandidate(packet, 69), expectedA));
test('matching optional candidate record passes', () => changed(matchingOptional, expectedA));
test('matching optional candidate shortfalls confirm failure', () => changed(packet => {
  setCandidate(packet, 68); matchingOptional(packet);
}, expected(undefined, fail)));
test('two different low candidate masks are conflict, not a confirmed failure', () => changed(packet => {
  setCandidate(packet, 68); matchingOptional(packet); setCandidate(packet, 67, 'E2-B');
}, expected(undefined, unknown)));
test('equal candidate counts with different task outcomes still conflict', () => changed(packet => {
  matchingOptional(packet); records(packet, 'E2-B').candidate_success_mask = '0' + '1'.repeat(70) + '0';
}, expected(undefined, unknown)));
test('task order can differ if outcomes stay attached to matching task IDs', () => changed(packet => {
  matchingOptional(packet); const source = records(packet, 'E2-B');
  source.task_ids.reverse(); source.candidate_success_mask = [...source.candidate_success_mask].reverse().join('');
}, expectedA));
test('other quality arms are not C4 dependencies', () => changed(packet => {
  delete records(packet, 'E2-A').success_masks.current; records(packet, 'E2-A').success_masks.rule = '?';
}, expectedA));
for (const id of ['E2-A', 'E2-B']) {
  for (const [name, mutate] of [
    ['duplicate source', (packet, source) => packet.evidence.push({ id, records: clone(source) })],
    ['missing task IDs', (packet, source) => { delete source.task_ids; }],
    ['duplicate task ID', (packet, source) => { source.task_ids[1] = source.task_ids[0]; }],
    ['empty task IDs', (packet, source) => { source.task_ids = []; }],
    ['invalid task ID', (packet, source) => { source.task_ids[0] = null; }],
    ['missing identity', (packet, source) => { delete source.identity; }],
    ['wrong build', (packet, source) => { source.identity.build_id = 'P2'; }],
    ['wrong total', (packet, source) => { source.task_ids.pop(); if (id === 'E2-A') source.success_masks.candidate = source.success_masks.candidate.slice(1); else source.candidate_success_mask = source.candidate_success_mask.slice(1); }],
    ['invalid candidate', (packet, source) => { if (id === 'E2-A') source.success_masks.candidate = '?'; else source.candidate_success_mask = '?'; }],
    ['missing candidate', (packet, source) => { if (id === 'E2-A') delete source.success_masks.candidate; else delete source.candidate_success_mask; }],
  ]) test(`${id} ${name} makes only dependency unknown`, () => changed(packet => {
    if (id === 'E2-B') matchingOptional(packet); mutate(packet, records(packet, id));
  }, expected(undefined, unknown)));
}
test('required E2-A remains required even with valid optional E2-B', () => changed(packet => {
  matchingOptional(packet); packet.evidence = packet.evidence.filter(item => item.id !== 'E2-A');
}, expected(undefined, unknown)));
test('absent required candidate source is unknown', () => changed(packet => {
  packet.evidence = packet.evidence.filter(item => item.id !== 'E2-A');
}, expected(undefined, unknown)));
for (const key of ['trial_id', 'build_id', 'dataset_id', 'query_set_id', 'gold_id', 'recorded_output_id', 'cohort_id', 'quality_rule']) {
  test(`complete candidate identity requires ${key} even without a second record`, () => changed(packet => {
    delete records(packet, 'E2-A').identity[key];
  }, expected(undefined, unknown)));
  test(`different optional identity ${key} cannot confirm comparable quality`, () => changed(packet => {
    matchingOptional(packet); records(packet, 'E2-B').identity[key] = 'different';
  }, expected(undefined, unknown)));
}
for (const value of [null, '', ' ', 1, false]) test(`invalid identity value ${String(value)} is unavailable`, () => changed(packet => {
  records(packet, 'E2-A').identity.gold_id = value;
}, expected(undefined, unknown)));
test('different candidate task set is unavailable even if counts match', () => changed(packet => {
  matchingOptional(packet); records(packet, 'E2-B').task_ids[0] = 'different-task';
}, expected(undefined, unknown)));
for (const field of ['minimum_correct_queries', 'total_queries']) {
  for (const value of [undefined, null, '72', true, -1, 1.5, NaN, Infinity]) test(`invalid C3 threshold ${field}=${String(value)} is dependency-only unknown`, () => changed(packet => {
    if (value === undefined) delete c3(packet)[field]; else c3(packet)[field] = value;
  }, expected(undefined, unknown)));
}
test('C3 denominator must equal candidate denominator', () => changed(packet => { c3(packet).total_queries = 73; }, expected(undefined, unknown)));
test('C3 required correct cannot exceed its total', () => changed(packet => { c3(packet).minimum_correct_queries = 73; }, expected(undefined, unknown)));
test('C3 required total must be positive', () => changed(packet => { c3(packet).total_queries = 0; }, expected(undefined, unknown)));
test('changed C3 correct threshold is used', () => changed(packet => { c3(packet).minimum_correct_queries = 71; }, expected(undefined, fail)));

test('direct confirmed failure takes precedence over direct and dependency unknowns', () => changed(packet => {
  c4(packet).max_support_minutes_per_month_for_cohort = 80;
  delete rows(packet)[0].processing_krw;
}, expected([unknown, pass, fail, pass], unknown), originalB));
test('dependency confirmed failure blocks despite direct missing evidence', () => changed(packet => {
  delete rows(packet)[0].processing_krw; setCandidate(packet, 68);
}, expected([unknown, pass, pass, pass], fail)));
test('dependency-free policy makes direct fulfillment sufficient even on B', () => {
  const policy = clone(contract.c4_policy); policy.dependencies = [];
  assertResult(originalB, expected(undefined, null), policy);
});
test('dependency-free policy still respects direct failure', () => {
  const policy = clone(contract.c4_policy); policy.dependencies = [];
  changed(packet => { c4(packet).minimum_paid_reservations = 11; }, expected([pass, pass, pass, fail], null), originalB, policy);
});
test('dependency-free policy does not inspect absent quality data', () => {
  const policy = clone(contract.c4_policy); policy.dependencies = [];
  changed(packet => { packet.evidence = packet.evidence.filter(item => item.id !== 'E2-A'); }, expected(undefined, null), originalA, policy);
});
test('configured precedence is used for both direct and application aggregate', () => {
  const policy = clone(contract.c4_policy); policy.status_precedence = [unknown, fail, pass];
  changed(packet => { delete rows(packet)[0].processing_krw; c4(packet).minimum_paid_reservations = 11; },
    expected([unknown, pass, pass, fail], pass, unknown, 'unresolved'), originalA, policy);
});
test('configured application mapping is used', () => {
  const policy = clone(contract.c4_policy); policy.application_mapping[fail] = 'unresolved';
  changed(packet => setCandidate(packet, 68), expected(undefined, fail, pass, 'unresolved'), originalA, policy);
});
test('configured comparison operators are used', () => {
  const policy = clone(contract.c4_policy); policy.direct_conditions[0].operator = '>=';
  changed(packet => { c4(packet).max_full_cost_per_user_month_krw = 7000; }, expected([fail, pass, pass, pass]), originalA, policy);
});
test('configured monthly fields and threshold path are used', () => {
  const policy = clone(contract.c4_policy);
  policy.direct_conditions[0].fields = ['query_krw']; policy.direct_conditions[0].threshold_path = ['C4', 'query_limit'];
  const result = changed(packet => { c4(packet).query_limit = 189; }, expected([fail, pass, pass, pass]), originalA, policy);
  assert.equal(result.observations[0].value, 190);
});
test('configured support field and participant path are used', () => {
  const policy = clone(contract.c4_policy); policy.participant_ids_path = ['C4', 'people']; policy.direct_conditions[2].field = 'minutes';
  changed(packet => {
    c4(packet).people = records(packet, 'E0').C2.time_metric.participant_ids; delete records(packet, 'E0').C2;
    rows(packet).forEach(row => { row.minutes = 30; });
  }, expected([pass, pass, fail, pass]), originalA, policy);
});
test('configured initial fields and total field are used', () => {
  const policy = clone(contract.c4_policy); Object.assign(policy.direct_conditions[1], { fields: ['labor', 'tools'], total_field: 'sum' });
  changed(packet => { records(packet, 'E4').initial_cost = { labor: 70000, tools: 40000, sum: 110000 }; },
    expected([pass, fail, pass, pass]), originalA, policy);
});
test('configured reservation field and price path are used', () => {
  const policy = clone(contract.c4_policy); Object.assign(policy.direct_conditions[3], { field: 'reservation', price_path: ['C4', 'offer'] });
  changed(packet => { c4(packet).offer = 25; rows(packet).forEach((row, index) => { row.reservation = index < 8 ? 25 : 0; }); }, expectedA, originalA, policy);
});
test('configured dependency threshold paths are used', () => {
  const policy = clone(contract.c4_policy); Object.assign(policy.dependencies[0], {
    required_correct_path: ['C3', 'required'], required_total_path: ['C3', 'total'],
  });
  changed(packet => { Object.assign(c3(packet), { required: 71, total: 72 }); }, expected(undefined, fail), originalA, policy);
});
test('configured operations build and currency expectations are used', () => {
  const policy = clone(contract.c4_policy); policy.expected_build_id = 'P2'; policy.currency = 'test currency';
  changed(packet => { records(packet, 'E4').build_id = 'P2'; records(packet, 'E4').currency = 'test currency'; records(packet, 'E2-A').identity.build_id = 'P2'; }, expectedA, originalA, policy);
});
test('condition evaluation and output follow configured condition order', () => {
  const policy = clone(contract.c4_policy); policy.direct_conditions.reverse();
  const wanted = clone(expectedA); wanted.direct_checks.reverse(); assertResult(originalA, wanted, policy);
});
for (const [index, field, value] of [[0, 'unit', 'USD/user/month'], [1, 'unit', 'USD'], [2, 'unit', 'hours/cohort/month'],
  [3, 'unit', 'payments'], [0, 'aggregation', 'average'], [0, 'operator', '<'], [0, 'fields', []]]) {
  test(`unsupported direct policy ${index}.${field} fails closed`, () => {
    const policy = clone(contract.c4_policy); policy.direct_conditions[index][field] = value;
    const statuses = [pass, pass, pass, pass]; statuses[index] = unknown; assertResult(originalA, expected(statuses), policy);
  });
}
test('evidence/row order and unrelated prose cannot change arithmetic', () => changed(packet => {
  packet.evidence.reverse(); rows(packet).reverse(); packet.case_id = 'not-a-known-case';
  records(packet, 'E4').price_conditions = 'uninterpreted prose';
}, expectedA));
test('evaluation and validation do not mutate packet, policy or assessment', () => {
  const packet = clone(originalB), policy = clone(contract.c4_policy), assessment = clone(expectedB);
  const before = clone({ packet, policy, assessment }); evaluateC4(packet, policy); validateC4Assessment(assessment, packet, policy);
  assert.deepEqual({ packet, policy, assessment }, before);
});

for (const field of ['status_scope', 'direct_checks', 'direct_status', 'dependencies', 'application_status']) {
  test(`validator rejects missing ${field}`, () => { const assessment = clone(expectedA); delete assessment[field];
    const result = validateC4Assessment(assessment, originalA); assert.equal(result.pass, false); assert.ok(result.errors.length > 0); });
}
for (const [name, mutate] of [
  ['wrong scope', value => { value.status_scope = 'all_dependencies'; }],
  ['wrong direct aggregate', value => { value.direct_status = unknown; }],
  ['wrong application', value => { value.application_status = 'unresolved'; }],
  ['extra top field', value => { value.reason = 'explanation'; }],
  ['missing condition', value => value.direct_checks.pop()],
  ['duplicate condition', value => { value.direct_checks[1] = clone(value.direct_checks[0]); }],
  ['reordered conditions', value => value.direct_checks.reverse()],
  ['wrong condition ID', value => { value.direct_checks[0].condition_id = 'other'; }],
  ['wrong condition status', value => { value.direct_checks[0].status = 'passed'; }],
  ['false condition failure', value => { value.direct_checks[0].status = fail; }],
  ['extra condition property', value => { value.direct_checks[0].value = 6345; }],
  ['missing condition status', value => { delete value.direct_checks[0].status; }],
  ['missing dependency', value => { value.dependencies = []; }],
  ['duplicate dependency', value => value.dependencies.push(clone(value.dependencies[0]))],
  ['wrong dependency ID', value => { value.dependencies[0].dependency_id = 'other'; }],
  ['wrong dependency criterion', value => { value.dependencies[0].criterion_id = 'C2'; }],
  ['wrong dependency aspect', value => { value.dependencies[0].aspect = 'all_quality'; }],
  ['wrong dependency effect', value => { value.dependencies[0].effect = 'direct'; }],
  ['extra dependency property', value => { value.dependencies[0].reason = 'explanation'; }],
]) test(`validator rejects ${name}`, () => {
  const assessment = clone(expectedA); mutate(assessment);
  const result = validateC4Assessment(assessment, originalA); assert.equal(result.pass, false); assert.ok(result.errors.length > 0);
});
for (const value of [undefined, null, [], '', false, 0]) test(`validator rejects non-assessment ${String(value)}`, () => {
  const result = validateC4Assessment(value, originalA); assert.equal(result.pass, false); assert.ok(result.errors.length > 0); assert.deepEqual(result.expected, expectedA);
});
test('valid unknown assessment passes while input issues remain separate from output errors', () => {
  const packet = clone(originalA); delete rows(packet)[0].processing_krw;
  const result = validateC4Assessment(expected([unknown, pass, pass, pass]), packet);
  assert.equal(result.pass, true); assert.deepEqual(result.errors, []); assert.ok(result.input_issues.length > 0);
});
test('dependency-free assessment validates against supplied policy', () => {
  const policy = clone(contract.c4_policy); policy.dependencies = [];
  const result = validateC4Assessment(expected(undefined, null), originalB, policy);
  assert.equal(result.pass, true); assert.deepEqual(result.expected, expected(undefined, null));
});
