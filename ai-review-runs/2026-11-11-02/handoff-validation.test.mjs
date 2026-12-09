import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {createValidationEnvelope, expectedValidationReceipt, validateValidationReceipt, validateEnvelope} from './handoff-validation.mjs';

// Small synthetic development fixtures only; no experimental output is read.
const roles = ['value', 'workflow', 'technology', 'operations', 'access_recovery', 'alternatives'];
const checks = ['all_six_valid', 'globally_unique_finding_ids', 'globally_unique_check_ids', 'no_new_evidence', 'all_questions_complete'];
const refs = roles.map((_, i) => `DEV-A${i + 1}`);
const canonical = value => Array.isArray(value) ? '[' + value.map(canonical).join(',') + ']'
  : value && typeof value === 'object' ? '{' + Object.keys(value).sort().map(key => JSON.stringify(key) + ':' + canonical(value[key])).join(',') + '}' : JSON.stringify(value);
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const clone = value => structuredClone(value);
function withFixture(body) {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'v07-handoff-test-'));
  const write = (relative, value) => {
    const target = path.join(base, relative);
    fs.mkdirSync(path.dirname(target), {recursive: true});
    fs.writeFileSync(target, typeof value === 'string' ? value : JSON.stringify(value, null, 2) + '\n');
  };
  const packet = {case_id: 'development-only', context_version: 4, evidence: [{id: 'E-dev', value: {z: 2, a: 1}}]};
  const assignments = roles.map((role_id, i) => ({assignment_id: refs[i], role_id, criterion_id: `C${i + 1}`, required: true, selection_reason: 'Synthetic development fixture'}));
  const config = {packet, roles: assignments.map(({criterion_id, role_id}) => ({criterion_id, role_id}))};
  const plan = {phase: 'plan', case_id: packet.case_id, context_version: 4, assignments};
  const audit = {pass: true, plan: {pass: true, errors: [], ignored: 'not part of report'}, reviews: assignments.map(a => ({criterion: a.criterion_id, pass: true, errors: []})), review_checks: Object.fromEntries(checks.map(key => [key, true]))};
  write('run-config.json', config);
  write('case-packet.json', packet);
  write('outputs/01-plan.json', plan);
  const planPayload = {phase: 'plan', case_packet: packet};
  write('payloads/01-plan.json', planPayload);
  write('inputs/01-plan.md', '# Synthetic plan input\n```json\n' + JSON.stringify(planPayload) + '\n```\n');
  for (const assignment of assignments) {
    const stem = '02-' + assignment.criterion_id;
    const payload = {phase: 'review', case_packet: packet, assignment};
    write('payloads/' + stem + '.json', payload);
    write('inputs/' + stem + '.md', '# Synthetic review input\n```json\n' + JSON.stringify(payload) + '\n```\n');
    write('outputs/' + stem + '.json', {phase: 'review', case_id: packet.case_id, context_version: 4, assignment_id: assignment.assignment_id, criterion_id: assignment.criterion_id, role_id: assignment.role_id, review_status: '완료', arbitrary: 'Unchanged fixture output'});
  }
  try { return body({base, write, packet, config, plan, audit, assignments}); }
  finally {
    const resolved = fs.realpathSync(base), tempRoot = fs.realpathSync(os.tmpdir());
    assert.equal(path.dirname(resolved).toLowerCase(), tempRoot.toLowerCase());
    assert.ok(path.basename(resolved).startsWith('v07-handoff-test-'));
    fs.rmSync(resolved, {recursive: true, force: true});
  }
}
function makeEnvelope(fixture) {
  const envelope = createValidationEnvelope(fixture.base, fixture.audit);
  assert.ok(envelope && envelope.report, 'createValidationEnvelope must return a report');
  assert.equal(envelope.report.scope, 'plan_and_reviews');
  return envelope;
}
function summaryFor(envelope) {
  const receipt = expectedValidationReceipt(envelope);
  const invalid = new Set(receipt.invalid_result_refs);
  return {
    validation_receipt: receipt,
    review_completion: receipt.status === 'passed' ? '전체' : '부분',
    decision: receipt.status === 'passed' ? '진행' : '추가 검증',
    ready_for_implementation_prompt: false,
    readiness: {implementation_prompt: {ready: false}},
    coverage: envelope ? envelope.report.reviews.map(review => ({criterion_id: review.criterion_id, role_id: review.role_id, execution_state:'응답 수신', received_result_ref:review.assignment_id, validation_state:invalid.has(review.assignment_id)?'invalid':'valid', result_ref: invalid.has(review.assignment_id) ? null : review.assignment_id, review_status: invalid.has(review.assignment_id) ? null : '완료', criterion_status: invalid.has(review.assignment_id) ? '미검토' : '충족'})) : [],
    decision_basis: [], conflicts: [],
  };
}
function failedFixture(fixture) {
  fixture.audit.pass = false;
  fixture.audit.reviews[1] = {criterion: 'C2', pass: false, errors: ['bad display', 'unknown basis']};
  fixture.audit.review_checks.all_six_valid = false;
  return makeEnvelope(fixture);
}

