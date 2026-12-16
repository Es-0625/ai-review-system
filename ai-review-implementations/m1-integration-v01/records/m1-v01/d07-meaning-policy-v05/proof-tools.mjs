// Local evidence bookkeeping only. No model, environment probe, or runtime launch.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, mkdirSync, readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve, relative, dirname, join} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {IMPLEMENTATION_FILES, TEST_FILES, EXPECTED_TEST_COUNT, inspectTapSummary} from './run-local-checks.mjs';
import {materializedContent} from './materialize.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const read = file => JSON.parse(readFileSync(file, 'utf8'));
const write = (file, value) => writeFileSync(file, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});
const fileRef = file => {const b = readFileSync(file); return {record_ref: resolve(file), sha256: hash(b), bytes: b.length};};
const verifyRef = row => {const actual = fileRef(row.record_ref); assert.equal(actual.sha256, row.sha256, row.record_ref); assert.equal(actual.bytes, row.bytes, row.record_ref);};
const localRef = (root, file) => {const r = fileRef(file); return {path: relative(root, file).replaceAll('\\', '/'), sha256: r.sha256, bytes: r.bytes};};
function tree(dir) {
  return readdirSync(dir, {withFileTypes: true}).flatMap(e => {
    assert.equal(e.isSymbolicLink(), false); const file = join(dir, e.name);
    return e.isDirectory() ? tree(file) : e.isFile() ? [file] : [];
  }).sort();
}
const caseNames = raw => raw.split(/\r?\n/).filter(l => /^ok [1-9][0-9]* - /.test(l)).map(l => l.replace(/^ok [1-9][0-9]* - /, ''));
const limits = {actual_new_model_calls: 0, environment_probes: 0, full156_prepared: false, full156_executed: false,
  natural_language_truth_verified_automatically: false, user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined', M1_complete: false};

export function capturePlan(config) {
  const {home, files, testFiles, expected, oldTap} = config;
  const oldRaw = readFileSync(oldTap, 'utf8'), cases = caseNames(oldRaw);
  assert.equal(config.inspect(oldRaw).status, 'passed', 'Prior successful suite must identify the fixed case list');
  assert.equal(cases.length, expected);
  const snapshotRoot = join(home, 'source-snapshots'); mkdirSync(snapshotRoot);
  const snapshot = join(snapshotRoot, 'proof-001'); mkdirSync(snapshot);
  const refs = [];
  for (const name of files.filter(x => x !== 'fixed-suite-plan.json')) {
    const bytes = readFileSync(join(home, name)), target = join(snapshot, name);
    mkdirSync(dirname(target), {recursive: true}); writeFileSync(target, bytes, {flag: 'wx'});
    refs.push({path: name, sha256: hash(bytes), bytes: bytes.length, snapshot_path: relative(home, target).replaceAll('\\', '/')});
  }
  write(join(home, 'fixed-suite-plan.json'), {schema_version: 'D07-FIXED-LOCAL-PLAN-0.1', captured_before_test_at: new Date().toISOString(),
    planned_proof: 'local-checks/proof-001', fixed_suite: {files: testFiles, expected_tests: expected, ordered_case_names: cases},
    case_list_origin: fileRef(oldTap), source_snapshot: refs,
    snapshot_scope: 'Owned implementation bytes captured before this execution. External read/import dependencies stay at their pinned original paths; no old run or proof was copied. This plan is separately hash-bound by the runner implementation snapshot.',
    command: {executable: process.execPath, arguments: ['--test', '--test-reporter=tap', ...testFiles], cwd: home},
    pass_rule: 'normal real Node exit 0; exact ordered cases and plan; no fail/cancel/skip/TODO; preserved source/material/dependency hashes',
    failure_rule: 'Preserve this attempt and its source snapshot. Do not repeat unchanged code; record cause and change before any distinct proof.', ...limits});
  return {status: 'fixed_before_test', expected_tests: expected, source_snapshot_files: refs.length, ...limits};
}

export function verifyEvidence(config) {
  const {home, workspace, testFiles, expected, files} = config;
  const plan = read(join(home, 'fixed-suite-plan.json'));
  assert.equal(plan.fixed_suite.expected_tests, expected); assert.deepEqual(plan.fixed_suite.files, testFiles);
  verifyRef(plan.case_list_origin);
  assert.deepEqual(plan.source_snapshot.map(x => x.path), files.filter(x => x !== 'fixed-suite-plan.json'));
  for (const row of plan.source_snapshot) {
    verifyRef({...row, record_ref: join(home, row.path)});
    verifyRef({...row, record_ref: join(home, row.snapshot_path)});
  }
  const sourcePins = read(join(home, 'source-pins.json'));
  for (const row of sourcePins.files) verifyRef({...row, record_ref: row.record_ref ?? resolve(workspace, row.path)});
  const before = read(join(home, 'preservation-before.json'));
  for (const row of before.files) verifyRef({...row, record_ref: resolve(workspace, row.path)});
  if (before.roots) {
    const actual = before.roots.flatMap(r => tree(resolve(workspace, r))).map(p => relative(workspace, p).replaceAll('\\', '/')).sort();
    assert.deepEqual(actual, before.files.map(r => r.path).sort(), 'Previous version inventory changed');
  }
  const proof = join(home, plan.planned_proof), manifest = read(join(proof, 'evidence-manifest.json'));
  for (const row of manifest.files) verifyRef({...row, record_ref: row.record_ref ?? join(proof, row.path)});
  const summary = read(join(proof, 'summary.json')), raw = readFileSync(join(proof, 'stdout.tap'), 'utf8');
  assert.equal(summary.status, 'passed'); assert.equal(summary.full_local_suite_passed, true);
  assert.equal(summary.launch.kind, 'node_test_runner'); assert.equal(summary.launch.normal_exit, true);
  assert.equal(summary.launch.exit_code, 0); assert.equal(summary.launch.signal, null); assert.equal(summary.launch.error, null);
  assert.equal(config.inspect(raw).status, 'passed'); assert.deepEqual(caseNames(raw), plan.fixed_suite.ordered_case_names);
  assert.equal(summary.tests, expected); assert.equal(summary.passed, expected);
  for (const field of ['failed', 'cancelled', 'skipped', 'todo']) assert.equal(summary[field], 0);
  for (const row of summary.implementation) verifyRef({...row, record_ref: row.record_ref ?? join(home, row.path)});
  if (config.materials) for (const [name, text] of Object.entries(config.materials())) assert.equal(readFileSync(join(home, 'materials', name), 'utf8'), text);
  return {status: 'passed', expected_tests: expected, exact_case_order_matched: true, source_snapshot_files: plan.source_snapshot.length,
    source_pin_files: sourcePins.files.length, previous_files_unchanged: before.files.length, prior_inventory_unchanged: true,
    materialized_current_exports_match: Boolean(config.materials), proof: fileRef(join(proof, 'summary.json')), ...limits};
}

export function finalizeEvidence(config) {
  const verified = verifyEvidence(config), {home, files} = config;
  write(join(home, 'preservation-after.json'), verified);
  write(join(home, 'implementation-manifest.json'), {schema_version: 'D07-IMPLEMENTATION-MANIFEST-0.1',
    files: files.map(f => localRef(home, join(home, f))), ...limits});
  const paths = [...tree(join(home, 'local-checks', 'proof-001')), ...tree(join(home, 'source-snapshots', 'proof-001')), join(home, 'fixed-suite-plan.json')];
  write(join(home, 'proof-manifest.json'), {schema_version: 'D07-PROOF-MANIFEST-0.1', fixed_suite: read(join(home, 'fixed-suite-plan.json')).fixed_suite,
    verification: verified, files: paths.map(file => localRef(home, file)), ...limits});
  return verified;
}

const home = fileURLToPath(new URL('./', import.meta.url));
const config = {home, workspace: resolve(home, '../../../../..'), files: IMPLEMENTATION_FILES, testFiles: TEST_FILES, expected: EXPECTED_TEST_COUNT,
  oldTap: resolve(home, '../d07-meaning-policy-v04/local-checks/proof-001/stdout.tap'), inspect: inspectTapSummary, materials: materializedContent};
if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const action = {capture: capturePlan, verify: verifyEvidence, finalize: finalizeEvidence}[process.argv[2]];
  assert.ok(action, 'Usage: node proof-tools.mjs capture|verify|finalize');
  console.log(JSON.stringify(action(config), null, 2));
}
