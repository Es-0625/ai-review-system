import {spawnSync} from 'node:child_process';
import {join, resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {HOME, WORKSPACE, LIMITS, VERSION, claim, writeNew, sourcePins, implementationSnapshot, inspectRefs, errorInfo, now, need, readJSON, descriptor} from './core.mjs';
import {TEST_FILES, EXPECTED_TEST_COUNT, inspectTap} from './checks.mjs';

export function runLocalChecks({name} = {}) {
  const directory = claim(join(HOME, 'local-checks'), name), evidence = [];
  const save = (file, value, raw = false) => { const ref = writeNew(join(directory, file), value, raw); evidence.push(ref); return ref; };
  let pinned = [], implementation = [], before = 'failed', after = 'failed', launched = null, failure = null;
  let previousBefore = 'failed', previousAfter = 'failed', previousFiles = [];
  save('invocation.json', {schema_version: VERSION, checked_at: now(), executable: process.execPath,
    arguments: ['--test', '--test-reporter=tap', ...TEST_FILES], cwd: HOME, fixed_suite: {files: TEST_FILES, expected_tests: EXPECTED_TEST_COUNT}});
  try {
    pinned = sourcePins().files; implementation = implementationSnapshot();
    previousFiles = readJSON(join(HOME, 'preservation-before.json')).files.map(row => ({record_ref: resolve(WORKSPACE, row.path), sha256: row.sha256, bytes: row.bytes}));
    inspectRefs(previousFiles); previousBefore = 'passed';
    save('previous-preservation-before.json', {status: previousBefore, files_checked: previousFiles.length, snapshot: descriptor(join(HOME, 'preservation-before.json'))});
    inspectRefs([...pinned, ...implementation]); before = 'passed';
    save('preservation-before.json', {status: before, pinned_sources: pinned, implementation});
    launched = spawnSync(process.execPath, ['--test', '--test-reporter=tap', ...TEST_FILES],
      {cwd: HOME, encoding: 'utf8', windowsHide: true, maxBuffer: 32 * 1024 * 1024});
  } catch (error) { failure = errorInfo(error); }
  const stdout = typeof launched?.stdout === 'string' ? launched.stdout : '', stderr = typeof launched?.stderr === 'string' ? launched.stderr : '';
  const stdoutRef = save('stdout.tap', stdout, true), stderrRef = save('stderr.txt', stderr, true);
  const launch = {kind: 'node_test_runner', started: launched !== null, exit_code: launched?.status ?? null, signal: launched?.signal ?? null,
    error: launched?.error ? errorInfo(launched.error) : failure, normal_exit: launched?.status === 0 && launched?.signal === null && !launched?.error && failure === null};
  save('launch.json', launch);
  try {
    need(pinned.length > 0 && implementation.length > 0 && previousFiles.length > 0, 'Missing preservation snapshot');
    inspectRefs([...pinned, ...implementation]); after = 'passed'; inspectRefs(previousFiles); previousAfter = 'passed';
  }
  catch (error) { failure ??= errorInfo(error); }
  save('previous-preservation-after.json', {status: previousAfter, files_checked: previousFiles.length, snapshot: descriptor(join(HOME, 'preservation-before.json'))});
  save('preservation-after.json', {status: after, pinned_sources: pinned, implementation, failure});
  const tap = inspectTap(stdout), passed = before === 'passed' && after === 'passed' && previousBefore === 'passed' && previousAfter === 'passed' && launch.normal_exit && tap.status === 'passed';
  const summary = {schema_version: 'D07-DRIVER-LOCAL-CHECKS-0.1', checked_at: now(), node_version: process.version,
    status: passed ? 'passed' : 'failed', full_local_suite_passed: passed, fixed_suite: {files: TEST_FILES, expected_tests: EXPECTED_TEST_COUNT},
    tests: tap.counts.tests, passed: tap.counts.pass, failed: tap.counts.fail, cancelled: tap.counts.cancelled, skipped: tap.counts.skipped, todo: tap.counts.todo,
    launch, tap_validation: tap, preservation: {before, after, pinned_source_files: pinned.length, implementation_files: implementation.length,
      previous_before: previousBefore, previous_after: previousAfter, previous_files: previousFiles.length},
    implementation, pinned_sources: pinned, stdout: stdoutRef, stderr: stderrRef, actual_new_model_calls: 0,
    simulations_are_not_actual_model_evidence: true, old_policy_or_formal_suites_rerun: false, ...LIMITS};
  save('summary.json', summary); writeNew(join(directory, 'evidence-manifest.json'), {schema_version: VERSION, status: summary.status, files: evidence});
  return summary;
}
if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  try {
    need(process.argv.length === 3, 'Usage: node run-local-checks.mjs NEW_PROOF_NAME');
    const summary = runLocalChecks({name: process.argv[2]});
    console.log(JSON.stringify({status: summary.status, tests: summary.tests, passed: summary.passed, failed: summary.failed,
      cancelled: summary.cancelled, skipped: summary.skipped, todo: summary.todo, preservation: summary.preservation}, null, 2));
    process.exitCode = summary.status === 'passed' ? 0 : 1;
  } catch (error) { console.error(JSON.stringify(errorInfo(error))); process.exitCode = 1; }
}
