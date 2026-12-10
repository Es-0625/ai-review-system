import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import test from 'node:test';
import {ROOT, schedule} from '../observer/md-config.mjs';

async function load(name) {
  const file = new URL(name, import.meta.url);
  try { return await import(file); } catch (error) {
    if (error.code !== 'ERR_MODULE_NOT_FOUND' || error.url !== file.href) throw error;
    return {};
  }
}

const activation = {session_id: randomUUID(), nonce: randomUUID(), observer_pid: process.pid, release_sha256: 'a'.repeat(64)};
const names = ['H01-M1', 'H02-D1', 'H03-D2', 'H04-M2'];
const reservation = path.join(ROOT, 'records', 'actual-md-session-v01');

test('actual public command remains unauthorized and leaves no reservation', async () => {
  const {runActual = async () => ({execution_authorized: true})} = await load('./run.mjs');
  assert.equal(fs.existsSync(reservation), false);
  await assert.rejects(runActual(), /explicit approval|authorization/i);
  assert.equal(fs.existsSync(reservation), false);
  await assert.rejects(runActual({force: true}), /accepts no arguments/i);
  assert.equal(fs.existsSync(reservation), false);
});

test('CLI accepts only the three single-word fixed commands', async () => {
  const {parseCommand = args => args[0]} = await load('./cli.mjs');
  for (const item of ['inspect', 'preflight', 'run']) assert.equal(parseCommand([item]), item);
  for (const args of [[], ['actual'], ['run', '--force'], ['run', 'H01-M1'], ['preflight', '--clear-environment']]) {
    assert.throws(() => parseCommand(args), /usage/i);
  }
});

test('actual preparation metadata preserves scope and rejected inherited guard presence', async () => {
  const {inspectAuthority = () => ({execution_authorized: true}), checkEnvironment = () => ({complete: true})} = await load('./authority.mjs');
  const current = inspectAuthority();
  assert.equal(current.complete, true);
  assert.equal(current.execution_authorized, false);
  assert.equal(current.actual_comparison_cells, 0);
  const marker = 'sensitive-test-value';
  for (const variable of ['NODE_OPTIONS', 'NODE_TEST_CONTEXT', 'M07_MD_LOCAL_CONFIG', 'M07_MONITOR_EXIT_TRACE_DIR']) {
    const check = checkEnvironment({[variable]: marker});
    assert.equal(check.complete, false, variable);
    assert.ok(!JSON.stringify(check).includes(marker), variable);
  }
  assert.equal(checkEnvironment({NODE_OPTIONS: ''}).complete, false);
  assert.equal(checkEnvironment({}).complete, true);
});

test('all actual configs fix the whole argv, input mode, peers, counts and protection identity', async () => {
  const {describeFixedCell = () => ({files: []}), validateFixedConfig = value => value} = await load('./config.mjs');
  const expectedCounts = [26, 5, 7, 5];
  for (const [index, id] of names.entries()) {
    const config = describeFixedCell(id, activation);
    assert.deepEqual(config.cell, schedule[index]);
    assert.equal(config.kind, 'physical_product_execution');
    assert.equal(config.root, ROOT);
    assert.equal(config.cwd, ROOT);
    assert.equal(config.config_path, path.join(reservation, 'cells', id, 'actual-config.json'));
    assert.deepEqual(config.files.map(row => row.expected_names.length), expectedCounts);
    assert.ok(config.files[0].entry.startsWith(path.join(ROOT, 'inputs', '00-' + config.cell.mode) + path.sep));
    assert.ok(config.files.slice(1).every(row => row.entry.startsWith(path.join(ROOT, 'inputs/10-peers') + path.sep)));
    assert.deepEqual(config.argv.slice(-7), ['--test', '--test-reporter=tap', '--test-concurrency=4', ...config.files.map(row => row.entry)]);
    assert.equal(config.exec_path, process.execPath);
    assert.match(config.plan_sha256, /^[a-f\d]{64}$/);
    assert.match(config.source_pins_sha256, /^[a-f\d]{64}$/);
    assert.deepEqual(validateFixedConfig(config, config.config_path), config);
    for (const mutate of [
      value => value.argv.unshift('--test-only'), value => value.argv.push('--test-name-pattern=.'),
      value => { value.cell.mode = value.cell.mode === 'M' ? 'D' : 'M'; },
      value => { value.kind = 'h-trace-01-authored-local-only'; },
      value => { value.root += '-other'; }, value => { value.cwd += '-other'; },
      value => { value.exec_path += '-other'; }, value => { value.plan_sha256 = 'z'; },
      value => { value.source_pins_sha256 = 'z'; }, value => { value.config_path += '.copy'; },
      value => { value.files[0].expected_names.pop(); }, value => { value.files[1].entry = value.files[2].entry; },
    ]) {
      const changed = structuredClone(config);
      mutate(changed);
      assert.throws(() => validateFixedConfig(changed, config.config_path), /fixed actual/i);
    }
    assert.throws(() => validateFixedConfig(config, config.config_path + '.copy'), /fixed actual/i);
  }
  assert.throws(() => describeFixedCell('C01-A1', activation), /fixed actual/i);
});

