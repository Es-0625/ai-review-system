import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import {ROOT, schedule} from '../observer/md-config.mjs';
import {hash} from '../observer/vendor/io.mjs';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {inspectAuthority} from './authority.mjs';
import * as protection from './protection.mjs';
import {createSequence, driveSequence} from './sequence.mjs';

const pin = (path, content = path) => ({path, bytes: Buffer.byteLength(content), sha256: hash(content)});
const mCases = 'inputs/00-M/records/live-connection-v01/latency-tests';
const dCases = 'inputs/00-D/records/live-connection-v01/latency-tests';
const peers = 'inputs/10-peers/records/live-connection-v01/latency-tests';
const isolated = 'inputs/10-peers/records/latency-v01/isolated';
const fixedCase = mCases + '/case-PrE001/control.json';
const mOut = mCases + '/case-MoN001/control.json';
const dOut = dCases + '/case-MoN002/control.json';
const peerOut = peers + '/case-PeE001/control.json';
const peerIsolatedOut = isolated + '/case-IsO001/records/evidence.json';
const pathsToParents = names => [...new Set(names.flatMap(name => {
  const parts = name.split('/');
  return parts.map((_, index) => parts.slice(0, index).join('/')).slice(3);
}))];

function view() {
  const fixed = [fixedCase, 'inputs/00-M/candidate/test/test.mjs', 'inputs/00-D/candidate/test/test.mjs',
    'inputs/10-peers/candidate/test/test.mjs', 'inputs/00-D/records/live-connection-v01/previous.md',
    'inputs/10-peers/records/live-connection-v01/previous.md', 'inputs/10-peers/records/latency-v01/previous.md'].map(name => pin(name));
  let files = structuredClone(fixed), extraDirs = [], treeIssues = [];
  const classify = protection.checkInputInventory ?? (() => ({complete: false, issues: [], generated: {files: [], directories: []}}));
  const tracker = (protection.createOutputTracker ?? (() => ({begin: () => ({captureAfter: () => ({complete: false}),
    recheck: () => ({complete: false}), accept() {}}), captureFinal: () => ({complete: false})})))((prior, cell) => classify({
    fixed, currentFiles: files, currentDirectories: [...pathsToParents(files.map(row => row.path)), ...extraDirs],
    treeIssues, prior, cell,
  }));
  return {tracker, add: name => files.push(pin(name)), edit: name => { files = files.map(row => row.path === name ? pin(name, 'changed') : row); },
    remove: name => { files = files.filter(row => row.path !== name); },
    addDir: name => extraDirs.push(name), addIssue: issue => treeIssues.push(issue)};
}

test('M and D each retain their new cases and share the two reviewed peer output paths', () => {
  const data = view(), m = data.tracker.begin(schedule[0]);
  for (const name of [mOut, peerOut, peerIsolatedOut]) data.add(name);
  const after = m.captureAfter();
  assert.equal(after.complete, true);
  assert.deepEqual(after.generated.files.map(row => row.path).sort(), [mOut, peerOut, peerIsolatedOut].sort());
  assert.ok(after.generated.directories.includes(isolated + '/case-IsO001'));
  assert.equal(m.recheck().complete, true);
  m.accept();
  const d = data.tracker.begin(schedule[1]);
  data.add(dOut);
  assert.equal(d.captureAfter().complete, true);
  assert.equal(d.recheck().complete, true);
  d.accept();
  assert.equal(data.tracker.captureFinal().complete, true);
});

