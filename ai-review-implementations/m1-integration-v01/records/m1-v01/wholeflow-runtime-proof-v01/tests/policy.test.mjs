import assert from 'node:assert/strict';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {syncBuiltinESMExports} from 'node:module';
import test from 'node:test';

const root = path.resolve(import.meta.dirname, '..');
const base = path.dirname(root);
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const read = relative => fs.readFileSync(path.join(root, relative));
const json = relative => JSON.parse(read(relative));
const required = [
  'policy/boundaries.json', 'policy/meaning-judgment-policy.json', 'policy/materials.mjs',
  'profile.json', 'base-pins.json', 'source-files.json', 'dependency-files.json', 'tests/policy.test.mjs',
  'policy/request-binding.mjs', 'policy/f01-prompt.mjs', 'policy/f01-policy-binding.json', 'policy/f01-prompt-lock.json',
  'f01/meaning-validator.mjs', 'f01/session.mjs', 'conversation/conversations.mjs', 'attribution-factory.mjs', 'prompt.mjs',
  'tests/f01-binding.test.mjs', 'source-provenance.json',
  'prompt-overlay/materials.mjs', 'prompt-overlay/contract.mjs', 'prompt-overlay/factory.mjs', 'prompt-overlay/trace.mjs',
  'prompt-overlay/index.mjs', 'prompt-overlay/pins.mjs', 'prompt-overlay/bindings.json', 'prompt-overlay/source-lock.json',
  'prompt-overlay/n05_generation.txt', 'prompt-overlay/n05_meaning.txt', 'prompt-overlay/baseline_generation.txt', 'prompt-overlay/baseline_meaning.txt',
  'wiring/base-slot-binding.mjs', 'wiring/slot-binding.mjs', 'tests/prompt-wire.test.mjs',
  'checker/applied-expectations.json', 'checker/scoped-confirmations.json', 'checker/expectations.mjs', 'checker/report.mjs', 'checker/execution-binding.mjs', 'tests/expectations.test.mjs',
  'controller/runner.mjs', 'controller/report.mjs', 'controller/failure-evidence.mjs', 'controller/inspection-worker.mjs', 'controller/inspection-worker-entry.mjs', 'controller/routing-hold-policy.mjs',
  'wiring/base-bindings.mjs', 'wiring/bindings.mjs', 'wiring/contract.json', 'wiring/runtime-dependencies.json',
  'observation/report-base.mjs', 'observation/f01-diagnostics.mjs', 'observation/routing-hold-evidence.mjs', 'observation/expectation-sidecar.mjs',
  'pipeline/evaluate.mjs', 'pipeline/final-base.mjs', 'pipeline/final-report.mjs', 'diagnostic-display.mjs', 'source.mjs', 'source-manifest.json', 'prepared-plan.json',
  'tests/fixtures.mjs', 'tests/report.test.mjs', 'tests/fullflow.test.mjs',
  'entrypoint/evaluate.mjs', 'entrypoint/prepare-evaluation.mjs', 'entrypoint/probe.mjs', 'entrypoint/build-local.mjs',
  'evaluation-binding.mjs', 'preparation.mjs', 'probe.mjs', 'runtime/control-records.mjs', 'runtime/execute-once.py', 'runtime/paths.mjs',
  'runtime/preparation-inputs.json', 'runtime/runtime-selection.json', 'runtime/prepare-safe-evaluation.mjs', 'runtime/run-safe-evaluation.mjs',
  'runtime/final-proof.mjs', 'runtime/readiness.mjs', 'runtime/local-check-contract.json', 'runtime/source-edges.mjs', 'runtime/source-edges.json',
  'tests/control-restoration.test.mjs', 'tests/execute-once.test.py', 'tests/runtime-fixtures.mjs', 'tests/runtime-inventory.test.mjs',
  'tests/source-closure.test.mjs', 'tests/readiness.test.mjs'
];
const expectedRoles = ['f01_generation', 'f01_meaning', 'n05_generation', 'n05_meaning', 'baseline_generation', 'baseline_meaning'];
const expectedRules = {
  f01_generation: ['SB01', 'SB02', 'SB05'],
  f01_meaning: ['SB01', 'SB02', 'SB05'],
  n05_generation: ['SB01', 'SB02', 'SB03', 'SB04'],
  n05_meaning: ['SB01', 'SB02', 'SB03', 'SB04', 'SB06'],
  baseline_generation: ['SB01', 'SB02', 'SB03', 'SB04', 'SB05'],
  baseline_meaning: ['SB01', 'SB02', 'SB03', 'SB04', 'SB05', 'SB06']
};
let api;
const getApi = () => { assert.ok(api, 'Task 1 shared policy renderer is not implemented'); return api; };

