import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import {observeChild} from './vendor/legacy/diagnostic-observer.mjs';
import {writeJSON} from './vendor/io.mjs';
import {calibrateClock} from './vendor/clock-check.mjs';
import {assertLocalNode, inspectInputs} from './build-inputs.mjs';
import {ROOT, readContract, schedule} from './md-config.mjs';
import {auditMdCell, auditPreservation} from './md-audit.mjs';
import {createSequence} from './md-sequence.mjs';
import {activeScenario, fixtureFiles, fixtureSource, pathsFor, scenarios, validateFixtureLaunch} from './local-fixtures.mjs';
import {checkAuditReplays, verifyScenario} from './local-checks.mjs';
import {capturePins, fixedProtectionPaths, fixtureProtectionPaths} from './local-protection.mjs';
import {expectedAuthoredArgv, sealCellBinding} from './local-evidence.mjs';
import {recordAndRethrow} from './failure-recording.mjs';

function copyFixtures(directory, config) {
  const paths = pathsFor(directory);
  for (const folder of [paths.barrier, paths.native, paths.trace]) fs.mkdirSync(folder);
  for (const file of config.files) {
    fs.mkdirSync(path.dirname(file.entry), {recursive: true});
    fs.writeFileSync(file.entry, fixtureSource(file.id), {flag: 'wx'});
  }
  const sources = {
    lifecycle: path.join(ROOT, 'inputs', '00-' + config.cell.mode, 'candidate/test/m07-latency-test-lifecycle.mjs'),
    common: path.join(ROOT, 'observer/common-boundary.mjs'),
  };
  if (config.cell.mode === 'D') sources.detail = path.join(ROOT, 'inputs/00-D/diagnostic-trace.mjs');
  if (config.scenario === 'detail_missing') sources.minimal = path.join(ROOT, 'inputs/00-M/candidate/test/m07-latency-test-lifecycle.mjs');
  for (const [kind, source] of Object.entries(sources)) fs.copyFileSync(source, paths[kind], fs.constants.COPYFILE_EXCL);
  fs.writeFileSync(paths.canary, 'Immutable authored fixture bytes\n', {flag: 'wx'});
  return paths;
}

function readOptional(file) {
  try {
    return fs.readFileSync(file, 'utf8');
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return null;
  }
}

function cleanEnvironment(configPath) {
  const entries = Object.entries(process.env)
    .filter(([key]) => ['systemroot', 'windir', 'temp', 'tmp'].includes(key.toLowerCase()));
  return {...Object.fromEntries(entries), M07_MD_LOCAL_CONFIG: configPath};
}

async function captureCell({runDirectory, directory, suite, cell, contract, fixed, fixedPins, clock, clockNonce, beforeSpawn}) {
  const config = {
    kind: 'h-trace-01-authored-local-only', run_directory: runDirectory, directory,
    suite, cell, scenario: activeScenario(suite, cell.cell_id),
    nonce: randomUUID(), files: fixtureFiles(directory, contract), observer_pid: process.pid,
  };
  const paths = copyFixtures(directory, config);
  const configPath = path.join(directory, 'synthetic-config.json');
  writeJSON(configPath, config);
  validateFixtureLaunch(config, configPath);

  const fixtureFilesOnDisk = fixtureProtectionPaths(directory);
  const protectedPaths = [...fixed, ...fixtureFilesOnDisk];
  const expected = [...fixedPins, ...capturePins(fixtureFilesOnDisk)];
  const before = capturePins(protectedPaths);
  writeJSON(path.join(directory, 'protection-before.json'), {expected, before});
  const precheck = auditPreservation({expected, before, after: before});
  if (!precheck.complete) throw new Error('Authored pre-spawn preservation gate blocked: ' + JSON.stringify(precheck));
  const binding = beforeSpawn({config, expected, clock, clockNonce});
  const argv = expectedAuthoredArgv(config);
  const outerDirectory = path.join(directory, 'outer');
  const outer = await observeChild({directory: outerDirectory, cwd: directory, argv, env: cleanEnvironment(configPath)});
  const pins = {expected, before, after: capturePins(protectedPaths)};
  writeJSON(path.join(directory, 'protection-after.json'), pins);
  sealCellBinding(binding);
  const raw = {
    cell, files: config.files, nonce: config.nonce, outer, binding,
    tap_text: readOptional(path.join(outerDirectory, 'stdout.log')),
    stderr_text: readOptional(path.join(outerDirectory, 'stderr.log')),
    parent_jsonl: readOptional(path.join(directory, 'file-events.jsonl')),
    common_jsonl: readOptional(paths.commonLog), clock, clockNonce, directory, pins,
  };
  const audit = auditMdCell(raw);
  writeJSON(path.join(directory, 'audit.json'), audit);
  return {raw, audit};
}

