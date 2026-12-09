import fs from 'node:fs';
import { isDeepStrictEqual } from 'node:util';

// This is the protocol's limited schema vocabulary, not a complete JSON Schema engine.
const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v09.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const own = (value, key) => Object.prototype.hasOwnProperty.call(value, key);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const list = value => Array.isArray(value) ? value : [];
const equal = isDeepStrictEqual;
const outcome = (errors, extra = {}) => ({ pass: errors.length === 0, errors, ...extra });

function safely(label, inspect) {
  const errors = [];
  try { return outcome(errors, inspect(errors) ?? {}); }
  catch (error) { errors.push(`${label}: could not validate input (${error.message})`); return outcome(errors); }
}

function matchesType(value, type) {
  if (type === 'null') return value === null;
  if (type === 'array') return Array.isArray(value);
  if (type === 'object') return object(value);
  if (type === 'integer') return typeof value === 'number' && Number.isFinite(value) && Number.isInteger(value);
  if (type === 'number') return typeof value === 'number' && Number.isFinite(value);
  return typeof value === type;
}

function definition(ref) {
  if (typeof ref !== 'string' || !ref.startsWith('#/')) return undefined;
  return ref.slice(2).split('/').reduce((node, key) => {
    const decoded = key.replace(/~1/g, '/').replace(/~0/g, '~');
    return object(node) && own(node, decoded) ? node[decoded] : undefined;
  }, protocol);
}

function schema(value, rule, path, errors) {
  if (!object(rule)) { errors.push(`${path}: unsupported or missing protocol definition`); return; }
  if (own(rule, '$ref')) {
    const resolved = definition(rule.$ref);
    if (!resolved) errors.push(`${path}: unresolved protocol $ref ${rule.$ref}`);
    else schema(value, resolved, path, errors);
  }
  if (Array.isArray(rule.anyOf)) {
    const alternatives = rule.anyOf.map(option => { const issues = []; schema(value, option, path, issues); return issues; });
    if (!alternatives.some(issues => issues.length === 0)) {
      errors.push(`${path}: anyOf has no matching definition`);
      alternatives.forEach(issues => errors.push(...issues));
    }
  }
  if (own(rule, 'type')) {
    const types = Array.isArray(rule.type) ? rule.type : [rule.type];
    if (!types.some(type => matchesType(value, type))) { errors.push(`${path}: expected ${types.join(' or ')}`); return; }
  }
  if (own(rule, 'enum') && !rule.enum.some(expected => equal(value, expected))) errors.push(`${path}: value is not in enum`);
  if (own(rule, 'const') && !equal(value, rule.const)) errors.push(`${path}: const mismatch`);
  if (typeof value === 'string') {
    if (own(rule, 'minLength') && [...value].length < rule.minLength) errors.push(`${path}: minLength ${rule.minLength}`);
    if (rule.nonempty && !value.trim()) errors.push(`${path}: nonempty string required`);
  }
  if (typeof value === 'number' && own(rule, 'minimum') && value < rule.minimum) errors.push(`${path}: minimum ${rule.minimum}`);
  if (Array.isArray(value)) {
    if (own(rule, 'minItems') && value.length < rule.minItems) errors.push(`${path}: minItems ${rule.minItems}`);
    if (own(rule, 'maxItems') && value.length > rule.maxItems) errors.push(`${path}: maxItems ${rule.maxItems}`);
    if (rule.uniqueItems && value.some((item, i) => value.slice(0, i).some(previous => equal(item, previous)))) errors.push(`${path}: uniqueItems violated`);
    if (rule.items) value.forEach((item, i) => schema(item, rule.items, `${path}[${i}]`, errors));
  }
  if (object(value)) {
    const properties = object(rule.properties) ? rule.properties : {};
    for (const key of list(rule.required)) if (!own(value, key)) errors.push(`${path}.${key}: required`);
    for (const [key, item] of Object.entries(value)) {
      if (own(properties, key)) schema(item, properties[key], `${path}.${key}`, errors);
      else if (rule.additionalProperties === false) errors.push(`${path}.${key}: additional property is not allowed; use declared extensions`);
      else if (object(rule.additionalProperties)) schema(item, rule.additionalProperties, `${path}.${key}`, errors);
    }
  }
}

