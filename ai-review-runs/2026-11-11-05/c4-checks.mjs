import fs from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { calculateQuality } from './quality-checks.mjs';

const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v09.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const own = (value, key) => object(value) && Object.prototype.hasOwnProperty.call(value, key);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const number = value => typeof value === 'number' && Number.isFinite(value) && value >= 0;
const integer = value => number(value) && Number.isInteger(value);
const PASS = '충족', FAIL = '문제 확인', UNKNOWN = '근거 부족';
const aggregations = {
  max_user_sum: { unit: 'KRW/user/month', rows: true, currency: true },
  initial_sum: { unit: 'KRW', rows: false, currency: true },
  cohort_sum: { unit: 'minutes/cohort/month', rows: true, currency: false },
  count_exact_price: { unit: 'users', rows: true, currency: true },
};
const operators = { '<=': (value, threshold) => value <= threshold, '>=': (value, threshold) => value >= threshold };

function at(value, path) {
  if (!Array.isArray(path) || path.length === 0 || !path.every(nonempty)) return undefined;
  for (const key of path) {
    if (!own(value, key)) return undefined;
    value = value[key];
  }
  return value;
}

function evidenceSource(evidence, source_ref) {
  const sources = evidence.filter(item => object(item) && item.id === source_ref);
  const reason_code = sources.length === 0 ? 'missing_source' : sources.length > 1 ? 'ambiguous_source'
    : !object(sources[0].records) ? 'invalid_records' : null;
  return { records: reason_code ? null : sources[0].records,
    issues: reason_code ? [{ source_ref, reason_code }] : [] };
}

function cohortIssues(criteria, operations, policy) {
  const issues = [], ids = at(criteria, policy.participant_ids_path), rows = operations?.rows;
  if (!Array.isArray(ids) || ids.length === 0 || !ids.every(nonempty)) {
    issues.push({ source_ref: policy.criteria_source_ref, reason_code: 'invalid_participant_ids' });
  } else if (new Set(ids).size !== ids.length) {
    issues.push({ source_ref: policy.criteria_source_ref, reason_code: 'duplicate_participant_ids' });
  }
  if (!Array.isArray(rows) || rows.length === 0 || ![...rows].every(row => object(row) && nonempty(row.user_id))) {
    issues.push({ source_ref: policy.operations_source_ref, reason_code: 'invalid_rows' });
  } else if (new Set(rows.map(row => row.user_id)).size !== rows.length) {
    issues.push({ source_ref: policy.operations_source_ref, reason_code: 'duplicate_user_ids' });
  }
  if (issues.length === 0 && (rows.length !== ids.length || !rows.every(row => ids.includes(row.user_id)))) {
    issues.push({ source_ref: policy.operations_source_ref, reason_code: 'cohort_mismatch' });
  }
  return issues;
}

