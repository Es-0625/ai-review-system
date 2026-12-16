import {spawnSync} from 'node:child_process';
import {readFileSync, writeFileSync, mkdirSync, lstatSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {resolve, dirname, basename} from 'node:path';
import {MATERIAL_NAMES} from './bindings.mjs';

const directory = fileURLToPath(new URL('./', import.meta.url));
const workspace = fileURLToPath(new URL('../../../../../', import.meta.url));
const recordRoot = resolve(directory, 'local-checks');
export const TEST_FILES = Object.freeze(['tests/policy.test.mjs', 'tests/checker.test.mjs', 'tests/runner-v02.test.mjs', 'tests/applicability.test.mjs', 'tests/model-view.test.mjs']);
export const EXPECTED_TEST_COUNT = 66; // Base case names/order retained; shared definitions and structural boundaries strengthened.
export const IMPLEMENTATION_FILES = Object.freeze(['baseline-contract.mjs', 'bindings.mjs', 'checker.mjs', 'evaluator.mjs',
  'index.mjs', 'materialize.mjs', 'materials.mjs', 'policy.mjs', 'validator.mjs', 'run-local-checks.mjs',
  'build-manifests.mjs', 'proof-tools.mjs', 'fixed-suite-plan.json', 'README.md', 'boundary-review.md', 'model-view-audit.md', 'preservation-before.json', 'source-pins.json',
  'materialized-manifest.json', 'tests/fixtures.mjs', ...TEST_FILES, ...MATERIAL_NAMES.map(name => 'materials/' + name)]);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const json = value => JSON.stringify(value, null, 2) + '\n';
const readJSON = path => JSON.parse(readFileSync(path, 'utf8'));
const counters = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo'];

/** Fixed, flat Node TAP suite gate; not a general TAP parser. */
export function inspectTapSummary(raw) {
  const errors = [], counts = Object.fromEntries(counters.map(key => [key, null]));
  if (typeof raw !== 'string') return {status: 'failed', counts, errors: ['TAP stdout must be a string.']};
  const lines = raw.split(/\r?\n/);
  for (const key of counters) {
    const found = lines.filter(line => new RegExp(`^# ${key}(?:\\s|$)`).test(line));
    if (found.length !== 1) {errors.push(`Expected one ${key} summary, found ${found.length}.`); continue;}
    const match = new RegExp(`^# ${key} (0|[1-9][0-9]*)$`).exec(found[0]);
    if (!match || !Number.isSafeInteger(Number(match[1]))) errors.push(`Malformed ${key} summary.`);
    else counts[key] = Number(match[1]);
  }
  const headers = lines.filter(line => /^TAP version(?:\s|$)/.test(line));
  if (headers.length !== 1 || headers[0] !== 'TAP version 13') errors.push('Expected one TAP version 13 header.');
  const plans = lines.filter(line => /^1\.\./.test(line));
  if (plans.length !== 1 || plans[0] !== `1..${EXPECTED_TEST_COUNT}`) errors.push(`Expected one complete 1..${EXPECTED_TEST_COUNT} plan.`);
  const durations = lines.filter(line => /^# duration_ms(?:\s|$)/.test(line));
  if (durations.length !== 1 || !/^# duration_ms (?:0|[1-9][0-9]*)(?:\.[0-9]+)?$/.test(durations[0])) errors.push('Expected one valid duration summary.');
  const results = lines.filter(line => /^(?:not )?ok(?:\s|$)/.test(line));
  if (results.length !== EXPECTED_TEST_COUNT) errors.push(`Expected ${EXPECTED_TEST_COUNT} top-level result rows, found ${results.length}.`);
  results.forEach((line, index) => {
    const match = /^(ok|not ok) ([1-9][0-9]*) - (.+)$/.exec(line);
    if (!match || match[1] !== 'ok' || Number(match[2]) !== index + 1 || /#\s*(?:SKIP|TODO)\b/i.test(line)) {
      errors.push(`Incomplete, failed, skipped, todo, or out-of-sequence result row ${index + 1}.`);
    }
  });
  if (lines.some(line => /^Bail out!/i.test(line))) errors.push('TAP bailout is not a completed suite.');
  if (counts.tests !== EXPECTED_TEST_COUNT || counts.pass !== EXPECTED_TEST_COUNT) errors.push(`All ${EXPECTED_TEST_COUNT} declared tests must run and pass.`);
  for (const key of ['suites', 'fail', 'cancelled', 'skipped', 'todo']) if (counts[key] !== 0) errors.push(`${key} must be zero for this fixed flat suite.`);
  return {status: errors.length ? 'failed' : 'passed', counts, errors};
}

function exists(path) {
  try {return lstatSync(path);} catch (error) {if (error.code === 'ENOENT') return null; throw error;}
}
function claimRecord(recordDirectory) {
  if (typeof recordDirectory !== 'string' || !recordDirectory.trim()) throw new TypeError('An explicit new record destination is required.');
  const destination = resolve(directory, recordDirectory);
  if (dirname(destination) !== recordRoot || !/^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(basename(destination))) {
    throw new TypeError('Record destination must be a direct new child of local-checks.');
  }
  // Check and atomically claim before material/source inspection or any launcher.
  if (exists(destination)) throw new Error('Record destination already exists; no existing evidence will be overwritten.');
  const parent = exists(recordRoot);
  if (parent && (!parent.isDirectory() || parent.isSymbolicLink())) throw new Error('Record root must be a real local directory.');
  if (!parent) mkdirSync(recordRoot);
  mkdirSync(destination); // No recursive or replace semantics; EEXIST fails closed.
  return destination;
}
function inspectFiles(root, refs) {
  if (!Array.isArray(refs)) throw new TypeError('Preservation manifest must contain a file list.');
  return refs.map(ref => {
    try {
      const bytes = readFileSync(resolve(root, ref.path));
      const actual_sha256 = hash(bytes);
      return {path: ref.path, expected_sha256: ref.sha256, actual_sha256,
        expected_bytes: ref.bytes, actual_bytes: bytes.length, unchanged: actual_sha256 === ref.sha256 && bytes.length === ref.bytes};
    } catch (error) {return {path: ref.path, unchanged: false, error: error.message};}
  });
}
function inspectPreservation() {
  try {
    const original = readJSON(resolve(directory, 'preservation-before.json'));
    const dependencies = readJSON(resolve(directory, 'source-pins.json'));
    const source_files = inspectFiles(workspace, dependencies.files);
    const previous_artifacts = inspectFiles(workspace, original.files);
    const all = [...source_files, ...previous_artifacts];
    return {status: source_files.length > 0 && previous_artifacts.length === original.files.length && all.every(row => row.unchanged) ? 'passed' : 'failed',
      source_files_checked: source_files.length, previous_artifacts_checked: previous_artifacts.length,
      source_files, previous_artifacts};
  } catch (error) {return {status: 'failed', error: error.message, source_files_checked: 0, previous_artifacts_checked: 0};}
}
export function implementationSnapshot() {
  return IMPLEMENTATION_FILES.map(path => {
    const bytes = readFileSync(resolve(directory, path));
    return {path, sha256: hash(bytes), bytes: bytes.length};
  });
}
function inspectMaterials() {
  try {
    const manifest = readJSON(resolve(directory, 'materialized-manifest.json'));
    const files = inspectFiles(directory, manifest.files);
    const unique = new Set(files.map(row => row.path)).size === files.length;
    return {status: files.length === 7 && unique && files.every(row => row.unchanged) ? 'passed' : 'failed',
      operation: 'verify_existing_materials_read_only', files};
  } catch (error) {return {status: 'failed', operation: 'verify_existing_materials_read_only', error: error.message};}
}

/** Explicit fixture launcher is for boundary tests only and never yields a real
 * passed proof. CLI execution always uses the fixed Node test runner below.
 */
export function runLocalChecks({recordDirectory, launch} = {}) {
  if (launch !== undefined && typeof launch !== 'function') throw new TypeError('Launcher fixture must be a function.');
  const destination = claimRecord(recordDirectory);
  const writes = [];
  const save = (name, value, raw = false) => {
    const bytes = Buffer.from(raw ? value : json(value), 'utf8');
    writeFileSync(resolve(destination, name), bytes, {flag: 'wx'});
    writes.push({path: name, sha256: hash(bytes), bytes: bytes.length});
  };
  const fixture = launch !== undefined;
  const command = {executable: process.execPath, arguments: ['--test', '--test-reporter=tap', ...TEST_FILES], cwd: directory};
  save('invocation.json', {schema_version: 'D07-LOCAL-CHECK-INVOCATION-0.2', checked_at: new Date().toISOString(),
    kind: fixture ? 'local_launcher_fixture' : 'node_test_runner', expected_tests: EXPECTED_TEST_COUNT, command});
  const before = inspectPreservation(); save('preservation-before.json', before);
  const implementation = implementationSnapshot(); save('implementation-before.json', {files: implementation});
  const materials = inspectMaterials(); save('materials-verification.json', materials);
  let result = null, started = false;
  if (before.status === 'passed' && materials.status === 'passed') {
    started = true;
    try {
      result = fixture ? launch() : spawnSync(command.executable, command.arguments,
        {cwd: command.cwd, encoding: 'utf8', windowsHide: true, maxBuffer: 16 * 1024 * 1024});
    } catch (error) {result = {status: null, signal: null, error, stdout: '', stderr: ''};}
  }
  const stdout = typeof result?.stdout === 'string' ? result.stdout : '';
  const stderr = typeof result?.stderr === 'string' ? result.stderr : '';
  save('stdout.tap', stdout, true); save('stderr.txt', stderr, true);
  const launchRecord = {kind: fixture ? 'local_launcher_fixture' : 'node_test_runner', started,
    exit_code: result?.status ?? null, signal: result?.signal ?? null,
    error: result?.error ? {name: result.error.name ?? null, code: result.error.code ?? null, message: result.error.message ?? String(result.error)} : null,
    normal_exit: started && result?.status === 0 && result?.signal === null && !result?.error
      && typeof result?.stdout === 'string' && typeof result?.stderr === 'string'};
  save('launch.json', launchRecord);
  const tap_validation = inspectTapSummary(stdout);
  const after = inspectPreservation(); save('preservation-after.json', after);
  const implementation_after = inspectFiles(directory, implementation);
  save('implementation-after.json', {files: implementation_after});
  const passed = launchRecord.normal_exit && tap_validation.status === 'passed'
    && before.status === 'passed' && after.status === 'passed' && materials.status === 'passed'
    && implementation_after.every(row => row.unchanged);
  const summary = {schema_version: 'D07-POLICY-LOCAL-CHECKS-0.2', checked_at: new Date().toISOString(), node_version: process.version,
    record_directory: destination, status: passed ? fixture ? 'fixture_passed' : 'passed' : 'failed',
    full_local_suite_passed: passed && !fixture,
    implementation, implementation_preserved: implementation_after.every(row => row.unchanged),
    fixed_suite: {files: [...TEST_FILES], expected_tests: EXPECTED_TEST_COUNT},
    tests: tap_validation.counts.tests, passed: tap_validation.counts.pass, failed: tap_validation.counts.fail,
    cancelled: tap_validation.counts.cancelled, skipped: tap_validation.counts.skipped, todo: tap_validation.counts.todo,
    tap_validation, launch: launchRecord,
    preservation: {before: before.status, after: after.status,
      source_files_checked: after.source_files_checked, previous_artifacts_checked: after.previous_artifacts_checked},
    materialized_files: materials.files?.length ?? 0, materials_status: materials.status,
    stdout: writes.find(row => row.path === 'stdout.tap'), stderr: writes.find(row => row.path === 'stderr.txt'),
    actual_new_model_calls: 0, simulated_model_calls: 0, natural_language_truth_verified_automatically: false,
    user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined', M1_complete: false};
  save('summary.json', summary);
  save('evidence-manifest.json', {schema_version: 'D07-LOCAL-CHECK-EVIDENCE-0.2', status: summary.status, files: [...writes]});
  return summary;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try {
    if (process.argv.length !== 3) throw new TypeError('Usage: node run-local-checks.mjs local-checks/<new-record-name>');
    const summary = runLocalChecks({recordDirectory: process.argv[2]});
    console.log(json(summary));
    if (summary.status !== 'passed') process.exitCode = 1;
  } catch (error) {console.error(json({status: 'failed_before_execution', error: error.message})); process.exitCode = 1;}
}