export function validateOutput(value, phase) {
  return safely('output', errors => {
    if (!own(protocol.output_schemas, phase)) { errors.push(`output.phase: unknown phase ${String(phase)}`); return; }
    schema(value, protocol.output_schemas[phase], phase, errors);
    if (phase === 'review' && object(value) && protocol.time_calculation.required_for_review_criteria.includes(value.criterion_id) && !own(value, protocol.time_calculation.output_field)) {
      errors.push(`review.${protocol.time_calculation.output_field}: required for ${value.criterion_id}`);
    }
  });
}

function packetBasis(packet, errors, includeFields = false) {
  const ids = new Set();
  if (!object(packet)) { errors.push('packet: object required'); return ids; }
  for (const field of ['facts', 'assumptions', 'evidence']) {
    if (!own(packet, field)) continue;
    if (!Array.isArray(packet[field])) { errors.push(`packet.${field}: array required`); continue; }
    packet[field].forEach((item, i) => {
      const path = `packet.${field}[${i}].id`;
      if (!object(item) || !nonempty(item.id)) { errors.push(`${path}: nonempty ID required`); return; }
      if (ids.has(item.id)) errors.push(`${path}: duplicate ID ${item.id}`);
      ids.add(item.id);
    });
  }
  if (includeFields) for (const field of Object.keys(packet)) if (field !== 'extensions') ids.add(field);
  return ids;
}

export function validateClassification(plan, packet) {
  return safely('classification', errors => {
    if (!object(plan)) { errors.push('plan: object required'); return; }
    const c = plan.classification;
    schema(c, protocol.$defs.classification, 'plan.classification', errors);
    const basis = packetBasis(packet, errors, true), catalog = protocol.classification.catalog_order;
    if (!object(c)) return;
    const assessments = list(c.target_assessments), ids = assessments.map(a => object(a) ? a.target_type : undefined);
    if (!equal(ids, catalog)) errors.push('plan.classification.target_assessments: each catalog ID must occur exactly once in catalog order');
    const selected = catalog.filter(id => assessments.some(a => object(a) && a.target_type === id && a.selected === true));
    if (!equal(c.target_types, selected)) errors.push('plan.classification.target_types: must equal selected assessment IDs in catalog order');
    assessments.forEach((a, i) => {
      if (!object(a)) return;
      for (const ref of list(a.basis_refs)) if (!basis.has(ref)) errors.push(`plan.classification.target_assessments[${i}].basis_refs: unknown reference ${String(ref)}`);
    });
    return { selected_target_types: selected };
  });
}

function inventoryStatus(packet, errors) {
  const rule = protocol.readiness, statuses = new Map();
  if (!object(packet)) { errors.push('packet: object required'); return statuses; }
  const inventory = packet[rule.inventory_field], path = `packet.${rule.inventory_field}`;
  if (!Array.isArray(inventory)) { errors.push(`${path}: array required`); return statuses; }
  inventory.forEach((entry, i) => {
    if (!object(entry)) { errors.push(`${path}[${i}]: object required`); return; }
    if (!rule.input_ids.includes(entry.input_id)) errors.push(`${path}[${i}].input_id: unknown input ID ${String(entry.input_id)}`);
    if (statuses.has(entry.input_id)) errors.push(`${path}[${i}].input_id: duplicate ${String(entry.input_id)}`);
    if (!rule.inventory_statuses.includes(entry.status)) errors.push(`${path}[${i}].status: unknown status ${String(entry.status)}`);
    statuses.set(entry.input_id, entry.status);
  });
  for (const id of rule.input_ids) if (!statuses.has(id)) errors.push(`${path}: missing input_id ${id}`);
  return statuses;
}