test('Task 7 artifacts include protected runtime and inactive preparation entrypoints', () => {
  for (const relative of required) assert.ok(fs.existsSync(path.join(root, relative)), `Missing Task 7 artifact: ${relative}`);
});

test('module import is read-only under the no-model preload', async () => {
  assert.ok(Array.isArray(globalThis.localForbiddenAttempts), 'Run this file with the existing no-model preload');
  assert.ok(fs.existsSync(path.join(root, 'policy/materials.mjs')), 'Task 1 shared policy renderer is not implemented');
  const attemptedWrites = [], restores = [];
  for (const object of [fs, fsp]) {
    for (const name of ['writeFile', 'writeFileSync', 'appendFile', 'appendFileSync', 'mkdir', 'mkdirSync', 'rm', 'rmSync', 'unlink', 'unlinkSync', 'rename', 'renameSync', 'copyFile', 'copyFileSync', 'createWriteStream', 'truncate', 'truncateSync']) {
      if (typeof object[name] !== 'function') continue;
      const original = object[name];
      object[name] = () => { attemptedWrites.push(name); throw new Error(`Forbidden import write: ${name}`); };
      restores.push(() => { object[name] = original; });
    }
  }
  syncBuiltinESMExports();
  try { api = await import('../policy/materials.mjs'); }
  finally { restores.reverse().forEach(restore => restore()); syncBuiltinESMExports(); }
  assert.deepEqual(attemptedWrites, []);
  assert.deepEqual(globalThis.localForbiddenAttempts, []);
});

test('six frozen roles route the single SB definitions exactly once', () => {
  const material = getApi(), policy = json('policy/boundaries.json');
  assert.deepEqual(material.roles, expectedRoles);
  assert.equal(Object.isFrozen(material.roles), true);
  assert.throws(() => material.roles.push('new_role'), TypeError);
  for (const role of expectedRoles) {
    const text = material.renderBoundaryPolicy(role);
    assert.equal(text.split('[M1-SEMANTIC-BOUNDARY-0.1]').length - 1, 1);
    assert.equal(text.split('[/M1-SEMANTIC-BOUNDARY-0.1]').length - 1, 1);
    assert.deepEqual([...text.matchAll(/^(SB\d{2}):/gmu)].map(match => match[1]), expectedRules[role]);
    assert.equal(text, ['[M1-SEMANTIC-BOUNDARY-0.1]', ...policy.rules.filter(rule => rule.roles.includes(role)).map(rule => `${rule.id}: ${rule.text}`), '[/M1-SEMANTIC-BOUNDARY-0.1]'].join('\n'));
  }
  for (const role of [undefined, null, '', 'answer_routing', 'f01_unknown', '__proto__']) {
    assert.throws(() => material.renderBoundaryPolicy(role), {code: 'SEMANTIC_BOUNDARY_ROLE_INVALID'});
  }
});

test('J01-J09 bytes and rendered markers/scope/rules match v03 exactly', async () => {
  const material = getApi();
  const original = fs.readFileSync(path.join(base, 'wholeflow-attribution-regression-live-v03/meaning-judgment-policy.json'));
  assert.deepEqual(read('policy/meaning-judgment-policy.json'), original);
  const legacy = await import('../../wholeflow-attribution-regression-live-v03/meaning-judgment-policy.mjs');
  assert.equal(material.renderJudgmentPolicy('f01_meaning'), legacy.renderMeaningPolicy());
  assert.deepEqual([...material.renderJudgmentPolicy('f01_meaning').matchAll(/^(J\d{2}):/gmu)].map(match => match[1]), Array.from({length: 9}, (_, index) => `J0${index + 1}`));
});

