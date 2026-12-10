import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import {ROOT} from '../observer/md-config.mjs';
import {inspectInputs} from '../observer/build-inputs.mjs';
import {auditLocalClockCapture} from '../observer/local-clock-audit.mjs';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {calibrateClock} from '../observer/vendor/clock-check.mjs';
import {hashFile, readJSON, safeResolve, stable} from '../observer/vendor/io.mjs';
import {ACTUAL_PLAN_SHA256, SESSION_DIRECTORY, readActualPlan, describeFixedCell} from './config.mjs';
import {checkEnvironment, inspectAuthority, requireActualAuthority, verifyRuntime} from './authority.mjs';
import {captureClockFiles} from './evidence.mjs';
import {SOURCE_PINS_SHA256} from './pin-contract.mjs';
import {inspectProviderSources} from './provider-static.mjs';
import {loadProtection} from './protection.mjs';
import {errorRecord, openActualReservation, persistJSON} from './sequence.mjs';
import {publishPreflightResult} from './publication.mjs';

function check(collect) {
  try { return collect(); } catch (error) { return {complete: false, issues: [{code: 'CHECK_EXCEPTION', error: errorRecord(error)}]}; }
}

function checkLocations(directory, session) {
  const issues = [];
  const outputParent = safeResolve(ROOT, 'records');
  if (!fs.lstatSync(outputParent).isDirectory()) issues.push({code: 'ACTUAL_RECORDS_DIRECTORY_REQUIRED'});
  if (Boolean(session) !== fs.existsSync(SESSION_DIRECTORY)) issues.push({code: 'ACTUAL_SESSION_ALREADY_RESERVED_OR_MISSING'});
  const probe = path.join(directory, 'write-probe.json');
  persistJSON(probe, {kind: 'local_preflight_write_probe'});
  const {plan} = readActualPlan();
  const entries = [];
  for (const cell of plan.schedule) {
    const config = describeFixedCell(cell.cell_id, {
      session_id: randomUUID(), nonce: randomUUID(), observer_pid: process.pid, release_sha256: '0'.repeat(64),
    });
    entries.push(...config.files.map(row => row.entry), config.preload_path);
    if (config.detail_tracer) entries.push(config.detail_tracer);
  }
  const unique = [...new Set(entries)];
  for (const entry of unique) {
    try { if (!fs.lstatSync(entry).isFile()) throw new Error('Regular file required'); }
    catch (error) { issues.push({code: 'FIXED_ENTRY_UNAVAILABLE', path: entry, message: error.code ?? error.message}); }
  }
  return {complete: issues.length === 0, issues, records_parent: outputParent, actual_reservation_path: SESSION_DIRECTORY,
    preflight_write_probe: probe, required_regular_files: unique};
}

async function perform(directory, authority, session) {
  const environment = checkEnvironment();
  const runtime = check(() => verifyRuntime(readActualPlan().runtime));
  const locations = check(() => checkLocations(directory, session));
  let protection;
  const inputs = check(() => inspectInputs({requireBuilt: true}));
  const before = check(() => {
    if (!authority.complete) throw new Error('Fixed preparation authority is unavailable');
    protection = loadProtection(authority);
    const snapshot = protection.capture();
    const file = path.join(directory, 'protection-before.json');
    persistJSON(file, {expected: protection.expected, before: snapshot.pins});
    const {pins, ...summary} = snapshot;
    return {...summary, file, ...hashFile(file)};
  });
  const provider = before.complete ? inspectProviderSources(protection.expected) : {
    complete: false, issues: [{code: 'PROVIDER_STATIC_PREREQUISITE_MISSING'}], provider_calls_observed: null,
    model_calls_observed: null, external_transport_calls_observed: null, network_observation_performed: false,
  };
  const preceding = {authority, environment, runtime, locations, inputs, before, provider};
  let clock_nonce = null, clock = null, clock_files = [], clock_audit = {complete: false, issues: [{code: 'CLOCK_NOT_RUN'}]};
  if (Object.values(preceding).every(check => check.complete)) {
    clock_nonce = randomUUID();
    try {
      clock = await calibrateClock(directory, clock_nonce);
      clock_files = captureClockFiles(directory);
      clock_audit = auditLocalClockCapture(directory, clock, clock_nonce, process.pid);
      if (clock_files.some(file => !file.sha256) || !clock?.complete ||
          stable(clock) !== stable(readJSON(path.join(directory, 'clock-check.json')))) {
        clock_audit.complete = false;
        clock_audit.issues.push({code: 'CLOCK_STORED_CAPTURE_INVALID'});
      }
    } catch (error) {
      clock_audit = {complete: false, issues: [{code: 'CLOCK_CALIBRATION_EXCEPTION', error: errorRecord(error)}]};
    }
  }
  const after = check(() => {
    if (!protection) throw new Error('Fixed preparation protection is unavailable');
    const snapshot = protection.capture();
    const file = path.join(directory, 'protection-after.json');
    persistJSON(file, {expected: protection.expected, after: snapshot.pins});
    const {pins, ...summary} = snapshot;
    return {...summary, file, ...hashFile(file)};
  });
  const gates = {...preceding, clock: clock_audit, after};
  const issues = Object.entries(gates).filter(([, gate]) => !gate.complete)
    .map(([gate, check]) => ({code: 'PREFLIGHT_GATE_FAILED', gate, issues: check.issues ?? []}));
  const complete = issues.length === 0;
  const result = {
    schema_version: 'M07-MD-ACTUAL-PREFLIGHT-0.1', status: complete ? 'passed' : 'blocked', complete,
    evidence_origin: 'local_preflight_only', execution_authorized: authority.execution_authorized,
    directory, session: session ?? null, reservation_consumed_by_this_preflight: false, actual_comparison_cells: 0,
    actual_product_tests: 0, selected_product_files_started: 0, model_calls: 0, provider_calls: 0, external_transport_calls: 0,
    plan_sha256: ACTUAL_PLAN_SHA256, source_pins_sha256: SOURCE_PINS_SHA256,
    next_actual_evaluation_ready: false, actual_execution: 'not_run_unverified', protected_state: authority.protected_state,
    local_clock_children_attempted: Number(clock_nonce !== null), gates, clock_nonce, clock, clock_files, issues,
  };
  publishPreflightResult(result, value => persistJSON(path.join(directory, 'result.json'), value));
  return result;
}

export async function preflightActual() {
  if (arguments.length) throw new Error('Fixed actual preflight accepts no arguments');
  const directory = safeResolve(ROOT, 'records/actual-md-preflight-' + randomUUID());
  fs.mkdirSync(directory);
  try { return await perform(directory, inspectAuthority(), null); } catch (error) {
    recordAndRethrow(error, () => persistJSON(path.join(directory, 'failure.json'), errorRecord(error)));
  }
}

export async function preflightReservedSession() {
  if (arguments.length) throw new Error('Fixed reserved preflight accepts no arguments');
  const authority = requireActualAuthority();
  const session = openActualReservation();
  if (session.observer_pid !== process.pid || session.release_sha256 !== authority.release_sha256) {
    throw new Error('Protected current actual reservation required for reserved preflight');
  }
  const directory = path.join(SESSION_DIRECTORY, 'preflight');
  fs.mkdirSync(directory);
  try { return await perform(directory, authority, session); } catch (error) {
    recordAndRethrow(error, () => persistJSON(path.join(directory, 'failure.json'), errorRecord(error)));
  }
}