export function validateReadiness(summary, packet, plan) {
  return safely('readiness', errors => {
    if (!object(summary)) { errors.push('summary: object required'); return; }
    const rules = protocol.output_schemas.synthesize.properties;
    for (const field of ['readiness', 'coverage', 'review_completion', 'decision', 'ready_for_implementation_prompt']) schema(summary[field], rules[field], `summary.${field}`, errors);
    const statuses = inventoryStatus(packet, errors);
    if (!object(plan)) { errors.push('plan: object required'); return; }
    schema(plan.assignments, protocol.output_schemas.plan.properties.assignments, 'plan.assignments', errors);
    const assignments = list(plan.assignments), coverage = list(summary.coverage), criteria = protocol.$defs.assignment.properties.criterion_id.enum;
    const assignmentIds = new Set(), pairs = new Set(), coveragePairs = new Set();
    assignments.forEach((a, i) => {
      if (!object(a)) return;
      const pair = `${a.criterion_id}/${a.role_id}`;
      if (assignmentIds.has(a.assignment_id)) errors.push(`plan.assignments[${i}].assignment_id: duplicate assignment`);
      if (pairs.has(pair)) errors.push(`plan.assignments[${i}]: duplicate criterion/role assignment`);
      assignmentIds.add(a.assignment_id); pairs.add(pair);
    });
    coverage.forEach((row, i) => {
      if (!object(row)) return;
      const pair = `${row.criterion_id}/${row.role_id}`;
      if (coveragePairs.has(pair)) errors.push(`summary.coverage[${i}]: duplicate criterion/role coverage`);
      if (!pairs.has(pair)) errors.push(`summary.coverage[${i}]: no matching assignment`);
      coveragePairs.add(pair);
    });
    const blocked = new Set();
    for (const assignment of assignments) {
      if (!object(assignment) || assignment.required !== true) continue;
      const rows = coverage.filter(row => object(row) && row.criterion_id === assignment.criterion_id && row.role_id === assignment.role_id);
      const row = rows[0];
      if (rows.length !== 1 || row.execution_state !== '응답 수신' || row.validation_state !== 'valid' || row.received_result_ref !== assignment.assignment_id || row.review_status !== '완료' || row.criterion_status !== '충족' || row.result_ref !== assignment.assignment_id) blocked.add(assignment.criterion_id);
    }
    const blocking = criteria.filter(id => blocked.has(id)), expected = {};
    for (const [id, stage] of Object.entries(protocol.readiness.stages)) {
      const missing = stage.required_inputs.filter(input => statuses.get(input) !== protocol.readiness.present_status);
      const blockers = stage.decision_gate ? blocking : [];
      const ready = missing.length === 0 && (!stage.decision_gate || (summary.validation_receipt?.status === 'passed' && expected.validation_plan?.ready === true && blockers.length === 0 && summary.review_completion === '전체' && summary.decision === '진행'));
      expected[id] = { purpose: stage.purpose, required_inputs: [...stage.required_inputs], missing_inputs: missing, blocking_criteria: blockers, ready };
      const actual = object(summary.readiness) ? summary.readiness[id] : undefined;
      if (!object(actual)) continue;
      for (const [field, value] of Object.entries(expected[id])) if (!equal(actual[field], value)) errors.push(`summary.readiness.${id}.${field}: expected ${JSON.stringify(value)}`);
    }
    const ready = expected.implementation_prompt.ready;
    if (summary.ready_for_implementation_prompt !== ready) errors.push(`summary.ready_for_implementation_prompt: expected ${ready}`);
    if (object(summary.readiness?.implementation_prompt) && summary.ready_for_implementation_prompt !== summary.readiness.implementation_prompt.ready) errors.push('summary.ready_for_implementation_prompt: must match implementation_prompt.ready');
    return { expected: { ...expected, ready_for_implementation_prompt: ready } };
  });
}

