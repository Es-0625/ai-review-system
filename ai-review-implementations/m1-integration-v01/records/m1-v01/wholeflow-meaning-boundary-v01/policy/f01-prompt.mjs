import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {preparePrompt as prepareAttributionPrompt, inspectAttributionPolicy as inspectOriginalAttributionPolicy} from '../../wholeflow-f01-attribution-diagnostics-v01/prompt.mjs';
import {buildGenerationRequest, prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {strictParse} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {descriptor, verifyPin} from '../../wholeflow-attribution-regression-live-v03/core.mjs';
import {inspectPolicy, renderBoundaryPolicy} from './materials.mjs';
import {assertBoundReviewRequest} from './request-binding.mjs';

const root = path.resolve(import.meta.dirname, '..');
const policyFile = path.join(import.meta.dirname, 'f01-policy-binding.json');
const lockFile = path.join(import.meta.dirname, 'f01-prompt-lock.json');
const roles = ['f01_generation', 'f01_meaning'];
const rendererFiles = ['policy/materials.mjs', 'policy/request-binding.mjs', 'policy/f01-prompt.mjs'];

/** The attribution content identity is retained separately from the new binding identity. */
export function inspectAttributionPolicy() {
  const original = inspectOriginalAttributionPolicy();
  const general = inspectPolicy();
  const binding = JSON.parse(fs.readFileSync(policyFile));
  const policy_ref = descriptor(policyFile), lock_ref = descriptor(lockFile);
  assert.deepEqual(binding, {
    schema_version: 'F01-SEMANTIC-BOUNDARY-POLICY-BINDING-0.1',
    binding_id: 'F01-ATTRIBUTION-SEMANTIC-BOUNDARY-0.1',
    model_visible: false,
    roles,
    attribution_policy_ref: original.policy_ref,
    attribution_lock_ref: original.lock_ref,
    boundary_ref: general.boundary_ref,
    judgment_ref: general.judgment_ref,
    renderer_ref: general.renderer_ref,
    combined_sha256: general.combined_sha256,
    judgment_rule_ids_by_role: general.judgment_rule_ids_by_role,
    output_schema_changed: false,
    approval_expanded: false,
    user_final: 'not_run',
    R3_B: 'undetermined',
    M1_complete: false
  }, 'F01 combined policy binding mismatch');
  const lock = JSON.parse(fs.readFileSync(lockFile));
  assert.deepEqual(Object.keys(lock).sort(), ['schema_version', 'model_visible', 'policy_ref', 'attribution_lock_ref', 'files'].sort());
  assert.equal(lock.schema_version, 'F01-SEMANTIC-BOUNDARY-PROMPT-LOCK-0.1');
  assert.equal(lock.model_visible, false);
  assert.deepEqual(lock.policy_ref, policy_ref);
  assert.deepEqual(lock.attribution_lock_ref, original.lock_ref);
  assert.deepEqual(lock.files.map(ref => ref.record_ref), rendererFiles.map(file => path.join(root, file)));
  lock.files.forEach(verifyPin);
  return {...original, policy_ref, lock_ref,
    attribution_policy_ref: original.policy_ref, attribution_lock_ref: original.lock_ref,
    general_policy: general, binding,
    consumed_refs: [...original.consumed_refs, policy_ref, lock_ref, ...lock.files, general.boundary_ref, general.judgment_ref]
  };
}

/** Validate the exact original prompt first, then bind one shared policy block. */
export function preparePrompt({role, request}) {
  const original = prepareAttributionPrompt({role, request});
  if (!roles.includes(role)) return original;
  const binding = inspectAttributionPolicy();
  let text;
  if (role === 'f01_generation') {
    buildGenerationRequest({inputBytes: request.inputBytes, bundle: prepareLocalBundle({contractVersion: 'F01-CONTRACT-0.4', executionMode: 'local_replay'})});
    text = renderBoundaryPolicy(role);
  } else {
    const input = strictParse(request.inputBytes);
    assertBoundReviewRequest(input);
    text = input.meaning_judgment_policy.text;
  }
  return {...original, request: {...original.request, system: original.request.system + '\n\n' + text},
    policy_ref: binding.policy_ref, lock_ref: binding.lock_ref};
}
