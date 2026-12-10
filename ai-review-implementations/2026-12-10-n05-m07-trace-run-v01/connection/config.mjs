import fs from 'node:fs';
import path from 'node:path';
import {ROOT, readContract, schedule} from '../observer/md-config.mjs';
import {hashFile, readJSON, safeResolve, stable} from '../observer/vendor/io.mjs';
import {nativeReportArgs} from '../observer/vendor/native-reports.mjs';
import {SOURCE_PINS_SHA256} from './pin-contract.mjs';

export const ACTUAL_PLAN_SHA256 = '67c1418ce0d9bf689bdf74598f0b7582148317bcdc52b586f5587b4e628f120a';
export const ACTUAL_AUTH_SHA256 = '1ee2ecd743cabfd1dc1a9c6b3d3b9da4e61c61c4bfd691ce1ec95f751c007e50';
export const PLAN_PATH = 'plan/actual-md-plan.json';
export const AUTHORITY_PATH = 'plan/actual-md-authorization.json';
export const SOURCE_PINS_PATH = 'plan/connection-source-pins.json';
export const SESSION_DIRECTORY = path.join(ROOT, 'records', 'actual-md-session-v01');
export const CONFIG_KEY = 'M07_MD_ACTUAL_CONFIG';
export const RUNNER_KEY = 'M07_MD_RUNNER_PID';
export const GUARD_KEYS = Object.freeze([
  'NODE_OPTIONS', 'NODE_TEST_CONTEXT', 'NODE_TEST_WORKER_ID', 'NODE_PATH', 'NODE_V8_COVERAGE',
  'NODE_CHANNEL_FD', 'NODE_CHANNEL_SERIALIZATION_MODE', 'NODE_UNIQUE_ID',
  CONFIG_KEY, RUNNER_KEY, 'M07_MD_LOCAL_CONFIG', 'M07_MD_COMMON_FILE', 'M07_MD_TARGET_ENTRY',
  'M07_MD_NONCE', 'M07_MONITOR_EXIT_TRACE_DIR', 'M07_COMPARISON_OBSERVER_CONFIG', 'M07_LOCAL_SYNTHETIC_RUNNER_PID',
]);
const HEX = /^[a-f0-9]{64}$/;
const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/;

export function readPinnedJSON(relative, sha256) {
  const file = safeResolve(ROOT, relative);
  if (!fs.lstatSync(file).isFile() || hashFile(file).sha256 !== sha256) throw new Error('Pinned file bytes differ: ' + relative);
  return readJSON(file);
}

export function readActualPlan() {
  const plan = readPinnedJSON(PLAN_PATH, ACTUAL_PLAN_SHA256);
  const {baseline, previous, contract} = readContract();
  const files = previous.files.map(file => ({...file, relative_path: file.relative_path.replace('00-target', '00-{mode}')}));
  if (plan.root !== ROOT || plan.schema_version !== 'M07-MD-ACTUAL-PLAN-0.1' || plan.scope !== 'preparation_only' ||
      plan.evidence_origin !== 'physical_product_execution' || stable(plan.schedule) !== stable(schedule) ||
      stable(plan.files) !== stable(files) || stable(plan.focus_names) !== stable(previous.exposure.focus_names) ||
      stable(plan.protected_state) !== stable(contract.protected_state) || plan.required_peer_full_spans !== 2 ||
      plan.reference_count !== 12 || plan.source_protection !== SOURCE_PINS_PATH ||
      plan.automatic_retries !== 0 || plan.replacement_cells !== 0) {
    throw new Error('Expected the exact fixed actual comparison plan at its declared root');
  }
  return {plan, runtime: baseline.runtime};
}

// This describes an invocation. It grants no authority to reserve or start it.
export function describeFixedCell(cellId, activation) {
  const {plan, runtime} = readActualPlan();
  const cell = schedule.find(row => row.cell_id === cellId);
  const {session_id, nonce, observer_pid, release_sha256} = activation ?? {};
  if (!cell || !UUID.test(session_id) || !UUID.test(nonce) || !Number.isSafeInteger(observer_pid) ||
      observer_pid <= 0 || !HEX.test(release_sha256)) throw new Error('Fixed actual slot and activation identity are required');
  const files = plan.files.map(({relative_path, ...file}) => ({
    id: file.id, role: file.role, expected_names: file.expected_names,
    entry: safeResolve(ROOT, relative_path.replace('{mode}', cell.mode)),
  }));
  const directory = path.join(SESSION_DIRECTORY, 'cells', cellId);
  const native_report_directory = path.join(directory, 'native-reports');
  const preload_path = path.join(ROOT, 'connection', 'preload.cjs');
  const runnerFlags = [...nativeReportArgs(native_report_directory), '--require', preload_path,
    '--test', '--test-reporter=tap', '--test-concurrency=4'];
  const direct_child_flags = plan.native_node_direct_child_flags.map(flag => flag
    .replace('@REPORT_DIR@', native_report_directory).replace('@PRELOAD@', preload_path));
  return {
    schema_version: 'M07-MD-ACTUAL-CONFIG-0.1', kind: plan.evidence_origin, root: ROOT, cwd: ROOT,
    cell, files, directory, session_id, nonce, observer_pid, release_sha256, native_report_directory, preload_path,
    config_path: path.join(directory, 'actual-config.json'),
    detail_tracer: cell.mode === 'D' ? safeResolve(ROOT, 'inputs/00-D/diagnostic-trace.mjs') : null,
    exec_path: runtime.exec_path, node_version: runtime.node_version, exec_sha256: runtime.sha256,
    plan_sha256: ACTUAL_PLAN_SHA256, source_pins_sha256: SOURCE_PINS_SHA256,
    runner_flags: runnerFlags, direct_child_flags, argv: [...runnerFlags, ...files.map(file => file.entry)],
  };
}

export function validateFixedConfig(config, filename) {
  const expected = describeFixedCell(config?.cell?.cell_id, config);
  if (filename !== expected.config_path || stable(config) !== stable(expected)) {
    throw new Error('Fixed actual config, argv, entries, mode, pins and path are required');
  }
  return config;
}

export function validateDirectChild(config, options) {
  const entry = options?.args?.at(-1);
  const file = config.files.find(row => row.entry === entry);
  const pairs = options?.envPairs ?? [];
  const values = key => pairs.filter(pair => pair.slice(0, pair.indexOf('=')).toUpperCase() === key);
  const exact = (key, value) => values(key).length === 1 && values(key)[0] === `${key}=${value}`;
  const worker = values('NODE_TEST_WORKER_ID');
  const permitted = new Set([CONFIG_KEY, 'NODE_TEST_CONTEXT', 'NODE_TEST_WORKER_ID']);
  if (!file || options.file !== config.exec_path || options.cwd !== config.cwd ||
      stable(options.args) !== stable([config.exec_path, ...config.direct_child_flags, file.entry]) ||
      !exact(CONFIG_KEY, config.config_path) || !exact('NODE_TEST_CONTEXT', 'child-v8') ||
      worker.length !== 1 || !/^NODE_TEST_WORKER_ID=[1-4]$/.test(worker[0]) ||
      GUARD_KEYS.some(key => !permitted.has(key) && values(key).length > 0)) {
    throw new Error('Unknown or altered direct Node child blocked before spawn');
  }
  return file;
}
