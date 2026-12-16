import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync, readFileSync, writeFileSync, readdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import {randomUUID} from 'node:crypto';

const api = await import('../run-local-checks-v02.mjs').catch(error => {
  if (error.code !== 'ERR_MODULE_NOT_FOUND') throw error;
  return {};
});
const directory = fileURLToPath(new URL('../', import.meta.url));
const expected = api.EXPECTED_TEST_COUNT ?? 53;
const ready = name => {assert.equal(typeof api[name], 'function', `Missing runner boundary export ${name}`); return api[name];};
const record = label => `local-checks-v02/fixture-${label}-${randomUUID()}`;
const read = (dir, name) => readFileSync(resolve(directory, dir, name), 'utf8');
function tap({tests = expected, pass = tests, fail = 0, skipped = 0, cancelled = 0, todo = 0} = {}) {
  return ['TAP version 13', ...Array.from({length: tests}, (_, i) => `ok ${i + 1} - fixture ${i + 1}`),
    `1..${tests}`, `# tests ${tests}`, '# suites 0', `# pass ${pass}`, `# fail ${fail}`,
    `# cancelled ${cancelled}`, `# skipped ${skipped}`, `# todo ${todo}`, '# duration_ms 1', ''].join('\n');
}
const normal = stdout => ({status: 0, signal: null, stdout, stderr: ''});

test('runner V02 accepts a complete unique fixed-suite TAP result', () => {
  const result = ready('inspectTapSummary')(tap());
  assert.equal(result.status, 'passed'); assert.equal(result.counts.tests, expected);
  assert.equal(result.counts.pass, expected); assert.deepEqual(result.errors, []);
});

test('runner V02 rejects an existing destination before checks or launch', () => {
  const run = ready('runLocalChecks'), dir = record('existing');
  mkdirSync(resolve(directory, dir), {recursive: true});
  writeFileSync(resolve(directory, dir, 'sentinel.txt'), 'preserve existing evidence', {flag: 'wx'});
  let launched = false;
  assert.throws(() => run({recordDirectory: dir, launch: () => {launched = true; return normal(tap());}}), /exist/i);
  assert.equal(launched, false);
  assert.deepEqual(readdirSync(resolve(directory, dir)), ['sentinel.txt']);
  assert.equal(read(dir, 'sentinel.txt'), 'preserve existing evidence');
});

test('runner V02 rejects missing malformed and duplicated summary counters', () => {
  const inspect = ready('inspectTapSummary');
  for (const raw of [
    '# fail 0\n',
    tap().replace(/^# pass .*\n/m, ''),
    tap().replace(/^# tests .*$/m, '# tests unknown'),
    tap() + '# pass 0\n',
    tap().replace(/^# cancelled .*$/m, '# cancelled -1'),
  ]) assert.equal(inspect(raw).status, 'failed', raw);
});

test('runner V02 rejects all-skipped suites including the previous 39-test regression', () => {
  const inspect = ready('inspectTapSummary');
  assert.equal(inspect(tap({pass: 0, skipped: expected})).status, 'failed');
  assert.equal(inspect(tap({tests: 39, pass: 0, skipped: 39})).status, 'failed');
});

test('runner V02 rejects cancelled tests even with fail zero', () => {
  assert.equal(ready('inspectTapSummary')(tap({pass: expected - 1, cancelled: 1})).status, 'failed');
});

test('runner V02 rejects todo tests even with fail zero', () => {
  assert.equal(ready('inspectTapSummary')(tap({pass: expected - 1, todo: 1})).status, 'failed');
});

test('runner V02 rejects truncated or contradictory TAP result lines', () => {
  const inspect = ready('inspectTapSummary');
  assert.equal(inspect(tap().replace(/^ok 2 - .*\n/m, '')).status, 'failed');
  assert.equal(inspect(tap().replace(/^ok 2 - /m, 'not ok 2 - ')).status, 'failed');
  assert.equal(inspect(tap() + `1..${expected}\n`).status, 'failed');
});

test('runner V02 preserves a thrown launcher failure in a newly claimed record', () => {
  const dir = record('launch-throw');
  const result = ready('runLocalChecks')({recordDirectory: dir, launch: () => {throw new Error('fixture launch failed');}});
  assert.equal(result.status, 'failed'); assert.equal(result.full_local_suite_passed, false);
  assert.match(read(dir, 'launch.json'), /fixture launch failed/);
  assert.equal(read(dir, 'stdout.tap'), '');
  assert.equal(JSON.parse(read(dir, 'summary.json')).status, 'failed');
});

test('runner V02 rejects launch errors even beside plausible successful TAP', () => {
  const dir = record('launch-error');
  const result = ready('runLocalChecks')({recordDirectory: dir, launch: () => ({...normal(tap()), error: new Error('spawn failed')})});
  assert.equal(result.status, 'failed'); assert.match(read(dir, 'launch.json'), /spawn failed/);
});

test('runner V02 rejects signal termination even beside plausible successful TAP', () => {
  const result = ready('runLocalChecks')({recordDirectory: record('signal'), launch: () => ({...normal(tap()), signal: 'SIGTERM'})});
  assert.equal(result.status, 'failed'); assert.equal(result.launch.signal, 'SIGTERM');
});

test('runner V02 rejects nonzero exit even beside plausible successful TAP', () => {
  const result = ready('runLocalChecks')({recordDirectory: record('exit-one'), launch: () => ({...normal(tap()), status: 1})});
  assert.equal(result.status, 'failed'); assert.equal(result.launch.exit_code, 1);
});

test('runner V02 records valid fixture evidence exclusively without claiming real suite execution', () => {
  const run = ready('runLocalChecks'), dir = record('valid');
  const result = run({recordDirectory: dir, launch: () => normal(tap())});
  assert.equal(result.status, 'fixture_passed'); assert.equal(result.tap_validation.status, 'passed');
  assert.equal(result.full_local_suite_passed, false);
  assert.equal(result.launch.kind, 'local_launcher_fixture');
  const saved = read(dir, 'summary.json');
  assert.throws(() => run({recordDirectory: dir, launch: () => normal(tap())}), /exist/i);
  assert.equal(read(dir, 'summary.json'), saved);
  assert.equal(read(dir, 'stdout.tap'), tap());
});

test('runner V02 preserves failed incomplete attempts when a later distinct attempt succeeds', () => {
  const run = ready('runLocalChecks'), failed = record('incomplete'), later = record('later');
  const first = run({recordDirectory: failed, launch: () => normal(tap({tests: 1}))});
  assert.equal(first.status, 'failed');
  const oldRaw = read(failed, 'stdout.tap'), oldSummary = read(failed, 'summary.json');
  assert.equal(run({recordDirectory: later, launch: () => normal(tap())}).status, 'fixture_passed');
  assert.equal(read(failed, 'stdout.tap'), oldRaw); assert.equal(read(failed, 'summary.json'), oldSummary);
});

test('runner V02 requires an explicit destination inside its new record root', () => {
  const run = ready('runLocalChecks'); let launched = false;
  for (const recordDirectory of [undefined, 'local-checks', '../outside-policy-record', 'local-checks-v02/nested/record']) {
    assert.throws(() => run({recordDirectory, launch: () => {launched = true; return normal(tap());}}), /record|destination/i);
  }
  assert.equal(launched, false);
});
