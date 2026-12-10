import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {hashFile, writeJSON} from '../observer/vendor/io.mjs';
import {collectNativeReports} from '../observer/vendor/native-reports.mjs';
import {checkEnvironment, requireActualAuthority, verifyRuntime} from './authority.mjs';
import {auditConnection} from './audit.mjs';
import {CONFIG_KEY, SESSION_DIRECTORY, describeFixedCell, readActualPlan} from './config.mjs';
import {captureFinalActualProtection, invocationRecord, issueActualEvidence} from './evidence.mjs';
import {preflightReservedSession} from './preflight.mjs';
import {createSequence, driveSequence, errorRecord, persistJSON, publishedJSONAt, reserveActualSequence} from './sequence.mjs';
import {finalProtectionObservation, noteRunnerObservation, preflightFailure, publishFinalRecords, stageCellObservation} from './publication.mjs';

const stamp = () => ({wall_clock: new Date().toISOString(), monotonic_ns: process.hrtime.bigint().toString()});
const terminal = (code, signal) => ({code, signal, code_signed32: Number.isInteger(code) ? code | 0 : null,
  code_unsigned32: Number.isInteger(code) ? code >>> 0 : null});

function terminalCause(launchError, result) {
  if (launchError) return launchError;
  const abnormal = value => value && (Number.isInteger(value.code) && value.code !== 0 || value.signal);
  if (!abnormal(result.exit) && !abnormal(result.close)) return undefined;
  const observed = abnormal(result.exit) ? result.exit : result.close;
  return Object.assign(new Error(`Observed Node runner terminal code=${observed.code}, signal=${observed.signal}`), {
    code: 'ACTUAL_RUNNER_ABNORMAL_TERMINATION', runner_exit: result.exit, runner_close: result.close,
  });
}

// This private observer has exactly one product-spawn call site. It waits for
// process and stream closure even after a diagnostic write failure.
async function observeFixedRunner(config, observations) {
  const directory = path.join(config.directory, 'outer');
  fs.mkdirSync(directory);
  const result = {
    schema_version: 'M07-MD-OUTER-RUNNER-0.1', kind: config.kind, exec_path: config.exec_path,
    node_version: config.node_version, cwd: config.cwd, argv: config.argv, observer_pid: process.pid,
    child_pid: null, events: [], spawn_error: null, exit: null, close: null, stdout: {bytes: 0}, stderr: {bytes: 0},
  };
  const open = [], secondary = [];
  let launchError;
  const targets = new Map();
  const write = (fd, data) => {
    try {
      if (fs.writeSync(fd, data) !== Buffer.byteLength(data)) throw new Error('Incomplete raw evidence write');
    } catch (error) { secondary.push(error); }
  };
  function record(event, properties = {}) {
    const row = {event, ...stamp(), ...properties};
    result.events.push(row);
    write(targets.get('events.jsonl'), JSON.stringify(row) + '\n');
    return row;
  }
  try {
    for (const name of ['events.jsonl', 'stdout.log', 'stderr.log']) {
      const fd = fs.openSync(path.join(directory, name), 'wx');
      open.push(fd);
      targets.set(name, fd);
    }
    record('spawn.request', {exec_path: config.exec_path, argv: config.argv, cwd: config.cwd});
    writeJSON(path.join(directory, 'invocation.json'), {
      ...invocationRecord(config), stream_capture: 'raw stdout and stderr; natural process and pipe closure',
    });
    const environment = checkEnvironment();
    if (!environment.complete) throw new Error('Inherited launch guard is present: ' + JSON.stringify(environment.issues));
    if (secondary.length) throw new Error('Spawn request evidence could not be preserved');
    const authority = requireActualAuthority();
    if (authority.release_sha256 !== config.release_sha256 || !verifyRuntime(readActualPlan().runtime).complete) {
      throw new Error('Fixed release or Node executable changed before launch');
    }
    let child;
    try {
      child = spawn(config.exec_path, config.argv, {cwd: config.cwd, windowsHide: true,
        env: {...process.env, [CONFIG_KEY]: config.config_path}, stdio: ['ignore', 'pipe', 'pipe']});
      result.child_pid = child.pid ?? null;
    } catch (error) {
      launchError = error;
      result.spawn_error = errorRecord(error);
      record('spawn.throw', {error: result.spawn_error});
    }
    if (child) {
      child.once('spawn', () => record('spawn', {child_pid: child.pid}));
      child.on('error', error => {
        launchError ??= error;
        result.spawn_error = errorRecord(launchError);
        record('error', {error: errorRecord(error)});
      });
      for (const stream of ['stdout', 'stderr']) {
        child[stream].on('data', bytes => {
          result[stream].bytes += bytes.length;
          write(targets.get(stream + '.log'), bytes);
        });
        child[stream].on('error', error => secondary.push(error));
      }
      child.once('exit', (code, signal) => { result.exit = record('exit', terminal(code, signal)); });
      await new Promise(resolve => child.once('close', (code, signal) => {
        result.close = record('close', terminal(code, signal));
        resolve();
      }));
    }
  } catch (error) { launchError ??= error; } finally {
    for (const fd of open) {
      try { fs.closeSync(fd); } catch (error) { secondary.push(error); }
    }
  }
  for (const stream of ['stdout', 'stderr']) {
    try { result[stream].sha256 = hashFile(path.join(directory, stream + '.log')).sha256; }
    catch (error) { secondary.push(error); }
  }
  result.abnormal = Boolean(launchError || result.exit?.code !== 0 || result.exit?.signal || result.close?.code !== 0 || result.close?.signal);
  noteRunnerObservation(observations, result);
  if (secondary.length) {
    const primary = terminalCause(launchError, result) ?? secondary.shift();
    const error = secondary.length ? new AggregateError([primary, ...secondary], 'Actual runner and raw observation failed', {cause: primary}) : primary;
    recordAndRethrow(error, () => persistJSON(path.join(directory, 'failure.json'), {result, error: errorRecord(error)}));
  }
  if (launchError && !result.spawn_error) {
    recordAndRethrow(launchError, () => persistJSON(path.join(directory, 'failure.json'), {result, error: errorRecord(launchError)}));
  }
  try { persistJSON(path.join(directory, 'result.json'), result); } catch (error) {
    const primary = terminalCause(launchError, result);
    if (!primary) throw error;
    recordAndRethrow(primary, () => { throw error; });
  }
  return result;
}

