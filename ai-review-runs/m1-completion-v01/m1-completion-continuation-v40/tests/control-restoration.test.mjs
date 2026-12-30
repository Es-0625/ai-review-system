import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {Writable} from 'node:stream';
import {test, after} from 'node:test';
import {fileURLToPath} from 'node:url';
import {descriptor, verifyPin, bytes, read, INVARIANTS} from '../../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import * as recordTools from '../evaluation-records.mjs';
import {protectControl, failureError} from '../control-restoration.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const legacy = process.env.C40_TEST_IMPLEMENTATION === 'legacy';
const prepareModule = await import(legacy ? './legacy-entrypoints.mjs' : '../prepare-evaluation.mjs');
const runModule = await import(legacy ? './legacy-entrypoints.mjs' : '../run-evaluation.mjs');
const {prepareEvaluation} = prepareModule, {runEvaluation} = runModule;
const tempRoot = path.join(HERE, 'tmp');
fs.mkdirSync(tempRoot, {recursive: true});
const quote = 'Local synthetic authorization fixture only';
const failure = code => Object.assign(new Error(code), {code});

function fixture(t) {
  const directory = fs.mkdtempSync(path.join(tempRoot, 'control-'));
  t.after(() => {
    assert.ok(path.resolve(directory).startsWith(path.resolve(tempRoot) + path.sep));
    fs.rmSync(directory, {recursive: true, force: true});
  });
  const records = path.join(directory, 'records'), prior = path.join(directory, 'prior'), preparedDir = path.join(directory, 'prepared');
  for (const p of [records, prior, preparedDir]) fs.mkdirSync(p);
  const runId = 'C40-synthetic-binding-v01';
  const p = {schema_version: 'F01-REGRESSION-PREPARATION-0.1', run_id: runId,
    evaluation_control: path.join(preparedDir, 'evaluation-control.json'), probe_control: path.join(preparedDir, 'probe-control.json'), run_directory: path.join(preparedDir, 'evaluation-run')};
  fs.writeFileSync(path.join(preparedDir, 'coordinates.json'), bytes(p));
  const preparationRef = descriptor(path.join(preparedDir, 'coordinates.json'));
  const original = Buffer.from(JSON.stringify({schema_version: 'F01-REGRESSION-CONTROL-0.1', run_id: runId,
    preparation: preparationRef, action: 'pause', authorized: false, grant: null, note: '원문 바이트'}, null, 1).replaceAll('\n', '\r\n') + '\r\n');
  fs.writeFileSync(p.evaluation_control, original);
  fs.writeFileSync(p.probe_control, bytes({authorized: false}));
  const snapshot = path.join(records, 'evaluation-control-before-v01.json');
  fs.writeFileSync(snapshot, original);
  const before = {records: [], control_snapshot: descriptor(snapshot), evaluation_control: descriptor(p.evaluation_control)};
  fs.writeFileSync(path.join(records, 'preservation-before.json'), bytes(before));
  fs.writeFileSync(path.join(records, 'captured-user-message.txt'), quote + '\n');
  fs.writeFileSync(path.join(preparedDir, 'evaluation-grant.template.json'), bytes({authorized: false, ...INVARIANTS}));
  const environmentFile = path.join(prior, 'environment.json');
  fs.writeFileSync(environmentFile, bytes({status: 'passed'}));
  const environmentRef = descriptor(environmentFile);
  fs.writeFileSync(path.join(prior, 'preflight-result-v01.json'), bytes({status: 'passed_zero_turn_preflight', environment: environmentRef}));
  fs.writeFileSync(path.join(prior, 'readiness-result-v01.json'), bytes({preparation: preparationRef, source_closure_files: 615, prior_local_tests: 158}));
  let calls = 0;
  const deps = {
    inspectPrepared: () => ({coordinates: p}),
    inspectEnvironment: () => ({}),
    inspectLiveAuthority: () => ({coordinates: p}),
    runLive: async options => {
      calls++;
      assert.deepEqual(Object.keys(options).sort(), ['environmentRef', 'grantRef', 'preparationRef', 'signal']);
      const report = {status: 'finished_provisional_live_regression', rows: [{observed: true, status: 'valid'}], stop: null, accounting: {synthetic: true}};
      fs.mkdirSync(p.run_directory);
      fs.writeFileSync(path.join(p.run_directory, 'report.json'), bytes(report));
      return report;
    }
  };
  const settings = {recordDirectory: records, preflightDirectory: prior, authorizationQuote: quote};
  const activate = () => {
    fs.writeFileSync(p.evaluation_control, bytes({...JSON.parse(original), action: 'run', authorized: true, grant: {synthetic: true}}));
    fs.writeFileSync(path.join(records, 'readiness-result-v01.json'), bytes({status: 'passed_live_evaluation_readiness'}));
    fs.writeFileSync(path.join(records, 'evaluation-options-v01.json'), bytes({preparationRef, grantRef: {synthetic: true}, environmentRef}));
  };
  const block = name => fs.mkdirSync(path.join(records, name));
  const restored = () => assert.deepEqual(fs.readFileSync(p.evaluation_control), original, 'control must equal original bytes');
  return {directory, records, p, preparationRef, original, snapshot, before, settings, deps, activate, block, restored, calls: () => calls,
    failRun: error => { deps.runLive = async () => { calls++; throw error; }; }};
}

