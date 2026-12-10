import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import test from 'node:test';
import {ROOT} from '../observer/md-config.mjs';
import * as persistence from './sequence.mjs';
import {createSequence, driveSequence, errorRecord, persistJSON} from './sequence.mjs';
import {stageCellObservation} from './publication.mjs';

function assessment(cell, pass) {
  return {...cell, execution_outcome: pass ? 'passed' : 'failed', can_continue: pass,
    common_evidence_status: 'complete', detail_trace_status: cell.mode === 'D' ? 'complete' : 'not_collected_by_design',
    exposure: 'concurrent_overlap_valid', capture: {complete: true, issues: []},
    tap: {issues: [], terminals: [{name: 'authored-persistent-case', ok: pass, directive: null}]}};
}

async function trial(fault, {passSecond = false, revision = 4} = {}) {
  const directory = path.join(ROOT, 'records', 'connection-local-publication-v04-' + randomUUID());
  fs.mkdirSync(directory);
  const interrupted = path.join(directory, `state-${String(revision).padStart(3, '0')}.json`);
  const eio = Object.assign(new Error('authored staging publication fault'), {code: 'EIO', linked: true, publication: {committed: true}});
  const visited = [], accepted = [];
  const original = {link: fs.linkSync, unlink: fs.unlinkSync};
  let sequence, returned, thrown, failure;
  fs.linkSync = function(from, to) {
    if (fault === 'before' && to === interrupted) throw eio;
    return Reflect.apply(original.link, this, [from, to]);
  };
  fs.unlinkSync = function(from) {
    if (fault === 'after' && from.startsWith(interrupted + '.pending-')) throw eio;
    return Reflect.apply(original.unlink, this, [from]);
  };
  try {
    sequence = createSequence(state => persistJSON(path.join(directory, `state-${String(state.revision).padStart(3, '0')}.json`), state));
    returned = await driveSequence(sequence, async (cell, observations) => {
      visited.push(cell.cell_id);
      const pass = cell.mode === 'M' || passSecond;
      let reads = 0;
      const staged = stageCellObservation({
        outer: {child_pid: 33, exit: {code: pass ? 0 : 1, signal: null}, close: {code: pass ? 0 : 1, signal: null}},
        journal: {storeAfter() {}, seal() {}}, saveReports() {}, saveAudit() {},
        readAudit: () => assessment(cell, ++reads === 1 ? pass : true),
      }, observations);
      return {...staged, accept() { accepted.push(cell.cell_id); }};
    }, (error, cell, state, observations) => {
      failure = {error: errorRecord(error), cell, state, observations};
      persistJSON(path.join(directory, 'failure.json'), failure);
    });
  } catch (error) { thrown = error; } finally {
    fs.linkSync = original.link;
    fs.unlinkSync = original.unlink;
  }
  const names = fs.readdirSync(directory);
  const latest = names.filter(name => /^state-\d{3}\.json$/.test(name)).sort().at(-1);
  const durable = JSON.parse(fs.readFileSync(path.join(directory, latest), 'utf8'));
  assert.deepEqual(visited, revision === 3 ? ['H01-M1'] : ['H01-M1', 'H02-D1']);
  assert.deepEqual(accepted, ['H01-M1']);
  assert.ok(durable.cells.slice(2).every(cell => cell.status === 'not_run'));
  if (fault) {
    assert.throws(() => sequence.begin('H03-D2'), /blocked/i);
    assert.equal(names.filter(name => name.startsWith(path.basename(interrupted) + '.pending-')).length, 1);
    assert.deepEqual(JSON.parse(fs.readFileSync(path.join(directory, 'failure.json'), 'utf8')), failure);
  } else assert.ok(names.every(name => !name.includes('.pending-')));
  return {durable, failure, thrown, returned, eio, directory, interrupted};
}

function checkFailedAudit({failure, thrown}, original) {
  assert.equal(failure.error.cause.code, 'ACTUAL_SLOT_OBSERVED_FAILURE');
  assert.equal(failure.error.errors[1].code, 'EIO');
  assert.equal(failure.observations.runner.exit.code, 1);
  assert.equal(failure.observations.initial_assessment.execution_outcome, 'failed');
  assert.equal(failure.observations.closure_assessment.execution_outcome, 'passed');
  assert.deepEqual(failure.observations.initial_assessment.issues.tap[0].names, ['authored-persistent-case']);
  if (original) assert.equal(thrown.errors[1], original);
}

test('EIO before the final link keeps the last published active slot despite error properties', async () => {
  const result = await trial('before');
  assert.equal(fs.existsSync(result.interrupted), false);
  assert.deepEqual(result.failure.state, result.durable);
  assert.equal(result.durable.revision, 3);
  assert.equal(result.durable.cells[1].status, 'in_progress');
  assert.equal(result.durable.blocked, false);
  checkFailedAudit(result, result.eio);
});

