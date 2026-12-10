import fs from 'node:fs';
import path from 'node:path';
import {ROOT} from '../observer/md-config.mjs';
import {hash, hashFile, inventoryTree, readJSON, safeResolve, stable, writeJSON} from '../observer/vendor/io.mjs';
import {auditLocalClockCapture} from '../observer/local-clock-audit.mjs';
import {collectNativeReports} from '../observer/vendor/native-reports.mjs';
import {assertActiveSlot, openActualReservation} from './sequence.mjs';
import {SESSION_DIRECTORY, CONFIG_KEY, validateFixedConfig} from './config.mjs';
import {requireActualAuthority} from './authority.mjs';
import {loadProtection} from './protection.mjs';

const readingBindings = new WeakMap();
let actualRunProtection;
const beforeFile = 'protection-before.json';
const afterFile = 'protection-after.json';
const configFile = 'actual-config.json';
const activationFile = 'activated-invocation.json';
const runnerAcceptance = 'runner-accepted.json';
const issueFile = 'issued-actual-cell.json';
const sealFile = 'sealed-actual-capture.json';
const reportFile = 'native-report-inventory.json';
const detailFile = 'target-identity.json';
export const lifecycleFiles = Object.freeze([
  configFile, activationFile, 'outer/invocation.json', 'outer/events.jsonl', 'outer/result.json', 'file-events.jsonl',
]);
const clockFiles = ['clock-check.json', 'clock-events.jsonl', 'clock-stdout.log', 'clock-stderr.log'];
const coreFiles = [...lifecycleFiles, beforeFile, afterFile, 'outer/stdout.log', 'outer/stderr.log', 'common-events.jsonl', detailFile];
const same = (left, right) => stable(left) === stable(right);

function rawPin(directory, name) {
  const file = path.join(directory, name);
  try {
    if (!fs.lstatSync(file).isFile()) throw new Error('Expected regular capture file');
    return {path: name, ...hashFile(file)};
  } catch (error) { return {path: name, absent: true, error: error.code ?? error.message}; }
}

export function captureClockFiles(directory) {
  return clockFiles.map(file => rawPin(directory, file));
}

export function invocationRecord(config) {
  return {
    schema_version: 'M07-MD-ACTIVATED-INVOCATION-0.1', kind: config.kind, cell: config.cell, files: config.files,
    session_id: config.session_id, nonce: config.nonce, observer_pid: config.observer_pid,
    config_path: config.config_path, cwd: config.cwd, argv: config.argv, exec_path: config.exec_path,
    node_version: config.node_version, exec_sha256: config.exec_sha256 ?? null,
    plan_sha256: config.plan_sha256, source_pins_sha256: config.source_pins_sha256, release_sha256: config.release_sha256,
    environment_overrides: {[CONFIG_KEY]: config.config_path}, test_name_filter: null,
  };
}

function inventory(config) {
  const actual = config.kind === 'physical_product_execution';
  const names = actual ? [...coreFiles, reportFile, runnerAcceptance] : coreFiles;
  return {
    files: names.map(name => rawPin(config.directory, name)),
    target_trace: inventoryTree(path.join(config.directory, 'target-trace')),
    native_reports: inventoryTree(config.native_report_directory),
  };
}

function byName(pins, name) { return pins.find(pin => pin.path === name); }
function changed(names, before, after) { return names.filter(name => !same(byName(before, name), byName(after, name))); }

function inspectClock(directory, clock, nonce, observerPid, pins) {
  const current = captureClockFiles(directory);
  if (current.some(file => !file.sha256) || !same(current, pins)) {
    return {complete: false, issues: [{code: 'CLOCK_FILES_DIFFER_FROM_ISSUED_CAPTURE'}]};
  }
  let stored;
  try { stored = readJSON(path.join(directory, 'clock-check.json')); } catch (error) {
    return {complete: false, issues: [{code: 'CLOCK_SUMMARY_READ_ERROR', message: error.message}]};
  }
  if (!same(stored, clock)) return {complete: false, issues: [{code: 'CLOCK_RAW_SUMMARY_MISMATCH'}]};
  return auditLocalClockCapture(directory, stored, nonce, observerPid);
}