async function rejected(operation) {
  try { await operation(); } catch (error) { return error; }
  assert.fail('operation must reject instead of hiding a failure');
}
const first = error => error.cause ?? error;
const codes = error => (error.errors ?? [error]).map(e => e.code);
function checkResult(f, expectedCodes) {
  const result = read(path.join(f.records, 'execution-result-v01.json'));
  assert.equal(result.automatic_retries, 0);
  for (const [key, value] of Object.entries(INVARIANTS)) assert.equal(result[key], value);
  if (expectedCodes.length) {
    assert.equal(result.status, 'failed_execution_wrapper');
    assert.equal(result.error.code, expectedCodes[0]);
    assert.deepEqual(result.errors.map(e => e.code), expectedCodes);
  }
  return result;
}

for (const name of ['evaluation-options-v01.json', 'host-session-v01.json', 'readiness-result-v01.json']) {
  test('prepare restores exact bytes after save failure: ' + name, async t => {
    const f = fixture(t); f.block(name);
    const error = await rejected(() => prepareEvaluation(f.settings, f.deps));
    assert.equal(first(error).code, 'EEXIST'); f.restored(); assert.equal(f.calls(), 0);
  });
}
test('prepare restores after authority failure and preserves the original error', async t => {
  const f = fixture(t), error = failure('AUTHORITY_FAILURE');
  f.deps.inspectLiveAuthority = () => { throw error; };
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); f.restored(); assert.equal(f.calls(), 0);
});
test('prepare restores when activation partially writes then throws', async t => {
  const f = fixture(t), error = failure('ACTIVATION_FAILURE'), write = fs.writeFileSync;
  let attempts = 0;
  t.mock.method(fs, 'writeFileSync', (file, ...args) => {
    if (file === f.p.evaluation_control && attempts++ === 0) { write(file, 'partial'); throw error; }
    return write(file, ...args);
  });
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); f.restored(); assert.equal(attempts, 2); assert.equal(f.calls(), 0);
});
test('prepare keeps active control only on total success', async t => {
  const f = fixture(t), result = await prepareEvaluation(f.settings, f.deps);
  assert.equal(result.status, 'passed_live_evaluation_readiness');
  assert.equal(read(f.p.evaluation_control).authorized, true);
  for (const name of ['evaluation-options-v01.json', 'host-session-v01.json', 'readiness-result-v01.json']) assert.equal(fs.existsSync(path.join(f.records, name)), true);
  assert.equal(f.calls(), 0);
});
test('prepare refuses a changed snapshot before activation', async t => {
  const f = fixture(t); fs.appendFileSync(f.snapshot, ' ');
  await rejected(() => prepareEvaluation(f.settings, f.deps));
  f.restored(); assert.equal(f.calls(), 0);
});
test('prepare retains original and restoration failures together', async t => {
  const f = fixture(t), error = failure('AUTHORITY_FAILURE');
  f.deps.inspectLiveAuthority = () => { fs.unlinkSync(f.p.evaluation_control); fs.mkdirSync(f.p.evaluation_control); throw error; };
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.equal(observed.errors.length, 2);
  assert.equal(observed.failures[1].phase, 'restoration'); assert.equal(f.calls(), 0);
});

