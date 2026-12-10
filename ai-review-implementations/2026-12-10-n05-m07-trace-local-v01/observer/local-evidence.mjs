import fs from 'node:fs';
import path from 'node:path';
import {hash, hashFile, inventoryTree, readJSON, stable, writeJSON} from './vendor/io.mjs';
import {nativeReportArgs} from './vendor/native-reports.mjs';
import {pathsFor, validateFixtureLaunch} from './local-fixtures.mjs';
import {readContract} from './md-config.mjs';
import {capturePins, fixedProtectionPaths, fixtureProtectionPaths} from './local-protection.mjs';
import {auditLocalClockCapture} from './local-clock-audit.mjs';

const bindings = new WeakMap();
const knownFiles = [
  'synthetic-config.json', 'protection-before.json', 'protection-after.json',
  'outer/invocation.json', 'outer/events.jsonl', 'outer/result.json',
  'outer/stdout.log', 'outer/stderr.log', 'file-events.jsonl', 'common-events.jsonl',
  'target-identity.json',
];
export const lifecycleCaptureFiles = Object.freeze([
  'synthetic-config.json', 'outer/invocation.json', 'outer/events.jsonl', 'outer/result.json',
  'file-events.jsonl',
]);
const exposureCellRecords = [...lifecycleCaptureFiles, 'common-events.jsonl'];
const exposureClockRecords = ['clock-check.json', 'clock-events.jsonl'];

export function expectedAuthoredArgv(config) {
  return [
    ...nativeReportArgs(pathsFor(config.directory).native), '--require', path.join(import.meta.dirname, 'local-preload.cjs'),
    '--test', '--test-reporter=tap', '--test-concurrency=4', ...config.files.map(file => file.entry),
  ];
}

export function issueCellBinding(config, {expected, clockNonce, clock}) {
  const filename = path.join(config.directory, 'synthetic-config.json');
  if (stable(config) !== stable(readJSON(filename))) throw new Error('Issued slot differs from stored launch configuration');
  validateFixtureLaunch(config, filename);
  const {baseline} = readContract();
  const protectedPaths = [...fixedProtectionPaths(baseline), ...fixtureProtectionPaths(config.directory)];
  const trustedPins = capturePins(protectedPaths);
  if (trustedPins.some(pin => !pin.sha256) || stable(expected) !== stable(trustedPins)) {
    throw new Error('The complete protected preparation and fixture inventory is required at issuance');
  }
  const beforeSnapshot = {expected: trustedPins, before: trustedPins};
  const beforePin = filePin(config.directory, 'protection-before.json');
  if (!beforePin.sha256 ||
      stable(readJSON(path.join(config.directory, beforePin.path))) !== stable(beforeSnapshot)) {
    throw new Error('The stored pre-spawn protection snapshot must match the complete issued inventory');
  }
  const clockFiles = clockInventory(config.run_directory);
  const clockAudit = auditLocalClockCapture(config.run_directory, clock, clockNonce, config.observer_pid);
  if (!clockAudit.complete || !clockFiles.every(row => row.sha256) ||
      stable(clock) !== stable(readJSON(path.join(config.run_directory, 'clock-check.json')))) {
    throw new Error('Issued slot has incomplete raw clock evidence: ' + JSON.stringify(clockAudit.issues));
  }
  const token = Object.freeze({});
  const manifest = {
    config: structuredClone(config), clockNonce, clock: structuredClone(clock), clockFiles,
    expectedPins: trustedPins, beforeSnapshot, beforePin, argv: expectedAuthoredArgv(config),
  };
  const claim = {
    schema_version: 'H-TRACE-01-ISSUED-LOCAL-CELL-0.3', run_directory: config.run_directory, suite: config.suite,
    directory: config.directory, cell: config.cell, nonce: config.nonce, observer_pid: config.observer_pid,
    argv: manifest.argv, clock_nonce: clockNonce, clock_files: clockFiles,
    protection_paths: expected.map(row => row.path), protection_sha256: hash(stable(expected)),
    protection_before: beforePin,
  };
  writeJSON(path.join(config.directory, 'issued-local-cell.json'), claim);
  bindings.set(token, {manifest, claim});
  return token;
}

