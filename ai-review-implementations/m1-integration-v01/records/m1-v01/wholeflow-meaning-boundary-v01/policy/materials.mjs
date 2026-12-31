import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {hash, descriptor, verifyPin, freeze} from '../../wholeflow-attribution-regression-live-v03/core.mjs';

export const roles = Object.freeze([
  'f01_generation', 'f01_meaning', 'n05_generation', 'n05_meaning', 'baseline_generation', 'baseline_meaning'
]);
export const BOUNDARY_POLICY_VERSION = 'M1-SEMANTIC-BOUNDARY-0.1';
const JUDGMENT_POLICY_VERSION = 'F01-MEANING-JUDGMENT-SCOPE-0.1';
const root = path.resolve(import.meta.dirname, '..');
const sourceManifestPath = path.join(root, 'source-files.json');
const sourceManifestRef = descriptor(sourceManifestPath);
const sourceManifest = freeze(JSON.parse(fs.readFileSync(sourceManifestPath)));
assert.equal(sourceManifest.schema_version, 'M1-SEMANTIC-BOUNDARY-SOURCES-0.1');
assert.equal(sourceManifest.final_wholeflow_closure, false);
assert.ok(Array.isArray(sourceManifest.files));
const localPins = sourceManifest.files.map(file => {
  assert.equal(typeof file.path, 'string');
  const target = path.resolve(root, file.path), relative = path.relative(root, target);
  assert.ok(relative && !relative.startsWith('..') && !path.isAbsolute(relative), 'Source path must stay in this package');
  return freeze({record_ref: target, sha256: file.sha256, bytes: file.bytes});
});
assert.equal(new Set(localPins.map(pin => pin.record_ref)).size, localPins.length, 'Duplicate source pin');
localPins.forEach(verifyPin);
const localPin = relative => {
  const pin = localPins.find(value => value.record_ref === path.join(root, relative));
  assert.ok(pin, `Missing source pin: ${relative}`);
  return pin;
};
const basePins = freeze(JSON.parse(fs.readFileSync(path.join(root, 'base-pins.json'))));
const dependencyPins = freeze(JSON.parse(fs.readFileSync(path.join(root, 'dependency-files.json'))));
assert.equal(basePins.schema_version, 'M1-SEMANTIC-BOUNDARY-BASE-PINS-0.1');
assert.equal(basePins.model_visible, false);
assert.equal(dependencyPins.schema_version, 'M1-SEMANTIC-BOUNDARY-DEPENDENCIES-0.1');
assert.equal(dependencyPins.final_wholeflow_closure, false);
const boundaryRef = localPin('policy/boundaries.json');
const judgmentRef = localPin('policy/meaning-judgment-policy.json');
const originalJudgmentRef = basePins.files.find(pin => pin.kind === 'judgment_policy');
assert.ok(originalJudgmentRef, 'Missing original J policy pin');
assert.equal(judgmentRef.sha256, originalJudgmentRef.sha256, 'J policy copy differs from original');
assert.equal(judgmentRef.bytes, originalJudgmentRef.bytes, 'J policy copy size differs from original');
const boundaryRaw = fs.readFileSync(boundaryRef.record_ref);
const judgmentRaw = fs.readFileSync(judgmentRef.record_ref);

function failure(code, message, cause) {
  return Object.assign(new Error(message, {cause}), {code});
}

function exactKeys(value, keys) {
  assert.ok(value && typeof value === 'object' && !Array.isArray(value));
  assert.deepEqual(Object.keys(value).sort(), [...keys].sort());
}

function plainText(value) {
  assert.ok(typeof value === 'string' && value.trim().length > 0, 'Nonempty policy text required');
  assert.ok(!value.includes(`[${BOUNDARY_POLICY_VERSION}]`) && !value.includes(`[/${BOUNDARY_POLICY_VERSION}]`), 'Nested boundary block is forbidden');
  assert.ok(!value.includes('[의미 판정 상태 구분'), 'Nested judgment block is forbidden');
}

function parseBoundary(raw) {
  assert.ok(raw instanceof Uint8Array, 'Policy source bytes required');
  const policy = JSON.parse(Buffer.from(raw).toString('utf8'));
  exactKeys(policy, ['policy_id', 'rules']);
  assert.equal(policy.policy_id, BOUNDARY_POLICY_VERSION);
  assert.ok(Array.isArray(policy.rules));
  assert.deepEqual(policy.rules.map(rule => rule.id), ['SB01', 'SB02', 'SB03', 'SB04', 'SB05', 'SB06']);
  for (const rule of policy.rules) {
    exactKeys(rule, ['id', 'roles', 'text']);
    assert.ok(Array.isArray(rule.roles) && rule.roles.length > 0);
    assert.equal(new Set(rule.roles).size, rule.roles.length, 'Duplicate role');
    assert.ok(rule.roles.every(role => roles.includes(role)), 'Unknown role');
    plainText(rule.text);
  }
  return policy;
}