test('run restores on readiness check failure before calling the runner', async t => {
  const f = fixture(t); f.activate();
  fs.writeFileSync(path.join(f.records, 'readiness-result-v01.json'), bytes({status: 'not_ready'}));
  const error = await rejected(() => runEvaluation(f.settings, f.deps));
  f.restored(); assert.equal(f.calls(), 0); checkResult(f, [first(error).code]);
});
test('run restores on missing options before calling the runner', async t => {
  const f = fixture(t); f.activate(); fs.unlinkSync(path.join(f.records, 'evaluation-options-v01.json'));
  const error = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(error).code, 'ENOENT'); f.restored(); assert.equal(f.calls(), 0); checkResult(f, ['ENOENT']);
});
test('run restores on authority check failure before calling the runner', async t => {
  const f = fixture(t), error = failure('START_AUTHORITY_FAILURE'); f.activate();
  f.deps.inspectLiveAuthority = () => { throw error; };
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); f.restored(); assert.equal(f.calls(), 0); checkResult(f, ['START_AUTHORITY_FAILURE']);
});
test('run restores after execution-start save failure without calling the runner', async t => {
  const f = fixture(t); f.activate(); f.block('execution-start-v01.json');
  const error = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(error).code, 'EEXIST'); f.restored(); assert.equal(f.calls(), 0); checkResult(f, ['EEXIST']);
});
test('run preserves the runner exception in the saved failure result', async t => {
  const f = fixture(t), error = failure('RUN_FAILURE'); f.activate(); f.failRun(error);
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); f.restored(); assert.equal(f.calls(), 1);
  const result = checkResult(f, ['RUN_FAILURE']); assert.equal(result.evaluation_control_restored, true);
});
test('run restores despite completion snapshot save failure', async t => {
  const f = fixture(t); f.activate(); f.block('evaluation-control-at-completion-v01.json');
  const error = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(error).code, 'EEXIST'); f.restored(); assert.equal(f.calls(), 1);
  const result = checkResult(f, ['EEXIST']); assert.equal(result.report_status, 'finished_provisional_live_regression');
});
test('run preserves runner plus completion save failures in their original order', async t => {
  const f = fixture(t), error = failure('RUN_FAILURE'); f.activate(); f.failRun(error); f.block('evaluation-control-at-completion-v01.json');
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.deepEqual(codes(observed), ['RUN_FAILURE', 'EEXIST']);
  f.restored(); assert.equal(f.calls(), 1); const result = checkResult(f, ['RUN_FAILURE', 'EEXIST']);
  t.diagnostic(JSON.stringify({case: 'run_and_completion_save_failure', first_error_identity_preserved: true,
    errors: result.errors, status: result.status, restored_original_bytes: true, mock_run_calls: f.calls(), automatic_retries: 0}));
});
test('run completion-read and restoration failures remain explicit after runner success', async t => {
  const f = fixture(t); f.activate(); const execute = f.deps.runLive;
  f.deps.runLive = async args => { const report = await execute(args); fs.unlinkSync(f.p.evaluation_control); fs.mkdirSync(f.p.evaluation_control); return report; };
  const error = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(f.calls(), 1);
  assert.equal(error.failures.at(-1).phase, 'restoration');
  const result = checkResult(f, codes(error)); assert.equal(result.evaluation_control_restored, false);
  t.diagnostic(JSON.stringify({case: 'restoration_failure', errors: result.errors, status: result.status,
    evaluation_control_restored: result.evaluation_control_restored, mock_run_calls: f.calls(), automatic_retries: 0}));
});
test('run records restoration-only failure without retry or success promotion', async t => {
  const f = fixture(t), error = failure('RESTORE_FAILURE'); f.activate(); const write = fs.writeFileSync;
  let restoreAttempts = 0;
  t.mock.method(fs, 'writeFileSync', (file, ...args) => {
    if (file === f.p.evaluation_control) { restoreAttempts++; throw error; }
    return write(file, ...args);
  });
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.deepEqual(codes(observed), ['RESTORE_FAILURE']);
  assert.equal(restoreAttempts, 1); assert.equal(f.calls(), 1);
  const result = checkResult(f, ['RESTORE_FAILURE']);
  assert.equal(result.evaluation_control_restored, false); assert.equal(result.evaluation_authorized, null);
  assert.equal(result.report_status, 'finished_provisional_live_regression');
  t.diagnostic(JSON.stringify({case: 'restoration_only_failure', errors: result.errors, status: result.status,
    evaluation_control_restored: false, restoration_attempts: restoreAttempts, mock_run_calls: f.calls(), automatic_retries: 0}));
});
test('run preserves operation, completion and restoration failures together', async t => {
  const f = fixture(t), error = failure('RUN_FAILURE'); f.activate(); f.block('evaluation-control-at-completion-v01.json');
  f.failRun(error); const execute = f.deps.runLive;
  f.deps.runLive = async () => { fs.unlinkSync(f.p.evaluation_control); fs.mkdirSync(f.p.evaluation_control); return execute(); };
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.equal(observed.errors.length, 3);
  assert.deepEqual(observed.failures.map(failure => failure.phase), ['operation', 'completion', 'restoration']);
  assert.equal(f.calls(), 1); checkResult(f, codes(observed));
});
test('run restores original bytes on normal completion and calls once', async t => {
  const f = fixture(t); f.activate(); const result = await runEvaluation(f.settings, f.deps);
  f.restored(); assert.equal(f.calls(), 1); assert.equal(result.status, 'finished_provisional_live_regression');
  assert.equal(result.evaluation_control_restored, true); checkResult(f, []);
  assert.equal(read(path.join(f.records, 'execution-start-v01.json')).automatic_retries, 0);
});
test('run uses captured original bytes even if the snapshot disappears during execution', async t => {
  const f = fixture(t); f.activate(); const execute = f.deps.runLive;
  f.deps.runLive = async args => { fs.unlinkSync(f.snapshot); return execute(args); };
  await runEvaluation(f.settings, f.deps); f.restored(); assert.equal(f.calls(), 1); checkResult(f, []);
});
test('run preserves its error if final result saving also fails', async t => {
  const f = fixture(t), error = failure('RUN_FAILURE'); f.activate(); f.failRun(error); f.block('execution-result-v01.json');
  const observed = await rejected(() => runEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.deepEqual(codes(observed), ['RUN_FAILURE', 'EEXIST']);
  assert.equal(observed.executionResult.automatic_retries, 0);
  assert.deepEqual(observed.executionResult.errors.map(e => e.code), ['RUN_FAILURE', 'EEXIST']);
  f.restored(); assert.equal(f.calls(), 1);
});
test('run does not promote a held report to success', async t => {
  const f = fixture(t); f.activate(); const execute = f.deps.runLive;
  f.deps.runLive = async args => ({...await execute(args), status: 'held', stop: {code: 'EXPECTED_HOLD'}});
  const result = await runEvaluation(f.settings, f.deps);
  assert.equal(result.status, 'held'); f.restored(); assert.equal(f.calls(), 1); checkResult(f, []);
});
test('importing the new modules cannot activate or run an evaluation', async t => {
  if (legacy) { t.skip('legacy fixture has no CLI; import guard belongs to new entrypoints'); return; }
  t.mock.method(fs, 'writeFileSync', () => { throw new Error('import attempted a filesystem write'); });
  await import('../prepare-evaluation.mjs?import-only-check');
  await import('../run-evaluation.mjs?import-only-check');
});

function invalidateBinding(f, kind, unrelated) {
  const original = JSON.parse(fs.readFileSync(f.snapshot));
  if (kind === 'unrelated-target') f.before.evaluation_control.record_ref = unrelated;
  if (kind === 'missing-preparation') delete original.preparation;
  if (kind === 'changed-preparation-pin') fs.appendFileSync(f.preparationRef.record_ref, ' ');
  if (kind === 'missing-preparation-file') fs.unlinkSync(f.preparationRef.record_ref);
  if (kind === 'different-run-id') original.run_id = 'different-synthetic-run';
  if (kind === 'invalid-preparation-schema' || kind === 'noncanonical-coordinate-target') {
    const coordinates = read(f.preparationRef.record_ref);
    if (kind === 'invalid-preparation-schema') coordinates.schema_version = 'not-preparation';
    else { coordinates.evaluation_control = unrelated; f.before.evaluation_control.record_ref = unrelated; }
    fs.writeFileSync(f.preparationRef.record_ref, bytes(coordinates));
    original.preparation = descriptor(f.preparationRef.record_ref);
  }
  fs.writeFileSync(f.snapshot, bytes(original));
  f.before.control_snapshot = descriptor(f.snapshot);
  Object.assign(f.before.evaluation_control, {sha256: f.before.control_snapshot.sha256, bytes: f.before.control_snapshot.bytes});
  fs.writeFileSync(path.join(f.records, 'preservation-before.json'), bytes(f.before));
}

for (const operation of ['prepare', 'run']) {
  for (const kind of ['unrelated-target', 'missing-preparation', 'changed-preparation-pin', 'missing-preparation-file', 'different-run-id', 'invalid-preparation-schema', 'noncanonical-coordinate-target']) {
    test(operation + ' refuses unbound restoration context before any write: ' + kind, async t => {
      const f = fixture(t);
      if (operation === 'run') f.activate();
      const unrelated = path.join(f.directory, 'unrelated.json'), unrelatedBytes = bytes({untouched: 'unrelated original bytes'});
      fs.writeFileSync(unrelated, unrelatedBytes);
      invalidateBinding(f, kind, unrelated);
      if (operation === 'prepare') fs.writeFileSync(f.p.evaluation_control, fs.readFileSync(f.snapshot));
      const current = fs.readFileSync(f.p.evaluation_control);
      const writes = [], write = fs.writeFileSync;
      t.mock.method(fs, 'writeFileSync', (file, ...args) => { writes.push(String(file)); return write(file, ...args); });
      const error = await rejected(() => (operation === 'run' ? runEvaluation : prepareEvaluation)(f.settings, f.deps));
      assert.equal(f.calls(), 0); assert.deepEqual(writes, [], 'untrusted context must not arm restoration or write any record');
      assert.deepEqual(fs.readFileSync(unrelated), unrelatedBytes);
      assert.deepEqual(fs.readFileSync(f.p.evaluation_control), current);
      assert.match(String(error.message), /preparation|coordinates|run.id|control target|source pin/iu);
      t.diagnostic(JSON.stringify({case: 'restoration_binding_refused', operation, kind,
        mock_run_calls: f.calls(), writes: writes.length, intended_control_unchanged: true, unrelated_target_unchanged: true,
        error: {code: error.code ?? null, message: error.message}}));
    });
  }
}

test('prepare publishes exactly once inside protection and retains active control after successful output', async t => {
  const f = fixture(t), output = [];
  const stream = new Writable({write(chunk, encoding, callback) { output.push(chunk.toString()); callback(); }});
  f.deps.publishResult = result => recordTools.writeResult(result, stream);
  const result = await prepareEvaluation(f.settings, f.deps);
  assert.equal(output.length, 1); assert.equal(JSON.parse(output[0]).status, result.status);
  assert.equal(read(f.p.evaluation_control).authorized, true); assert.equal(stream.listenerCount('error'), 0);
});

test('prepare restores after a synchronous output failure and preserves its identity', async t => {
  const f = fixture(t), error = failure('EPIPE'); let publishes = 0;
  f.deps.publishResult = () => { publishes++; throw error; };
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); assert.equal(publishes, 1); f.restored(); assert.equal(f.calls(), 0);
});

