import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {randomUUID} from 'node:crypto';
import test from 'node:test';
import {ROOT, schedule} from '../observer/md-config.mjs';
import {hash, hashFile} from '../observer/vendor/io.mjs';
import {SOURCE_PINS_SHA256} from './pin-contract.mjs';

const roles = {
  current_request: 'records/approved-actual-md-request.md',
  local_validation: 'records/approved-actual-md-local-validation.json',
  specification: 'records/approved-actual-md-specification.json',
  quality: 'records/approved-actual-md-quality.json',
};
const selector = value => '// A new, explicitly approved release must pin the fixed release document here.\n' +
  `export const RELEASE_SHA256 = ${JSON.stringify(value)};\n`;
const json = value => JSON.stringify(value, null, 2) + '\n';

test('fixed source pins leave release evidence paths to the nonduplicating release protection layer', () => {
  const lock = JSON.parse(fs.readFileSync(path.join(ROOT, 'plan/connection-source-pins.json')));
  const sourceNames = new Set(lock.files.map(row => row.path.toLowerCase()));
  const releasePaths = ['plan/actual-md-release.json', ...Object.values(roles)];
  const overlap = releasePaths.filter(name => sourceNames.has(name.toLowerCase()));
  assert.deepEqual(overlap, [], 'loadProtection rejects duplicate protected paths when the release is authorized');
});

