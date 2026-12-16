import {join, resolve, dirname} from 'node:path';
import {HOME, need, readJSON, readRef, implementationSnapshot, inspectRefs, strictParse, descriptor} from './core.mjs';
export const TEST_FILES = Object.freeze(['tests/driver.test.mjs']);
export const EXPECTED_TEST_COUNT = 29;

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
  need(summary.preservation.v01_before === 'passed' && summary.preservation.v01_after === 'passed', 'Complete v01 preservation failed');
  inspectRefs(summary.implementation);
  need(JSON.stringify(summary.implementation) === JSON.stringify(implementationSnapshot()), 'Local proof code binding differs from current driver');
  return {directory: dir, summary, files: [...manifest.files, ...summary.implementation, ...summary.pinned_sources, descriptor(join(dir, 'evidence-manifest.json'))]};
}