test('normal report and exact eight-field receipt pass', () => withFixture(f => {
  const envelope = makeEnvelope(f);
  assert.equal(envelope.report.status, 'passed');
  assert.deepEqual(Object.keys(envelope).sort(), ['report', 'report_sha256']);
  assert.equal(envelope.report.report_schema_version, '1.0');
  assert.equal(envelope.report.validator_revision, '0.9');
  assert.equal(envelope.report.case_id, f.packet.case_id);
  assert.equal(envelope.report.context_version, 4);
  assert.deepEqual(envelope.report.plan, {pass: true, errors: []});
  assert.deepEqual(envelope.report.review_checks, f.audit.review_checks);
  assert.deepEqual(expectedValidationReceipt(envelope), {source: 'review_validation', scope: 'plan_and_reviews', report_sha256: envelope.report_sha256, status: 'passed', valid_result_refs: refs, invalid_result_refs: [], errors: [], summary_status: 'not_yet_validated'});
  assert.deepEqual(validateEnvelope(envelope, f.base, f.audit), {pass: true, errors: []});
  const result = validateValidationReceipt(summaryFor(envelope), envelope);
  assert.equal(result.pass, true, JSON.stringify(result));
  assert.deepEqual(result.errors, []);
  assert.deepEqual(result.expected, expectedValidationReceipt(envelope));
}));

test('canonical report hash and sorted source hashes cover all 23 source files without mutations', () => withFixture(f => {
  const beforeAudit = clone(f.audit);
  const envelope = makeEnvelope(f);
  assert.equal(envelope.report_sha256, sha(Buffer.from(canonical(envelope.report), 'utf8')));
  const expectedPaths = ['run-config.json', 'case-packet.json', ...['01-plan', ...roles.map((_, i) => `02-C${i + 1}`)].flatMap(stem => ['outputs/' + stem + '.json', 'payloads/' + stem + '.json', 'inputs/' + stem + '.md'])].sort();
  assert.deepEqual(envelope.report.source_hashes.map(item => item.path), expectedPaths);
  const beforeFiles = expectedPaths.map(relative => fs.readFileSync(path.join(f.base, relative)));
  envelope.report.source_hashes.forEach(item => assert.equal(item.sha256, sha(fs.readFileSync(path.join(f.base, item.path)))));
  envelope.report.reviews.forEach(review => assert.equal(review.output_sha256, sha(fs.readFileSync(path.join(f.base, 'outputs/02-' + review.criterion_id + '.json')))));
  assert.deepEqual(createValidationEnvelope(f.base, f.audit), envelope);
  assert.deepEqual(f.audit, beforeAudit);
  expectedPaths.forEach((relative, i) => assert.deepEqual(fs.readFileSync(path.join(f.base, relative)), beforeFiles[i]));
  assert.deepEqual(fs.readdirSync(f.base).sort(), ['case-packet.json', 'inputs', 'outputs', 'payloads', 'run-config.json']);
}));

