import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { SCHEMA, VERSIONS, CATALOG, SUMMARY_FIELDS, strictParse, shapeErrors } from '../src/contracts.mjs';

const fixtures = JSON.parse(readFileSync(new URL('../fixtures/p1-examples.json', import.meta.url), 'utf8'));
const sourceSchema = JSON.parse(readFileSync(new URL('../schema/contract.json', import.meta.url), 'utf8'));
const bytes = (text) => Buffer.from(text, 'utf8');
const identity = structuredClone(fixtures['EX-INPUT'].request_identity);
const artifact = { record_ref: 'local-test:artifact', sha256: 'a'.repeat(64), bytes: 10 };
const receive = {
  schema_version: 'N05-RECEIVE-0.1', request_identity: identity,
  versions: fixtures['EX-INPUT'].versions, f01_handoff: artifact,
  f01_artifacts: { input: artifact, output: artifact, model_report: artifact, acceptance: artifact, state: artifact },
  review_evidence: { ai_request: null, ai_response: null, user_final: null },
  current_control: {
    revision: 1, control: 'none', pending_change: false, pending_block: false,
    next_review_authorized: true, authorization_ref: artifact, observed_at: '2026-12-02T00:00:00+09:00',
    input_status: 'complete', budget: { mode: 'record_only', status: 'not_applicable', policy_ref: null },
  },
};
const semantic = {
  schema_version: 'N05-SEMANTIC-0.1', record_kind: 'illustrative', request_identity: identity,
  actor: 'ai', rubric_version: 'N05-MEANING-0.1',
  subjects: { model_input: artifact, raw_model_output: artifact, published_report: null },
  verdicts: Array.from({ length: 8 }, (_, i) => ({ check_id: `N05-M0${i + 1}`, status: 'aligned', reason: 'Local shape example only.', source_refs: [] })),
  actor_record: artifact,
};
const roots = {
  ReceiveInput: receive, ModelInput: fixtures['EX-INPUT'], ModelOutput: fixtures['EX-OUTPUT'],
  CheckRecord: fixtures['EX-GATE'], RunResult: fixtures['EX-FAILED-RUN'], SemanticRecord: semantic,
};

test('exports the unchanged schema and fixed contract values', () => {
  assert.deepEqual(SCHEMA, sourceSchema);
  assert.deepEqual(VERSIONS, fixtures['EX-INPUT'].versions);
  assert.deepEqual(CATALOG, fixtures['EX-INPUT'].review_catalog);
  assert.deepEqual(SUMMARY_FIELDS, ['goal', 'background', 'expected_result', 'use_context', 'scope_in', 'scope_out', 'key_conditions', 'done_criteria']);
});

test('strictParse preserves Unicode, nested JSON, and own __proto__ keys', () => {
  const parsed = strictParse(bytes('{"한글":"자료 😀","a":[true,false,null,-1.25e2,{"x":3}],"__proto__":{"polluted":true}}'));
  assert.equal(parsed['한글'], '자료 😀');
  assert.deepEqual(parsed.a, [true, false, null, -125, { x: 3 }]);
  assert.equal(Object.hasOwn(parsed, '__proto__'), true);
  assert.equal({}.polluted, undefined);
});

for (const invalid of [
  '{"a":1,"a":2}', '{"a":1,"\\u0061":2}', '{"a":{"b":1,"b":2}}',
  '{"a":[{"b":1,"\\u0062":2}]}', '{} {}', '{} trailing', '[]', 'null', 'true', '"text"',
  '{"a":01}', '{"a":1,}', '{a:1}', '{"a":NaN}', '{"a":Infinity}',
  '{"a":"raw\nline"}', '{"a":"\\x41"}', '{"a":', '\uFEFF{}', '\u00A0{}',
]) test(`strictParse rejects malformed or non-object JSON ${JSON.stringify(invalid)}`, () => {
  assert.throws(() => strictParse(bytes(invalid)));
});

test('strictParse rejects invalid UTF-8 instead of replacement characters', () => {
  assert.throws(() => strictParse(Buffer.from([0x7b, 0x22, 0x61, 0x22, 0x3a, 0x22, 0xc3, 0x28, 0x22, 0x7d])));
});

test('strictParse accepts valid whitespace and does not reject equal keys in separate objects', () => {
  assert.deepEqual(strictParse(bytes(' \t\r\n{"a":{"x":1},"b":{"x":2}}\n')), { a: { x: 1 }, b: { x: 2 } });
});

for (const [name, value] of Object.entries(roots)) {
  test(`${name} passes its named shape and the six-root contract`, () => {
    assert.deepEqual(shapeErrors(name, value), []);
    assert.deepEqual(shapeErrors(SCHEMA, value), []);
  });
  test(`${name} rejects added and missing root fields`, () => {
    const extra = { ...structuredClone(value), model_claims_passed: true };
    assert.ok(shapeErrors(name, extra).length > 0);
    assert.ok(shapeErrors(SCHEMA, extra).length > 0);
    const missing = structuredClone(value);
    delete missing.schema_version;
    assert.ok(shapeErrors(name, missing).length > 0);
  });
}