test('N05 and baseline J blocks select exact common source rules and pin the selection', () => {
  const material = getApi(), judgment = json('policy/meaning-judgment-policy.json');
  const commonIds = ['J01', 'J02', 'J03', 'J04', 'J05', 'J08', 'J09'];
  const expectedSelections = Object.fromEntries(expectedRoles.map(role => [role, !role.endsWith('_meaning') ? [] : role === 'f01_meaning' ? Array.from({length: 9}, (_, index) => `J0${index + 1}`) : commonIds]));
  for (const role of ['n05_meaning', 'baseline_meaning']) {
    const text = material.renderJudgmentPolicy(role);
    assert.deepEqual([...text.matchAll(/^(J\d{2}):/gmu)].map(match => match[1]), commonIds);
    assert.equal(text, ['[의미 판정 상태 구분 — ' + judgment.policy_id + ']', judgment.scope, ...judgment.rules.filter(rule => commonIds.includes(rule.slice(0, 3))), '[의미 판정 상태 구분 끝 — ' + judgment.policy_id + ']'].join('\n'));
    assert.doesNotMatch(text, /^(?:J06|J07):/mu);
  }
  assert.deepEqual(material.inspectPolicy().judgment_rule_ids_by_role, expectedSelections);
  for (const role of ['f01_generation', 'n05_generation', 'baseline_generation', '', undefined, 'answer_routing']) {
    assert.throws(() => material.renderJudgmentPolicy(role), {code: 'SEMANTIC_BOUNDARY_ROLE_INVALID'});
  }
});

test('role renderer combines one SB block and meaning-only J blocks without duplication', () => {
  const material = getApi();
  assert.equal(typeof material.renderRolePolicy, 'function');
  for (const role of expectedRoles) {
    const text = material.renderRolePolicy(role), isMeaning = role.endsWith('_meaning');
    assert.equal(text, material.renderBoundaryPolicy(role) + (isMeaning ? '\n\n' + material.renderJudgmentPolicy(role) : ''));
    assert.equal(text.split('[M1-SEMANTIC-BOUNDARY-0.1]').length - 1, 1);
    assert.equal(text.split('[의미 판정 상태 구분 — ').length - 1, isMeaning ? 1 : 0);
    assert.equal(text.split('[의미 판정 상태 구분 끝 — ').length - 1, isMeaning ? 1 : 0);
  }
  assert.throws(() => material.renderRolePolicy('answer_routing'), {code: 'SEMANTIC_BOUNDARY_ROLE_INVALID'});
});

test('F01 envelope binds deterministic boundary-then-J bytes and both exact texts', () => {
  const material = getApi(), envelope = material.f01MeaningEnvelope();
  assert.deepEqual(Object.keys(envelope).sort(), ['sha256', 'text', 'version']);
  assert.equal(envelope.version, 'M1-SEMANTIC-BOUNDARY-0.1');
  assert.equal(envelope.sha256, hash(Buffer.concat([read('policy/boundaries.json'), read('policy/meaning-judgment-policy.json')])));
  assert.equal(envelope.text, material.renderBoundaryPolicy('f01_meaning') + '\n\n' + material.renderJudgmentPolicy('f01_meaning'));
  assert.equal(material.validateF01MeaningEnvelope(envelope), true);
  for (const changed of [
    {...envelope, version: 'F01-MEANING-JUDGMENT-SCOPE-0.1'},
    {...envelope, sha256: '0'.repeat(64)},
    {...envelope, text: envelope.text + '\n' + material.renderBoundaryPolicy('f01_meaning')},
    {...envelope, text: material.renderBoundaryPolicy('f01_meaning')},
    {...envelope, extra: true}
  ]) assert.throws(() => material.validateF01MeaningEnvelope(changed), {code: 'SEMANTIC_BOUNDARY_ENVELOPE_INVALID'});
});

