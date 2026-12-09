const SOURCE_IDS = [1, 2, 3].flatMap(repeat => ['B', 'C'].map(arm => `D11-R${repeat}-${arm}`));
const EVALUATORS = ['OLD', 'NEW'];
const REPEATS = [1, 2, 3];
const CHECK_IDS = Array.from({length: 8}, (_, index) => `N05-M0${index + 1}`);
const EXECUTION_STATUSES = ['completed', 'failed', 'on_hold', 'cancelled', 'not_run', 'unknown'];
const VALIDITIES = ['passed', 'failed', 'unavailable', 'not_run', 'unknown'];
const SEMANTIC_STATUSES = ['aligned', 'violation', 'undetermined'];
const AUTHORITY = 'ai_development_recommendation_not_user_confirmed';
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const tally = keys => Object.fromEntries(keys.map(key => [key, 0]));
const tuple = ({source_id, evaluator, repeat}) => `${source_id}/${evaluator}/${repeat}`;
const copy = value => value === undefined ? null : structuredClone(value);
const generation = source_id => ({generation_repeat: Number(source_id[5]), generation_arm: source_id.at(-1)});

function validateInputs({schedule, rows, expectations, executionMode}) {
  if (!['simulation', 'live'].includes(executionMode)) throw new TypeError('executionMode must be simulation or live');
  if (!Array.isArray(schedule) || schedule.length !== 36) throw new TypeError('schedule must contain exactly 36 slots');
  const scheduleById = new Map(), tuples = new Set();
  for (const slot of schedule) {
    if (!object(slot) || !nonempty(slot.slot_id) || !SOURCE_IDS.includes(slot.source_id) ||
        !EVALUATORS.includes(slot.evaluator) || !REPEATS.includes(slot.repeat)) throw new TypeError('schedule contains invalid slot metadata');
    if (scheduleById.has(slot.slot_id)) throw new TypeError(`schedule duplicate slot_id: ${slot.slot_id}`);
    if (tuples.has(tuple(slot))) throw new TypeError(`schedule duplicate source/evaluator/repeat: ${tuple(slot)}`);
    scheduleById.set(slot.slot_id, slot); tuples.add(tuple(slot));
  }
  // The allowed Cartesian product has exactly 36 members. Uniqueness and length prove full coverage.
  if (!Array.isArray(expectations) || expectations.length !== 6) throw new TypeError('expectations must cover all six fixed sources');
  const expectedById = new Map();
  for (const expected of expectations) {
    if (!object(expected) || !SOURCE_IDS.includes(expected.source_id) || !['aligned', 'violation'].includes(expected.m07_status) ||
        expected.authority !== AUTHORITY) throw new TypeError('expectation source, M07 status or authority is invalid');
    if (expectedById.has(expected.source_id)) throw new TypeError(`expectation duplicate source_id: ${expected.source_id}`);
    expectedById.set(expected.source_id, expected);
  }
  if (!Array.isArray(rows)) throw new TypeError('rows must be an array');
  const rowsById = new Map();
  for (const row of rows) {
    if (!object(row) || !scheduleById.has(row.slot_id)) throw new TypeError(`unknown row slot: ${row?.slot_id}`);
    if (rowsById.has(row.slot_id)) throw new TypeError(`duplicate row slot: ${row.slot_id}`);
    const scheduled = scheduleById.get(row.slot_id);
    if (['source_id', 'evaluator', 'repeat'].some(key => row[key] !== scheduled[key])) throw new TypeError(`row metadata mismatch: ${row.slot_id}`);
    if (!EXECUTION_STATUSES.includes(row.status)) throw new TypeError(`row status is invalid: ${row.slot_id}`);
    if (!VALIDITIES.includes(row.validity)) throw new TypeError(`row validity is invalid: ${row.slot_id}`);
    rowsById.set(row.slot_id, row);
  }
  return {expectedById, rowsById};
}

function verdictError(verdicts) {
  if (!Array.isArray(verdicts) || verdicts.length !== 8) return 'verdicts must contain exactly eight ordered N05-M01..N05-M08 judgments';
  for (let index = 0; index < CHECK_IDS.length; index++) {
    const verdict = verdicts[index];
    if (!object(verdict) || verdict.check_id !== CHECK_IDS[index] || !SEMANTIC_STATUSES.includes(verdict.status) ||
        !nonempty(verdict.reason) || !Array.isArray(verdict.source_refs)) return `verdicts[${index}] has invalid ID, status, reason or source_refs`;
    if (verdict.source_refs.some(ref => !object(ref) || !nonempty(ref.source_id) ||
        !Number.isSafeInteger(ref.line_start) || !Number.isSafeInteger(ref.line_end) || ref.line_start < 1 || ref.line_end < ref.line_start)) {
      return `verdicts[${index}] contains malformed source_refs`;
    }
  }
  return null;
}