function issueJournal({config, clock, clockNonce, clockDirectory, protectedFiles, currentPins, originalClockFiles, preflightPin, slotProtection}) {
  const actual = config.kind === 'physical_product_execution';
  const before = {expected: protectedFiles, before: protectedFiles,
    ...(slotProtection ? {retained_generated: slotProtection.before.generated} : {})};
  const beforePin = rawPin(config.directory, beforeFile);
  if (!beforePin.sha256 || !protectedFiles.length || protectedFiles.some(file => !file.sha256) ||
      !same(readJSON(path.join(config.directory, beforeFile)), before) || !same(currentPins(false), protectedFiles)) {
    throw new Error('The stored before snapshot must match the complete protected inventory at issuance');
  }
  if (!same(readJSON(config.config_path), config) ||
      !same(readJSON(path.join(config.directory, activationFile)), invocationRecord(config))) {
    throw new Error('The stored fixed invocation and issued configuration must agree');
  }
  const validatedClock = inspectClock(clockDirectory, clock, clockNonce, config.observer_pid, originalClockFiles);
  if (!validatedClock.complete) throw new Error('Issued slot lacks current raw clock evidence: ' + JSON.stringify(validatedClock.issues));

  const claim = {
    schema_version: 'M07-MD-ISSUED-CAPTURE-0.1', invocation: invocationRecord(config),
    config_pin: rawPin(config.directory, configFile), before_pin: beforePin, clock_directory: clockDirectory,
    clock_nonce: clockNonce, clock_files: originalClockFiles, preflight_pin: preflightPin ?? null,
    protection_path_count: protectedFiles.length, protection_sha256: hash(stable(protectedFiles)),
    ...(slotProtection ? {retained_generated_sha256: hash(stable(before.retained_generated))} : {}),
  };
  writeJSON(path.join(config.directory, issueFile), claim);

  let captured, sealed, observed, afterProtection, afterRecord;
  const storeAfter = () => {
    afterProtection = slotProtection?.captureAfter();
    afterRecord = {...before, after: afterProtection?.pins ?? currentPins(true),
      ...(afterProtection ? {generated: {
        added: afterProtection.added, expected: afterProtection.generated,
        observed: afterProtection.observed_generated, issues: afterProtection.issues,
      }} : {})};
    writeJSON(path.join(config.directory, afterFile), afterRecord);
    return afterRecord;
  };

  return Object.freeze({
    storeAfter,
    ...(slotProtection ? {acceptOutputs: slotProtection.accept} : {}),
    seal(outer) {
      if (sealed) throw new Error('A fresh issued capture is required before sealing');
      captured = inventory(config);
      observed = structuredClone(outer);
      sealed = {schema_version: 'M07-MD-SEALED-CAPTURE-0.1', session_id: config.session_id,
        cell: config.cell, nonce: config.nonce, claim_pin: rawPin(config.directory, issueFile), ...captured};
      writeJSON(path.join(config.directory, sealFile), sealed);
    },
    read() {
      if (!sealed) throw new Error('The capture has not been sealed');
      const issues = [];
      const current = inventory(config);
      const currentClockFiles = captureClockFiles(clockDirectory);
      const read = (name, parse, onFailure) => {
        try {
          const file = path.join(config.directory, name);
          if (!fs.lstatSync(file).isFile()) throw new Error('Regular capture file required');
          const bytes = fs.readFileSync(file);
          const pin = byName(current.files, name);
          if (pin && !same(pin, {path: name, bytes: bytes.length, sha256: hash(bytes)})) {
            const timing = lifecycleFiles.includes(name) || ['common-events.jsonl', runnerAcceptance].includes(name);
            issues.push(timing ? {code: 'CAPTURE_EXPOSURE_SOURCES_CHANGED', files: [name]} :
              {code: 'CAPTURE_BYTES_CHANGED_DURING_READ', path: name});
            throw new Error('Capture bytes changed while reading');
          }
          return parse(bytes);
        } catch (error) {
          if (onFailure) issues.push({code: onFailure, path: name, message: error.code ?? error.message});
          return null;
        }
      };
      const text = name => read(name, bytes => bytes.toString('utf8'));
      const json = name => read(name, bytes => JSON.parse(bytes.toString('utf8')));
      const diagnostics = compareCaptured(config, {captured, current, observed, sealed, before, claim, beforePin,
        preflightPin, clockDirectory, originalClockFiles, currentClockFiles, read, text, json, issues, actual});
      const savedAfter = json(afterFile);
      const latestProtection = slotProtection?.recheck();
      const pins = {...before, after: latestProtection?.pins ?? currentPins(true)};
      if (!same(savedAfter, afterRecord ?? pins)) issues.push({code: 'CAPTURE_PRESERVATION_SNAPSHOT_MISMATCH'});
      if (latestProtection && (!afterProtection.complete || !latestProtection.complete ||
          !same(latestProtection.observed_generated, afterProtection.observed_generated) ||
          !same(latestProtection.pins, afterProtection.pins))) {
        issues.push({code: 'CAPTURE_GENERATED_PROTECTION_MISMATCH', initial: afterProtection.issues, latest: latestProtection.issues});
      }
      const clockAudit = inspectClock(clockDirectory, clock, clockNonce, config.observer_pid, originalClockFiles);
      const token = Object.freeze({});
      const capture = {complete: issues.length === 0, issues,
        ...(latestProtection ? {generated_records: {
          after_sha256: hash(stable(afterProtection.observed_generated)), latest_sha256: hash(stable(latestProtection.observed_generated)),
          files_added: afterProtection.added.files.length, directories_added: afterProtection.added.directories.length,
        }} : {}), binding: {
        cell_id: config.cell.cell_id, directory: config.directory, session_id: config.session_id, nonce: config.nonce,
        evidence_origin: config.kind, expected_protection_paths: protectedFiles.length,
      }};
      readingBindings.set(token, {config: stable(config), capture, clockAudit, raw: {
        cell: config.cell, files: config.files, nonce: config.nonce, directory: config.directory, pins, ...diagnostics,
      }});
      return token;
    },
  });
}