test('malformed/missing/duplicate/unknown policy structures fail closed', () => {
  const material = getApi(), boundary = json('policy/boundaries.json'), judgment = read('policy/meaning-judgment-policy.json');
  const encode = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
  const malformed = [];
  for (const mutate of [
    value => { value.extra = true; },
    value => { value.rules.pop(); },
    value => { value.rules[1] = structuredClone(value.rules[0]); },
    value => { value.rules[0].roles.push(value.rules[0].roles[0]); },
    value => { value.rules[0].roles[0] = 'answer_routing'; },
    value => { value.rules[0].text = ''; },
    value => { value.rules[0].text += '[M1-SEMANTIC-BOUNDARY-0.1]'; }
  ]) { const value = structuredClone(boundary); mutate(value); malformed.push(encode(value)); }
  malformed.push(Buffer.from('{'));
  for (const boundaryRaw of malformed) {
    assert.throws(() => material.validatePolicySources({boundaryRaw, judgmentRaw: judgment}), {code: 'SEMANTIC_BOUNDARY_POLICY_INVALID'});
  }
  const invalidJudgment = JSON.parse(judgment);
  invalidJudgment.rules[1] = invalidJudgment.rules[0];
  assert.throws(() => material.validatePolicySources({boundaryRaw: read('policy/boundaries.json'), judgmentRaw: encode(invalidJudgment)}), {code: 'SEMANTIC_BOUNDARY_POLICY_INVALID'});
});

test('valid JSON with changed source bytes cannot acquire the pinned policy identity', () => {
  const material = getApi(), boundaryRaw = read('policy/boundaries.json'), judgmentRaw = read('policy/meaning-judgment-policy.json');
  assert.equal(material.validatePolicySources({boundaryRaw, judgmentRaw}), true);
  for (const changed of [
    {boundaryRaw: Buffer.concat([boundaryRaw, Buffer.from(' ')]), judgmentRaw},
    {boundaryRaw, judgmentRaw: Buffer.concat([judgmentRaw, Buffer.from(' ')])},
    {boundaryRaw: Buffer.from(boundaryRaw.toString('utf8').replace('SB01', 'SB99')), judgmentRaw}
  ]) assert.throws(() => material.validatePolicySources(changed));
});

test('every public render rejects observed source or manifest drift without mutating originals', () => {
  const material = getApi();
  for (const relative of ['policy/boundaries.json', 'policy/meaning-judgment-policy.json', 'source-files.json', 'base-pins.json']) {
    const target = path.resolve(root, relative), originalRead = fs.readFileSync;
    fs.readFileSync = function(file, ...args) {
      const bytes = originalRead.call(this, file, ...args);
      return typeof file === 'string' && path.resolve(file) === target ? Buffer.concat([Buffer.from(bytes), Buffer.from(' ')]) : bytes;
    };
    try {
      for (const action of [() => material.inspectPolicy(), () => material.renderBoundaryPolicy('n05_meaning'), () => material.renderJudgmentPolicy('f01_meaning'), () => material.renderRolePolicy('baseline_meaning'), () => material.f01MeaningEnvelope()]) {
        assert.throws(action, {code: 'SEMANTIC_BOUNDARY_BINDING_INVALID'});
      }
    } finally { fs.readFileSync = originalRead; }
    assert.equal(material.inspectPolicy().policy_id, 'M1-SEMANTIC-BOUNDARY-0.1');
  }
});

test('private provenance and original contracts remain byte-identical', () => {
  getApi();
  const pins = json('base-pins.json');
  assert.equal(pins.model_visible, false);
  for (const pin of pins.files) {
    const bytes = fs.readFileSync(pin.record_ref);
    assert.equal(bytes.length, pin.bytes, pin.kind);
    assert.equal(hash(bytes), pin.sha256, pin.kind);
  }
  const byKind = new Map(pins.files.map(pin => [pin.kind, pin]));
  for (const kind of ['attribution_policy', 'attribution_prompt_lock', 'judgment_policy', 'f01_input_schema', 'f01_output_schema', 'f01_meaning_schema_source', 'f01_stage_policy', 'n05_output_contract', 'n05_meaning_schema', 'baseline_output_contract', 'baseline_meaning_schema', 'd07_policy', 'approval_scope_ledger', 'control_restoration']) {
    assert.ok(byKind.has(kind), `Missing original provenance: ${kind}`);
  }
  const lock = JSON.parse(fs.readFileSync(byKind.get('attribution_prompt_lock').record_ref));
  for (const pin of lock.files) {
    assert.equal(hash(fs.readFileSync(pin.record_ref)), pin.sha256);
    assert.ok(pins.files.some(basePin => basePin.record_ref === pin.record_ref && basePin.sha256 === pin.sha256));
  }
  const stage = JSON.parse(fs.readFileSync(byKind.get('f01_stage_policy').record_ref));
  assert.deepEqual(Object.keys(stage.stages), ['current_result', 'later_review']);
});