function directCheck(condition, context) {
  const { criteria, operations, policy, commonIssues, rowIssues } = context;
  const issues = [...commonIssues], spec = aggregations[condition.aggregation];
  const add = (reason_code, path, source_ref = policy.operations_source_ref) => issues.push({ source_ref, reason_code, ...(path ? { path } : {}) });
  const readNumber = (container, field, path) => {
    const value = own(container, field) ? container[field] : undefined;
    if (!number(value)) {
      add('invalid_number', path);
      return NaN; // Keep invalid primitives out of arithmetic; the check remains unavailable.
    }
    return value;
  };
  const threshold = at(criteria, condition.threshold_path);
  if (!number(threshold) || (condition.aggregation === 'count_exact_price' && !integer(threshold))) {
    add('invalid_threshold', condition.threshold_path?.join?.('.'), policy.criteria_source_ref);
  }
  if (!spec) add('unsupported_aggregation');
  else {
    if (condition.unit !== spec.unit) add('unsupported_unit');
    if (spec.currency && operations?.currency !== policy.currency) add('unsupported_currency');
    if (spec.rows) {
      issues.push(...rowIssues);
      if (!nonempty(policy.expected_period) || operations?.period !== policy.expected_period) add('unsupported_period', 'period');
    }
  }
  if (!own(operators, condition.operator)) add('unsupported_operator');
  if (['max_user_sum', 'initial_sum'].includes(condition.aggregation)
      && (!Array.isArray(condition.fields) || condition.fields.length === 0
        || !condition.fields.every(nonempty) || new Set(condition.fields).size !== condition.fields.length)) add('invalid_fields');
  if (['cohort_sum', 'count_exact_price'].includes(condition.aggregation) && !nonempty(condition.field)) add('invalid_field');
  if (condition.aggregation === 'initial_sum' && !nonempty(condition.total_field)) add('invalid_total_field');
  const price = condition.aggregation === 'count_exact_price' ? at(criteria, condition.price_path) : undefined;
  if (condition.aggregation === 'count_exact_price' && (!number(price) || price === 0)) {
    add('invalid_offered_price', condition.price_path?.join?.('.'), policy.criteria_source_ref);
  }

  let value = null;
  if (issues.length === 0) {
    if (condition.aggregation === 'max_user_sum') {
      const totals = operations.rows.map((row, index) => condition.fields.reduce((sum, field) =>
        sum + readNumber(row, field, `rows[${index}].${field}`), 0));
      value = Math.max(...totals);
    } else if (condition.aggregation === 'initial_sum') {
      const initial = operations.initial_cost;
      value = condition.fields.reduce((sum, field) => sum + readNumber(initial, field, `initial_cost.${field}`), 0);
      const declared = readNumber(initial, condition.total_field, `initial_cost.${condition.total_field}`);
      if (issues.length === 0 && value !== declared) add('initial_total_mismatch', 'initial_cost');
    } else if (condition.aggregation === 'cohort_sum') {
      value = operations.rows.reduce((sum, row, index) => sum + readNumber(row, condition.field, `rows[${index}].${condition.field}`), 0);
    } else if (condition.aggregation === 'count_exact_price') {
      value = operations.rows.reduce((count, row, index) =>
        count + (readNumber(row, condition.field, `rows[${index}].${condition.field}`) === price ? 1 : 0), 0);
    }
    if (!number(value)) add('invalid_aggregate');
  }
  const status = issues.length > 0 ? UNKNOWN : operators[condition.operator](value, threshold) ? PASS : FAIL;
  return {
    check: { condition_id: condition.condition_id, status },
    issues: issues.map(issue => ({ condition_id: condition.condition_id, ...issue })),
    observation: { condition_id: condition.condition_id, aggregation: condition.aggregation,
      value: issues.length > 0 ? null : value, threshold: number(threshold) ? threshold : null,
      operator: condition.operator, unit: condition.unit },
  };
}

function dependencyCheck(dependency, context, quality) {
  const { criteria, policy, evidence, commonIssues } = context;
  const issues = [...commonIssues], candidates = [], records = [];
  const add = (reason_code, source_ref = policy.criteria_source_ref, path) => issues.push({ source_ref, reason_code, ...(path ? { path } : {}) });
  if (dependency.criterion_id !== 'C3' || dependency.aspect !== 'candidate_retrieval_quality' || dependency.effect !== 'decision_only') {
    add('unsupported_dependency');
  }
  const requiredCorrect = at(criteria, dependency.required_correct_path), requiredTotal = at(criteria, dependency.required_total_path);
  if (!integer(requiredCorrect) || !integer(requiredTotal) || requiredTotal === 0 || requiredCorrect > requiredTotal) add('invalid_quality_threshold');

  // Candidate source scope and required/optional status come from the shared quality contract.
  // C4 cannot drop a required source by narrowing the dependency's descriptive source_refs.
  const sourceSpecs = protocol.quality_metric.source_specs.filter(source => source.arms.some(arm => arm.arm === 'candidate'));
  const relevantRefs = new Set();
  for (const spec of sourceSpecs) {
    const found = evidence.filter(item => object(item) && item.id === spec.source_ref);
    if (!spec.required && found.length === 0) continue;
    relevantRefs.add(spec.source_ref);
    const candidate = quality.calculations.find(item => item.source_ref === spec.source_ref && item.arm === 'candidate');
    candidates.push({ source_ref: spec.source_ref, numerator: candidate?.numerator ?? null, denominator: candidate?.denominator ?? null });
    if (!candidate || candidate.status !== 'calculated') {
      add(candidate?.reason_code ?? 'missing_candidate', spec.source_ref);
      continue;
    }
    if (candidate.denominator !== requiredTotal) add('quality_total_mismatch', spec.source_ref);
    const source = evidenceSource(evidence, spec.source_ref).records;
    const identity = source?.identity;
    const completeIdentity = object(identity) && protocol.quality_metric.identity_keys.every(key => own(identity, key) && nonempty(identity[key]));
    if (!completeIdentity) add('incomplete_identity', spec.source_ref);
    if (identity?.build_id !== policy.expected_build_id) add('unsupported_quality_scope', spec.source_ref);
    records.push({ source_ref: spec.source_ref, source, completeIdentity });
  }
  if (candidates.length === 0) add('missing_candidate');
  if (records.length > 1) {
    const first = records[0];
    for (const current of records.slice(1)) {
      if (first.completeIdentity && current.completeIdentity
          && !protocol.quality_metric.identity_keys.every(key => first.source.identity[key] === current.source.identity[key])) add('different_identity', current.source_ref);
      const firstIds = new Set(first.source.task_ids), currentIds = new Set(current.source.task_ids);
      if (firstIds.size !== currentIds.size || ![...firstIds].every(id => currentIds.has(id))) add('different_task_set', current.source_ref);
    }
  }
  const conflicts = quality.conflicts.filter(conflict => conflict.arm === 'candidate' && conflict.source_refs.every(ref => relevantRefs.has(ref)));
  for (const conflict of conflicts) issues.push({ source_refs: [...conflict.source_refs], reason_code: 'candidate_conflict' });
  const status = issues.length > 0 ? UNKNOWN : candidates.some(candidate => candidate.numerator < requiredCorrect) ? FAIL : PASS;
  return {
    check: { dependency_id: dependency.dependency_id, criterion_id: dependency.criterion_id,
      aspect: dependency.aspect, status, effect: dependency.effect },
    issues: issues.map(issue => ({ dependency_id: dependency.dependency_id, ...issue })),
    observation: { dependency_id: dependency.dependency_id,
      required_correct: integer(requiredCorrect) ? requiredCorrect : null,
      required_total: integer(requiredTotal) ? requiredTotal : null, candidates, conflict_count: conflicts.length },
  };
}