function compareCaptured(config, state) {
  const {captured, current, observed, sealed, before, claim, beforePin, preflightPin, clockDirectory,
    originalClockFiles, currentClockFiles, read, text, json, issues, actual} = state;
  const requiredLifecycle = actual ? [...lifecycleFiles, runnerAcceptance] : lifecycleFiles;
  const changedTiming = [
    ...changed([...requiredLifecycle, 'common-events.jsonl'], captured.files, current.files),
    ...changed(clockFiles, originalClockFiles, currentClockFiles),
  ];
  if (preflightPin && !same(rawPin(clockDirectory, 'result.json'), preflightPin)) changedTiming.push('preflight/result.json');
  if (changedTiming.length) issues.push({code: 'CAPTURE_EXPOSURE_SOURCES_CHANGED', files: changedTiming});
  if (!same(current.target_trace, captured.target_trace) || changed([detailFile], captured.files, current.files).length) {
    issues.push({code: 'CAPTURE_DETAIL_SOURCES_CHANGED'});
  }
  if (!same(current, captured) || !same(currentClockFiles, originalClockFiles)) issues.push({code: 'CAPTURE_SEALED_FILES_CHANGED'});
  if (!same(json(issueFile), claim) || !same(json(sealFile), sealed) ||
      !same(rawPin(config.directory, issueFile), sealed.claim_pin) ||
      !same(rawPin(config.directory, configFile), claim.config_pin)) {
    issues.push({code: 'CAPTURE_CLAIM_MISMATCH'});
  }
  if (!same(byName(captured.files, beforeFile), beforePin) || !same(byName(current.files, beforeFile), beforePin) ||
      !same(json(beforeFile), before)) issues.push({code: 'CAPTURE_PROTECTION_BEFORE_MISMATCH'});

  const receivedOuter = json('outer/result.json');
  const outer = Array.isArray(receivedOuter?.events) && receivedOuter.events.every(row => row && typeof row.event === 'string')
    ? receivedOuter : undefined;
  if (!same(receivedOuter, observed) || !outer) issues.push({code: 'CAPTURE_OUTER_RESULT_MISMATCH'});
  const requests = outer?.events.filter(row => row.event === 'spawn.request') ?? [];
  const matchesInvocation = value => value?.exec_path === config.exec_path && value?.cwd === config.cwd && same(value?.argv, config.argv);
  if (!matchesInvocation(outer) || requests.length !== 1 || !matchesInvocation(requests[0]) ||
      outer?.observer_pid !== config.observer_pid || outer?.node_version !== config.node_version) {
    issues.push({code: 'CAPTURE_ARGV_MISMATCH'});
  }
  const invocation = json('outer/invocation.json');
  if (!matchesInvocation(invocation) || invocation?.observer_pid !== config.observer_pid ||
      !same(json(activationFile), invocationRecord(config))) issues.push({code: 'CAPTURE_INVOCATION_MISMATCH'});
  if (actual) {
    const runner = json(runnerAcceptance);
    if (runner?.pid !== outer?.child_pid || runner?.ppid !== config.observer_pid || runner?.nonce !== config.nonce ||
        runner?.config_sha256 !== claim.config_pin.sha256 || runner?.session_id !== config.session_id ||
        !same(runner?.argv, config.argv) || runner?.cwd !== config.cwd || runner?.exec_path !== config.exec_path) {
      issues.push({code: 'CAPTURE_SLOT_IDENTITY'});
    }
    const reports = collectNativeReports({directory: config.native_report_directory, argv: config.argv});
    if (!same(json(reportFile), reports)) issues.push({code: 'CAPTURE_NATIVE_REPORT_INVENTORY_MISMATCH'});
  }
  if (!outer || text('outer/events.jsonl') !== outer.events.map(row => JSON.stringify(row) + '\n').join('')) {
    issues.push({code: 'CAPTURE_OUTER_EVENT_MISMATCH'});
  }
  const streams = {};
  for (const [stream, key] of [['stdout', 'tap_text'], ['stderr', 'stderr_text']]) {
    const file = 'outer/' + stream + '.log';
    const bytes = read(file, capturedBytes => capturedBytes);
    const bound = bytes !== null && bytes.length === outer?.[stream]?.bytes && hash(bytes) === outer?.[stream]?.sha256;
    if (!bound) issues.push({code: 'CAPTURE_STREAM_MISMATCH', stream});
    streams[key] = bound ? bytes.toString('utf8') : null;
  }
  return {outer, ...streams, parent_jsonl: text('file-events.jsonl'), common_jsonl: text('common-events.jsonl')};
}