test('model views have no ledger, future case answers, private paths, or cross-role schema additions', () => {
  const material = getApi();
  const boundaryTexts = expectedRoles.map(role => material.renderBoundaryPolicy(role));
  const views = [...boundaryTexts, ...expectedRoles.map(role => material.renderRolePolicy(role)), material.f01MeaningEnvelope().text];
  // D07-MEANING-POLICY-0.5 is a required policy identity, not a case expectation.
  const privateTokens = /\b(?:AC|AG)\d{2}\b|\b(?:D(?!07-MEANING-POLICY)\d{2}|[PX]\d{2})\b|C39-|user-confirmations|approved5|approved_case|C:[\\/]|record_ref|expected_item_ids\s*:/u;
  for (const view of views) assert.equal(privateTokens.test(view), false);
  for (const role of ['n05_generation', 'n05_meaning', 'baseline_generation', 'baseline_meaning']) {
    assert.doesNotMatch(material.renderRolePolicy(role), /explicit_unknown|unlinked_claims_unknown/);
  }
  assert.equal(json('base-pins.json').approval_scope.past_judgments, 5);
  assert.equal(json('base-pins.json').approval_scope.prospective_rules, 1);
  assert.equal(json('base-pins.json').approval_scope.blanket_acceptance, false);
  // Compare privately; neither the content nor a matching value is printed on failure.
  const ledgerPin = json('base-pins.json').files.find(pin => pin.kind === 'approval_scope_ledger');
  const ledger = JSON.parse(fs.readFileSync(ledgerPin.record_ref));
  const strings = value => typeof value === 'string' ? [value] : value && typeof value === 'object' ? Object.values(value).flatMap(strings) : [];
  for (const privateText of strings(ledger).filter(value => value.length >= 24)) {
    assert.ok(!views.some(view => view.includes(privateText)), 'Private ledger text copied into a model-facing policy view');
  }
});

test('Task 7 inventory is exact and separates source closure from execution authority', () => {
  getApi();
  const profile = json('profile.json'), manifest = json('source-files.json'), dependencies = json('dependency-files.json');
  assert.equal(profile.status, 'task07_final_source_and_inactive_readiness');
  assert.deepEqual(profile.invariants, {automatic_retries: 0, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false});
  assert.equal(profile.final_wholeflow_closure, true);
  assert.equal(profile.model_calls, 0);
  assert.equal(profile.actual_execution_authority, false);
  assert.deepEqual(manifest.files.map(file => file.path).sort(), required.filter(name => name !== 'source-files.json').sort());
  for (const file of manifest.files) {
    const bytes = read(file.path);
    assert.equal(hash(bytes), file.sha256, file.path);
    assert.equal(bytes.length, file.bytes, file.path);
  }
  assert.equal(manifest.final_wholeflow_closure, false);
  assert.equal(dependencies.final_wholeflow_closure, false);
  for (const usage of ['runtime_primitive_import', 'test_legacy_renderer', 'test_no_model_preload', 'task02_external_import', 'task02_derivative_source']) {
    assert.ok(dependencies.files.some(file => file.usage === usage), `Missing dependency category: ${usage}`);
  }
  assert.equal(new Set(dependencies.files.map(file => file.record_ref)).size, dependencies.files.length);
  for (const relative of required.filter(name => name.endsWith('.mjs'))) {
    const source = read(relative).toString('utf8');
    for (const match of source.matchAll(/(?:from\s*|import\s*\()\s*['"]([^'"]+)['"]/gu)) {
      if (!match[1].startsWith('.')) continue;
      const target = path.resolve(path.dirname(path.join(root, relative)), match[1]);
      if (!path.relative(root, target).startsWith('..')) continue;
      assert.ok(dependencies.files.some(file => file.record_ref === target), `Unpinned direct external import: ${relative}: ${match[1]}`);
    }
  }
  for (const pin of dependencies.files) assert.equal(hash(fs.readFileSync(pin.record_ref)), pin.sha256);
  assert.deepEqual(globalThis.localForbiddenAttempts, []);
});