test('prepare preserves output and restoration failures together', async t => {
  const f = fixture(t), outputError = failure('EPIPE'), restoreError = failure('RESTORE_FAILURE'), write = fs.writeFileSync;
  f.deps.publishResult = () => { throw outputError; };
  t.mock.method(fs, 'writeFileSync', (file, data, ...args) => {
    if (file === f.p.evaluation_control && Buffer.from(data).equals(f.original)) throw restoreError;
    return write(file, data, ...args);
  });
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), outputError); assert.deepEqual(observed.errors, [outputError, restoreError]);
  assert.deepEqual(observed.failures.map(item => item.phase), ['completion', 'restoration']);
  assert.equal(f.calls(), 0);
});

test('prepare awaits real Writable callback error and its error event before leaving control active', async t => {
  const f = fixture(t), error = failure('EPIPE');
  const stream = new Writable({write(chunk, encoding, callback) { setImmediate(() => callback(error)); }});
  f.deps.publishResult = result => recordTools.writeResult(result, stream);
  const observed = await rejected(() => prepareEvaluation(f.settings, f.deps));
  assert.equal(first(observed), error); f.restored(); assert.equal(f.calls(), 0);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(stream.listenerCount('error'), 0);
});

/** Execute the actual CLI body with only imports/host boundaries supplied locally. */
async function prepareCli(f, outputError = null) {
  const sourceFile = path.join(HERE, '../prepare-evaluation.mjs');
  const source = fs.readFileSync(sourceFile, 'utf8').replace(/^import .*;\r?\n/gmu, '').replace(/^export /gmu, '').replaceAll('import.meta.url', 'MODULE_URL');
  const processStub = {argv: ['node', sourceFile, f.records, f.settings.preflightDirectory, quote], exitCode: undefined};
  const output = [];
  const stream = new Writable({write(chunk, encoding, callback) { output.push(chunk.toString()); callback(); }});
  if (outputError) stream.write = () => { throw outputError; };
  let reported = null;
  const imports = {assert, fs, path, crypto, ...f.deps, descriptor, verifyPin, read, bytes, INVARIANTS,
    protectControl, failureError, ...recordTools, isEntrypoint: () => true,
    printFailure: error => { reported = error; processStub.exitCode = 1; },
    writeResult: value => recordTools.writeResult(value, stream),
    process: processStub, console: {log: text => { if (outputError) throw outputError; output.push(text); }}, MODULE_URL: new URL('../prepare-evaluation.mjs', import.meta.url).href};
  const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
  await new AsyncFunction(...Object.keys(imports), source)(...Object.values(imports));
  return {reported, exitCode: processStub.exitCode, output};
}