test('required file read and protection mismatch stop a preparation gate', async () => {
  const {verifyPinnedFiles = () => ({complete: true})} = await load('./protection.mjs');
  const dir = path.join(ROOT, 'records', 'connection-local-file-test-' + randomUUID());
  fs.mkdirSync(dir);
  const target = path.join(dir, 'required.txt');
  const pins = [{path: 'required.txt', bytes: 0, sha256: 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}];
  assert.equal(verifyPinnedFiles(dir, pins).complete, false);
  fs.writeFileSync(target, 'wrong', {flag: 'wx'});
  assert.equal(verifyPinnedFiles(dir, pins).complete, false);
  fs.writeFileSync(target, '');
  assert.equal(verifyPinnedFiles(dir, pins).complete, true);
});

test('direct Node child must match the entire pinned child invocation', async () => {
  const {describeFixedCell, validateDirectChild = () => false} = await load('./config.mjs');
  assert.equal(typeof describeFixedCell, 'function', 'Actual child invocation descriptor is missing');
  const config = describeFixedCell('H01-M1', activation);
  const local = path.join(ROOT, 'records', 'connection-local-node-argv-' + randomUUID());
  fs.mkdirSync(local);
  const probe = path.join(local, 'probe.cjs');
  fs.writeFileSync(probe, `
const fs = require('node:fs');
const path = require('node:path');
const {ChildProcess} = require('node:child_process');
const write = (name, value) => fs.writeFileSync(path.join(__dirname, name), JSON.stringify(value), {flag:'wx'});
if (process.env.NODE_TEST_CONTEXT === undefined) {
  const real = ChildProcess.prototype.spawn;
  write('parent.json', {argv: process.argv, execArgv: process.execArgv, pid: process.pid, ppid: process.ppid});
  ChildProcess.prototype.spawn = function(option) {
    const {file, args, cwd, envPairs} = option;
    write(path.basename(args.at(-1)) + '.spawn.json', {file, args, cwd, context: envPairs.filter(value => value.startsWith('NODE_TEST_'))});
    return Reflect.apply(real, this, [option]);
  };
} else {
  write(path.basename(process.argv[1]) + '.child.json', {argv: process.argv, execArgv: process.execArgv, pid: process.pid, ppid: process.ppid});
}
`, {flag: 'wx'});
  const authored = config.files.map(({id}) => {
    const file = path.join(local, id + '.test.cjs');
    fs.writeFileSync(file, `require('node:test')('authored argv fixture ${id}', () => {});\n`, {flag: 'wx'});
    return file;
  });
  const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => ['systemroot', 'windir', 'temp', 'tmp'].includes(key.toLowerCase())));
  const launched = spawnSync(process.execPath, ['--report-on-fatalerror', '--report-directory=' + local, '--report-exclude-env',
    '--require', probe, '--test', '--test-reporter=tap', '--test-concurrency=4', ...authored], {cwd: ROOT, env, encoding: 'utf8'});
  fs.writeFileSync(path.join(local, 'result.json'), JSON.stringify({kind: 'authored_argv_probe',
    status: launched.status, signal: launched.signal, stdout: launched.stdout, stderr: launched.stderr}, null, 2), {flag: 'wx'});
  assert.equal(launched.status, 0, launched.stderr);
  const get = name => JSON.parse(fs.readFileSync(path.join(local, name), 'utf8'));
  const translate = value => authored.reduce((text, file, index) => text.replace(file, config.files[index].entry), value)
    .replace(probe, config.preload_path).replace(local, config.native_report_directory);
  const parent = get('parent.json');
  assert.equal(parent.ppid, process.pid);
  assert.deepEqual(parent.argv.map(translate), [config.exec_path, ...config.files.map(row => row.entry)]);
  assert.deepEqual(parent.execArgv.map(translate), config.runner_flags);
  const direct = authored.map((file, index) => {
    const observed = get(path.basename(file) + '.spawn.json');
    const child = get(path.basename(file) + '.child.json');
    assert.equal(child.ppid, parent.pid);
    assert.deepEqual(child.argv.map(translate), [config.exec_path, config.files[index].entry]);
    assert.deepEqual(child.execArgv.map(translate), config.direct_child_flags);
    const options = {file: observed.file, args: observed.args.map(translate), cwd: observed.cwd,
      envPairs: [...observed.context, `M07_MD_ACTUAL_CONFIG=${config.config_path}`]};
    assert.deepEqual(validateDirectChild(config, options), config.files[index]);
    return options;
  });
  for (const change of [
    value => value.args.unshift('--test-only'), value => value.args.splice(2, 1), value => value.args.push('--test-name-pattern=.'),
    value => { value.file += '.different'; }, value => { value.cwd += '.different'; },
    value => { value.args[value.args.length - 1] = path.join(ROOT, 'unknown.test.mjs'); },
    value => value.envPairs.push('NODE_OPTIONS=anything'), value => value.envPairs.push('M07_MD_RUNNER_PID=1'),
  ]) {
    const changed = structuredClone(direct[0]);
    change(changed);
    assert.throws(() => validateDirectChild(config, changed), /direct.*child/i);
  }
});