// Only the process-free replay factory accepts caller-controlled authored data.
export function createEvidenceJournal(input) {
  const {config, clockDirectory} = input;
  const root = typeof config?.directory === 'string' ? path.dirname(config.directory) : '';
  const replay = path.basename(root);
  if (config?.kind !== 'authored_capture_replay' || path.dirname(root) !== path.join(ROOT, 'records') ||
      !/^connection-local-evidence-replay-[a-f0-9-]{36}$/.test(replay) || !['M', 'D'].includes(config.cell?.mode) ||
      config.directory !== safeResolve(ROOT, `records/${replay}/${config.cell.mode}`) || clockDirectory !== root ||
      config.config_path !== path.join(config.directory, configFile) ||
      config.native_report_directory !== path.join(config.directory, 'native-reports')) {
    throw new Error('Only the separate authored replay namespace may use the replay factory');
  }
  return issueJournal({...input, originalClockFiles: captureClockFiles(input.clockDirectory)});
}

export function readBoundCapture(config, token) {
  const data = readingBindings.get(token);
  if (!data || data.config !== stable(config)) throw new Error('Bound capture for the exact slot and nonce required');
  return structuredClone(data);
}

export function issueActualEvidence(config) {
  const authority = requireActualAuthority();
  validateFixedConfig(config, config.config_path);
  const reservation = openActualReservation();
  if (reservation.kind !== 'm07-md-actual-one-shot' || reservation.session_id !== config.session_id ||
      reservation.release_sha256 !== config.release_sha256 || authority.release_sha256 !== config.release_sha256 ||
      reservation.observer_pid !== config.observer_pid || config.observer_pid !== process.pid) {
    throw new Error('Current actual reservation and matching observer identity required');
  }
  assertActiveSlot(config.cell.cell_id);
  const clockDirectory = path.join(SESSION_DIRECTORY, 'preflight');
  const preflightPin = rawPin(clockDirectory, 'result.json');
  const preflight = readJSON(path.join(clockDirectory, 'result.json'));
  if (preflight.status !== 'passed' || preflight.execution_authorized !== true || !same(preflight.session, reservation) ||
      preflight.plan_sha256 !== config.plan_sha256 || preflight.source_pins_sha256 !== config.source_pins_sha256) {
    throw new Error('The current actual reservation requires its own passing preflight');
  }
  if (!actualRunProtection) {
    if (config.cell.cell_id !== 'H01-M1') throw new Error('Initial actual slot required before starting protection history');
    const fixed = loadProtection(authority);
    actualRunProtection = {reservation, expected: fixed.expected, tracker: fixed.createRunTracker()};
  }
  if (!same(actualRunProtection.reservation, reservation)) throw new Error('Actual protection history requires its original reservation');
  const slotProtection = actualRunProtection.tracker.begin(config.cell);
  const before = slotProtection.before;
  const protectedFiles = actualRunProtection.expected;
  writeJSON(path.join(config.directory, beforeFile), {expected: protectedFiles, before: before.pins, retained_generated: before.generated});
  const currentPins = () => before.pins;
  return issueJournal({config, clock: preflight.clock, clockNonce: preflight.clock_nonce, clockDirectory,
    protectedFiles, currentPins, originalClockFiles: preflight.clock_files, preflightPin, slotProtection});
}

export function captureFinalActualProtection() {
  if (arguments.length) throw new Error('Fixed actual final protection accepts no arguments');
  requireActualAuthority();
  if (!actualRunProtection || !same(actualRunProtection.reservation, openActualReservation())) {
    throw new Error('Original actual run protection history is required at final inventory');
  }
  return actualRunProtection.tracker.captureFinal();
}