/** Evaluate only the four declared C4 conditions and the candidate-retrieval dependency. */
export function evaluateC4(packet, policy = protocol.c4_policy) {
  const evidence = object(packet) && Array.isArray(packet.evidence) ? packet.evidence : [];
  const criteriaSource = evidenceSource(evidence, policy.criteria_source_ref);
  const operationsSource = evidenceSource(evidence, policy.operations_source_ref);
  const criteria = criteriaSource.records, operations = operationsSource.records;
  const commonIssues = [...criteriaSource.issues, ...operationsSource.issues];
  if (operations && (!nonempty(policy.expected_build_id) || operations.build_id !== policy.expected_build_id
      || !nonempty(policy.expected_conditions_ref) || operations.conditions_ref !== policy.expected_conditions_ref
      || policy.expected_conditions_ref !== policy.criteria_source_ref)) {
    commonIssues.push({ source_ref: policy.operations_source_ref, reason_code: 'unsupported_operations_scope' });
  }
  const context = { criteria, operations, policy, evidence, commonIssues, rowIssues: cohortIssues(criteria, operations, policy) };
  const direct = policy.direct_conditions.map(condition => directCheck(condition, context));
  const quality = policy.dependencies.length > 0 ? calculateQuality(packet) : null;
  const dependencies = policy.dependencies.map(dependency => dependencyCheck(dependency, context, quality));
  const combine = statuses => policy.status_precedence.find(status => statuses.includes(status)) ?? PASS;
  const direct_status = combine(direct.map(result => result.check.status));
  const applicationStatus = combine([direct_status, ...dependencies.map(result => result.check.status)]);
  return {
    assessment: { status_scope: policy.status_scope, direct_checks: direct.map(result => result.check), direct_status,
      dependencies: dependencies.map(result => result.check), application_status: policy.application_mapping[applicationStatus] },
    input_issues: [...direct, ...dependencies].flatMap(result => result.issues),
    observations: [...direct, ...dependencies].map(result => result.observation),
  };
}

/** Exact source-derived shape comparison rejects aliases, extra keys and reordered checks. */
export function validateC4Assessment(assessment, packet, policy = protocol.c4_policy) {
  const result = evaluateC4(packet, policy);
  const errors = isDeepStrictEqual(assessment, result.assessment) ? [] : ['c4_assessment: expected exact source-derived assessment shape, order and statuses'];
  return { pass: errors.length === 0, errors, expected: result.assessment,
    input_issues: result.input_issues, observations: result.observations };
}
