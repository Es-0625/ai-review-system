import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import test from 'node:test';
import {ROOT} from '../observer/md-config.mjs';
import {hashFile, readJSON, writeJSON} from '../observer/vendor/io.mjs';

async function load(name) {
  const file = new URL(name, import.meta.url);
  try { return await import(file); } catch (error) {
    if (error.code !== 'ERR_MODULE_NOT_FOUND' || error.url !== file.href) throw error;
    return {};
  }
}

const authored = path.join(path.dirname(ROOT), '2026-12-10-n05-m07-trace-local-v01', 'records',
  'implementation-authored-2e596c29-20b2-4a56-ab0f-1f2ce5444f70');

function fixture(mode) {
  const directory = path.join(ROOT, 'records', 'connection-local-evidence-replay-' + randomUUID());
  const retained = path.join(authored, 'normal', mode === 'M' ? 'H01-M1' : 'H02-D1');
  const cellPath = path.join(directory, mode);
  const relative = path.relative(ROOT, directory).replaceAll(path.sep, '/');
  fs.mkdirSync(path.join(cellPath, 'outer'), {recursive: true});
  fs.mkdirSync(path.join(cellPath, 'target-trace'));
  fs.mkdirSync(path.join(cellPath, 'native-reports'));
  const oldConfig = readJSON(path.join(retained, 'synthetic-config.json'));
  const nonce = randomUUID();
  const replace = value => value.replaceAll(retained, cellPath).replaceAll(oldConfig.nonce, nonce);
  const bind = value => typeof value === 'string' ? replace(value) : Array.isArray(value) ? value.map(bind) :
    value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).map(([key, item]) => [key, bind(item)])) : value;
  const lines = file => fs.readFileSync(path.join(retained, file), 'utf8').trimEnd().split('\n')
    .map(line => JSON.stringify(bind(JSON.parse(line))) + '\n').join('');

  for (const name of ['clock-events.jsonl', 'clock-check.json', 'clock-stdout.log', 'clock-stderr.log']) {
    fs.copyFileSync(path.join(authored, name), path.join(directory, name), fs.constants.COPYFILE_EXCL);
  }
  const clock = readJSON(path.join(directory, 'clock-check.json'));
  const outer = bind(readJSON(path.join(retained, 'outer/result.json')));
  const config = {
    kind: 'authored_capture_replay', ...bind({cell: oldConfig.cell, files: oldConfig.files}),
    session_id: randomUUID(), nonce, observer_pid: oldConfig.observer_pid, directory: cellPath,
    cwd: cellPath, exec_path: outer.exec_path, argv: outer.argv, node_version: outer.node_version,
    config_path: path.join(cellPath, 'actual-config.json'), native_report_directory: path.join(cellPath, 'native-reports'),
    plan_sha256: 'a'.repeat(64), source_pins_sha256: 'b'.repeat(64), release_sha256: 'c'.repeat(64),
  };
  writeJSON(config.config_path, config);
  for (const stream of ['stdout', 'stderr']) {
    const file = path.join(cellPath, `outer/${stream}.log`);
    fs.copyFileSync(path.join(retained, `outer/${stream}.log`), file, fs.constants.COPYFILE_EXCL);
    outer[stream] = hashFile(file);
  }
  writeJSON(path.join(cellPath, 'outer/result.json'), outer);
  writeJSON(path.join(cellPath, 'outer/invocation.json'), bind(readJSON(path.join(retained, 'outer/invocation.json'))));
  fs.writeFileSync(path.join(cellPath, 'outer/events.jsonl'), outer.events.map(row => JSON.stringify(row) + '\n').join(''), {flag: 'wx'});
  for (const name of ['file-events.jsonl', 'common-events.jsonl']) {
    fs.writeFileSync(path.join(cellPath, name), lines(name), {flag: 'wx'});
  }
  if (mode === 'D') {
    const identity = bind(readJSON(path.join(retained, 'target-identity.json')));
    writeJSON(path.join(cellPath, 'target-identity.json'), {...identity, kind: config.kind});
    for (const file of fs.readdirSync(path.join(retained, 'target-trace'))) {
      fs.copyFileSync(path.join(retained, 'target-trace', file), path.join(cellPath, 'target-trace', file), fs.constants.COPYFILE_EXCL);
    }
  }
  const protectedFiles = ['first-canary', 'second-canary'].map(name => {
    const absolute = path.join(directory, name);
    fs.writeFileSync(absolute, name, {flag: 'wx'});
    return {path: relative + '/' + name, ...hashFile(absolute)};
  });
  const currentPins = () => protectedFiles.map(({path: relativePath}) => ({path: relativePath, ...hashFile(path.join(ROOT, relativePath))}));
  const before = {expected: protectedFiles, before: currentPins()};
  writeJSON(path.join(cellPath, 'protection-before.json'), before);
  writeJSON(path.join(cellPath, 'protection-after.json'), {...before, after: currentPins()});
  return {config, outer, directory, clock, clockNonce: clock.nonce, clockDirectory: directory, protectedFiles, currentPins};
}

