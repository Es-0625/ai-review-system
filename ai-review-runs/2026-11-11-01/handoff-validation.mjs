import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';

const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v08.json', import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const contract = protocol.validation_handoff;
const receiptFields = protocol.$defs.validation_receipt.required;
const checkNames = ['all_six_valid', 'globally_unique_finding_ids', 'globally_unique_check_ids', 'no_new_evidence', 'all_questions_complete'];
const globalInvalidators = ['globally_unique_finding_ids', 'globally_unique_check_ids', 'no_new_evidence'];
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const has = (value, key) => Object.prototype.hasOwnProperty.call(value, key);
const sha256 = value => crypto.createHash('sha256').update(value).digest('hex');
const fail = message => { throw new Error(message); };
const requireObject = (value, label) => { if (!object(value)) fail(label + ' must be a JSON object'); };
const requireString = (value, label) => { if (typeof value !== 'string' || !value.length) fail(label + ' must be a nonempty string'); };
function canonical(value) {
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
  if (object(value)) return '{' + Object.keys(value).sort().map(key => JSON.stringify(key) + ':' + canonical(value[key])).join(',') + '}';
  if (value === null || typeof value === 'string' || typeof value === 'boolean' || (typeof value === 'number' && Number.isFinite(value))) return JSON.stringify(value);
  return fail('canonical JSON cannot contain non-JSON values');
}
function auditResult(value, label) {
  requireObject(value, label);
  if (typeof value.pass !== 'boolean' || !Array.isArray(value.errors) || value.errors.some(error => typeof error !== 'string')) fail(label + ' requires boolean pass and string errors');
  if (value.pass && value.errors.length) fail(label + ' cannot pass with errors');
  return {pass: value.pass, errors: [...value.errors]};
}
function reviewChecks(value, label) {
  requireObject(value, label);
  for (const name of checkNames) if (typeof value[name] !== 'boolean') fail(label + '.' + name + ' must be boolean');
  return Object.fromEntries(checkNames.map(name => [name, value[name]]));
}

/** Snapshot the configured plan/review files and supplied fresh validator audit.
 * No file is written. Missing, malformed or ambiguous inputs throw explicitly.
 */
export function createValidationEnvelope(base, audit) {
  const sources = new Map(), json = new Map();
  const read = relative => {
    if (sources.has(relative)) return sources.get(relative);
    let bytes;
    try { bytes = fs.readFileSync(path.join(base, relative)); }
    catch (error) { fail('source ' + relative + ': ' + error.message); }
    sources.set(relative, bytes);
    return bytes;
  };
  const parse = (text, label) => {
    let value;
    try { value = JSON.parse(text.replace(/^\uFEFF/, '')); }
    catch (error) { fail('source JSON ' + label + ': ' + error.message); }
    requireObject(value, 'source JSON ' + label);
    return value;
  };
  const readJSON = relative => {
    if (!json.has(relative)) json.set(relative, parse(read(relative).toString('utf8'), relative));
    return json.get(relative);
  };
  const readInput = relative => {
    const blocks = [...read(relative).toString('utf8').matchAll(/```json\s*\r?\n([\s\S]*?)\r?\n```/g)];
    if (!blocks.length) fail('source JSON block absent: ' + relative);
    parse(blocks.at(-1)[1], relative + ' final JSON block');
  };
  const config = readJSON('run-config.json'), packet = readJSON('case-packet.json'), plan = readJSON('outputs/01-plan.json');
  if (!isDeepStrictEqual(config.packet, packet)) fail('case packet differs between run-config.json and case-packet.json');
  requireString(packet.case_id, 'case packet.case_id');
  if (!Number.isInteger(packet.context_version) || packet.context_version < 1) fail('case packet.context_version must be a positive integer');
  if (!Array.isArray(config.roles) || config.roles.length !== 6) fail('source run-config.json requires six configured role slots');
  if (!Array.isArray(plan.assignments)) fail('source plan assignments must be an array');
  const criterionIds = new Set(), roleIds = new Set(), assignmentIds = new Set();
  const slots = config.roles.map(role => {
    requireObject(role, 'source configured role');
    if (!/^C[1-6]$/.test(role.criterion_id) || criterionIds.has(role.criterion_id)) fail('source configured criterion slots must be unique C1-C6');
    requireString(role.role_id, 'source configured role_id');
    if (roleIds.has(role.role_id)) fail('source configured role slots must be unique');
    criterionIds.add(role.criterion_id); roleIds.add(role.role_id);
    const assignments = plan.assignments.filter(assignment => object(assignment) && assignment.criterion_id === role.criterion_id && assignment.role_id === role.role_id);
    if (assignments.length !== 1) fail('missing or ambiguous assignment slot: ' + role.criterion_id + '/' + role.role_id);
    const assignment = assignments[0];
    requireString(assignment.assignment_id, 'source assignment_id');
    if (assignmentIds.has(assignment.assignment_id)) fail('ambiguous assignment_id: ' + assignment.assignment_id);
    assignmentIds.add(assignment.assignment_id);
    return {assignment_id: assignment.assignment_id, criterion_id: role.criterion_id, role_id: role.role_id};
  });
  requireObject(audit, 'audit');
  if (typeof audit.pass !== 'boolean') fail('audit.pass must be boolean');
  const planResult = auditResult(audit.plan, 'audit.plan');
  const checks = reviewChecks(audit.review_checks, 'audit.review_checks');
  if (!Array.isArray(audit.reviews) || audit.reviews.length !== slots.length) fail('audit.reviews must contain every configured slot once');
  readJSON('payloads/01-plan.json'); readInput('inputs/01-plan.md');
  const reviews = slots.map(slot => {
    const matches = audit.reviews.filter(review => object(review) && review.criterion === slot.criterion_id);
    if (matches.length !== 1) fail('missing or ambiguous audit review: ' + slot.criterion_id);
    const result = auditResult(matches[0], 'audit.' + slot.criterion_id);
    const stem = '02-' + slot.criterion_id, output = 'outputs/' + stem + '.json';
    readJSON(output); readJSON('payloads/' + stem + '.json'); readInput('inputs/' + stem + '.md');
    // Identity always comes from configured slots + plan, never raw review claims.
    return {...slot, output_sha256: sha256(read(output)), ...result};
  });
  const report = {
    report_schema_version: contract.report_schema_version,
    validator_revision: contract.validator_revision,
    scope: contract.scope,
    case_id: packet.case_id,
    context_version: packet.context_version,
    status: audit.pass && planResult.pass && reviews.every(review => review.pass) && Object.values(checks).every(Boolean) ? 'passed' : 'failed',
    plan: planResult,
    reviews,
    review_checks: checks,
    source_hashes: [...sources.keys()].sort().map(relative => ({path: relative, sha256: sha256(sources.get(relative))})),
  };
  return {report_sha256: sha256(Buffer.from(canonical(report), 'utf8')), report};
}

