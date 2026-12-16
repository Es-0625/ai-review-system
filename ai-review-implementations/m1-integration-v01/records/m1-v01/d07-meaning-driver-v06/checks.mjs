import {join, resolve, dirname} from 'node:path';
import {HOME, WORKSPACE, need, readJSON, readRef, implementationSnapshot, inspectRefs, inspectSourcePins, strictParse, descriptor} from './core.mjs';
import {POLICY_PROOF_DIRECTORY} from './dependency-bindings.mjs';
import {TEST_FILES as POLICY_TEST_FILES, EXPECTED_TEST_COUNT as POLICY_TEST_COUNT, inspectTapSummary,
  implementationSnapshot as policySnapshot} from '../d07-meaning-policy-v05/run-local-checks.mjs';
export const TEST_FILES = Object.freeze(['tests/driver.test.mjs', 'tests/scope-bindings.test.mjs']);
export const EXPECTED_TEST_COUNT = 36;

export function inspectPolicyProof() {
  const dir = POLICY_PROOF_DIRECTORY, policy = resolve(dir, '../..');
  const manifest = readJSON(join(dir, 'evidence-manifest.json'));
  const ref = (row, root = dir) => ({record_ref: resolve(root, row.path), sha256: row.sha256, bytes: row.bytes});
  const files = manifest.files.map(row => ref(row)); inspectRefs(files);
  const summary = strictParse(readRef(files.find(row => row.record_ref === join(dir, 'summary.json'))));
  need(summary.status === 'passed' && summary.full_local_suite_passed === true && summary.implementation_preserved === true, 'Policy proof did not fully pass');
  need(summary.launch.kind === 'node_test_runner' && summary.launch.normal_exit === true && summary.launch.exit_code === 0
    && summary.launch.signal === null && summary.launch.error === null, 'Policy proof did not exit normally');
  need(summary.fixed_suite.expected_tests === POLICY_TEST_COUNT && JSON.stringify(summary.fixed_suite.files) === JSON.stringify(POLICY_TEST_FILES), 'Policy proof fixed suite differs');
  need(summary.tests === POLICY_TEST_COUNT && summary.passed === POLICY_TEST_COUNT && ['failed', 'cancelled', 'skipped', 'todo'].every(k => summary[k] === 0), 'Policy proof counts differ');
  need(inspectTapSummary(readRef(ref(summary.stdout)).toString('utf8')).status === 'passed', 'Policy proof TAP is incomplete');
  need(summary.preservation.before === 'passed' && summary.preservation.after === 'passed' && summary.materials_status === 'passed', 'Policy preservation/material proof failed');
  need(JSON.stringify(summary.implementation) === JSON.stringify(policySnapshot()), 'Policy proof code/material binding differs');
  const sources = readJSON(join(policy, 'source-pins.json')).files.map(row => ref(row, WORKSPACE)); inspectRefs(sources);
  return {directory: dir, summary, files: [...files, ...summary.implementation.map(row => ref(row, policy)), ...sources, descriptor(join(dir, 'evidence-manifest.json'))]};
}

/** Fixed flat suite evidence gate. A successful process alone is not a test proof. */
export function inspectTap(raw) {
  const errors = [], counts = {};
  const lines = typeof raw === 'string' ? raw.split(/\r?\n/) : [];
  for (const key of ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']) {
    const found = lines.filter(l => new RegExp(`^# ${key}(?:\\s|$)`).test(l));
    const match = found.length === 1 && new RegExp(`^# ${key} (0|[1-9][0-9]*)$`).exec(found[0]);
    counts[key] = match && Number.isSafeInteger(Number(match[1])) ? Number(match[1]) : null;
    if (counts[key] === null) errors.push(`Missing, duplicated or malformed ${key} counter`);
  }
  if (lines.filter(l => /^TAP version/.test(l)).join('|') !== 'TAP version 13') errors.push('Invalid TAP header');
  if (lines.filter(l => /^1\.\./.test(l)).join('|') !== `1..${EXPECTED_TEST_COUNT}`) errors.push('Incomplete test plan');
  const results = lines.filter(l => /^(?:not )?ok(?:\s|$)/.test(l));
  if (results.length !== EXPECTED_TEST_COUNT) errors.push('Wrong result count');
  results.forEach((l, i) => { if (!l.startsWith(`ok ${i + 1} - `) || /#\s*(?:skip|todo)\b/i.test(l)) errors.push('Failed, skipped, todo, or reordered result'); });
  const duration = lines.filter(l => /^# duration_ms(?:\s|$)/.test(l));
  if (duration.length !== 1 || !/^# duration_ms (?:0|[1-9][0-9]*)(?:\.[0-9]+)?$/.test(duration[0])) errors.push('Missing duration');
  if (lines.some(l => /^Bail out!/i.test(l))) errors.push('Bailout');
  if (counts.tests !== EXPECTED_TEST_COUNT || counts.pass !== EXPECTED_TEST_COUNT) errors.push('All declared tests must pass');
  for (const k of ['suites', 'fail', 'cancelled', 'skipped', 'todo']) if (counts[k] !== 0) errors.push(`${k} is not zero`);
  return {status: errors.length ? 'failed' : 'passed', counts, errors};
}

export function inspectLocalProof(proofDirectory) {
  need(typeof proofDirectory === 'string', 'A fresh completed driver local proof is required for live preparation', 'LOCAL_PROOF_REQUIRED');
  const dir = resolve(HOME, proofDirectory);
  need(dirname(dir) === resolve(HOME, 'local-checks'), 'Local proof must belong to this driver');
  const manifest = readJSON(join(dir, 'evidence-manifest.json'));
  inspectRefs(manifest.files);
  const summary = strictParse(readRef(manifest.files.find(f => f.record_ref === join(dir, 'summary.json'))));
  need(summary.status === 'passed' && summary.full_local_suite_passed === true, 'Driver local proof did not fully pass');
  need(summary.launch.kind === 'node_test_runner' && summary.launch.normal_exit === true && summary.launch.exit_code === 0 && summary.launch.signal === null && summary.launch.error === null, 'Local proof has no normal real test exit');
  need(JSON.stringify(summary.fixed_suite.files) === JSON.stringify(TEST_FILES) && summary.fixed_suite.expected_tests === EXPECTED_TEST_COUNT, 'Local proof has different fixed suite');
  need(inspectTap(readRef(summary.stdout).toString('utf8')).status === 'passed', 'Local proof TAP did not complete');
  need(summary.preservation.before === 'passed' && summary.preservation.after === 'passed', 'Local preservation failed');
  need(summary.preservation.previous_before === 'passed' && summary.preservation.previous_after === 'passed', 'Complete previous-version preservation failed');
  inspectRefs(summary.implementation);
  inspectSourcePins({files: summary.pinned_sources});
  need(JSON.stringify(summary.implementation) === JSON.stringify(implementationSnapshot()), 'Local proof code binding differs from current driver');
  return {directory: dir, summary, files: [...manifest.files, ...summary.implementation, ...summary.pinned_sources, descriptor(join(dir, 'evidence-manifest.json'))]};
}