test('persistent reservation refuses repeat and concurrent claims, including an incomplete claim', async () => {
  const {reserveLocalSequence = async () => 'fresh'} = await load('./sequence.mjs');
  const dir = path.join(ROOT, 'records', 'connection-local-driver-test-' + randomUUID());
  const attempts = await Promise.allSettled(Array.from({length: 3}, () => Promise.resolve().then(() => reserveLocalSequence(dir))));
  assert.equal(attempts.filter(row => row.status === 'fulfilled').length, 1);
  assert.equal(attempts.filter(row => row.status === 'rejected' && /already reserved/i.test(row.reason.message)).length, 2);
  await assert.rejects(async () => reserveLocalSequence(dir), /already reserved/i);
  const interrupted = path.join(ROOT, 'records', 'connection-local-driver-test-' + randomUUID());
  fs.mkdirSync(interrupted);
  await assert.rejects(async () => reserveLocalSequence(interrupted), /already reserved/i);
  assert.throws(() => reserveLocalSequence(reservation), /local driver/i);
});

const assessment = (cell, overrides) => ({
  ...cell, execution_outcome: 'passed', can_continue: true,
  common_evidence_status: 'complete', detail_trace_status: cell.mode === 'M' ? 'not_collected_by_design' : 'complete',
  exposure: 'concurrent_overlap_valid', capture: {issues: []}, ...overrides,
});