async function ready(mode = 'M', beforeIssue = () => {}) {
  const {createEvidenceJournal, invocationRecord} = await load('./evidence.mjs');
  assert.equal(typeof createEvidenceJournal, 'function', 'Trusted capture journal is missing');
  const {auditConnection} = await load('./audit.mjs');
  assert.equal(typeof auditConnection, 'function', 'Shared actual evidence assessment is missing');
  const fixtureData = fixture(mode);
  const {config, outer} = fixtureData;
  writeJSON(path.join(config.directory, 'activated-invocation.json'), invocationRecord(config));
  beforeIssue(fixtureData);
  const journal = createEvidenceJournal(fixtureData);
  const seal = () => journal.seal(outer);
  return {...fixtureData, journal, seal, audit: () => auditConnection(config, journal.read())};
}

const has = (result, code) => result.capture.issues.some(issue => issue.code === code);
function removeFromCapture(file, directory) {
  fs.renameSync(file, path.join(directory, 'retained-' + path.basename(file) + '-' + randomUUID()));
}

for (const mode of ['M', 'D']) {
  test(`replays an authored ${mode} capture with valid original exposure and detail`, async () => {
    const caseData = await ready(mode);
    caseData.seal();
    const result = caseData.audit();
    assert.equal(result.can_continue, true, JSON.stringify(result.capture.issues));
    assert.equal(result.execution_outcome, 'passed');
    assert.equal(result.exposure, 'concurrent_overlap_valid');
    assert.equal(result.detail_trace_status, mode === 'M' ? 'not_collected_by_design' : 'complete');
    assert.equal(result.evidence_origin, 'authored_capture_replay');
  });
}

test('rejects a coherent attempt to shrink all submitted protection snapshots before issue', async () => {
  await assert.rejects(ready('M', ({config, protectedFiles}) => {
    const shortened = protectedFiles.slice(0, 1);
    fs.writeFileSync(path.join(config.directory, 'protection-before.json'), JSON.stringify({expected: shortened, before: shortened}));
    fs.writeFileSync(path.join(config.directory, 'protection-after.json'), JSON.stringify({expected: shortened, before: shortened, after: shortened}));
  }), /complete protected|before snapshot/i);
});

for (const [part, locate, issue] of [
  ['common marks', ({config}) => path.join(config.directory, 'common-events.jsonl'), 'CAPTURE_EXPOSURE_SOURCES_CHANGED'],
  ['file lifetime', ({config}) => path.join(config.directory, 'file-events.jsonl'), 'CAPTURE_EXPOSURE_SOURCES_CHANGED'],
  ['raw clock', ({directory}) => path.join(directory, 'clock-events.jsonl'), 'CAPTURE_EXPOSURE_SOURCES_CHANGED'],
  ['clock summary', ({directory}) => path.join(directory, 'clock-check.json'), 'CAPTURE_EXPOSURE_SOURCES_CHANGED'],
]) {
  test(`latest ${part} loss makes D exposure unavailable without restoring continuation`, async () => {
    const data = await ready('D');
    data.seal();
    assert.equal(data.audit().can_continue, true);
    removeFromCapture(locate(data), data.directory);
    const result = data.audit();
    assert.equal(result.can_continue, false);
    assert.equal(result.exposure, 'unavailable');
    assert.ok(has(result, issue));
    if (part === 'file lifetime') assert.equal(result.detail_trace_status, 'partial');
  });
}

test('stdout-only loss keeps independent D timing and detail but blocks continuation', async () => {
  const data = await ready('D');
  data.seal();
  removeFromCapture(path.join(data.config.directory, 'outer/stdout.log'), data.directory);
  const result = data.audit();
  assert.equal(result.can_continue, false);
  assert.equal(result.detail_trace_status, 'complete');
  assert.equal(result.exposure, 'concurrent_overlap_valid');
  assert.ok(has(result, 'CAPTURE_STREAM_MISMATCH'));
});

test('the current before snapshot must still match the issued bytes', async () => {
  const data = await ready();
  data.seal();
  removeFromCapture(path.join(data.config.directory, 'protection-before.json'), data.directory);
  assert.ok(has(data.audit(), 'CAPTURE_PROTECTION_BEFORE_MISMATCH'));
  assert.equal(data.audit().can_continue, false);
});

test('a stored capture or valid audit cannot be used for another nonce or slot', async () => {
  const first = await ready(), second = await ready('D');
  first.seal(); second.seal();
  const {auditConnection} = await load('./audit.mjs');
  assert.throws(() => auditConnection(second.config, first.journal.read()), /bound capture/i);
  assert.throws(() => auditConnection({...first.config, nonce: second.config.nonce}, first.journal.read()), /bound capture/i);
  const target = path.join(second.config.directory, 'issued-actual-cell.json');
  removeFromCapture(target, second.directory);
  fs.copyFileSync(path.join(first.config.directory, 'issued-actual-cell.json'), target, fs.constants.COPYFILE_EXCL);
  const result = second.audit();
  assert.equal(result.can_continue, false);
  assert.equal(result.exposure, 'unavailable');
  assert.ok(has(result, 'CAPTURE_CLAIM_MISMATCH'));
});

test('authored replay factory cannot issue any physical or active-session records', async () => {
  const {createEvidenceJournal} = await load('./evidence.mjs');
  const physical = {kind: 'physical_product_execution', directory: path.join(ROOT, 'records/actual-md-session-v01')};
  assert.throws(() => createEvidenceJournal({config: physical}), /authored replay namespace/i);
  assert.throws(() => createEvidenceJournal({config: {...physical, kind: 'authored_capture_replay'}}), /authored replay namespace/i);
  assert.equal(fs.existsSync(physical.directory), false);
});