test('expected roles and plan assignments cannot be overwritten by raw claimed IDs', () => withFixture(f => {
  f.write('outputs/02-C2.json', {assignment_id: refs[0], criterion_id: 'C1', role_id: roles[0]});
  const envelope = failedFixture(f), review = envelope.report.reviews[1];
  assert.equal(review.assignment_id, refs[1]);
  assert.equal(review.criterion_id, 'C2');
  assert.equal(review.role_id, roles[1]);
  assert.equal(review.pass, false);
  assert.deepEqual(expectedValidationReceipt(envelope).invalid_result_refs, [refs[1]]);
}));

test('failed review produces exact errors and only its expected result ID is invalid', () => withFixture(f => {
  const envelope = failedFixture(f), receipt = expectedValidationReceipt(envelope);
  assert.equal(receipt.status, 'failed');
  assert.deepEqual(receipt.valid_result_refs, refs.filter(ref => ref !== refs[1]));
  assert.deepEqual(receipt.invalid_result_refs, [refs[1]]);
  assert.deepEqual(receipt.errors, ['C2: bad display', 'C2: unknown basis', 'review_checks: all_six_valid=false']);
  const result = validateValidationReceipt(summaryFor(envelope), envelope);
  assert.equal(result.pass, true, JSON.stringify(result));
}));

test('plan failure invalidates every result and prefixes plan errors', () => withFixture(f => {
  f.audit.pass = false;
  f.audit.plan = {pass: false, errors: ['bad classification', 'invalid selection']};
  const envelope = makeEnvelope(f), receipt = expectedValidationReceipt(envelope);
  assert.deepEqual(receipt.valid_result_refs, []);
  assert.deepEqual(receipt.invalid_result_refs, refs);
  assert.deepEqual(receipt.errors, ['plan: bad classification', 'plan: invalid selection']);
  assert.equal(validateValidationReceipt(summaryFor(envelope), envelope).pass, true);
}));

for (const name of ['globally_unique_finding_ids', 'globally_unique_check_ids', 'no_new_evidence']) {
  test(name + ' failure invalidates every result', () => withFixture(f => {
    f.audit.pass = false;
    f.audit.review_checks[name] = false;
    const envelope = makeEnvelope(f), receipt = expectedValidationReceipt(envelope);
    assert.equal(receipt.status, 'failed');
    assert.deepEqual(receipt.valid_result_refs, []);
    assert.deepEqual(receipt.invalid_result_refs, refs);
    assert.deepEqual(receipt.errors, ['review_checks: ' + name + '=false']);
    assert.equal(validateValidationReceipt(summaryFor(envelope), envelope).pass, true);
  }));
}

test('incomplete questions preserve format-valid partial reports while overall status fails', () => withFixture(f => {
  f.audit.pass = false;
  f.audit.review_checks.all_questions_complete = false;
  const envelope = makeEnvelope(f), receipt = expectedValidationReceipt(envelope);
  assert.equal(receipt.status, 'failed');
  assert.deepEqual(receipt.valid_result_refs, refs);
  assert.deepEqual(receipt.invalid_result_refs, []);
  assert.deepEqual(receipt.errors, ['review_checks: all_questions_complete=false']);
  const summary = summaryFor(envelope);
  summary.coverage[0].review_status = '부분 완료';
  assert.equal(validateValidationReceipt(summary, envelope).pass, true);
}));

for (const [name, mutate] of [
  ['false passed status', receipt => {receipt.status = 'passed';}],
  ['missing error', receipt => {receipt.errors.pop();}],
  ['missing invalid ID', receipt => {receipt.invalid_result_refs = [];}],
  ['missing valid ID', receipt => {receipt.valid_result_refs.pop();}],
  ['changed hash', receipt => {receipt.report_sha256 = '0'.repeat(64);}],
  ['missing field', receipt => {delete receipt.scope;}],
  ['extra field', receipt => {receipt.extra = false;}],
  ['wrong type', receipt => {receipt.errors = receipt.errors.join('; ');}],
  ['changed array order', receipt => {receipt.valid_result_refs.reverse();}],
  ['premature summary passed', receipt => {receipt.summary_status = 'passed';}],
]) test('receipt rejects ' + name, () => withFixture(f => {
  const envelope = failedFixture(f), summary = summaryFor(envelope);
  mutate(summary.validation_receipt);
  const result = validateValidationReceipt(summary, envelope);
  assert.equal(result.pass, false);
  assert.ok(result.errors.some(error => error.includes('validation_receipt')), JSON.stringify(result));
  assert.deepEqual(result.expected, expectedValidationReceipt(envelope));
}));

