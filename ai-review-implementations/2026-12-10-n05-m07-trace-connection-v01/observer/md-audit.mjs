import fs from 'node:fs';
import path from 'node:path';
import {auditTap} from './vendor/tap-audit.mjs';
import {auditLifecycle} from './vendor/lifecycle-audit.mjs';
import {auditExposure} from './vendor/exposure.mjs';
import {auditTargetTrace} from './vendor/target-trace.mjs';
import {collectNativeReports} from './vendor/native-reports.mjs';
import {stable} from './vendor/io.mjs';
import {auditCommon} from './common-audit.mjs';
import {readContract, schedule} from './md-config.mjs';
import {auditCaptureBinding, lifecycleCaptureFiles} from './local-evidence.mjs';
import {auditLocalClockCapture} from './local-clock-audit.mjs';

const auditedResults = new WeakMap();
const lifecycleBindingIssues = new Set([
  'CAPTURE_NOT_ISSUED_OR_SEALED', 'CAPTURE_SLOT_IDENTITY', 'CAPTURE_ARGV_MISMATCH',
  'CAPTURE_CLAIM_MISMATCH', 'CAPTURE_OUTER_RESULT_MISMATCH',
  'CAPTURE_INVOCATION_MISMATCH', 'CAPTURE_OUTER_EVENT_MISMATCH',
]);
const timingSourceIssue = issue => ['CAPTURE_EXPOSURE_SOURCES_CHANGED', 'CAPTURE_INNER_LOG_MISMATCH'].includes(issue.code);
export function revalidateMdAudit(audit, binding) {
  const stored = auditedResults.get(audit);
  if (!stored || stored.binding !== binding) return null;
  return auditMdCell(stored);
}

function jsonl(raw) {
  if (typeof raw !== 'string' || !raw.endsWith('\n')) throw new Error('Missing or unterminated JSONL');
  return raw.slice(0, -1).split('\n').map(line => JSON.parse(line));
}

function inspectDetail(directory, identityFile) {
  const issues = [];
  let trace_files = [], identity_present = false, identity = null;
  try {
    if (!fs.lstatSync(directory).isDirectory()) throw new Error('Detailed trace path must be a directory');
    trace_files = fs.readdirSync(directory).sort();
    for (const file of trace_files) {
      if (!fs.lstatSync(path.join(directory, file)).isFile()) throw new Error('Non-regular detailed trace file: ' + file);
    }
  } catch (error) {
    issues.push({code: 'DETAIL_INVENTORY_ERROR', message: error.message});
  }
  try {
    if (!fs.lstatSync(identityFile).isFile()) throw new Error('Detailed identity must be a regular file');
    identity_present = true;
    identity = JSON.parse(fs.readFileSync(identityFile, 'utf8'));
  } catch (error) {
    if (error.code !== 'ENOENT') issues.push({code: 'DETAIL_IDENTITY_ERROR', message: error.message});
  }
  return {directory, trace_files, identity_present, identity, issues};
}

export function classifyDetail({mode, artifacts, context}) {
  const issues = [...(artifacts.issues ?? [])];
  const present = artifacts.trace_files.length > 0 || artifacts.identity_present;
  if (mode === 'M') {
    if (present) issues.push({code: 'M_DETAILED_TRACE_CONTAMINATION'});
    return {status: present ? 'contaminated' : issues.length ? 'unavailable' : 'not_collected_by_design', artifacts, issues};
  }
  if (mode !== 'D') throw new Error('Expected mode M or D');

  const trace = context ? auditTargetTrace({
    directory: artifacts.directory, identity: artifacts.identity,
    expectedNames: context.expectedNames, targetPid: context.target?.pid,
    runnerPid: context.runnerPid, expectedNonce: context.nonce,
    expectedEntry: context.target?.entry, targetLifetime: context.lifetimeBound === false ? undefined : context.target,
  }) : null;
  if (!trace) issues.push({code: 'D_STRICT_AUDIT_CONTEXT_MISSING'});
  else issues.push(...trace.issues);
  if (!present) issues.push({code: 'D_DETAILED_TRACE_MISSING'});
  if (trace?.complete && context.common?.status === 'complete') {
    for (const window of context.common.windows) {
      const detail = trace.windows.find(row => row.test_name === window.test_name);
      if (!detail || BigInt(detail.start_ns) > BigInt(window.start_ns) || BigInt(window.end_ns) > BigInt(detail.end_ns)) {
        issues.push({code: 'D_COMMON_AND_DETAIL_WINDOW_MISMATCH', test_name: window.test_name});
      }
    }
  }
  return {status: !present ? 'unavailable' : issues.length ? 'partial' : 'complete', artifacts, trace, issues};
}