test('shape errors reject blank text, wrong enums, array shape, number limits, and null relationships', () => {
  for (const mutate of [
    (o) => { o.review.classification.reason = ' \t\n'; },
    (o) => { o.review.classification.type = 'service'; },
    (o) => { o.review.findings = {}; },
    (o) => { o.review.next_actions[0].order = 0; },
    (o) => { o.review.next_actions[0].order = 1.2; },
    (o) => { o.review.next_actions[0].needed_materials = []; },
    (o) => { o.review = null; },
    (o) => { o.mode = 'f01_recheck_required'; },
    (o) => { o.review.findings[0].supports[0].line_start = '1'; },
  ]) {
    const output = structuredClone(roots.ModelOutput); mutate(output);
    assert.ok(shapeErrors('ModelOutput', output).length > 0);
  }
});

test('input shape enforces the full fixed catalog including question text', () => {
  const input = structuredClone(roots.ModelInput);
  input.review_catalog[0].questions[0] += ' changed';
  assert.ok(shapeErrors('ModelInput', input).length > 0);
});

test('the schema subset fails closed on unknown definitions, refs, and keywords even in unselected branches', () => {
  for (const schema of [
    'MissingDefinition', { $ref: '#/definitions/MissingDefinition' }, { type: 'string', format: 'email' },
    { anyOf: [{ type: 'string' }, { type: 'null', unnoticed: true }] },
    { type: 'object', properties: { unused: { type: 'string', unknown: true } } },
    { if: { const: 'x' }, then: { unexpected: true } },
  ]) assert.ok(shapeErrors(schema, 'value').length > 0, JSON.stringify(schema));
});

test('subset supports const/enum deep equality, oneOf exclusivity, and allOf conditionals', () => {
  assert.deepEqual(shapeErrors({ const: { a: 1, b: [2] } }, { b: [2], a: 1 }), []);
  assert.ok(shapeErrors({ enum: [{ a: 1 }] }, { a: 2 }).length);
  assert.ok(shapeErrors({ oneOf: [{ type: 'string' }, { type: 'string' }] }, 'same').length);
  assert.ok(shapeErrors({ allOf: [{ type: 'integer' }, { minimum: 3 }] }, 2).length);
  assert.ok(shapeErrors({ type: 'number' }, Infinity).length);
  assert.deepEqual(shapeErrors({ type: 'string', minLength: 1 }, '😀'), []);
  assert.ok(shapeErrors({ type: 'string', minLength: 2 }, '😀').length);
});

test('schema audit rejects recursive refs even when the recursive property is unused', () => {
  const schema = {
    type: 'object', properties: { unused: { $ref: '#/definitions/Loop' } },
    definitions: { Loop: { $ref: '#/definitions/Loop' } },
  };
  assert.ok(shapeErrors(schema, {}).some((error) => /recursive schema/u.test(error)));
});

test('schema audit rejects mutual recursion even in an unselected conditional branch', () => {
  const schema = {
    if: { const: 'never selected' }, then: { $ref: '#/definitions/A' },
    definitions: { A: { $ref: '#/definitions/B' }, B: { $ref: '#/definitions/A' } },
  };
  assert.ok(shapeErrors(schema, {}).some((error) => /recursive schema/u.test(error)));
});

test('schema audit allows nonrecursive shared refs in multiple properties', () => {
  const schema = {
    type: 'object', properties: { first: { $ref: '#/definitions/Shared' }, second: { $ref: '#/definitions/Shared' } },
    definitions: { Shared: { type: 'string', minLength: 1 } },
  };
  assert.deepEqual(shapeErrors(schema, { first: 'A', second: 'B' }), []);
});

for (const token of [
  '9007199254740992', '9007199254740993', '-9007199254740993',
  '1.0000000000000001', '1.00000000000000001', '10000000000000001e-16',
  '0.99999999999999999', '1e-400', '-1e-400',
]) test(`strictParse rejects integer precision loss in numeric token ${token}`, () => {
  assert.throws(() => strictParse(bytes(`{"value":${token}}`)), /integer|precision/u);
});

test('strictParse accepts exactly represented safe integer forms and ordinary fractions', () => {
  for (const [token, expected] of [
    ['1', 1], ['1.0', 1], ['1e0', 1], ['10e-1', 1], ['100e-2', 1],
    ['9007199254740991', Number.MAX_SAFE_INTEGER], ['-9007199254740991', Number.MIN_SAFE_INTEGER],
    ['-0.0', -0], ['0e1000', 0], ['1e-2', 0.01], ['-0.125', -0.125],
  ]) assert.deepEqual(strictParse(bytes(`{"value":${token}}`)), { value: expected });
});

test('integer schema types reject unsafe in-memory integer values', () => {
  assert.ok(shapeErrors({ type: 'integer' }, 9007199254740992).length);
  assert.ok(shapeErrors({ type: 'integer' }, -9007199254740992).length);
  assert.deepEqual(shapeErrors({ type: 'integer' }, Number.MAX_SAFE_INTEGER), []);
});