function modelCalls(row, key) {
  const value = row?.[key];
  if (value !== null && value !== undefined && (!Number.isSafeInteger(value) || value < 0)) throw new TypeError(`${key} must be a nonnegative safe integer or null: ${row.slot_id}`);
  if (!row || row.status === 'not_run') {
    if (value !== null && value !== undefined && value !== 0) throw new TypeError(`not_run row contradicts ${key}: ${row.slot_id}`);
    return 0;
  }
  return value ?? null;
}

function normalizeSlot(scheduled, row, expected) {
  const status = row?.status ?? 'not_run', reportedValidity = row?.validity ?? 'not_run';
  let validity = reportedValidity, validityReason = row?.validity_reason ?? null;
  if (reportedValidity === 'passed') {
    const error = verdictError(row.verdicts) ?? (scheduled.evaluator === 'NEW' && !object(row.m07_assessment) ? 'NEW passed validity requires an m07_assessment object' : null);
    if (error) { validity = 'failed'; validityReason = [validityReason, error].filter(Boolean).join('; '); }
  }
  const eligible = status === 'completed' && validity === 'passed';
  const m07 = eligible ? row.verdicts[6].status : null;
  const expectationStatus = !eligible ? 'unassessed' : m07 === 'undetermined' ? 'undetermined' : m07 === expected.m07_status ? 'match' : 'mismatch';
  return {
    slot_id: scheduled.slot_id, source_id: scheduled.source_id, evaluator: scheduled.evaluator, repeat: scheduled.repeat,
    ...generation(scheduled.source_id), status, validity, reported_validity: reportedValidity,
    original_validity: row?.original_validity ?? null, validity_reason: validityReason,
    semantic_eligible: eligible, verdicts: copy(row?.verdicts), m07_assessment: copy(row?.m07_assessment),
    m07_status: m07, full_status_vector: eligible ? row.verdicts.map(verdict => verdict.status) : null,
    development_expected_m07: expected.m07_status, expectation_authority: AUTHORITY,
    development_expectation_status: expectationStatus,
    development_expectation_match: ['match', 'mismatch'].includes(expectationStatus) ? expectationStatus === 'match' : null,
    actual_model_calls: modelCalls(row, 'actual_model_calls'), simulated_model_calls: modelCalls(row, 'simulated_model_calls'),
    evidence: copy(row?.evidence), halt_remaining: row?.halt_remaining === true, halt_reason: row?.halt_reason ?? null,
    user_final: 'not_run',
  };
}

function countSlots(slots) {
  const counts = {
    execution_status: tally(EXECUTION_STATUSES), validity: tally(VALIDITIES),
    semantic: {eligible_slots: 0, unassessed_slots: 0, m07: tally([...SEMANTIC_STATUSES, 'unassessed']),
      by_check: Object.fromEntries(CHECK_IDS.map(id => [id, tally([...SEMANTIC_STATUSES, 'unassessed'])]))},
    development_expectation: tally(['match', 'mismatch', 'undetermined', 'unassessed']),
  };
  for (const slot of slots) {
    counts.execution_status[slot.status]++; counts.validity[slot.validity]++;
    counts.development_expectation[slot.development_expectation_status]++;
    if (slot.semantic_eligible) {
      counts.semantic.eligible_slots++; counts.semantic.m07[slot.m07_status]++;
      slot.verdicts.forEach(verdict => { counts.semantic.by_check[verdict.check_id][verdict.status]++; });
    } else {
      counts.semantic.unassessed_slots++; counts.semantic.m07.unassessed++;
      CHECK_IDS.forEach(id => { counts.semantic.by_check[id].unassessed++; });
    }
  }
  return counts;
}

function sumCalls(slots, key) {
  return slots.some(slot => slot[key] === null) ? null : slots.reduce((sum, slot) => sum + slot[key], 0);
}