export function auditPreservation({expected = [], before = [], after = []} = {}) {
  const issues = [];
  const normalize = list => [...list].sort((first, second) => first.path.localeCompare(second.path));
  const known = normalize(expected);
  if (!known.length || new Set(known.map(row => row.path)).size !== known.length ||
      known.some(row => !row.path || !Number.isSafeInteger(row.bytes) || row.bytes < 0 || !/^[a-f0-9]{64}$/.test(row.sha256))) {
    issues.push({code: 'EXPECTED_PRESERVATION_PINS_INVALID'});
  }
  for (const [stage, records] of [['before', before], ['after', after]]) {
    const actual = normalize(records);
    if (stable(actual) !== stable(known)) {
      const indexed = new Map(actual.map(row => [row.path, row]));
      const expectedByPath = new Map(known.map(row => [row.path, row]));
      const paths = [...new Set([...expectedByPath.keys(), ...indexed.keys()])];
      const changed = paths.filter(file => stable(indexed.get(file)) !== stable(expectedByPath.get(file)));
      issues.push({code: 'PRESERVATION_PIN_MISMATCH', stage, changed, count_expected: known.length, count_actual: actual.length});
    }
  }
  return {complete: issues.length === 0, issues};
}

export function auditMdCell(raw) {
  const {cell, files, outer, clock, clockNonce, binding} = raw;
  const planned = schedule.find(row => row.cell_id === cell?.cell_id);
  const {contract} = readContract();
  const profile = files?.map(({id, role, expected_names}) => ({id, role, expected_names}));
  if (!planned || stable(cell) !== stable(planned) || stable(profile) !== stable(contract.files) ||
      new Set(files.map(file => file.entry)).size !== 4 ||
      files.some(file => typeof file.entry !== 'string' || !path.isAbsolute(file.entry))) {
    throw new Error('Exact H-TRACE-01 slot and pinned four-file profile required');
  }
  const capture = auditCaptureBinding(binding, raw);
  const clockAudit = capture.binding
    ? auditLocalClockCapture(capture.binding.run_directory, clock, clockNonce, outer?.observer_pid)
    : {complete: false, issues: [{code: 'CLOCK_BOUND_CAPTURE_UNAVAILABLE'}]};
  const result = calculateMdEvidence(raw, {capture, clockAudit, contract, lifecycleFiles: lifecycleCaptureFiles});
  if (binding && capture.binding) {
    const {binding: retainedBinding, ...evidence} = raw;
    auditedResults.set(result, {...structuredClone(evidence), binding: retainedBinding});
  }
  return result;
}