export function validateSummaryReferences(summary, reports, packet) {
  return safely('summary references', errors => {
    const format = validateOutput(summary, 'synthesize');
    errors.push(...format.errors);
    const basis = packetBasis(packet, errors), results = new Map(), findings = new Set(), checks = new Set();
    if (!Array.isArray(reports)) errors.push('reports: array required');
    list(reports).forEach((report, index) => {
      const path = `reports[${index}]`;
      errors.push(...validateOutput(report, 'review').errors.map(message => `${path}: ${message}`));
      if (!object(report)) return;
      if (nonempty(report.assignment_id)) {
        if (results.has(report.assignment_id)) errors.push(`${path}.assignment_id: duplicate result ID ${report.assignment_id}`);
        results.set(report.assignment_id, report);
      }
      for (const field of ['case_id', 'context_version']) if (object(packet) && report[field] !== packet[field]) errors.push(`${path}.${field}: source does not match packet`);
      list(report.findings).forEach((finding, i) => {
        if (!object(finding) || !nonempty(finding.finding_id)) return;
        if (findings.has(finding.finding_id)) errors.push(`${path}.findings[${i}].finding_id: duplicate finding ID ${finding.finding_id}`);
        findings.add(finding.finding_id);
      });
      list(report.next_checks).forEach((check, i) => {
        if (!object(check) || !nonempty(check.check_id)) return;
        if (checks.has(check.check_id)) errors.push(`${path}.next_checks[${i}].check_id: duplicate check ID ${check.check_id}`);
        checks.add(check.check_id);
      });
      list(report.new_evidence).forEach((evidence, i) => {
        if (!object(evidence) || !nonempty(evidence.id)) return;
        if (basis.has(evidence.id)) errors.push(`${path}.new_evidence[${i}].id: duplicate basis ID ${evidence.id}`);
        basis.add(evidence.id);
      });
    });
    if (!object(summary)) return;
    for (const field of ['case_id', 'context_version']) if (object(packet) && summary[field] !== packet[field]) errors.push(`summary.${field}: does not match packet`);
    list(summary.coverage).forEach((row, i) => {
      if (!object(row)) return;
      const path = `summary.coverage[${i}]`, report = results.get(row.result_ref);
      if (row.result_ref !== null && !report) errors.push(`${path}.result_ref: unknown result ${String(row.result_ref)}`);
      const adopted = row.execution_state === '응답 수신' && row.validation_state === 'valid';
      if (adopted && !report) errors.push(`${path}: valid received coverage requires a known result_ref`);
      if (adopted && row.received_result_ref !== row.result_ref) errors.push(`${path}: adopted result_ref must match received_result_ref`);
      if (!adopted && (row.result_ref !== null || row.review_status !== null || row.criterion_status !== '미검토')) errors.push(`${path}: unreceived/invalid/unverified result must have null result_ref/review_status and 미검토 criterion_status`);
      if (row.execution_state !== '응답 수신' && row.received_result_ref !== null) errors.push(`${path}: unreceived slot requires received_result_ref=null`);
      if (report) for (const field of ['criterion_id', 'role_id', 'review_status', 'criterion_status']) if (row[field] !== report[field]) errors.push(`${path}.${field}: differs from referenced source`);
    });
    function scan(node, path, inExtension=false) {
      if (Array.isArray(node)) { node.forEach((item, i) => scan(item, `${path}[${i}]`, inExtension)); return; }
      if (!object(node)) return;
      for (const key of ['result_refs','finding_refs','source_check_refs']) if (own(node,key) && !Array.isArray(node[key])) errors.push(`${path}.${key}: reference array required`);
      const linked = list(node.result_refs).map(ref => results.get(ref)).filter(Boolean);
      if (own(node, 'result_ref') && node.result_ref !== null && !results.has(node.result_ref)) errors.push(`${path}.result_ref: unknown result ${String(node.result_ref)}`);
      if (own(node, 'result_refs')) for (const ref of list(node.result_refs)) if (!results.has(ref)) errors.push(`${path}.result_refs: unknown result ${String(ref)}`);
      if (own(node, 'finding_refs')) {
        const linkedFindings = new Set(linked.flatMap(report => list(report.findings).filter(object).map(finding => finding.finding_id)));
        for (const ref of list(node.finding_refs)) if (!linkedFindings.has(ref)) errors.push(`${path}.finding_refs: finding ${String(ref)} is not in the linked result_refs`);
      }
      if (!inExtension && own(node, 'basis_refs')) for (const ref of list(node.basis_refs)) if (!basis.has(ref)) errors.push(`${path}.basis_refs: unknown source ${String(ref)}`);
      if (own(node, 'source_check_refs')) for (const ref of list(node.source_check_refs)) if (!checks.has(ref)) errors.push(`${path}.source_check_refs: unknown check ${String(ref)}`);
      for (const [key, child] of Object.entries(node)) if (!(path==='summary' && key==='validation_receipt')) scan(child, `${path}.${key}`, inExtension || key==='extensions');
    }
    scan(summary, 'summary');
    return { source_counts: { results: results.size, findings: findings.size, checks: checks.size, basis: basis.size } };
  });
}