test('sequence retains fixed order and original/current statuses across M and D', async () => {
  const {createSequence = () => ({begin() {}}), driveSequence = async () => ({cells: []})} = await load('./sequence.mjs');
  const saves = [], visited = [];
  const sequence = createSequence(state => saves.push(state));
  assert.throws(() => sequence.begin('C01-A1'), /H01-M1/);
  assert.throws(() => sequence.begin('H02-D1'), /H01-M1/);
  const state = await driveSequence(sequence, async cell => {
    visited.push(cell.cell_id);
    assert.throws(() => sequence.begin(cell.cell_id), /in progress/);
    const initial = assessment(cell);
    return {initial, revalidate: () => assessment(cell)};
  });
  assert.deepEqual(visited, names);
  assert.equal(saves.length, 9);
  assert.ok(state.cells.every(cell => cell.status === 'closed' && cell.closure_can_continue && cell.initial_assessment.can_continue));
  assert.equal(state.cells[0].detail_trace_status, 'not_collected_by_design');
  assert.equal(state.cells[1].detail_trace_status, 'complete');
  assert.throws(() => sequence.begin('H01-M1'), /none/);
});

for (const outcome of ['failed', 'aborted', 'unknown']) {
  test(`initial ${outcome} blocks after recovery and retains subsequent not_run`, async () => {
    const {createSequence = () => ({}), driveSequence = async () => ({cells: []})} = await load('./sequence.mjs');
    const visited = [];
    const state = await driveSequence(createSequence(() => {}), async cell => {
      visited.push(cell.cell_id);
      const initial = assessment(cell, {execution_outcome: outcome, can_continue: false, exposure: 'unavailable'});
      return {initial, revalidate: () => assessment(cell)};
    });
    assert.deepEqual(visited, ['H01-M1']);
    assert.equal(state.cells[0].execution_outcome, outcome);
    assert.equal(state.cells[0].initial_assessment.exposure, 'unavailable');
    assert.equal(state.cells[0].exposure, 'concurrent_overlap_valid');
    assert.equal(state.cells[0].can_continue, false);
    assert.ok(state.cells.slice(1).every(cell => cell.status === 'not_run'));
  });
}

test('latest D damage preserves the observed pass and blocks subsequent slots', async () => {
  const {createSequence = () => ({}), driveSequence = async () => ({cells: []})} = await load('./sequence.mjs');
  const visited = [];
  const state = await driveSequence(createSequence(() => {}), async cell => {
    visited.push(cell.cell_id);
    const initial = assessment(cell);
    return {initial, revalidate: () => cell.mode === 'M' ? initial : assessment(cell, {
      execution_outcome: 'unknown', can_continue: false, exposure: 'unavailable', detail_trace_status: 'partial',
    })};
  });
  assert.deepEqual(visited, names.slice(0, 2));
  assert.equal(state.cells[1].execution_outcome, 'passed');
  assert.equal(state.cells[1].initial_assessment.detail_trace_status, 'complete');
  assert.equal(state.cells[1].detail_trace_status, 'partial');
  assert.equal(state.cells[1].can_continue, false);
  assert.ok(state.cells.slice(2).every(cell => cell.status === 'not_run'));
});

test('a failed state save leaves later slots not_run and never launches a retry', async () => {
  const {createSequence = () => ({}), driveSequence = async () => {}} = await load('./sequence.mjs');
  const saveError = new Error('injected state save error');
  const firstFailure = new Error('injected failure recorder error');
  const visited = [];
  const sequence = createSequence(state => { if (state.revision === 2) throw saveError; });
  await assert.rejects(driveSequence(sequence, async cell => {
    visited.push(cell.cell_id);
    const initial = assessment(cell);
    return {initial, revalidate: () => initial};
  }, () => { throw firstFailure; }), error => error.cause === saveError && error.errors[1] === firstFailure);
  assert.deepEqual(visited, names.slice(0, 1));
  assert.ok(sequence.snapshot().cells.slice(1).every(cell => cell.status === 'not_run'));
  assert.throws(() => sequence.begin('H01-M1'), /blocked|in progress/);
});