for (const [label, action, code] of [
  ['changed pinned original inside a case', data => data.edit(fixedCase), 'PROTECTED_FILE_CHANGED'],
  ['deleted pinned original inside a case', data => data.remove(fixedCase), 'PROTECTED_FILE_MISSING'],
  ['new file in a baseline case', data => data.add(mCases + '/case-PrE001/extra.json'), 'UNEXPECTED_INPUT_FILE'],
  ['new file outside reviewed paths', data => data.add('inputs/00-M/records/elsewhere/case-MoN001/log.json'), 'UNEXPECTED_INPUT_FILE'],
  ['new directory outside reviewed paths', data => data.addDir('inputs/00-M/candidate/unexpected'), 'UNEXPECTED_INPUT_DIRECTORY'],
  ['new file in the inactive D root', data => data.add(dOut), 'UNEXPECTED_INPUT_FILE'],
  ['isolated writes in the target root', data => data.add('inputs/00-M/records/latency-v01/isolated/case-MoN001/log.json'), 'UNEXPECTED_INPUT_FILE'],
  ['directory symlink in an allowed case', data => data.addIssue({code: 'SYMLINK_NOT_ALLOWED'}), 'SYMLINK_NOT_ALLOWED'],
  ['non-regular file in an allowed case', data => data.addIssue({code: 'NON_REGULAR_FILE'}), 'NON_REGULAR_FILE'],
]) {
  test(`post-slot inventory rejects ${label}`, () => {
    const data = view(), slot = data.tracker.begin(schedule[0]);
    action(data);
    const result = slot.captureAfter();
    assert.equal(result.complete, false);
    assert.ok(result.issues.some(issue => issue.code === code), JSON.stringify(result.issues));
    assert.throws(() => slot.accept(), /complete|closure/i);
  });
}

for (const [label, mutate] of [
  ['byte change', data => data.edit(peerOut)], ['deletion', data => data.remove(peerOut)],
  ['new file under previous case', data => data.add(peers + '/case-PeE001/extra.json')],
  ['new directory under previous case', data => data.addDir(peers + '/case-PeE001/newdir')],
]) {
  test(`a later slot rejects ${label} in a previously retained case`, () => {
    const data = view(), m = data.tracker.begin(schedule[0]);
    data.add(peerOut);
    assert.equal(m.captureAfter().complete, true);
    assert.equal(m.recheck().complete, true);
    m.accept();
    const d = data.tracker.begin(schedule[1]);
    mutate(data);
    assert.equal(d.captureAfter().complete, false);
  });
}

test('closure rejects changed retained output and keeps later slots not_run', async () => {
  const data = view(), visited = [];
  const state = await driveSequence(createSequence(() => {}), async cell => {
    visited.push(cell.cell_id);
    const slot = data.tracker.begin(cell);
    data.add(mOut);
    const initial = { ...cell, execution_outcome: 'passed', detail_trace_status: 'not_collected_by_design',
      exposure: 'concurrent_overlap_valid', capture: {issues: []}, common_evidence_status: 'complete',
      can_continue: slot.captureAfter().complete };
    return {initial, accept: slot.accept, revalidate() {
      data.edit(mOut);
      const changed = slot.recheck();
      return {...initial, can_continue: changed.complete, capture: {issues: changed.issues}};
    }};
  });
  assert.deepEqual(visited, ['H01-M1']);
  assert.equal(state.cells[0].initial_assessment.can_continue, true);
  assert.equal(state.cells[0].execution_outcome, 'passed');
  assert.equal(state.cells[0].closure_can_continue, false);
  assert.ok(state.cells.slice(1).every(cell => cell.status === 'not_run'));
});

