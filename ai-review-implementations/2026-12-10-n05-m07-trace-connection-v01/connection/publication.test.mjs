import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {createSequence, driveSequence, errorRecord} from './sequence.mjs';

function previousRegion(filename, start, end) {
  const source = fs.readFileSync(new URL(`../records/revision-v02-before/connection/${filename}`, import.meta.url), 'utf8');
  const from = source.indexOf(start), to = source.indexOf(end, from + start.length);
  assert.ok(from >= 0 && to > from, `Frozen ${filename} publication region required`);
  return source.slice(from, to);
}

const file = new URL('./publication.mjs', import.meta.url);
const publication = await import(file).catch(error => {
  if (error.code !== 'ERR_MODULE_NOT_FOUND' || error.url !== file.href) throw error;
  const initial = new Function('journal', 'saveReports', 'outer', 'auditConnection', 'config', 'persistJSON', 'path',
    previousRegion('run.mjs', '      journal.storeAfter();', '      const expectedNames') + '\nreturn audit;');
  const close = new Function('auditConnection', 'config', 'journal', 'persistJSON', 'path',
    previousRegion('run.mjs', '          const latest =', '        },'));
  const preflight = new Function('persistJSON','path','directory','result','complete','issues','recordAndRethrow',
    previousRegion('preflight.mjs', "  try { persistJSON(path.join(directory, 'result.json'), result);", '  return result;'));
  const final = new Function('captureFinalActualProtection', 'persistJSON', 'path', 'SESSION_DIRECTORY',
    'state', 'session', 'captures', 'authority', 'preflight', previousRegion('run.mjs',
      '    const final = captureFinalActualProtection();', '  } catch (error) {'));
  return {
    stageCellObservation({outer, journal, saveReports, readAudit, saveAudit}) {
      const config = {directory: 'authored-memory-only'};
      return {initial: initial(journal, saveReports, outer, readAudit, config, (_, value) => saveAudit('initial', value), path),
        revalidate: () => close(readAudit, config, journal, (_, value) => saveAudit('latest', value), path)};
    },
    publishPreflightResult(record, save) { preflight(save, path, 'authored-memory-only', record, record.complete, record.issues, recordAndRethrow); },
    publishFinalRecords(record, saveInventory, saveResult) {
      return final(() => record, (name, value) => path.basename(name) === 'result.json' ? saveResult(value) : saveInventory(value),
        path, 'authored-memory-only', {blocked: false}, {}, [], {}, {gates: {}});
    },
  };
});

const terminal = code => ({code, signal: null});
const runner = code => ({child_pid: 201, exit: terminal(code), close: terminal(code), abnormal: code !== 0, spawn_error: null});
const storage = () => Object.assign(new Error('authored publication error'), {code: 'EIO'});
const audit = (cell, pass) => ({...cell, execution_outcome: pass ? 'passed' : 'failed',
  common_evidence_status: pass ? 'complete' : 'partial', detail_trace_status: 'not_collected_by_design',
  exposure: pass ? 'concurrent_overlap_valid' : 'unavailable', can_continue: pass,
  tap: {issues: pass ? [] : [{code: 'AUTHORED_NAMED_CASE_FAILED', path: 'authored/test.mjs'}]}, capture: {issues: []}});
const checkRecorded = (error, code, secondary) => {
  assert.ok(error instanceof AggregateError, 'Both failures must reach the structured failure serializer');
  assert.equal(error.errors[1], secondary);
  const recorded = JSON.parse(JSON.stringify(errorRecord(error)));
  assert.equal(recorded.cause.code, code);
  assert.equal(recorded.errors[1].code, 'EIO');
  return recorded.cause.observations;
};

async function driveAuthored({failAt, writer, runnerCode, firstPass, latestPass = firstPass, fallback}) {
  let durable, reported, visits = 0, accepted = 0;
  const shouldSave = stage => { if (stage === failAt) throw writer; };
  const sequence = createSequence(snapshot => {
    if (snapshot.revision === 2) shouldSave('close_state');
    durable = snapshot;
  });
  let thrown;
  try {
    await driveSequence(sequence, async (cell, observations = {}) => {
      visits++;
      let read = 0;
      return {...publication.stageCellObservation({outer: runner(runnerCode),
        journal: {storeAfter: () => shouldSave('after'), seal: () => shouldSave('seal')},
        saveReports: () => shouldSave('reports'), readAudit: () => audit(cell, read++ === 0 ? firstPass : latestPass),
        saveAudit: shouldSave}, observations), accept() { accepted++; }};
    }, (error, cell, state, observations) => {
      reported = {error: JSON.parse(JSON.stringify(errorRecord(error))), cell, state, observations};
      if (fallback) throw fallback;
    });
  } catch (error) { thrown = error; }
  assert.equal(visits, 1);
  assert.equal(accepted, 0);
  assert.equal(durable.cells[0].status, 'in_progress');
  assert.equal(reported.state.cells[0].execution_outcome, 'not_run');
  assert.ok(reported.state.cells.slice(1).every(cell => cell.status === 'not_run'));
  return {thrown, reported};
}