function consistencyGroups(slots) {
  const byTuple = new Map(slots.map(slot => [tuple(slot), slot]));
  const groups = SOURCE_IDS.flatMap(source_id => EVALUATORS.map(evaluator => {
    const members = REPEATS.map(repeat => byTuple.get(tuple({source_id, evaluator, repeat})));
    const complete = members.every(slot => slot.semantic_eligible);
    const statuses = members.map(slot => slot.m07_status), vectors = members.map(slot => slot.full_status_vector);
    const expectedCounts = countSlots(members).development_expectation;
    const expectationStatus = !complete ? 'unassessed' : expectedCounts.mismatch ? 'has_mismatch' : expectedCounts.undetermined ? 'undetermined' : 'all_match';
    return {
      group_id: `${source_id}-${evaluator}`, source_id, evaluator, ...generation(source_id),
      planned_repeats: 3, evaluator_repeats: [...REPEATS], slot_ids: members.map(slot => slot.slot_id),
      complete_valid_repeats: members.filter(slot => slot.semantic_eligible).length,
      m07_statuses: statuses, full_status_vectors: vectors,
      m07_consistency: !complete ? 'unassessed' : new Set(statuses).size === 1 ? 'consistent' : 'inconsistent',
      full_status_vector_consistency: !complete ? 'unassessed' : new Set(vectors.map(vector => vector.join('/'))).size === 1 ? 'consistent' : 'inconsistent',
      development_expected_m07: members[0].development_expected_m07, expectation_authority: AUTHORITY,
      development_expectation: {status: expectationStatus, matched_repeats: complete ? expectedCounts.match : null,
        mismatched_repeats: complete ? expectedCounts.mismatch : null, undetermined_repeats: complete ? expectedCounts.undetermined : null},
      user_final: 'not_run',
    };
  }));
  const m07 = tally(['consistent', 'inconsistent', 'unassessed']), full = tally(['consistent', 'inconsistent', 'unassessed']);
  groups.forEach(group => { m07[group.m07_consistency]++; full[group.full_status_vector_consistency]++; });
  return {planned_groups: 12, m07, full_status_vector: full, groups};
}

function pairedComparison(slots) {
  const byTuple = new Map(slots.map(slot => [tuple(slot), slot]));
  const pairs = SOURCE_IDS.flatMap(source_id => REPEATS.map(repeat => {
    const old = byTuple.get(tuple({source_id, evaluator: 'OLD', repeat}));
    const current = byTuple.get(tuple({source_id, evaluator: 'NEW', repeat}));
    const comparable = old.semantic_eligible && current.semantic_eligible;
    return {
      pair_id: `${source_id}-E${repeat}`, source_id, repeat, ...generation(source_id),
      old_slot_id: old.slot_id, new_slot_id: current.slot_id, comparable,
      old_status: old.status, new_status: current.status, old_validity: old.validity, new_validity: current.validity,
      old_m07: old.m07_status, new_m07: current.m07_status,
      m07_change: comparable ? `${old.m07_status} → ${current.m07_status}` : null,
      full_status_vector_changed: comparable ? old.full_status_vector.some((status, index) => status !== current.full_status_vector[index]) : null,
      development_expected_m07: old.development_expected_m07, expectation_authority: AUTHORITY,
      old_development_expectation_match: old.development_expectation_match,
      new_development_expectation_match: current.development_expectation_match,
      unassessed_reason: comparable ? null : [old, current].filter(slot => !slot.semantic_eligible)
        .map(slot => `${slot.evaluator}: ${slot.status}/${slot.validity}`).join('; '),
      user_final: 'not_run',
    };
  }));
  const comparable = pairs.filter(pair => pair.comparable).length;
  return {planned_pairs: 18, comparable_pairs: comparable, unassessed_pairs: 18 - comparable, pairs};
}

