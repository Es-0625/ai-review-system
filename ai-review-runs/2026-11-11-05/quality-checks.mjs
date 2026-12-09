import fs from 'node:fs';
import { isDeepStrictEqual } from 'node:util';

// Read only the frozen contract. No expected case counts are encoded in this module.
const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v09.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const metric = protocol.quality_metric;
const calculationDefinition = protocol.$defs.quality_calculation;
const conflictDefinition = protocol.$defs.quality_conflict;
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const own = (value, key) => value !== null && typeof value === 'object' && Object.prototype.hasOwnProperty.call(value, key);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const pair = item => `${item.source_ref}/${item.arm}`;
const fixed = Object.fromEntries(Object.entries(calculationDefinition.properties)
  .filter(([, rule]) => own(rule, 'const')).map(([key]) => [key, metric[key]]));
const sourcePairs = new Set(metric.source_specs.flatMap(source => source.arms.map(arm => `${source.source_ref}/${arm.arm}`)));
const explanations = {
  missing_source: 'The required evidence source is absent.',
  ambiguous_source: 'More than one evidence entry uses this source reference.',
  missing_task_ids: 'The source records do not provide task_ids.',
  invalid_task_ids: 'task_ids must be an array of nonempty strings.',
  empty_task_ids: 'task_ids must contain at least one task.',
  duplicate_task_ids: 'task_ids contains duplicate identifiers; tasks cannot be silently deduplicated.',
  missing_mask: 'The source records do not provide the configured success mask.',
  invalid_mask: 'The success mask must be a string containing only binary digits 0 and 1.',
  mask_length_mismatch: 'The success mask length must equal the number of task_ids.',
};

function renderTemplate(status, values) {
  const template = metric.display_templates?.[status];
  if (typeof template !== 'string') throw new TypeError('Missing exact display template in contract.');
  return template.replace(/\{([a-z_]+)\}/g, (_, key) => {
    if (!own(values, key)) throw new TypeError('Unknown display placeholder: ' + key);
    return String(values[key]);
  });
}

/** Render a valid calculation; the ratio text always derives from its integer counts. */
export function renderQuality(item) {
  if (!object(item) || !sourcePairs.has(pair(item))) throw new TypeError('A configured source_ref/arm is required.');
  if (item.status === 'not_calculable') {
    if (![item.numerator, item.denominator, item.rate].every(value => value === null)
        || !metric.reason_codes.includes(item.reason_code) || !nonempty(item.reason)) {
      throw new TypeError('An unavailable calculation requires null values, a reason_code and a nonempty reason.');
    }
    return renderTemplate('not_calculable', item);
  }
  if (item.status !== 'calculated'
      || !Number.isInteger(item.numerator) || item.numerator < 0
      || !Number.isInteger(item.denominator) || item.denominator <= 0
      || item.numerator > item.denominator
      || typeof item.rate !== 'number' || !Number.isFinite(item.rate) || item.rate < 0 || item.rate > 1
      || Math.abs(item.rate - item.numerator / item.denominator) > metric.numeric_absolute_tolerance
      || item.reason_code !== null || item.reason !== null) {
    throw new TypeError('A calculated item requires valid integer counts and their finite 0–1 ratio.');
  }
  return renderTemplate('calculated', {...item, rate_fixed: (item.numerator / item.denominator).toFixed(metric.display_decimals)});
}

function valueAt(records, path) {
  let value = records;
  for (const key of path) {
    if (!object(value) || !own(value, key)) return { present: false };
    value = value[key];
  }
  return { present: true, value };
}

// Precedence is intentional: source -> ID shape -> empty -> duplicates -> invalid IDs -> mask.
function sourceIssue(sources, arm) {
  if (sources.length === 0) return 'missing_source';
  if (sources.length > 1) return 'ambiguous_source';
  const records = sources[0].records;
  if (!object(records) || !own(records, 'task_ids')) return 'missing_task_ids';
  const ids = records.task_ids;
  if (!Array.isArray(ids)) return 'invalid_task_ids';
  if (ids.length === 0) return 'empty_task_ids';
  if (new Set(ids).size !== ids.length) return 'duplicate_task_ids';
  if (![...ids].every(nonempty)) return 'invalid_task_ids';
  const mask = valueAt(records, arm.mask_path);
  if (!mask.present) return 'missing_mask';
  if (typeof mask.value !== 'string' || /[^01]/u.test(mask.value)) return 'invalid_mask';
  if (mask.value.length !== ids.length) return 'mask_length_mismatch';
  return null;
}