for (const stage of ['after', 'reports', 'seal', 'initial']) {
  test(`runner exit 1 survives the ${stage} publication failure`, async () => {
    const writer = storage();
    const {thrown, reported} = await driveAuthored({failAt: stage, writer, runnerCode: 1, firstPass: false});
    const observations = checkRecorded(thrown, 'ACTUAL_SLOT_OBSERVED_FAILURE', writer);
    assert.deepEqual(observations.runner.exit, terminal(1));
    assert.deepEqual(observations.runner.close, terminal(1));
    assert.deepEqual(reported.observations, observations);
    if (stage === 'initial') {
      assert.equal(observations.initial_assessment.execution_outcome, 'failed');
      assert.equal(observations.initial_assessment.issues.tap[0].code, 'AUTHORED_NAMED_CASE_FAILED');
    } else assert.equal(observations.initial_assessment, null);
  });
}

for (const stage of ['latest', 'close_state']) {
  test(`both obtained audits survive the ${stage} publication failure`, async () => {
    const writer = storage();
    const {thrown, reported} = await driveAuthored({failAt: stage, writer, runnerCode: 0, firstPass: false, latestPass: true});
    const observations = checkRecorded(thrown, 'ACTUAL_SLOT_OBSERVED_FAILURE', writer);
    assert.equal(observations.initial_assessment.execution_outcome, 'failed');
    assert.equal(observations.closure_assessment.execution_outcome, 'passed');
    assert.deepEqual(reported.observations, observations);
  });
}

test('a successful observation plus an isolated closure write error retains the same EIO object', async () => {
  const writer = storage();
  const {thrown, reported} = await driveAuthored({failAt: 'close_state', writer, runnerCode: 0, firstPass: true});
  assert.equal(thrown, writer);
  assert.equal(reported.observations.initial_assessment.execution_outcome, 'passed');
  assert.equal(reported.observations.closure_assessment.execution_outcome, 'passed');
});

test('a failed fallback recorder retains the observed failure and both storage errors', async () => {
  const writer = storage(), fallback = new Error('authored fallback record failure');
  const {thrown} = await driveAuthored({failAt: 'initial', writer, runnerCode: 1, firstPass: false, fallback});
  assert.equal(thrown.errors[1], fallback);
  const observations = checkRecorded(thrown.cause, 'ACTUAL_SLOT_OBSERVED_FAILURE', writer);
  assert.equal(observations.runner.exit.code, 1);
});

const blocked = {
  complete: false, status: 'blocked', issues: [{code: 'PREFLIGHT_GATE_FAILED', gate: 'locations', issues: [
    {code: 'FIXED_ENTRY_UNAVAILABLE', path: 'authored/missing.test.mjs'},
  ]}],
};
test('blocked preflight fallback and CLI JSON preserve the gate, issue code and path alongside EIO', () => {
  const writer = storage();
  let fallback, cli;
  try { publication.publishPreflightResult(blocked, () => { throw writer; }); }
  catch (error) {
    try { recordAndRethrow(error, () => { fallback = JSON.parse(JSON.stringify(errorRecord(error))); }); }
    catch (returned) { cli = returned; }
  }
  const original = checkRecorded(cli, 'ACTUAL_PREFLIGHT_BLOCKED', writer);
  assert.deepEqual(original.preflight, {complete: false, issues: blocked.issues});
  assert.deepEqual(fallback.cause.observations.preflight, original.preflight);
  assert.equal(fallback.errors[1].code, 'EIO');
  const fallbackError = new Error('authored fallback serialization failure');
  assert.throws(() => recordAndRethrow(cli, () => { throw fallbackError; }), error =>
    error.cause === cli && error.errors[1] === fallbackError);
});

test('a passing preflight plus result write failure retains the same EIO', () => {
  const writer = storage();
  assert.throws(() => publication.publishPreflightResult({complete: true, issues: []}, () => { throw writer; }), error => error === writer);
});

const final = {complete: false, issues: [{code: 'PROTECTED_FILE_CHANGED', path: 'authored/pinned.md'}]};
for (const stage of ['inventory', 'result']) {
  test(`failed final protection survives the ${stage} publication failure`, () => {
    const writer = storage(), saved = [];
    const store = label => () => { if (stage === label) throw writer; saved.push(label); };
    assert.throws(() => publication.publishFinalRecords(final, store('inventory'), store('result')), error => {
      const observations = checkRecorded(error, 'ACTUAL_FINAL_PROTECTION_FAILED', writer);
      assert.deepEqual(observations.final_protection, final);
      return true;
    });
    assert.deepEqual(saved, stage === 'result' ? ['inventory'] : []);
  });
  test(`passed final protection plus the ${stage} write failure retains the same EIO`, () => {
    const writer = storage(), passed = {complete: true, issues: []};
    const store = label => () => { if (stage === label) throw writer; };
    assert.throws(() => publication.publishFinalRecords(passed, store('inventory'), store('result')), error => error === writer);
  });
}