// This is an authored authority-only fixture. It has no input trees, run module,
// actual product entry point or reservation API. Its records cannot authorize ROOT.
function fixture(options = {}) {
  const root = path.join(ROOT, 'records', 'release-boundary-authored-' + randomUUID());
  const put = (relative, content) => {
    const file = path.join(root, relative);
    fs.mkdirSync(path.dirname(file), {recursive: true});
    fs.writeFileSync(file, content);
    return file;
  };
  for (const relative of ['connection/authority.mjs', 'connection/config.mjs', 'connection/pin-contract.mjs',
    'observer/md-config.mjs', 'observer/vendor/io.mjs', 'observer/vendor/native-reports.mjs',
    'input-baseline.json', 'scope.json', 'plan/previous-four-file-plan.json', 'plan/md-contract.json',
    'records/source-pins-v01.json']) put(relative, fs.readFileSync(path.join(ROOT, relative)));
  const plan = JSON.parse(fs.readFileSync(path.join(ROOT, 'plan/actual-md-plan.json')));
  plan.root = root;
  const planSha = hash(json(plan));
  put('plan/actual-md-plan.json', json(plan));
  const preparation = JSON.parse(fs.readFileSync(path.join(ROOT, 'plan/actual-md-authorization.json')));
  preparation.root = root;
  preparation.plan_sha256 = planSha;
  const preparationSha = hash(json(preparation));
  put('plan/actual-md-authorization.json', json(preparation));
  let config = fs.readFileSync(path.join(root, 'connection/config.mjs'), 'utf8');
  config = config.replace(/(ACTUAL_PLAN_SHA256 = ')[a-f0-9]{64}/, '$1' + planSha)
    .replace(/(ACTUAL_AUTH_SHA256 = ')[a-f0-9]{64}/, '$1' + preparationSha);
  put('connection/config.mjs', config);
  const records = {};
  for (const [role, relative] of Object.entries(roles)) {
    const content = role === 'current_request' ? 'Authored authority-only request; no real product execution.\n' :
      json({kind: 'authored_release_boundary_fixture', status: 'passed', plan_sha256: planSha,
        source_pins_sha256: SOURCE_PINS_SHA256, ...(options.recordRole === role ? options.recordOverride : {})});
    records[role] = {path: relative, ...hashFile(put(relative, content))};
  }
  const release = {schema_version: 'M07-MD-EXPLICIT-ACTUAL-RELEASE-0.1', root,
    approved_action: 'fixed_actual_md_comparison_once', execution_authorized: true,
    approval_expanded: false, external_transport_authorized: false, provider_authorized: false,
    model_evaluation_authorized: false, full_product_suite_authorized: false,
    plan_sha256: planSha, preparation_authority_sha256: preparationSha, source_pins_sha256: SOURCE_PINS_SHA256,
    schedule: schedule.map(cell => cell.cell_id), automatic_retries: 0, replacement_cells: 0,
    records, ...(options.releaseOverride ?? {})};
  const releaseSha = hash(json(release));
  put('plan/actual-md-release.json', json(release));
  put('connection/release-selector.mjs', selector(Object.hasOwn(options, 'selectorValue') ? options.selectorValue : releaseSha) +
    (options.selectorExtra ?? ''));
  return {root, put, releaseSha,
    load: () => import(pathToFileURL(path.join(root, 'connection/authority.mjs')).href)};
}

test('authored exact release authorizes inspection without changing pinned authority bytes', async () => {
  const sample = fixture();
  const before = hashFile(path.join(sample.root, 'connection/authority.mjs'));
  const api = await sample.load();
  const result = api.inspectAuthority();
  assert.equal(result.complete, true, JSON.stringify(result.issues));
  assert.equal(result.execution_authorized, true);
  assert.equal(result.release_sha256, sample.releaseSha);
  assert.deepEqual(hashFile(path.join(sample.root, 'connection/authority.mjs')), before);
  assert.equal(fs.existsSync(path.join(sample.root, 'records/actual-md-session-v01')), false);
  assert.equal(fs.existsSync(path.join(ROOT, 'records/actual-md-session-v01')), false);
});

test('authored null release remains complete preparation and unauthorized', async () => {
  const sample = fixture({selectorValue: null});
  const result = (await sample.load()).inspectAuthority();
  assert.equal(result.complete, true);
  assert.equal(result.execution_authorized, false);
});

test('authored noncanonical selector changed before load is rejected', async () => {
  const sample = fixture({selectorExtra: '// unexpected bytes\n'});
  const result = (await sample.load()).inspectAuthority();
  assert.equal(result.complete, false);
  assert.match(result.issues[0].message, /selector bytes/i);
});

test('authored selector mutation after module load is rejected by each fresh inspection', async () => {
  const sample = fixture();
  const api = await sample.load();
  assert.equal(api.inspectAuthority().execution_authorized, true);
  sample.put('connection/release-selector.mjs', selector(null));
  const result = api.inspectAuthority();
  assert.equal(result.complete, false);
  assert.equal(result.execution_authorized, false);
  assert.match(result.issues[0].message, /selector bytes/i);
});

test('authored wrong or malformed release hash cannot authorize', async () => {
  for (const value of ['0'.repeat(64), 'A'.repeat(64), '', false, 1]) {
    const sample = fixture({selectorValue: value});
    const result = (await sample.load()).inspectAuthority();
    assert.equal(result.complete, false, JSON.stringify(value));
    assert.equal(result.execution_authorized, false);
  }
});

test('authored missing or changed review bytes invalidate a previously valid release', async () => {
  for (const role of ['local_validation', 'specification', 'quality']) {
    const sample = fixture();
    const api = await sample.load();
    assert.equal(api.inspectAuthority().execution_authorized, true);
    const relative = roles[role];
    const original = fs.readFileSync(path.join(sample.root, relative));
    fs.renameSync(path.join(sample.root, relative), path.join(sample.root, relative + '.preserved'));
    assert.equal(api.inspectAuthority().execution_authorized, false, role + ' missing');
    sample.put(relative, Buffer.concat([original, Buffer.from(' ')]));
    const result = api.inspectAuthority();
    assert.equal(result.execution_authorized, false, role + ' changed');
    assert.match(result.issues[0].message, /evidence pin changed/i);
  }
});

test('authored pending or inapplicable reviews and expanded release scope are rejected', async () => {
  for (const options of [
    {recordRole: 'specification', recordOverride: {status: 'pending'}},
    {recordRole: 'quality', recordOverride: {plan_sha256: '0'.repeat(64)}},
    {recordRole: 'local_validation', recordOverride: {source_pins_sha256: '0'.repeat(64)}},
    {releaseOverride: {approval_expanded: true}},
    {releaseOverride: {provider_authorized: true}},
    {releaseOverride: {model_evaluation_authorized: true}},
    {releaseOverride: {replacement_cells: 1}},
  ]) {
    const sample = fixture(options);
    const result = (await sample.load()).inspectAuthority();
    assert.equal(result.complete, false);
    assert.equal(result.execution_authorized, false);
    assert.match(result.issues[0].message, /review is required|release field mismatch/i);
  }
});