test('actual prepare CLI retains activation only after successful result output', async t => {
  const f = fixture(t), cli = await prepareCli(f);
  assert.equal(cli.reported, null); assert.equal(cli.exitCode, undefined); assert.equal(cli.output.length, 1);
  assert.equal(JSON.parse(cli.output[0]).status, 'passed_live_evaluation_readiness');
  assert.equal(read(f.p.evaluation_control).authorized, true); assert.equal(f.calls(), 0);
});

test('actual prepare CLI restores on final synchronous output EPIPE', async t => {
  const f = fixture(t), error = failure('EPIPE');
  const cli = await prepareCli(f, error);
  assert.equal(cli.exitCode, 1); assert.equal(first(cli.reported), error); f.restored(); assert.equal(f.calls(), 0);
});

test('actual prepare CLI retains final output and restoration errors', async t => {
  const f = fixture(t), outputError = failure('EPIPE'), restoreError = failure('RESTORE_FAILURE'), write = fs.writeFileSync;
  t.mock.method(fs, 'writeFileSync', (file, data, ...args) => {
    if (file === f.p.evaluation_control && Buffer.from(data).equals(f.original)) throw restoreError;
    return write(file, data, ...args);
  });
  const cli = await prepareCli(f, outputError);
  assert.equal(cli.exitCode, 1); assert.equal(first(cli.reported), outputError);
  assert.deepEqual(cli.reported.errors, [outputError, restoreError]); assert.equal(f.calls(), 0);
});

after(t => {
  assert.deepEqual(globalThis.localForbiddenAttempts, [], 'no model/process/network/auth operations');
  t.diagnostic('forbidden_attempts=[]; actual_model_calls=0; actual_probe_calls=0; automatic_retries=0');
});