// Self-integrity alone does not establish authority. validateEnvelope also
// compares against a freshly built report and the current source bytes.
function inspectEnvelope(envelope) {
  requireObject(envelope, 'review_validation');
  requireObject(envelope.report, 'review_validation.report');
  const report = envelope.report;
  if (typeof envelope.report_sha256 !== 'string' || !/^[a-f0-9]{64}$/.test(envelope.report_sha256) || envelope.report_sha256 !== sha256(Buffer.from(canonical(report), 'utf8'))) fail('review_validation report_sha256 does not match canonical report');
  for (const key of ['report_schema_version', 'validator_revision', 'scope']) if (report[key] !== contract[key]) fail('review_validation.report.' + key + ' differs from contract');
  if (!['passed', 'failed'].includes(report.status)) fail('review_validation.report.status is invalid');
  auditResult(report.plan, 'review_validation.report.plan');
  reviewChecks(report.review_checks, 'review_validation.report.review_checks');
  if (!Array.isArray(report.reviews) || report.reviews.length !== 6) fail('review_validation.report.reviews must contain six slots');
  const ids = new Set(), criteria = new Set();
  for (const review of report.reviews) {
    auditResult(review, 'review_validation.report.review');
    for (const key of ['assignment_id', 'criterion_id', 'role_id']) requireString(review[key], 'review_validation.report.review.' + key);
    if (ids.has(review.assignment_id) || criteria.has(review.criterion_id)) fail('review_validation.report has duplicate review slots');
    ids.add(review.assignment_id); criteria.add(review.criterion_id);
  }
  if (report.status === 'passed' && (!report.plan.pass || report.reviews.some(review => !review.pass) || checkNames.some(name => !report.review_checks[name]))) fail('review_validation.report cannot claim passed with failed checks');
  return report;
}