test('EIO removing the staging name keeps the newly published closed slot', async () => {
  const result = await trial('after');
  assert.equal(fs.existsSync(result.interrupted), true);
  assert.deepEqual(result.failure.state, result.durable);
  assert.equal(result.durable.revision, 4);
  assert.equal(result.durable.cells[1].status, 'closed');
  assert.equal(result.durable.cells[1].execution_outcome, 'failed');
  assert.equal(result.durable.blocked, true);
  checkFailedAudit(result);
  assert.equal(result.thrown.errors[1].cause, result.eio);
  assert.equal(result.failure.error.errors[1].publication.stage, 'staging_cleanup');
});

test('successful publication reports the closed gate and keeps the original failed audit', async () => {
  const {returned, durable, thrown} = await trial(null);
  assert.equal(thrown, undefined);
  assert.deepEqual(returned, durable);
  assert.equal(durable.revision, 4);
  assert.equal(durable.cells[1].status, 'closed');
  assert.equal(durable.cells[1].execution_outcome, 'failed');
  assert.equal(durable.cells[1].initial_assessment.can_continue, false);
  assert.equal(durable.cells[1].closure_can_continue, true);
  assert.equal(durable.blocked, true);
});

test('a published passing slot with cleanup EIO still stops before output acceptance', async () => {
  const {durable, failure, thrown, eio} = await trial('after', {passSecond: true});
  assert.deepEqual(failure.state, durable);
  assert.equal(durable.revision, 4);
  assert.equal(durable.cells[1].status, 'closed');
  assert.equal(durable.cells[1].execution_outcome, 'passed');
  assert.equal(durable.blocked, false);
  assert.equal(thrown.code, 'EIO');
  assert.equal(thrown.cause, eio);
  assert.equal(failure.observations.initial_assessment.execution_outcome, 'passed');
  assert.equal(failure.observations.closure_assessment.execution_outcome, 'passed');
});

test('an unrelated completed link with another publication payload does not advance sequence state', () => {
  const directory = path.join(ROOT, 'records', 'connection-local-publication-v04-' + randomUUID());
  fs.mkdirSync(directory);
  const wrong = path.join(directory, 'unrelated.json');
  const unlink = fs.unlinkSync;
  const error = Object.assign(new Error('authored unrelated staging fault'), {code: 'EIO'});
  const sequence = createSequence(state => {
    if (state.revision === 0) persistJSON(path.join(directory, 'state-000.json'), state);
    else persistJSON(wrong, {different_payload: state.revision});
  });
  fs.unlinkSync = function(filename) {
    if (filename.startsWith(wrong + '.pending-')) throw error;
    return Reflect.apply(unlink, this, [filename]);
  };
  try { assert.throws(() => sequence.begin('H01-M1'), {code: 'EIO'}); }
  finally { fs.unlinkSync = unlink; }
  assert.equal(fs.existsSync(wrong), true);
  assert.equal(sequence.snapshot().revision, 0);
  assert.throws(() => sequence.begin('H01-M1'), /blocked/i);
});

for (const fault of ['before', 'after']) {
  test(`${fault}-link fault on a slot start preserves the published state and starts no file runner`, async () => {
    const result = await trial(fault, {revision: 3});
    assert.deepEqual(result.failure.state, result.durable);
    assert.equal(result.durable.revision, fault === 'before' ? 2 : 3);
    assert.equal(result.durable.cells[1].status, fault === 'before' ? 'not_run' : 'in_progress');
    assert.equal(result.failure.observations.stage, 'begin_state');
    assert.equal(result.failure.observations.runner, null);
  });
}

for (const fault of [null, 'before', 'after']) {
  test(`initial state recovery matches final-name publication for ${fault ?? 'no'} fault`, () => {
    const directory = path.join(ROOT, 'records', 'connection-local-publication-v04-' + randomUUID());
    fs.mkdirSync(directory);
    const filename = path.join(directory, 'state-000.json');
    const original = {link: fs.linkSync, unlink: fs.unlinkSync};
    const eio = Object.assign(new Error('authored initial publication error'), {code: 'EIO'});
    fs.linkSync = function(from, to) {
      if (fault === 'before' && to === filename) throw eio;
      return Reflect.apply(original.link, this, [from, to]);
    };
    fs.unlinkSync = function(from) {
      if (fault === 'after' && from.startsWith(filename + '.pending-')) throw eio;
      return Reflect.apply(original.unlink, this, [from]);
    };
    const publishedJSONAt = persistence.publishedJSONAt ?? (() => null);
    let state = null, interrupted;
    try { state = createSequence(value => persistJSON(filename, value)).snapshot(); }
    catch (error) {
      interrupted = error;
      state ??= publishedJSONAt(error, filename);
      assert.equal(publishedJSONAt(error, path.join(directory, 'state-001.json')), null);
      persistJSON(path.join(directory, 'failure.json'), {state, error: errorRecord(error)});
    } finally {
      fs.linkSync = original.link;
      fs.unlinkSync = original.unlink;
    }
    const published = fs.existsSync(filename) ? JSON.parse(fs.readFileSync(filename, 'utf8')) : null;
    assert.deepEqual(state, published);
    assert.equal(interrupted?.code, fault ? 'EIO' : undefined);
    if (fault) assert.deepEqual(JSON.parse(fs.readFileSync(path.join(directory, 'failure.json'), 'utf8')).state, published);
  });
}