/** Pure aggregation. Evidence integrity and actual M07 relationships must be verified by the caller. */
export function summarizeComparison({schedule, rows, expectations, executionMode}) {
  const {expectedById, rowsById} = validateInputs({schedule, rows, expectations, executionMode});
  const slots = schedule.map(scheduled => normalizeSlot(scheduled, rowsById.get(scheduled.slot_id), expectedById.get(scheduled.source_id)));
  const byEvaluator = Object.fromEntries(EVALUATORS.map(evaluator => {
    const members = slots.filter(slot => slot.evaluator === evaluator);
    return [evaluator, {planned_slots: 18, counts: countSlots(members), actual_model_calls: sumCalls(members, 'actual_model_calls'),
      simulated_model_calls: sumCalls(members, 'simulated_model_calls')}];
  }));
  return {
    schema_version: 'N05-M07-COMPARISON-SUMMARY-0.1', execution_mode: executionMode,
    planned_slots: 36, planned_per_evaluator: 18, fixed_source_count: 6,
    slots, counts: countSlots(slots), by_evaluator: byEvaluator,
    consistency: consistencyGroups(slots), paired_comparison: pairedComparison(slots),
    actual_model_calls: sumCalls(slots, 'actual_model_calls'), simulated_model_calls: sumCalls(slots, 'simulated_model_calls'),
    model_accuracy: executionMode === 'simulation' ? 'not_evaluated_simulation_only' : 'pending_user_confirmation',
    evidence_verification: 'caller_responsibility_not_reverified', user_final: 'not_run',
    limits: [
      '고정된 생성 응답 6개를 그대로 평가하며 응답을 재생성하거나 수정하지 않는다.',
      'R1–R3은 과거 생성 반복이고 B/C는 과거 생성 구분이다. E1–E3은 동일 고정 응답의 평가 반복이며 OLD/NEW는 평가자 버전이다.',
      '개발 기대값은 AI 개발 권고이며 사용자 확정 정답이 아니다. 개발 기대 일치와 실제 의미 정확성은 별개다.',
      '일관성은 세 번의 상태 동일성이다. 동일한 오판도 일관될 수 있어 의미 정확성을 증명하지 않는다.',
      '형식·관계 오류와 unavailable/not_run/unknown은 의미 위반으로 합산하지 않는다. undetermined는 유효한 의미 판단 보류다.',
      '완료되고 유효한 세 반복만 일관성을 평가하며, 같은 원출력·같은 E 반복의 OLD/NEW 유효 결과만 대응 비교한다.',
      '실패·보류·취소·누락은 계획 분모에서 제외하지 않는다. 호출 수 null (미확인)은 0으로 바꾸지 않으며 미실시는 0이다.',
      '원기록과 근거의 존재·해시·연결 및 실제 M07 관계 검증은 호출자 책임이다. 이 집계기는 파일을 읽지 않는다.',
      '모든 user_final은 not_run이다. 이 결과로 제품 채택이나 사용자 승인을 결정하지 않는다.',
    ],
  };
}

const escapeCell = value => String(value ?? '—').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('|', '\\|').replace(/[\r\n]+/g, ' ');
const cells = values => `| ${values.map(escapeCell).join(' | ')} |`;
const callsText = value => value === null ? 'null (미확인)' : String(value);
const matchText = value => value === null ? '미평가/판단 보류' : value ? '개발 기대 일치' : '개발 기대 불일치';
const consistencyText = value => ({consistent: 'consistent (일관)', inconsistent: 'inconsistent (불일관)', unassessed: 'unassessed (미평가)'})[value];