/** The exact structured acknowledgment required of the synthesis output. */
export function expectedValidationReceipt(envelope) {
  const fixed = {source: contract.receipt_source, scope: contract.scope};
  if (envelope === null) return {...fixed, report_sha256: null, status: 'unavailable', valid_result_refs: [], invalid_result_refs: [], errors: ['review_validation unavailable'], summary_status: contract.summary_status};
  const report = inspectEnvelope(envelope);
  const invalidateAll = !report.plan.pass || globalInvalidators.some(name => !report.review_checks[name]);
  const errors = [
    ...report.plan.errors.map(error => 'plan: ' + error),
    ...report.reviews.flatMap(review => review.errors.map(error => review.criterion_id + ': ' + error)),
    ...checkNames.filter(name => !report.review_checks[name]).map(name => 'review_checks: ' + name + '=false'),
  ];
  return {
    ...fixed, report_sha256: envelope.report_sha256, status: report.status,
    valid_result_refs: report.reviews.filter(review => !invalidateAll && review.pass).map(review => review.assignment_id),
    invalid_result_refs: report.reviews.filter(review => invalidateAll || !review.pass).map(review => review.assignment_id),
    errors, summary_status: contract.summary_status,
  };
}

/** Check only the explicit receipt, invalid-result use and readiness gates.
 * Full output-schema, reference and semantic checks belong to stage-validator.
 */
export function validateValidationReceipt(summary, envelope) {
  const errors = [];
  let expected;
  try { expected = expectedValidationReceipt(envelope); }
  catch (error) { return {pass: false, errors: ['review_validation invalid: ' + error.message], expected: null}; }
  if (!object(summary)) return {pass: false, errors: ['summary must be a JSON object'], expected};
  const receipt = summary.validation_receipt;
  if (!object(receipt)) errors.push('validation_receipt must be an object');
  else {
    for (const key of receiptFields) {
      if (!has(receipt, key)) errors.push('validation_receipt.' + key + ' missing');
      else if (!isDeepStrictEqual(receipt[key], expected[key])) errors.push('validation_receipt.' + key + ' differs from review_validation');
    }
    for (const key of Object.keys(receipt).sort()) if (!receiptFields.includes(key)) errors.push('validation_receipt.' + key + ' is not allowed');
  }
  if (object(summary.extensions)) for (const key of ['validation', 'format_validation']) if (has(summary.extensions, key)) errors.push('extensions.' + key + ' is forbidden; use validation_receipt');
  if (expected.status !== 'passed') {
    if (summary.decision === '진행') errors.push('failed/unavailable review_validation cannot support decision 진행');
    if (summary.ready_for_implementation_prompt === true) errors.push('failed/unavailable review_validation cannot support ready_for_implementation_prompt=true');
    if (summary.readiness?.implementation_prompt?.ready === true) errors.push('failed/unavailable review_validation cannot support readiness.implementation_prompt.ready=true');
  }
  const invalid = new Set(expected.invalid_result_refs);
  if ((invalid.size > 0 || envelope === null) && summary.review_completion !== '부분') errors.push('invalid/unavailable required reviews require review_completion=부분');
  if (invalid.size > 0) {
    const coverage = Array.isArray(summary.coverage) ? summary.coverage : [];
    for (const review of envelope.report.reviews.filter(item => invalid.has(item.assignment_id))) {
      const rows = coverage.filter(row => object(row) && row.criterion_id === review.criterion_id);
      if (rows.length !== 1) { errors.push('coverage missing/duplicate invalid review ' + review.criterion_id); continue; }
      const required = {role_id: review.role_id, execution_state: '형식 오류', result_ref: null, review_status: null, criterion_status: '미검토'};
      for (const [key, value] of Object.entries(required)) if (rows[0][key] !== value) errors.push('coverage.' + review.criterion_id + '.' + key + ' must reflect invalid review');
    }
    for (const row of coverage) if (object(row) && invalid.has(row.result_ref)) errors.push('coverage adopts invalid result_ref: ' + row.result_ref);
    const visit = (value, location) => {
      if (Array.isArray(value)) { value.forEach((item, index) => visit(item, location + '[' + index + ']')); return; }
      if (!object(value)) return;
      for (const [key, child] of Object.entries(value)) {
        if (location === 'summary' && key === 'validation_receipt') continue;
        if (key === 'result_refs' && Array.isArray(child)) for (const ref of child) if (invalid.has(ref)) errors.push(location + '.result_refs adopts invalid result_ref: ' + ref);
        visit(child, location + '.' + key);
      }
    };
    visit(summary, 'summary');
  }
  return {pass: errors.length === 0, errors, expected};
}

/** Rebuild from current files + the caller's fresh audit; never trust a sidecar. */
export function validateEnvelope(envelope, base, audit) {
  const errors = [];
  let fresh;
  try { fresh = createValidationEnvelope(base, audit); }
  catch (error) { return {pass: false, errors: ['cannot rebuild review_validation: ' + error.message]}; }
  try { inspectEnvelope(envelope); }
  catch (error) { errors.push(error.message); }
  if (!isDeepStrictEqual(envelope, fresh)) errors.push('review_validation differs from fresh audit and source hashes');
  return {pass: errors.length === 0, errors};
}