async function runScenario(runDirectory, context, suite) {
  const session = path.join(runDirectory, suite);
  fs.mkdirSync(session);
  writeJSON(path.join(session, 'sequence-claim.json'), {suite, observer_pid: process.pid, actual_execution_allowed: false});
  const sequence = createSequence(
    state => writeJSON(path.join(session, 'state-' + String(state.revision).padStart(3, '0') + '.json'), state),
    {run_directory: runDirectory, suite, observer_pid: process.pid},
  );
  const cells = [], blocked_calls = [];
  const reject = (label, action, reason) => {
    assert.throws(action, error => {
      blocked_calls.push({label, message: error.message});
      return reason.test(error.message);
    });
  };
  if (suite === 'normal') {
    reject('old-comparison-cell', () => sequence.begin('C01-A1'), /H01-M1/);
    reject('reordered', () => sequence.begin('H02-D1'), /H01-M1/);
  }
  for (const cell of schedule) {
    const directory = path.join(session, cell.cell_id);
    fs.mkdirSync(directory);
    const result = await captureCell({
      ...context, runDirectory, directory, suite, cell,
      beforeSpawn(claim) {
        const binding = sequence.begin(cell.cell_id, claim);
        if (suite === 'normal' && cell.cell_id === 'H01-M1') {
          reject('duplicate-in-progress', () => sequence.begin(cell.cell_id), /in progress/);
        }
        if (cells.length) {
          reject('previous-slot-audit', () => sequence.finish(cell.cell_id, cells.at(-1).audit), /active local slot claim/);
        }
        return binding;
      },
    });
    cells.push(result);
    const state = sequence.finish(cell.cell_id, result.audit);
    if (state.blocked) {
      const next = state.cells.find(row => row.status === 'not_run');
      if (next) reject('failed-predecessor', () => sequence.begin(next.cell_id), /Prior/);
      reject('retry-closed-failure', () => sequence.begin(cell.cell_id), /Prior/);
      break;
    }
  }
  if (suite === 'normal' && cells.length === 4 && !sequence.snapshot().blocked) {
    reject('repeat-completed-sequence', () => sequence.begin('H01-M1'), /none/);
  }
  const state = sequence.snapshot();
  const summary = {
    suite, launched: cells.length, blocked_calls, state,
    slots: cells.map(({audit, raw}) => {
      const closed = state.cells.find(row => row.cell_id === audit.cell_id);
      return {
        ...closed, audit_path: path.relative(ROOT, path.join(raw.directory, 'audit.json')),
        passed: audit.tap.passed, reported: audit.tap.terminals.length,
        detailed_workers_observed: audit.detail.trace?.strict.workers.length ?? 0,
      };
    }),
  };
  writeJSON(path.join(session, 'summary.json'), summary);
  verifyScenario(suite, state, cells);
  return {summary, cells};
}

export async function runAuthoredChecks() {
  const {baseline, contract} = readContract();
  assertLocalNode(baseline);
  const initial = inspectInputs({requireBuilt: true});
  if (!initial.complete) throw new Error('Static preparation verification failed before authored checks');
  const directory = path.join(ROOT, 'records', 'implementation-authored-' + randomUUID());
  fs.mkdirSync(directory);
  try {
    const fixed = fixedProtectionPaths(baseline);
    const fixedPins = capturePins(fixed);
    writeJSON(path.join(directory, 'bound-protection-pins.json'), fixedPins);
    const clockNonce = randomUUID();
    const clock = await calibrateClock(directory, clockNonce);
    if (!clock.complete) throw new Error('Local clock calibration evidence unavailable');
    const context = {fixed, fixedPins, clock, clockNonce, contract};
    const verified = [];
    let replays;
    for (const suite of scenarios) {
      const {summary, cells} = await runScenario(directory, context, suite);
      verified.push(summary);
      if (suite === 'normal') {
        replays = checkAuditReplays({
          directory, minimal: cells[0], detailed: cells[1],
          save: (file, data) => writeJSON(path.join(directory, file), data),
        });
      }
    }
    const final = inspectInputs({requireBuilt: true});
    assert.equal(final.complete, true);
    assert.equal(auditPreservation({expected: fixedPins, before: fixedPins, after: capturePins(fixed)}).complete, true);
    const result = {
      schema_version: 'H-TRACE-01-AUTHORED-CHECKS-0.3', complete: true, synthetic_only: true,
      directory: path.relative(ROOT, directory), suites: verified, audit_replays: replays,
      normal_passed_case_observations: verified[0].slots.reduce((count, slot) => count + slot.passed, 0),
      local_test_runners: verified.reduce((count, suite) => count + suite.launched, 0),
      local_clock_children: 1, local_file_processes: verified.reduce((count, suite) => count + suite.launched * 4, 0),
      actual_comparison_cells: 0, actual_product_tests: 0, actual_product_workers: 0,
      model_calls: 0, provider_calls: 0, genuine_probe_calls: 0, retries: 0,
      actual_execution: 'not_run_unverified', protected_state: contract.protected_state,
      independent_full_readiness_established: false, external_dependencies_remaining: 12,
    };
    writeJSON(path.join(directory, 'result.json'), result);
    return result;
  } catch (error) {
    recordAndRethrow(error, () => writeJSON(path.join(directory, 'failure.json'), {
      code: 'AUTHORED_CHECK_FAILED', error: error.stack,
    }));
  }
}