for (const name of ['validation', 'format_validation']) test('forbidden extensions.' + name + ' is rejected even when false', () => withFixture(f => {
  const envelope = makeEnvelope(f), summary = summaryFor(envelope);
  summary.extensions = {[name]: false};
  const result = validateValidationReceipt(summary, envelope);
  assert.equal(result.pass, false);
  assert.ok(result.errors.some(error => error.includes('extensions.' + name)));
}));

for (const [name, mutate] of [
  ['decision 진행', summary => {summary.decision = '진행';}],
  ['top-level ready true', summary => {summary.ready_for_implementation_prompt = true;}],
  ['implementation ready true', summary => {summary.readiness.implementation_prompt.ready = true;}],
  ['review completion 전체', summary => {summary.review_completion = '전체';}],
]) test('failed required review rejects ' + name, () => withFixture(f => {
  const envelope = failedFixture(f), summary = summaryFor(envelope);
  mutate(summary);
  assert.equal(validateValidationReceipt(summary, envelope).pass, false);
}));

for (const [name, mutate] of [
  ['missing invalid row', summary => {summary.coverage.splice(1, 1);}],
  ['duplicate invalid row', summary => {summary.coverage.push(clone(summary.coverage[1]));}],
  ['wrong role', summary => {summary.coverage[1].role_id = roles[0];}],
  ['false valid state', summary => {summary.coverage[1].validation_state = 'valid';}],
  ['non-null result ref', summary => {summary.coverage[1].result_ref = refs[1];}],
  ['non-null review status', summary => {summary.coverage[1].review_status = '완료';}],
  ['non-unreviewed criterion', summary => {summary.coverage[1].criterion_status = '충족';}],
]) test('invalid coverage rejects ' + name, () => withFixture(f => {
  const envelope = failedFixture(f), summary = summaryFor(envelope);
  mutate(summary);
  const result = validateValidationReceipt(summary, envelope);
  assert.equal(result.pass, false);
  assert.ok(result.errors.some(error => error.includes('coverage')), JSON.stringify(result));
}));

for (const location of ['decision_basis', 'conflicts', 'unresolved', 'extensions']) test('invalid result cannot be adopted in ' + location, () => withFixture(f => {
  const envelope = failedFixture(f), summary = summaryFor(envelope);
  summary[location] = location === 'extensions' ? {nested: {result_refs: [refs[1]]}} : [{result_refs: [refs[1]]}];
  const result = validateValidationReceipt(summary, envelope);
  assert.equal(result.pass, false);
  assert.ok(result.errors.some(error => error.includes('invalid result_ref')), JSON.stringify(result));
}));

test('valid result evidence and unrelated prose are outside invalid evidence rejection', () => withFixture(f => {
  const envelope = failedFixture(f), summary = summaryFor(envelope);
  summary.decision_basis = [{result_refs: [refs[0]], explanation: 'Arbitrary prose says passed; this is not an NLP checker.'}];
  summary.extensions = {plain_note: 'Unstructured statement'};
  assert.equal(validateValidationReceipt(summary, envelope).pass, true);
}));

test('unavailable report has exact fixed receipt and accepts safe partial summary', () => {
  assert.deepEqual(expectedValidationReceipt(null), {source: 'review_validation', scope: 'plan_and_reviews', report_sha256: null, status: 'unavailable', valid_result_refs: [], invalid_result_refs: [], errors: ['review_validation unavailable'], summary_status: 'not_yet_validated'});
  const result = validateValidationReceipt(summaryFor(null), null);
  assert.equal(result.pass, true, JSON.stringify(result));
});