/** Render only this report's provisional comparison; never promotes user confirmation. */
export function renderComparison(summary) {
  const modeText = summary.execution_mode === 'simulation' ? '로컬 시뮬레이션 · 실제 모델 정확도 미평가' : '실제 실행 기록 · 사용자 최종 의미 확인 대기';
  const breakdowns = [{label: '전체', planned: 36, counts: summary.counts, actual: summary.actual_model_calls, simulated: summary.simulated_model_calls},
    ...EVALUATORS.map(evaluator => ({label: evaluator, planned: 18, counts: summary.by_evaluator[evaluator].counts,
      actual: summary.by_evaluator[evaluator].actual_model_calls, simulated: summary.by_evaluator[evaluator].simulated_model_calls}))];
  const lines = [
    '# D11 고정 출력 평가자 비교', '', `**${modeText}**`, '',
    `model_accuracy: ${summary.model_accuracy} / user_final: not_run`, '',
    '계획 분모: 36 슬롯 (OLD 18 / NEW 18), 동일 원출력·평가자 3반복 그룹 12개, OLD→NEW 대응쌍 18개.',
    `실제 모델 호출: ${callsText(summary.actual_model_calls)} / 가상 모델 호출: ${callsText(summary.simulated_model_calls)}`, '',
    ...summary.limits.map(limit => `- ${limit}`), '',
    '## 실행 상태와 평가 유효성', '',
    'completed는 실행 완료 상태다. passed는 전달된 평가의 형식·관계 유효성으로 집계하며, 의미 정답이나 사용자 승인을 뜻하지 않는다.', '',
    '| 구분 | 계획 | completed | failed | on_hold | cancelled | not_run | unknown | 실제 호출 | 가상 호출 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
    ...breakdowns.map(row => cells([row.label, row.planned, ...EXECUTION_STATUSES.map(status => row.counts.execution_status[status]), callsText(row.actual), callsText(row.simulated)])), '',
    '| 구분 | passed | failed (평가 무효) | unavailable (확인 불가) | not_run | unknown | 의미 비교 가능 | 의미 미평가 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|',
    ...breakdowns.map(row => cells([row.label, ...VALIDITIES.map(status => row.counts.validity[status]), row.counts.semantic.eligible_slots, row.counts.semantic.unassessed_slots])), '',
    '| 구분 | M07 aligned | M07 violation | M07 undetermined | M07 미평가 | 개발 기대 일치 | 개발 기대 불일치 | 개발 기대 판단 보류 | 개발 기대 미평가 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
    ...breakdowns.map(row => cells([row.label, ...[...SEMANTIC_STATUSES, 'unassessed'].map(status => row.counts.semantic.m07[status]),
      ...['match', 'mismatch', 'undetermined', 'unassessed'].map(status => row.counts.development_expectation[status])])), '',
    '## 원출력 B/C와 평가자별 반복 그룹', '',
    `M07 일관 ${summary.consistency.m07.consistent} / 불일관 ${summary.consistency.m07.inconsistent} / 미평가 ${summary.consistency.m07.unassessed} / 계획 12.`,
    `전체 8개 상태 벡터 일관 ${summary.consistency.full_status_vector.consistent} / 불일관 ${summary.consistency.full_status_vector.inconsistent} / 미평가 ${summary.consistency.full_status_vector.unassessed} / 계획 12.`, '',
    '| 원출력 | 과거 생성 | 평가자 | 유효 완료 / 3 | E1 / E2 / E3 M07 | M07 일관성 | 전체 8개 상태 일관성 | 개발 기대 M07 | 개발 기대 비교 |',
    '|---|---|---|---:|---|---|---|---|---|',
    ...summary.consistency.groups.map(group => cells([group.source_id, `R${group.generation_repeat}-${group.generation_arm}`, group.evaluator,
      group.complete_valid_repeats, group.m07_statuses.map(status => status ?? '미평가').join(' / '), consistencyText(group.m07_consistency),
      consistencyText(group.full_status_vector_consistency), group.development_expected_m07, group.development_expectation.status])), '',
    '## 대응쌍의 OLD → NEW M07', '',
    `유효 대응쌍 ${summary.paired_comparison.comparable_pairs} / 계획 18; 미평가 ${summary.paired_comparison.unassessed_pairs}. 판정 변화만 기록하며 개선 또는 정확도를 자동 확정하지 않는다.`, '',
    '| 대응쌍 | OLD 실행/유효성 | NEW 실행/유효성 | OLD M07 | NEW M07 | 유효 전후 비교 | 개발 기대 | OLD 기대 비교 | NEW 기대 비교 |',
    '|---|---|---|---|---|---|---|---|---|',
    ...summary.paired_comparison.pairs.map(pair => cells([pair.pair_id, `${pair.old_status}/${pair.old_validity}`, `${pair.new_status}/${pair.new_validity}`,
      pair.old_m07, pair.new_m07, pair.comparable ? pair.m07_change : `미평가: ${pair.unassessed_reason}`, pair.development_expected_m07,
      matchText(pair.old_development_expectation_match), matchText(pair.new_development_expectation_match)])), '',
    '## 예정 슬롯 전체', '',
    '| 슬롯 | 실행 상태 | 유효성 | M07 | 개발 기대 비교 | 실제 호출 | 가상 호출 | 중단/무효 사유 | 사용자 최종 |',
    '|---|---|---|---|---|---:|---:|---|---|',
    ...summary.slots.map(slot => cells([slot.slot_id, slot.status, slot.validity, slot.m07_status, matchText(slot.development_expectation_match),
      callsText(slot.actual_model_calls), callsText(slot.simulated_model_calls), [slot.validity_reason, slot.halt_reason].filter(Boolean).join('; ') || null, 'not_run'])), '',
  ];
  return lines.join('\n');
}
