import fs from 'node:fs';
import path from 'node:path';
import {ROOT, schedule} from '../observer/md-config.mjs';
import {hash, hashFile, readJSON, safeResolve, stable} from '../observer/vendor/io.mjs';
import {ACTUAL_AUTH_SHA256, ACTUAL_PLAN_SHA256, AUTHORITY_PATH, GUARD_KEYS, readActualPlan, readPinnedJSON} from './config.mjs';
import {SOURCE_PINS_SHA256} from './pin-contract.mjs';
import {RELEASE_SHA256} from './release-selector.mjs';

const RELEASE_PATH = 'plan/actual-md-release.json';
export const RELEASE_SELECTOR_SOURCE = '// A new, explicitly approved release must pin the fixed release document here.\n' +
  `export const RELEASE_SHA256 = ${JSON.stringify(RELEASE_SHA256)};\n`;
const requiredRecords = {
  current_request: 'records/approved-actual-md-request.md', local_validation: 'records/approved-actual-md-local-validation.json',
  specification: 'records/approved-actual-md-specification.json', quality: 'records/approved-actual-md-quality.json',
};

export function checkEnvironment(environment = process.env, permitted = []) {
  const provided = new Set(Object.keys(environment).map(key => key.toUpperCase()));
  const guard_presence = Object.fromEntries(GUARD_KEYS.map(key => [key, provided.has(key)]));
  const issues = GUARD_KEYS.filter(key => guard_presence[key] && !permitted.includes(key))
    .map(key => ({code: 'INHERITED_' + key, variable: key}));
  return {complete: issues.length === 0, guard_presence, issues};
}

function readRelease() {
  if (RELEASE_SHA256 === null) return null;
  const release = readPinnedJSON(RELEASE_PATH, RELEASE_SHA256);
  const expected = {
    schema_version: 'M07-MD-EXPLICIT-ACTUAL-RELEASE-0.1', root: ROOT,
    approved_action: 'fixed_actual_md_comparison_once', execution_authorized: true,
    approval_expanded: false, external_transport_authorized: false, provider_authorized: false,
    model_evaluation_authorized: false, full_product_suite_authorized: false,
    plan_sha256: ACTUAL_PLAN_SHA256, preparation_authority_sha256: ACTUAL_AUTH_SHA256,
    source_pins_sha256: SOURCE_PINS_SHA256, schedule: schedule.map(cell => cell.cell_id),
    automatic_retries: 0, replacement_cells: 0,
  };
  for (const [key, value] of Object.entries(expected)) {
    if (stable(release?.[key]) !== stable(value)) throw new Error('Actual release field mismatch: ' + key);
  }
  for (const [role, expectedPath] of Object.entries(requiredRecords)) {
    const record = release.records?.[role];
    if (record?.path !== expectedPath) throw new Error('Exact actual release evidence path required: ' + role);
    const file = safeResolve(ROOT, expectedPath);
    if (!fs.lstatSync(file).isFile() || stable(hashFile(file)) !== stable({bytes: record.bytes, sha256: record.sha256})) {
      throw new Error('Actual release evidence pin changed: ' + role);
    }
    if (role === 'current_request') {
      if (!fs.readFileSync(file, 'utf8').trim()) throw new Error('Explicit new request evidence is required');
    } else {
      const review = readJSON(file);
      if (review.status !== 'passed' || review.plan_sha256 !== ACTUAL_PLAN_SHA256 || review.source_pins_sha256 !== SOURCE_PINS_SHA256) {
        throw new Error('Applicable passed actual release review is required: ' + role);
      }
    }
  }
  return release;
}

export function inspectAuthority() {
  if (arguments.length) throw new Error('Fixed authority accepts no arguments');
  try {
    if (RELEASE_SHA256 !== null && (typeof RELEASE_SHA256 !== 'string' || !/^[a-f0-9]{64}$/.test(RELEASE_SHA256))) {
      throw new Error('Fixed actual release selector must be null or a lowercase SHA-256 digest');
    }
    const {plan} = readActualPlan();
    const preparation = readPinnedJSON(AUTHORITY_PATH, ACTUAL_AUTH_SHA256);
    if (hashFile(safeResolve(ROOT, 'connection/release-selector.mjs')).sha256 !== hash(RELEASE_SELECTOR_SOURCE)) {
      throw new Error('Fixed actual release selector bytes do not match this version');
    }
    if (preparation.root !== ROOT || preparation.plan_sha256 !== ACTUAL_PLAN_SHA256 ||
        preparation.status !== 'preparation_only' || preparation.execution_authorized !== false ||
        preparation.explicit_actual_approval !== false || preparation.environment_preflight_authorized !== true) {
      throw new Error('Fixed preparation-only authority is required');
    }
    const release = readRelease();
    return {
      complete: true, execution_authorized: release !== null, release_sha256: RELEASE_SHA256,
      preparation, plan_sha256: ACTUAL_PLAN_SHA256, protected_state: plan.protected_state, actual_comparison_cells: 0, issues: [],
    };
  } catch (error) {
    return {complete: false, execution_authorized: false, release_sha256: null, actual_comparison_cells: 0,
      issues: [{code: 'ACTUAL_AUTHORITY_INVALID', message: error.message}]};
  }
}

export function requireActualAuthority() {
  const authority = inspectAuthority();
  if (!authority.execution_authorized) {
    throw new Error('Actual M/D requires separate explicit approval and a pinned authorization release' +
      (authority.issues.length ? ': ' + authority.issues[0].message : ''));
  }
  return authority;
}

export function verifyRuntime(runtime) {
  const runtimePin = hashFile(process.execPath);
  const current = {exec_path: process.execPath, node_version: process.version, ...runtimePin};
  const complete = path.resolve(current.exec_path) === runtime.exec_path && current.node_version === runtime.node_version &&
    current.sha256 === runtime.sha256 && fs.lstatSync(process.execPath).isFile();
  return {...current, complete, issues: complete ? [] : [{code: 'PINNED_NODE_RUNTIME_MISMATCH'}]};
}