function filePin(directory, file) {
  try {
    const filename = path.join(directory, file);
    if (!fs.lstatSync(filename).isFile()) throw new Error('Expected regular raw record');
    return {path: file, ...hashFile(filename)};
  } catch (error) {
    return {path: file, absent: true, error: error.code ?? error.message};
  }
}

function clockInventory(directory) {
  return ['clock-check.json', 'clock-events.jsonl', 'clock-stdout.log', 'clock-stderr.log']
    .map(file => filePin(directory, file));
}

function rawInventory(directory) {
  const files = knownFiles.map(file => filePin(directory, file));
  const trees = ['target-trace', 'native-reports'].map(name => ({
    name, ...inventoryTree(path.join(directory, name)),
  }));
  return {files, trees};
}

export function sealCellBinding(token) {
  const binding = bindings.get(token);
  if (!binding || binding.capture) throw new Error('A fresh issued local cell is required before sealing a capture');
  binding.capture = rawInventory(binding.manifest.config.directory);
  binding.seal = {
    schema_version: 'H-TRACE-01-SEALED-LOCAL-CAPTURE-0.3', cell_id: binding.manifest.config.cell.cell_id,
    nonce: binding.manifest.config.nonce, ...binding.capture,
  };
  writeJSON(path.join(binding.manifest.config.directory, 'sealed-local-capture.json'), binding.seal);
}

function optionalFile(directory, relative, encoding) {
  try {
    return fs.readFileSync(path.join(directory, relative), encoding);
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return null;
  }
}

function matchesStream(actual, reported) {
  return actual !== null && reported?.bytes === actual.length && reported.sha256 === hash(actual);
}

function changedPins(paths, sealed, current) {
  return paths.filter(file => stable(sealed.find(pin => pin.path === file)) !==
    stable(current.find(pin => pin.path === file)));
}

function auditBeforeSnapshot(manifest, capture, pins) {
  const {config, beforePin, beforeSnapshot} = manifest;
  try {
    if (stable(capture.files.find(row => row.path === beforePin.path)) === stable(beforePin) &&
        stable(filePin(config.directory, beforePin.path)) === stable(beforePin) &&
        stable(readJSON(path.join(config.directory, beforePin.path))) === stable(beforeSnapshot) &&
        stable(pins?.before) === stable(beforeSnapshot.before)) return null;
  } catch (error) {
    return {code: 'CAPTURE_PROTECTION_BEFORE_MISMATCH', message: error.message};
  }
  return {code: 'CAPTURE_PROTECTION_BEFORE_MISMATCH', expected_count: beforeSnapshot.before.length};
}