export async function runActual() {
  if (arguments.length) throw new Error('Fixed actual run accepts no arguments, paths, adapters or authorization flags');
  // A denied call ends here, before preflight, reservation or any subprocess.
  const authority = requireActualAuthority();
  const environment = checkEnvironment();
  if (!environment.complete) throw new Error('Inherited actual launch guard is present: ' + JSON.stringify(environment.issues));
  const session = reserveActualSequence();
  let state = null, lastObservations = null;
  const statePath = revision => path.join(SESSION_DIRECTORY, `state-${String(revision).padStart(3, '0')}.json`);
  try {
    const sequence = createSequence(snapshot => persistJSON(statePath(snapshot.revision), snapshot));
    state = sequence.snapshot();
    const preflight = await preflightReservedSession();
    if (!preflight.complete || preflight.execution_authorized !== true) {
      throw preflightFailure(preflight);
    }
    const cellsDirectory = path.join(SESSION_DIRECTORY, 'cells');
    fs.mkdirSync(cellsDirectory);
    const captures = [];
    state = await driveSequence(sequence, async (cell, observations) => {
      const config = describeFixedCell(cell.cell_id, {...session, nonce: randomUUID()});
      fs.mkdirSync(config.directory);
      fs.mkdirSync(config.native_report_directory);
      fs.mkdirSync(path.join(config.directory, 'target-trace'));
      writeJSON(config.config_path, config);
      writeJSON(path.join(config.directory, 'activated-invocation.json'), invocationRecord(config));
      const journal = issueActualEvidence(config);
      const saveReports = () => writeJSON(path.join(config.directory, 'native-report-inventory.json'),
        collectNativeReports({directory: config.native_report_directory, argv: config.argv}));
      let outer;
      observations.stage = 'runner_observation';
      try { outer = await observeFixedRunner(config, observations); } catch (error) {
        recordAndRethrow(error, () => {
          const failures = [];
          for (const save of [journal.storeAfter, saveReports]) {
            try { save(); } catch (secondary) { failures.push(secondary); }
          }
          if (failures.length) throw new AggregateError(failures, 'Could not save all failure-time slot evidence');
        });
      }
      const staged = stageCellObservation({outer, journal, saveReports,
        readAudit: () => auditConnection(config, journal.read()),
        saveAudit: (stage, audit) => persistJSON(path.join(config.directory, stage === 'initial' ? 'audit-initial.json' : 'audit-at-close.json'), audit),
      }, observations);
      const expectedNames = new Set(config.files.flatMap(file => file.expected_names));
      captures.push({cell_id: cell.cell_id, file_runner_spawned: outer.events.some(row => row.event === 'spawn'),
        named_cases_observed: new Set(staged.initial.tap.terminals.filter(row => !row.directive && expectedNames.has(row.name))
          .map(row => row.name)).size});
      return {...staged, accept: journal.acceptOutputs};
    }, (error, cell, current, observations) => {
      state = current;
      lastObservations = observations;
      persistJSON(path.join(SESSION_DIRECTORY, 'slot-failure.json'), {cell, state, observations, error: errorRecord(error)});
    });
    const final = captureFinalActualProtection();
    lastObservations = finalProtectionObservation(final);
    const result = {
      schema_version: 'M07-MD-ACTUAL-RESULT-0.1', status: !state.blocked && final.complete ? 'completed' : 'blocked',
      session, evidence_origin: 'physical_product_execution', execution_authorized: true, state, captures,
      actual_comparison_cells: captures.filter(row => row.file_runner_spawned).length,
      actual_execution: captures.some(row => row.file_runner_spawned) ? 'physically_observed' : 'not_run_unverified',
      protected_state: authority.protected_state, provider_static_evidence: preflight.gates.provider,
      final_protection_complete: final.complete, next_actual_evaluation_ready: false,
    };
    return publishFinalRecords(final, value => persistJSON(path.join(SESSION_DIRECTORY, 'protection-final.json'), value), () => {
      persistJSON(path.join(SESSION_DIRECTORY, 'result.json'), result);
      return result;
    });
  } catch (error) {
    state ??= publishedJSONAt(error, statePath(0));
    recordAndRethrow(error, () => persistJSON(path.join(SESSION_DIRECTORY, 'failure.json'), {
      session, state, observations: lastObservations, error: errorRecord(error),
    }));
  }
}