function comparable(left, right) {
  const leftIdentity = left.records.identity, rightIdentity = right.records.identity;
  if (!object(leftIdentity) || !object(rightIdentity)) return false;
  if (!metric.identity_keys.every(key => own(leftIdentity, key) && own(rightIdentity, key)
      && nonempty(leftIdentity[key]) && nonempty(rightIdentity[key]) && leftIdentity[key] === rightIdentity[key])) return false;
  // Both populations have already passed uniqueness and nonempty validation.
  return left.outcomes.size === right.outcomes.size && [...left.outcomes.keys()].every(id => right.outcomes.has(id));
}

/** Recalculate independently from original evidence, preserving unavailable records and conflicts. */
export function calculateQuality(packet) {
  const calculations = [], conflicts = [], input_issues = [], calculatedSources = [];
  const evidence = object(packet) && Array.isArray(packet.evidence) ? packet.evidence : [];
  for (const source of metric.source_specs) {
    const sources = evidence.filter(item => object(item) && item.id === source.source_ref);
    if (!source.required && sources.length === 0) continue;
    for (const arm of source.arms) {
      const reason_code = sourceIssue(sources, arm);
      const item = { ...fixed, source_ref: source.source_ref, arm: arm.arm };
      if (reason_code) {
        Object.assign(item, { status: 'not_calculable', numerator: null, denominator: null, rate: null, reason_code, reason: explanations[reason_code] });
        input_issues.push({ source_ref: item.source_ref, arm: item.arm, reason_code, reason: item.reason });
      } else {
        const records = sources[0].records, mask = valueAt(records, arm.mask_path).value;
        let numerator = 0;
        for (const outcome of mask) if (outcome === '1') numerator += 1;
        Object.assign(item, { status: 'calculated', numerator, denominator: records.task_ids.length,
          rate: numerator / records.task_ids.length, reason_code: null, reason: null });
        calculatedSources.push({ item, records, outcomes: new Map(records.task_ids.map((id, index) => [id, mask[index]])) });
      }
      item.display = renderQuality(item);
      calculations.push(item);
    }
  }
  // Pair order follows source_specs order, and each source's configured arm order.
  for (let i = 0; i < calculatedSources.length; i += 1) {
    const left = calculatedSources[i];
    for (let j = i + 1; j < calculatedSources.length; j += 1) {
      const right = calculatedSources[j];
      if (left.item.source_ref === right.item.source_ref || left.item.arm !== right.item.arm || !comparable(left, right)) continue;
      if ([...left.outcomes].some(([id, outcome]) => right.outcomes.get(id) !== outcome)) {
        conflicts.push({ source_refs: [left.item.source_ref, right.item.source_ref], arm: left.item.arm,
          comparison: metric.conflict_comparison, status: conflictDefinition.properties.status.const });
      }
    }
  }
  return { calculations, conflicts, input_issues };
}

// The quality API validates its own small schema even when the wider format checker is not called.
function matchesType(value, type) {
  if (type === 'null') return value === null;
  if (type === 'object') return object(value);
  if (type === 'array') return Array.isArray(value);
  if (type === 'integer') return typeof value === 'number' && Number.isFinite(value) && Number.isInteger(value);
  if (type === 'number') return typeof value === 'number' && Number.isFinite(value);
  return typeof value === type;
}

function structure(value, rule, path, errors) {
  const types = Array.isArray(rule.type) ? rule.type : [rule.type];
  if (!types.some(type => matchesType(value, type))) { errors.push(`${path}: expected ${types.join(' or ')}`); return; }
  if (own(rule, 'const') && value !== rule.const) errors.push(`${path}: constant mismatch`);
  if (rule.enum && !rule.enum.includes(value)) errors.push(`${path}: unsupported value`);
  if (typeof value === 'string') {
    if (rule.nonempty && !nonempty(value)) errors.push(`${path}: nonempty string required`);
    if (own(rule, 'minLength') && value.length < rule.minLength) errors.push(`${path}: too short`);
  }
  if (typeof value === 'number') {
    if (own(rule, 'minimum') && value < rule.minimum) errors.push(`${path}: below minimum`);
    if (own(rule, 'maximum') && value > rule.maximum) errors.push(`${path}: above maximum`);
  }
  if (Array.isArray(value)) {
    if (own(rule, 'minItems') && value.length < rule.minItems) errors.push(`${path}: too few items`);
    if (own(rule, 'maxItems') && value.length > rule.maxItems) errors.push(`${path}: too many items`);
    if (rule.uniqueItems && new Set(value).size !== value.length) errors.push(`${path}: duplicate items`);
    if (rule.items) value.forEach((item, index) => structure(item, rule.items, `${path}[${index}]`, errors));
  } else if (object(value) && rule.properties) {
    for (const key of rule.required ?? []) if (!own(value, key)) errors.push(`${path}.${key}: required`);
    for (const key of Object.keys(value)) {
      if (own(rule.properties, key)) structure(value[key], rule.properties[key], `${path}.${key}`, errors);
      else if (rule.additionalProperties === false) errors.push(`${path}.${key}: unexpected property`);
    }
  }
}