export function auditCaptureBinding(token, raw) {
  const binding = bindings.get(token);
  if (!binding?.capture) return {complete: false, issues: [{code: 'CAPTURE_NOT_ISSUED_OR_SEALED'}]};
  const {manifest, claim, capture} = binding;
  const {config, expectedPins, argv, clock, clockNonce, clockFiles} = manifest;
  const {cell, files, nonce, outer, tap_text, stderr_text, parent_jsonl, common_jsonl, directory, pins} = raw;
  const issues = [];
  if (directory !== config.directory || nonce !== config.nonce ||
      stable(cell) !== stable(config.cell) || stable(files) !== stable(config.files) ||
      outer?.observer_pid !== config.observer_pid || raw.clockNonce !== clockNonce ||
      stable(raw.clock) !== stable(clock)) {
    issues.push({code: 'CAPTURE_SLOT_IDENTITY'});
  }
  if (stable(outer?.argv) !== stable(argv) ||
      outer?.events?.filter(row => row.event === 'spawn.request').length !== 1 ||
      stable(outer?.events?.find(row => row.event === 'spawn.request')?.argv) !== stable(argv) ||
      outer?.cwd !== config.directory || outer?.exec_path !== process.execPath) {
    issues.push({code: 'CAPTURE_ARGV_MISMATCH'});
  }
  if (!pins || stable(pins.expected) !== stable(expectedPins)) {
    issues.push({code: 'PRESERVATION_ANCHOR_MISMATCH', expected_count: expectedPins.length});
  }
  const protectionIssue = auditBeforeSnapshot(manifest, capture, pins);
  if (protectionIssue) issues.push(protectionIssue);
  const observed = config.directory;
  const currentRecords = rawInventory(observed);
  const currentClock = clockInventory(config.run_directory);
  const changedExposureSources = [
    ...changedPins(exposureCellRecords, capture.files, currentRecords.files),
    ...changedPins(exposureClockRecords, clockFiles, currentClock),
  ];
  if (changedExposureSources.length) {
    issues.push({code: 'CAPTURE_EXPOSURE_SOURCES_CHANGED', files: changedExposureSources});
  }
  let claimMatches = false;
  try {
    claimMatches = stable(readJSON(path.join(observed, 'issued-local-cell.json'))) === stable(claim) &&
      stable(readJSON(path.join(observed, 'sealed-local-capture.json'))) === stable(binding.seal);
  } catch (error) {
    issues.push({code: 'CAPTURE_CLAIM_READ_ERROR', message: error.message});
  }
  if (!claimMatches) issues.push({code: 'CAPTURE_CLAIM_MISMATCH'});
  if (!claimMatches || stable(currentRecords) !== stable(capture) || stable(currentClock) !== stable(clockFiles)) {
    issues.push({code: 'CAPTURE_SEALED_FILES_CHANGED'});
  }
  try {
    if (stable(readJSON(path.join(observed, 'outer/result.json'))) !== stable(outer)) issues.push({code: 'CAPTURE_OUTER_RESULT_MISMATCH'});
    const invocation = readJSON(path.join(observed, 'outer/invocation.json'));
    if (stable(invocation.argv) !== stable(argv) || invocation.cwd !== observed ||
        invocation.exec_path !== process.execPath || invocation.observer_pid !== config.observer_pid) {
      issues.push({code: 'CAPTURE_INVOCATION_MISMATCH'});
    }
    const events = optionalFile(observed, 'outer/events.jsonl', 'utf8');
    if (events !== outer?.events?.map(row => JSON.stringify(row) + '\n').join('')) {
      issues.push({code: 'CAPTURE_OUTER_EVENT_MISMATCH'});
    }
    for (const [stream, supplied] of [['stdout', tap_text], ['stderr', stderr_text]]) {
      const saved = optionalFile(observed, 'outer/' + stream + '.log');
      if (!matchesStream(saved, outer?.[stream]) || supplied !== saved?.toString('utf8')) {
        issues.push({code: 'CAPTURE_STREAM_MISMATCH', stream});
      }
    }
    const innerMismatch = [['file-events.jsonl', parent_jsonl], ['common-events.jsonl', common_jsonl]]
      .filter(([file, supplied]) => supplied !== optionalFile(observed, file, 'utf8')).map(([file]) => file);
    if (innerMismatch.length) issues.push({code: 'CAPTURE_INNER_LOG_MISMATCH', files: innerMismatch});
    if (stable(readJSON(path.join(observed, 'protection-after.json'))) !== stable(pins)) {
      issues.push({code: 'CAPTURE_PRESERVATION_SNAPSHOT_MISMATCH'});
    }
  } catch (error) {
    issues.push({code: 'CAPTURE_READ_ERROR', message: error.message});
  }
  return {
    complete: issues.length === 0, issues,
    binding: {
      cell_id: config.cell.cell_id, directory: config.directory, nonce: config.nonce,
      suite: config.suite, run_directory: config.run_directory, expected_protection_paths: expectedPins.length,
    },
  };
}