for (const [name, mutate] of [
  ['whole completion', summary => {summary.review_completion = '전체';}],
  ['proceed', summary => {summary.decision = '진행';}],
  ['top ready true', summary => {summary.ready_for_implementation_prompt = true;}],
  ['implementation ready true', summary => {summary.readiness.implementation_prompt.ready = true;}],
]) test('unavailable report rejects ' + name, () => {
  const summary = summaryFor(null);
  mutate(summary);
  assert.equal(validateValidationReceipt(summary, null).pass, false);
});

test('missing summary or missing receipt cannot pass', () => withFixture(f => {
  const envelope = makeEnvelope(f);
  assert.equal(validateValidationReceipt(null, envelope).pass, false);
  assert.equal(validateValidationReceipt({}, envelope).pass, false);
}));

for (const [name, mutate] of [
  ['forged report hash', envelope => {envelope.report_sha256 = '0'.repeat(64);}],
  ['self-consistent forged audit content', envelope => {envelope.report.plan.errors = ['forged']; envelope.report_sha256 = sha(canonical(envelope.report));}],
  ['forged source hash', envelope => {envelope.report.source_hashes[0].sha256 = 'a'.repeat(64); envelope.report_sha256 = sha(canonical(envelope.report));}],
  ['unknown envelope field', envelope => {envelope.extra = true;}],
]) test('fresh validation rejects ' + name, () => withFixture(f => {
  const envelope = makeEnvelope(f);
  mutate(envelope);
  const result = validateEnvelope(envelope, f.base, f.audit);
  assert.equal(result.pass, false);
  assert.ok(result.errors.length > 0);
}));

for (const source of ['outputs/01-plan.json', 'outputs/02-C2.json', 'inputs/01-plan.md', 'inputs/02-C2.md', 'payloads/01-plan.json', 'payloads/02-C2.json', 'case-packet.json', 'run-config.json']) {
  test('fresh validation rejects changed source bytes: ' + source, () => withFixture(f => {
    const envelope = makeEnvelope(f);
    fs.appendFileSync(path.join(f.base, source), '\n');
    assert.equal(validateEnvelope(envelope, f.base, f.audit).pass, false);
  }));
}

test('fresh validation rejects changed audit status and errors', () => withFixture(f => {
  const envelope = makeEnvelope(f);
  f.audit.pass = false;
  f.audit.reviews[0] = {criterion: 'C1', pass: false, errors: ['fresh failure']};
  f.audit.review_checks.all_six_valid = false;
  assert.equal(validateEnvelope(envelope, f.base, f.audit).pass, false);
}));

for (const [name, mutate] of [
  ['missing source', f => {fs.unlinkSync(path.join(f.base, 'payloads/02-C6.json'));}],
  ['malformed JSON', f => {f.write('outputs/02-C4.json', '{broken');}],
  ['non-object JSON', f => {f.write('outputs/02-C4.json', 'null');}],
  ['malformed embedded input JSON', f => {f.write('inputs/02-C2.md', '```json\n{broken\n```\n');}],
  ['packet mismatch', f => {f.write('case-packet.json', {...f.packet, case_id: 'other'});}],
  ['missing audit check', f => {delete f.audit.review_checks.no_new_evidence;}],
  ['missing audit review', f => {f.audit.reviews.pop();}],
  ['ambiguous audit review', f => {f.audit.reviews[1].criterion = 'C1';}],
  ['missing assignment slot', f => {f.plan.assignments.pop(); f.write('outputs/01-plan.json', f.plan);}],
]) test(name + ' cannot produce a false passed envelope', () => withFixture(f => {
  mutate(f);
  assert.throws(() => createValidationEnvelope(f.base, f.audit), /source|JSON|packet|audit|assignment/i);
  const result = validateEnvelope(null, f.base, f.audit);
  assert.equal(result.pass, false);
  assert.ok(result.errors.length > 0);
}));

test('a failed top-level audit cannot be upgraded to passed', () => withFixture(f => {
  f.audit.pass = false;
  const envelope = makeEnvelope(f);
  assert.equal(envelope.report.status, 'failed');
  assert.equal(expectedValidationReceipt(envelope).status, 'failed');
}));
