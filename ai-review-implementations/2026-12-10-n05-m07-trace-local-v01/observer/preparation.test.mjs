import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

async function implementation(file, name, previous) {
  const location = new URL(file, import.meta.url);
  try {
    return (await import(location.href))[name];
  } catch (error) {
    if (error.code !== 'ERR_MODULE_NOT_FOUND' || error.url !== location.href) throw error;
    return previous;
  }
}

const names = [
  'latency worker stale result cannot authorize',
  'latency worker mixed result cannot authorize',
];
const target = {role: 'target', entry: '/target', pid: 31, start_ns: '10', end_ns: '90'};
function markers() {
  return names.flatMap(test_name => ['body.start', 'after-hook.end'].map(event => ({
    event, test_name, pid: 31, ppid: 27, entry: '/target', nonce: 'local-test',
  }))).map((row, index) => ({...row, sequence: index + 1, monotonic_ns: String(20 + index * 10)}));
}
for (const [description, mutate, expected] of [
  ['accepts both complete marker pairs', rows => rows, 'complete'],
  ['rejects a missing boundary', rows => rows.slice(0, -1), 'partial'],
  ['rejects a duplicated boundary', rows => [...rows, rows[0]], 'partial'],
  ['rejects a mismatched file PID', rows => [{...rows[0], pid: 32}, ...rows.slice(1)], 'partial'],
  ['rejects a mismatched runner PID', rows => [{...rows[0], ppid: 32}, ...rows.slice(1)], 'partial'],
  ['rejects a mismatched entry', rows => [{...rows[0], entry: '/peer'}, ...rows.slice(1)], 'partial'],
  ['rejects a mismatched nonce', rows => [{...rows[0], nonce: 'other'}, ...rows.slice(1)], 'partial'],
  ['rejects unexpected fields', rows => [{...rows[0], extra: 'unbound'}, ...rows.slice(1)], 'partial'],
  ['rejects a boundary outside the direct file lifetime', rows => [{...rows[0], monotonic_ns: '9'}, ...rows.slice(1)], 'partial'],
  ['rejects a reversed marker clock', rows => [{...rows[0], monotonic_ns: '30'}, ...rows.slice(1)], 'partial'],
  ['distinguishes entirely absent evidence', () => [], 'unavailable'],
]) {
  test(description, async () => {
    const audit = await implementation('./common-audit.mjs', 'auditCommon', () => ({status: 'unclassified'}));
    const jsonl = mutate(markers()).map(row => JSON.stringify(row) + '\n').join('');
    assert.equal(audit({jsonl, target, runnerPid: 27, nonce: 'local-test'}).status, expected);
  });
}

test('rejects an unexpected lifecycle source without a partial replacement', async () => {
  const transform = await implementation('./build-inputs.mjs', 'patchLifecycle', source => source);
  assert.throws(() => transform('unsupported source', 'M'), /exactly one/);
});

test('inserts both boundaries and preserves existing guards, cleanup, and promise flow', async () => {
  const transform = await implementation('./build-inputs.mjs', 'patchLifecycle', source => source);
  for (const mode of ['M', 'D']) {
    const readOnlyCovarianceFolder = new URL('../../2026-12-09-n05-m07-concurrency-run-v01/', import.meta.url);
    const variant = mode === 'M' ? '10-peers' : '00-target';
    const source = readFileSync(new URL(`inputs/${variant}/candidate/test/m07-latency-test-lifecycle.mjs`, readOnlyCovarianceFolder), 'utf8');
    const patch = transform(source, mode);
    assert.ok(patch.includes("recordCommonBoundary(name,'body.start');return body(t);"));
    assert.ok(patch.includes("clearTimeout(timer);t.signal.removeEventListener('abort',abort);recordCommonBoundary(name,'after-hook.end');"));
    assert.ok(patch.includes('Local test cleanup/quiescence guard exceeded 5000ms'));
    assert.ok(patch.includes('return operation;'));
    assert.ok(patch.includes(mode === 'M' ? 'own(()=>worker.terminate())' : "own(()=>traceTerminate(worker,'ownWorker.cleanup'))"));
    assert.equal(patch.includes("traceScope(scope,'after-hook.end'"), mode === 'D');
  }
});

test('D rejects missing detail and M bars detailed contamination', async () => {
  const detail = await implementation('./md-audit.mjs', 'classifyDetail', () => ({status: 'not_collected_by_design'}));
  assert.equal(detail({mode: 'D', artifacts: {trace_files: [], identity_present: false}}).status, 'unavailable');
  assert.equal(detail({mode: 'M', artifacts: {trace_files: ['unexpected.jsonl'], identity_present: false}}).status, 'contaminated');
  assert.equal(detail({mode: 'M', artifacts: {trace_files: [], identity_present: false}}).status, 'not_collected_by_design');
});

test('rejects an older, reordered, round-tripped, or repeated slot', async () => {
  const create = await implementation('./md-sequence.mjs', 'createSequence', () => ({begin: () => ({}), finish: () => ({}), snapshot: () => ({})}));
  const sequence = create();
  assert.throws(() => sequence.begin('C01-A1'), /H01-M1/);
  assert.throws(() => sequence.begin('H02-D1'), /H01-M1/);
  assert.throws(() => sequence.begin('H01-M1'), /claim/i);
  assert.throws(() => sequence.finish('H01-M1', {can_continue: true}), /in-progress/i);
});

test('command parser permits only explicit local preparation entrypoints', async () => {
  const command = await implementation('./cli.mjs', 'parseCommand', args => args[0]);
  assert.equal(command(['inspect']), 'inspect');
  assert.equal(command(['build']), 'build');
  assert.equal(command(['local-authored-check']), 'local-authored-check');
  for (const args of [[], ['run'], ['live'], ['actual'], ['inspect', '--live'], ['local-authored-check', 'H01-M1']]) {
    assert.throws(() => command(args), /only|usage/i);
  }
});
