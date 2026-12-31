import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {readArtifact, sha256, EvidenceError} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {directory, originalRoot, originals, targetRoles, unchangedRoles, marker, freeze, fullInstructions, roleBlock, evidencePath} from './materials.mjs';
import {inspectPolicy} from '../policy/materials.mjs';
import {BINDINGS, SOURCE_LOCK} from './pins.mjs';

const pinsBytes = readFileSync(new URL('./pins.mjs', import.meta.url));
const pinsRef = {record_ref: join(directory, 'pins.mjs'), sha256: sha256(pinsBytes), bytes: pinsBytes.length};
// Deterministic text is frozen once, like the shared renderer's parsed source.
// Every inspection still verifies the complete current policy/source closure,
// saved role text, original system/schema and effective/full fingerprints.
const expectedBlocks = freeze(Object.fromEntries(targetRoles.map(role => [role, roleBlock(role)])));
export const refFor = (path, bytes) => ({record_ref: path, sha256: sha256(bytes), bytes: bytes.length});
export const json = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
export const uniqueRefs = refs => {const seen = new Map(); for (const ref of refs) {const old = seen.get(ref.record_ref); if (old) assert.deepEqual(old, ref, 'Consumed artifact changed during inspection'); else seen.set(ref.record_ref, ref);} return [...seen.values()];};

/** The same role-specific package calculation is used before dispatch and on replay. */
export function snapshotRequest(args, role, inspection) {
  assert.ok([...targetRoles, ...unchangedRoles].includes(role), 'Unknown wholeflow model role');
  assert.ok(args?.inputBytes instanceof Uint8Array, 'Exact input bytes required');
  const input = Buffer.from(args.inputBytes);
  assert.equal(sha256(input), args.input_sha256, 'Input hash mismatch');
  assert.equal(typeof args.system, 'string');
  assert.ok(args.outputSchema && typeof args.outputSchema === 'object' && !Array.isArray(args.outputSchema));
  const schemaText = JSON.stringify(args.outputSchema, null, 2), schema = JSON.parse(schemaText);
  assert.equal(JSON.stringify(schema, null, 2), schemaText, 'Schema serialization cannot change after snapshot');
  const binding = inspection.bindings.roles[role], block = inspection.blocks[role];
  assert.equal(args.system.includes(marker), false, 'Duplicate or misplaced four-role overlay');
  if (role === 'answer_routing') assert.equal(args.system.includes('[M1-SEMANTIC-BOUNDARY-0.1]'), false, 'Shared policy is not an answer-routing overlay');
  if (binding) {
    assert.equal(typeof block, 'string'); assert.equal(sha256(block), binding.overlay_sha256);
    assert.equal(sha256(args.system), binding.original_system_sha256, 'Original system mismatch or duplicate policy');
    assert.equal(sha256(schemaText), binding.schema_sha256, 'Original schema mismatch');
  } else assert.equal(block, undefined, 'Unchanged role has an overlay block');
  const effective = binding ? args.system + '\n\n' + block : args.system, full = fullInstructions(effective, schema);
  if (binding) {assert.equal(sha256(effective), binding.effective_system_sha256); assert.equal(sha256(full), binding.full_instructions_sha256);}
  return {input, system: args.system, schema: schemaText, effective, full, overlay_applied: !!binding,
    outgoing: {inputBytes: input, input_sha256: args.input_sha256, system: effective, outputSchema: freeze(schema), signal: args.signal, onEvent: args.onEvent}};
}

export function inspectPromptBindings() {
  const roots = [originalRoot], consumed = [], policy = inspectPolicy();
  const get = ref => {const raw = readArtifact(ref, {roots}); consumed.push(ref); return raw;};
  const bindings = JSON.parse(get(BINDINGS)), lock = JSON.parse(get(SOURCE_LOCK)); get(pinsRef);
  assert.equal(bindings.schema_version, 'M1-PROMPT-OVERLAY-BINDINGS-0.2');
  assert.equal(lock.schema_version, 'M1-PROMPT-OVERLAY-SOURCES-0.2');
  assert.equal(lock.final_wholeflow_closure, false);
  assert.deepEqual(Object.keys(bindings.roles), targetRoles); assert.deepEqual(bindings.unchanged_roles, unchangedRoles);
  assert.deepEqual(bindings.policy, policy); assert.equal(bindings.evidence_direction.record_ref, evidencePath);
  get(bindings.evidence_direction);
  assert.equal(new Set(lock.sources.map(ref => ref.record_ref)).size, lock.sources.length, 'Duplicate overlay source pin');
  for (const ref of lock.sources) get(ref);
  const blocks = {}, values = originals();
  for (const role of targetRoles) {
    const binding = bindings.roles[role], value = values[role], block = get(binding.text_ref).toString('utf8');
    assert.equal(binding.text_ref.record_ref, join(directory, role + '.txt'), 'Role text belongs to another role');
    assert.equal(block, expectedBlocks[role], 'Rendered role policy changed');
    assert.equal(block.split(marker).length - 1, 1); assert.equal(binding.overlay_sha256, binding.text_ref.sha256);
    assert.equal(binding.arm, role.startsWith('baseline_') ? 'baseline' : 'candidate');
    for (const ref of binding.materials) get(ref);
    blocks[role] = block;
    snapshotRequest({...value, inputBytes: Buffer.alloc(0), input_sha256: sha256(Buffer.alloc(0))}, role, {bindings, blocks});
  }
  return freeze({status: 'passed', bindingRef: BINDINGS, sourceLockRef: SOURCE_LOCK, bindings, blocks, consumed_refs: uniqueRefs(consumed)});
}

export function validateContext(context) {
  assert.ok([...targetRoles, ...unchangedRoles].includes(context?.role), 'Unknown wholeflow model role');
  assert.ok(['candidate', 'baseline'].includes(context.arm), 'Unknown arm');
  assert.ok(context.arm === 'candidate' ? !context.role.startsWith('baseline_') : !context.role.startsWith('f01_') && !context.role.startsWith('n05_'), 'Role belongs to a different comparison arm');
  if ('index' in context) assert.ok(Number.isSafeInteger(context.index) && context.index > 0);
  assert.ok(context.turn_index == null || Number.isSafeInteger(context.turn_index) && context.turn_index >= 0);
  assert.ok(context.turn_id == null || typeof context.turn_id === 'string' && context.turn_id.length > 0);
}
export function problem(error) {return {status: error?.status === 'unavailable' ? 'unavailable' : 'failed', code: error?.code ?? 'PROMPT_OVERLAY_INVALID', message: error?.message ?? String(error)};}
export function blocking(message, cause, response) {const error = new EvidenceError(message, cause?.status === 'unavailable' ? 'unavailable' : 'failed', 'PROMPT_OVERLAY_BLOCKED'); error.cause = cause; if (response) error.response = response; return error;}
export function deriveSummaryStatus(entryStates, factoryFailures) {
  assert.ok(Array.isArray(entryStates) && Array.isArray(factoryFailures));
  const states = [...entryStates, ...factoryFailures.map(() => 'failed')];
  for (const state of states) assert.ok(['unavailable', 'failed', 'not_run', 'passed'].includes(state), 'Unknown summary entry status');
  if (states.includes('unavailable')) return 'unavailable';
  if (states.includes('failed')) return 'failed';
  if (!states.length || states.includes('not_run')) return 'not_run';
  return 'passed';
}