function calculationsMatch(actual, expected, errors) {
  if (!Array.isArray(actual)) { errors.push('quality_calculations: array required'); return; }
  if (actual.length !== expected.length) errors.push(`quality_calculations: expected ${expected.length} entries, received ${actual.length}`);
  const seen = new Set(), expectedKeys = new Set(expected.map(pair));
  actual.forEach((item, index) => {
    const path = `quality_calculations[${index}]`;
    structure(item, calculationDefinition, path, errors);
    if (!object(item)) return;
    const key = pair(item);
    if (seen.has(key)) errors.push(`${path}: duplicate source/arm ${key}`);
    seen.add(key);
    if (!expectedKeys.has(key)) errors.push(`${path}: unknown or unavailable source/arm ${key}`);
    const wanted = expected[index];
    if (!wanted) return;
    for (const field of [...Object.keys(fixed), 'source_ref', 'arm', 'status', 'numerator', 'denominator', 'reason_code', 'display']) {
      if (item[field] !== wanted[field]) errors.push(`${path}.${field}: source-derived value mismatch`);
    }
    if (wanted.status === 'calculated') {
      if (typeof item.rate !== 'number' || !Number.isFinite(item.rate) || item.rate < 0 || item.rate > 1
          || Math.abs(item.rate - wanted.rate) > metric.numeric_absolute_tolerance) errors.push(`${path}.rate: source-derived ratio mismatch`);
      if (item.reason !== null) errors.push(`${path}.reason: calculated values require null`);
    } else {
      if (item.rate !== null) errors.push(`${path}.rate: unavailable value must be null`);
      if (!nonempty(item.reason)) errors.push(`${path}.reason: unavailable value requires a nonempty explanation`);
    }
  });
  for (const key of expectedKeys) if (!seen.has(key)) errors.push(`quality_calculations: missing source/arm ${key}`);
}

function conflictsMatch(actual, expected, errors) {
  if (!Array.isArray(actual)) { errors.push('quality_conflicts: array required'); return; }
  actual.forEach((item, index) => structure(item, conflictDefinition, `quality_conflicts[${index}]`, errors));
  if (!isDeepStrictEqual(actual, expected)) errors.push('quality_conflicts: source-derived unresolved conflicts or canonical order mismatch');
}

function markersMatch(output, expected, errors) {
  const keys = new Set(expected.map(pair)), ancestors = new WeakSet();
  function visit(value, path) {
    if (typeof value === 'string') {
      // Only explicit marker attempts are checked. Arbitrary unmarked prose is deliberately not parsed.
      for (const start of value.matchAll(/\[\s*quality\b/gi)) {
        const end = value.indexOf(']', start.index);
        const marker = end < 0 ? value.slice(start.index) : value.slice(start.index, end + 1);
        const match = /^\[quality:([^\s/\[\]:]+)\/([^\s/\[\]:]+)\]$/u.exec(marker);
        if (!match) errors.push(`${path}: malformed quality marker ${marker}`);
        else if (!keys.has(`${match[1]}/${match[2]}`)) errors.push(`${path}: unknown quality marker ${marker}`);
      }
      return;
    }
    if (value === null || typeof value !== 'object') return;
    if (ancestors.has(value)) { errors.push(`${path}: cyclic output is not valid JSON`); return; }
    ancestors.add(value);
    for (const [key, child] of Object.entries(value)) {
      if (path === '$' && key === 'quality_calculations') continue;
      visit(child, `${path}.${key}`);
    }
    ancestors.delete(value);
  }
  visit(output, '$');
}

/** Check output arithmetic, canonical displays, preserved conflicts and explicit narrative references. */
export function validateQuality(output, packet) {
  const errors = [];
  const computed = calculateQuality(packet);
  const expected = { calculations: computed.calculations, conflicts: computed.conflicts };
  const result = () => ({ pass: errors.length === 0, errors, input_issues: computed.input_issues, expected });
  try {
    if (!object(output)) { errors.push('quality output: object required'); return result(); }
    if (!['plan', ...metric.required_for_phases].includes(output.phase)) { errors.push('quality output: a supported phase is required'); return result(); }
    if (metric.required_for_phases.includes(output.phase) || own(output, 'quality_calculations') || own(output, 'quality_conflicts')) {
      calculationsMatch(output.quality_calculations, expected.calculations, errors);
      conflictsMatch(output.quality_conflicts, expected.conflicts, errors);
    }
    markersMatch(output, expected.calculations, errors);
  } catch (error) {
    errors.push(`quality output: could not validate malformed input (${error.message})`);
  }
  return result();
}