test('fixed installed inventory accepts an authored addition through the full actual input scanner', () => {
  const authority = inspectAuthority();
  const scanner = protection.loadProtection(authority);
  const tracker = scanner.createRunTracker();
  const slot = tracker.begin(schedule[0]);
  const file = path.join(ROOT, mOut);
  const original = {read: fs.readFileSync, stat: fs.lstatSync, entries: fs.readdirSync};
  const added = new Map();
  for (let name = file; !fs.existsSync(name); name = path.dirname(name)) added.set(name, name === file ? 'file' : 'directory');
  const bytes = Buffer.from('{"written_by":"authored read-only filesystem view"}\n');
  try {
    fs.readFileSync = function(filename, ...rest) { return filename === file ? bytes : original.read.call(this, filename, ...rest); };
    fs.lstatSync = function(filename, ...rest) {
      const kind = added.get(filename);
      return kind ? {isSymbolicLink: () => false, isFile: () => kind === 'file', isDirectory: () => kind === 'directory'} :
        original.stat.call(this, filename, ...rest);
    };
    fs.readdirSync = function(directory, options) {
      const entries = added.has(directory) ? [] : original.entries.call(this, directory, options);
      for (const item of added.keys()) if (path.dirname(item) === directory) entries.push({name: path.basename(item)});
      return entries;
    };
    const after = slot.captureAfter();
    assert.equal(after.complete, true, JSON.stringify(after.issues));
    assert.deepEqual(after.pins, slot.before.pins);
    assert.equal(after.input_count, 16590);
    assert.deepEqual(after.added.files, [{path: mOut, bytes: bytes.length, sha256: hash(bytes)}]);
    assert.equal(slot.recheck().complete, true);
    slot.accept();
    assert.equal(tracker.captureFinal().complete, true);
  } finally {
    fs.readFileSync = original.read;
    fs.lstatSync = original.stat;
    fs.readdirSync = original.entries;
  }
  assert.equal(fs.existsSync(file), false);
});

for (const name of ['pin-contract.mjs', 'release-selector.mjs']) {
  test(`fixed ${name} bytes reject a comment both before and after protection creation`, () => {
    const authority = inspectAuthority();
    const earlier = protection.loadProtection(authority);
    const file = path.join(ROOT, 'connection', name);
    const read = fs.readFileSync;
    const altered = Buffer.concat([read(file), Buffer.from('// Authored isolated memory view\n')]);
    try {
      fs.readFileSync = function(filename, ...rest) { return filename === file ? altered : read.call(this, filename, ...rest); };
      assert.throws(() => protection.loadProtection(authority), /anchor|protected source/i);
      assert.equal(earlier.capture().complete, false);
    } finally { fs.readFileSync = read; }
  });
}

function publishRunnerResult(result, launchError, failure) {
  const source = fs.readFileSync(new URL('./run.mjs', import.meta.url), 'utf8');
  const start = source.indexOf("  try { persistJSON(path.join(directory, 'result.json'), result); } catch (error) {");
  const end = source.indexOf('  return result;', start);
  assert.ok(start >= 0 && end > start, 'The actual runner publication block is required');
  const invoke = new Function('persistJSON', 'path', 'directory', 'result', 'launchError', 'recordAndRethrow', 'terminalCause', source.slice(start, end));
  return invoke(() => { throw failure; }, path, 'authored-memory-only', result, launchError, recordAndRethrow,
    (primary, observed) => {
      const start = source.indexOf('function terminalCause(');
      if (start < 0) return primary;
      const end = source.indexOf('\n}\n', start) + 3;
      return new Function('launchError', 'result', source.slice(start, end) + '\nreturn terminalCause(launchError, result);')(primary, observed);
    });
}

test('result write failure retains already observed abnormal runner exit and close', () => {
  const failure = Object.assign(new Error('authored result write failure'), {code: 'EIO'});
  for (const terminal of [{code: 1, signal: null}, {code: null, signal: 'SIGTERM'}]) {
    assert.throws(() => publishRunnerResult({abnormal: true, exit: terminal, close: terminal}, undefined, failure), error =>
      error instanceof AggregateError && error.errors[0] === error.cause && error.errors[1] === failure &&
      error.cause.runner_exit === terminal && error.cause.runner_close === terminal);
  }
});

test('runner spawn error is preserved; a Worker exit code has no bearing on result write failure', () => {
  const failure = new Error('authored result write failure'), spawnError = new Error('authored spawn Error');
  assert.throws(() => publishRunnerResult({exit: null, close: null}, spawnError, failure), error =>
    error.cause === spawnError && error.errors[1] === failure);
  const terminal = {code: 0, signal: null};
  assert.throws(() => publishRunnerResult({exit: terminal, close: terminal, worker_exit: 1}, undefined, failure), error => error === failure);
});
