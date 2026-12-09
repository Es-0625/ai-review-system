import { writeFileSync, readFileSync, existsSync } from 'node:fs';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { newInput, ready, clarifying, snapshot, initialState, bytes } from './fixtures.mjs';
import { validateModelOutput } from '../src/contract.mjs';
import { sha256 } from '../src/artifacts.mjs';

const directory = fileURLToPath(new URL('../records/', import.meta.url));
const input = newInput(); const rawInput = bytes(input);
const artifacts = [];
function preserve(name, data) {
  const path = join(directory, name);
  if (existsSync(path)) assert.deepEqual(readFileSync(path), data, `Preserved seed ${name} must not change`);
  else writeFileSync(path, data, { flag: 'wx' });
  artifacts.push({ name, sha256: sha256(data), bytes: data.length });
}
preserve('core-seed-input.json', rawInput);
for (const [name, output] of [['ready', ready(input)], ['clarifying', clarifying(input)]]) {
  const raw = bytes(output);
  const report = validateModelOutput({ inputBytes: rawInput, outputBytes: raw, runtimeSnapshot: snapshot(input), state: initialState() });
  assert.equal(report.automatic.status, 'passed');
  preserve(`core-seed-${name}.json`, raw);
  preserve(`core-seed-${name}-validation.json`, Buffer.from(JSON.stringify(report, null, 2) + '\n'));
}
const manifest = { kind: 'synthetic_core_seed_manifest', contract_version: input.contract_version, actual_model_calls: 0, actual_user_deliveries: 0, semantic_status: 'not_run', automatic_scope: 'Pure contract checks; connector V13/V15/V16 are explicitly not_applicable in these standalone seed reports. Workflow tests exercise their observed transitions separately.', artifacts };
const manifestBytes = Buffer.from(JSON.stringify(manifest, null, 2) + '\n');
const manifestPath = join(directory, 'core-seed-manifest.json');
if (existsSync(manifestPath)) assert.deepEqual(readFileSync(manifestPath), manifestBytes); else writeFileSync(manifestPath, manifestBytes, { flag: 'wx' });
console.log(JSON.stringify({ seed_variants: 2, automatic: 'passed', semantic: 'not_run', actual_model_calls: 0, manifest: manifestPath }));