function parseJudgment(raw) {
  assert.ok(raw instanceof Uint8Array, 'Policy source bytes required');
  const policy = JSON.parse(Buffer.from(raw).toString('utf8'));
  exactKeys(policy, ['policy_id', 'scope', 'rules']);
  assert.equal(policy.policy_id, JUDGMENT_POLICY_VERSION);
  plainText(policy.scope);
  assert.ok(Array.isArray(policy.rules) && policy.rules.length === 9);
  policy.rules.forEach((rule, index) => {
    plainText(rule);
    assert.ok(rule.startsWith(`J0${index + 1}: `), 'Missing, duplicate, or out-of-order J rule');
  });
  return policy;
}

/** Structural/source binding only. This function does not classify natural language. */
export function validatePolicySources({boundaryRaw: boundaryBytes, judgmentRaw: judgmentBytes} = {}) {
  try {
    parseBoundary(boundaryBytes);
    parseJudgment(judgmentBytes);
    for (const [bytes, pin] of [[boundaryBytes, boundaryRef], [judgmentBytes, judgmentRef]]) {
      assert.equal(bytes.length, pin.bytes, 'Policy source byte count changed');
      assert.equal(hash(bytes), pin.sha256, 'Policy source digest changed');
    }
  } catch (cause) {
    throw failure('SEMANTIC_BOUNDARY_POLICY_INVALID', 'Malformed or changed semantic boundary policy source', cause);
  }
  return true;
}

validatePolicySources({boundaryRaw, judgmentRaw});
const boundary = freeze(parseBoundary(boundaryRaw));
const judgment = freeze(parseJudgment(judgmentRaw));
const commonJudgmentIds = Object.freeze(['J01', 'J02', 'J03', 'J04', 'J05', 'J08', 'J09']);
const judgmentRuleIdsByRole = freeze(Object.fromEntries(roles.map(role => [
  role, !role.endsWith('_meaning') ? [] : role === 'f01_meaning' ? judgment.rules.map(rule => rule.slice(0, 3)) : [...commonJudgmentIds]
])));
// Exact deterministic source binding: boundary bytes first, J bytes second, no delimiter.
const combinedDigest = hash(Buffer.concat([boundaryRaw, judgmentRaw]));

/** Private source descriptors are checked here; no ledger text enters rendered policy. */
export function inspectPolicy() {
  try {
    verifyPin(sourceManifestRef);
    localPins.forEach(verifyPin);
    basePins.files.forEach(verifyPin);
    dependencyPins.files.forEach(verifyPin);
    validatePolicySources({boundaryRaw: fs.readFileSync(boundaryRef.record_ref), judgmentRaw: fs.readFileSync(judgmentRef.record_ref)});
  } catch (cause) {
    throw failure('SEMANTIC_BOUNDARY_BINDING_INVALID', 'Pinned semantic boundary material or source changed', cause);
  }
  return {
    policy_id: BOUNDARY_POLICY_VERSION,
    boundary_ref: {...boundaryRef},
    judgment_ref: {...judgmentRef},
    original_judgment_ref: {record_ref: originalJudgmentRef.record_ref, sha256: originalJudgmentRef.sha256, bytes: originalJudgmentRef.bytes},
    renderer_ref: {...localPin('policy/materials.mjs')},
    judgment_rule_ids_by_role: structuredClone(judgmentRuleIdsByRole),
    combined_sha256: combinedDigest
  };
}

function boundaryText(role) {
  return [`[${BOUNDARY_POLICY_VERSION}]`, ...boundary.rules.filter(rule => rule.roles.includes(role)).map(rule => `${rule.id}: ${rule.text}`), `[/${BOUNDARY_POLICY_VERSION}]`].join('\n');
}

function judgmentText(role) {
  const selected = judgment.rules.filter(rule => judgmentRuleIdsByRole[role].includes(rule.slice(0, 3)));
  return ['[의미 판정 상태 구분 — ' + judgment.policy_id + ']', judgment.scope, ...selected, '[의미 판정 상태 구분 끝 — ' + judgment.policy_id + ']'].join('\n');
}

function assertRole(role) {
  if (!roles.includes(role)) throw failure('SEMANTIC_BOUNDARY_ROLE_INVALID', 'Unknown semantic boundary policy role');
}

export function renderBoundaryPolicy(role) {
  assertRole(role);
  inspectPolicy();
  return boundaryText(role);
}

export function renderJudgmentPolicy(role) {
  assertRole(role);
  if (!role.endsWith('_meaning')) throw failure('SEMANTIC_BOUNDARY_ROLE_INVALID', 'Judgment policy requires a meaning role');
  inspectPolicy();
  return judgmentText(role);
}

export function renderRolePolicy(role) {
  assertRole(role);
  inspectPolicy();
  return boundaryText(role) + (role.endsWith('_meaning') ? '\n\n' + judgmentText(role) : '');
}

export function f01MeaningEnvelope() {
  return {version: BOUNDARY_POLICY_VERSION, sha256: combinedDigest, text: renderRolePolicy('f01_meaning')};
}

export function validateF01MeaningEnvelope(envelope) {
  const expected = f01MeaningEnvelope();
  try { assert.deepEqual(envelope, expected); }
  catch (cause) { throw failure('SEMANTIC_BOUNDARY_ENVELOPE_INVALID', 'Missing, changed, or duplicate F01 meaning policy binding', cause); }
  return true;
}

// Import only reads and verifies pinned files. It never writes, activates, or launches work.
inspectPolicy();