// Calculates an assessment from observations supplied by a mode-specific,
// already validated capture reader. It issues no capture or sequence identity.
export function calculateMdEvidence(raw, {capture, clockAudit, contract, lifecycleFiles, origin}) {
  const {cell, files, nonce, outer, tap_text, stderr_text, parent_jsonl, common_jsonl, directory, pins} = raw;
  const entries = files.map(file => file.entry);
  const runnerPid = outer?.child_pid;
  const native_reports = collectNativeReports({directory: path.join(directory, 'native-reports'), argv: outer?.argv});
  let events = [], parentError;
  try {
    events = jsonl(parent_jsonl);
    if (events.some(row => !row || typeof row.event !== 'string')) throw new Error('Invalid direct file event');
  } catch (error) {
    parentError = error.message;
    events = [];
  }
  const lifecycle = auditLifecycle({outer, events, files: files.map(file => ({...file, absolute_path: file.entry})), nonce});
  if (parentError) lifecycle.issues.push({code: 'PARENT_EVENT_READ_ERROR', message: parentError});
  if (capture.issues.some(issue => ['CAPTURE_ARGV_MISMATCH', 'CAPTURE_INVOCATION_MISMATCH'].includes(issue.code))) {
    lifecycle.issues.push({code: origin === 'physical_product_execution' ? 'FIXED_ACTUAL_INVOCATION_MISMATCH' : 'FIXED_LOCAL_INVOCATION_MISMATCH'});
    lifecycle.complete = false;
  }
  lifecycle.complete = lifecycle.complete && !parentError;

  const target = lifecycle.file_lifetimes.find(row => row.role === 'target');
  const tap = auditTap(tap_text ?? '', contract.files.flatMap(file => file.expected_names), entries);
  const common = auditCommon({jsonl: common_jsonl, target, runnerPid, nonce});
  const common_writer_failures = [tap_text ?? '', stderr_text ?? ''].flatMap(text => text.split(/\r?\n/)
    .filter(line => /^(?:# )?M07_MD_COMMON_WRITE_FAILURE /.test(line)));
  if (common_writer_failures.length) {
    common.issues.push({code: 'COMMON_WRITE_FAILURE', diagnostics: common_writer_failures});
    common.status = common.rows.length ? 'partial' : 'unavailable';
  }
  const unavailableExposureSources = capture.issues.filter(issue => lifecycleBindingIssues.has(issue.code) || timingSourceIssue(issue));
  const exposureBound = unavailableExposureSources.length === 0;
  const lifetimeBound = !unavailableExposureSources.some(issue => lifecycleBindingIssues.has(issue.code) ||
    issue.files?.some(file => lifecycleFiles.includes(file)));
  const artifacts = inspectDetail(path.join(directory, 'target-trace'), path.join(directory, 'target-identity.json'));
  const detailChanged = capture.issues.filter(issue => issue.code === 'CAPTURE_DETAIL_SOURCES_CHANGED');
  if (origin && artifacts.identity_present && artifacts.identity?.kind !== origin) {
    artifacts.issues.push({code: 'DETAIL_EVIDENCE_ORIGIN_MISMATCH'});
  }
  if (cell.mode === 'D') artifacts.issues.push(...detailChanged);
  const detail = classifyDetail({mode: cell.mode, artifacts, context: {
    target, runnerPid, nonce, expectedNames: files[0].expected_names,
    lifetimeBound, common: exposureBound ? common : undefined,
  }});
  const exposureAudit = auditExposure({
    arm: 'B', windows: exposureBound && common.status === 'complete' ? common.windows : [],
    peers: exposureBound && lifecycle.complete ? lifecycle.file_lifetimes.filter(row => row.role === 'peer') : [],
    clock: clockAudit, target: exposureBound ? target : undefined,
  });
  if (!exposureBound) exposureAudit.issues.push({code: 'EXPOSURE_SOURCE_BINDING_UNAVAILABLE', causes: unavailableExposureSources});
  const preservation = auditPreservation(pins);
  const preservationMismatches = capture.issues.filter(issue => [
    'PRESERVATION_ANCHOR_MISMATCH', 'CAPTURE_PROTECTION_BEFORE_MISMATCH', 'CAPTURE_PRESERVATION_SNAPSHOT_MISMATCH',
    'CAPTURE_GENERATED_PROTECTION_MISMATCH',
  ].includes(issue.code));
  if (preservationMismatches.length) {
    preservation.issues.push(...preservationMismatches);
    preservation.complete = false;
  }
  const execution_outcome = lifecycle.aborted ? 'aborted'
    : lifecycle.failed || tap.failed ? 'failed'
      : lifecycle.complete && lifecycle.closed && tap.complete ? 'passed' : 'unknown';
  const commonComplete = tap.complete && lifecycle.complete && lifecycle.closed &&
    clockAudit.complete && common.status === 'complete' && preservation.complete && native_reports.complete && capture.complete;
  const common_evidence_status = commonComplete ? 'complete'
    : events.length || tap.terminals.length || common.rows.length ? 'partial' : 'unavailable';
  const can_continue = execution_outcome === 'passed' && commonComplete &&
    exposureAudit.exposure === 'concurrent_overlap_valid' &&
    detail.status === (cell.mode === 'M' ? 'not_collected_by_design' : 'complete');
  return Object.freeze({
    schema_version: origin ? 'M07-MD-CONNECTION-CELL-AUDIT-0.1' : 'H-TRACE-01-MD-CELL-AUDIT-0.3',
    ...(origin ? {evidence_origin: origin} : {}), cell_id: cell.cell_id, mode: cell.mode,
    execution_outcome, common_evidence_status, detail_trace_status: detail.status,
    exposure: exposureAudit.exposure, can_continue,
    actual_execution: origin === 'physical_product_execution' && outer?.events.some(row => row.event === 'spawn')
      ? 'physically_observed' : 'not_run_unverified',
    tap, lifecycle, common, detail, clock: clockAudit, exposure_audit: exposureAudit,
    preservation, native_reports, capture,
  });
}
