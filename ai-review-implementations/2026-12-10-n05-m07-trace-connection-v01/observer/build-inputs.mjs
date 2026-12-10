import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {hash, hashFile, inventoryTree, safeResolve, stable, writeJSON} from './vendor/io.mjs';
import {COMMON_MODULE, DETAIL_MODULE, LIFECYCLE, ROOT, detailDifferences, readContract} from './md-config.mjs';
import {recordAndRethrow} from './failure-recording.mjs';

const edits = {
  M: [
    ['.then(()=>body(t))', ".then(()=>{recordCommonBoundary(name,'body.start');return body(t);})"],
    ["clearTimeout(timer);t.signal.removeEventListener('abort',abort);", "clearTimeout(timer);t.signal.removeEventListener('abort',abort);recordCommonBoundary(name,'after-hook.end');"],
  ],
  D: [
    ["trace('test.body.start');return body(t);", "trace('test.body.start');recordCommonBoundary(name,'body.start');return body(t);"],
    ["clearTimeout(timer);t.signal.removeEventListener('abort',abort);traceScope", "clearTimeout(timer);t.signal.removeEventListener('abort',abort);recordCommonBoundary(name,'after-hook.end');traceScope"],
  ],
};
const moduleImport = "import {recordCommonBoundary} from '../../common-boundary.mjs';";
const buildDir = path.join(ROOT, 'records/implementation-input-build-v01');
const revisionDir = path.join(ROOT, 'records/implementation-input-build-v02');
const withinRoot = relative => safeResolve(ROOT, relative);

function replaceOnce(source, before, after) {
  const index = source.indexOf(before);
  if (index === -1 || index !== source.lastIndexOf(before)) throw new Error('Expected exactly one lifecycle patch anchor: ' + before);
  return source.slice(0, index) + after + source.slice(index + before.length);
}

export function patchLifecycle(source, mode) {
  if (!Object.hasOwn(edits, mode)) throw new Error('Expected lifecycle mode M or D');
  if (source.includes('recordCommonBoundary')) throw new Error('Unexpected preexisting common observer wiring');
  const eol = source.includes('\r\n') ? '\r\n' : '\n';
  const transformed = moduleImport + eol + edits[mode].reduce((text, pair) => replaceOnce(text, ...pair), source);
  const restored = edits[mode].reduce((text, [before, after]) => replaceOnce(text, after, before),
    transformed.slice(moduleImport.length + eol.length));
  if (restored !== source) throw new Error('Lifecycle transformation was not byte reversible');
  return transformed;
}

const pin = bytes => ({bytes: bytes.length, sha256: hash(bytes)});
const barePin = ({bytes, sha256}) => ({bytes, sha256});
const samePin = (a, b) => stable(a) === stable(b);

function expectedTrees(baseline, patched, helper = fs.readFileSync(withinRoot('observer/common-boundary.mjs'))) {
  return baseline.inputs.map(input => {
    if (!patched || input.id === 'peers') return input;
    const original = fs.readFileSync(path.join(buildDir, 'before', input.id + '.mjs'));
    if (!samePin(pin(original), barePin(input.files.find(file => file.path === LIFECYCLE)))) {
      throw new Error('Archived original lifecycle does not match the baseline: ' + input.id);
    }
    const lifecycle = pin(Buffer.from(patchLifecycle(original.toString('utf8'), input.id)));
    return {...input, files: [
      ...input.files.map(file => file.path === LIFECYCLE ? {path: LIFECYCLE, ...lifecycle} : file),
      {path: COMMON_MODULE, ...pin(helper)},
    ]};
  });
}

export function expectedInstalledInputs() {
  const {baseline} = readContract();
  const helper = fs.readFileSync(path.join(revisionDir, 'after', COMMON_MODULE));
  return expectedTrees(baseline, true, helper);
}

function verifyTrees(expected) {
  const issues = [];
  let file_count = 0;
  for (const input of expected) {
    const actual = inventoryTree(withinRoot(input.relative_root));
    const pins = new Map(input.files.map(file => [file.path, barePin(file)]));
    file_count += actual.files.length;
    for (const issue of actual.issues) issues.push({input: input.id, ...issue});
    for (const {path: file, ...actualPin} of actual.files) {
      const expectedPin = pins.get(file);
      if (!samePin(actualPin, expectedPin)) issues.push({code: 'INPUT_BYTES_MISMATCH', input: input.id, path: file, expected: expectedPin ?? null, actual: actualPin});
      pins.delete(file);
    }
    for (const file of pins.keys()) issues.push({code: 'PINNED_INPUT_MISSING', input: input.id, path: file});
  }
  return {file_count, issues};
}

function sourceParity(baseline) {
  const map = id => new Map(baseline.inputs.find(input => input.id === id).files
    .filter(file => file.path.startsWith('candidate/')).map(file => [file.path, file.sha256]));
  const m = map('M'), d = map('D'), peers = map('peers');
  const mismatches = [...new Set([...m.keys(), ...d.keys()])].filter(file => m.get(file) !== d.get(file)).sort();
  if (stable(mismatches) !== stable([...detailDifferences].sort()) ||
      stable([...m].sort()) !== stable([...peers].sort()) || m.size !== 302) {
    throw new Error('Unexpected candidate input difference outside the pinned five');
  }
  return {candidate_files_per_root: m.size, original_M_same_as_shared_peers: true, prior_D_changed_paths: mismatches};
}

function verifyVendor(sourcePins) {
  const prefix = 'ai-review-implementations/2026-12-09-n05-m07-concurrency-run-v01/observer/';
  const expected = new Map(sourcePins.files.filter(file => file.path.startsWith(prefix))
    .map(file => [file.path.slice(prefix.length), barePin(file)]));
  const actual = inventoryTree(withinRoot('observer/vendor'));
  const issues = [...actual.issues];
  for (const {path: file, ...actualPin} of actual.files) {
    if (!samePin(actualPin, expected.get(file))) issues.push({code: 'VENDOR_BYTES_MISMATCH', path: file});
    expected.delete(file);
  }
  for (const file of expected.keys()) issues.push({code: 'VENDOR_FILE_MISSING', path: file});
  return {file_count: actual.files.length, issues};
}

export function assertLocalNode(baseline) {
  if (process.env.NODE_OPTIONS || process.env.NODE_TEST_CONTEXT !== undefined ||
      baseline.runtime.exec_path !== process.execPath || baseline.runtime.node_version !== process.version ||
      baseline.runtime.sha256 !== hashFile(process.execPath).sha256) {
    throw new Error('Pinned standalone Node runtime required without inherited NODE_OPTIONS/NODE_TEST_CONTEXT');
  }
}

export function inspectInputs({requireBuilt = false} = {}) {
  const {baseline, scope, contract} = readContract();
  const built = fs.existsSync(path.join(buildDir, 'result.json'));
  if (requireBuilt && !built) throw new Error('Static input build must complete before local authored checks');
  if (!built && fs.existsSync(buildDir)) throw new Error('Unfinished static input build retained for review');
  const revisionBuilt = fs.existsSync(path.join(revisionDir, 'result.json'));
  if (fs.existsSync(revisionDir) && !revisionBuilt) throw new Error('Unfinished observer revision retained for review');
  const installedHelper = built ? fs.readFileSync(path.join(revisionBuilt ? revisionDir : buildDir, 'after', COMMON_MODULE)) : undefined;
  const inputs = verifyTrees(expectedTrees(baseline, built, installedHelper));
  if (built && !samePin(pin(installedHelper), hashFile(withinRoot('observer/common-boundary.mjs')))) {
    inputs.issues.push({code: 'OBSERVER_REVISION_NOT_MATERIALIZED'});
  }
  const vendor = verifyVendor(JSON.parse(fs.readFileSync(withinRoot('records/source-pins-v01.json'), 'utf8')));
  const parity = sourceParity(baseline);
  return {
    built, revision: revisionBuilt ? 'v02' : 'v01', complete: inputs.issues.length === 0 && vendor.issues.length === 0,
    ...inputs, vendor, parity, contract, protected_state: scope.protected_state,
    actual_execution: 'not_run_unverified', actual_execution_allowed: false,
  };
}

function reviseCommonBoundary() {
  if (fs.existsSync(revisionDir)) throw new Error('A static observer revision is already recorded');
  const {baseline} = readContract();
  assertLocalNode(baseline);
  const old = fs.readFileSync(path.join(buildDir, 'after', COMMON_MODULE));
  const updated = fs.readFileSync(withinRoot('observer/common-boundary.mjs'));
  const previous = JSON.parse(fs.readFileSync(path.join(buildDir, 'result.json'), 'utf8'));
  if (!previous.complete || samePin(pin(old), pin(updated)) ||
      previous.changes.filter(change => change.file.endsWith('/' + COMMON_MODULE)).length !== 2 ||
      !previous.changes.filter(change => change.file.endsWith('/' + COMMON_MODULE)).every(change => samePin(change.after, pin(old)))) {
    throw new Error('Revision requires the exact previous built helper');
  }
  const before = verifyTrees(expectedTrees(baseline, true, old));
  if (before.issues.length) throw new Error('Previous static input revision did not match archived bytes');
  fs.mkdirSync(revisionDir);
  fs.mkdirSync(path.join(revisionDir, 'before'));
  fs.mkdirSync(path.join(revisionDir, 'after'));
  const changes = [];
  try {
    fs.writeFileSync(path.join(revisionDir, 'before', COMMON_MODULE), old, {flag: 'wx'});
    fs.writeFileSync(path.join(revisionDir, 'after', COMMON_MODULE), updated, {flag: 'wx'});
    const syntax = [];
    for (const mode of ['M', 'D']) {
      const input = 'inputs/00-' + mode;
      const lifecycle = withinRoot(input + '/' + LIFECYCLE);
      const lifecyclePin = hashFile(lifecycle);
      const prior = previous.changes.find(change => change.file === input + '/' + LIFECYCLE);
      if (!samePin(lifecyclePin, prior.after)) throw new Error('Lifecycle revision changed unexpectedly: ' + mode);
      const helper = withinRoot(input + '/' + COMMON_MODULE);
      if (!samePin(hashFile(helper), pin(old))) throw new Error('Installed common module changed after preparation');
      fs.copyFileSync(path.join(revisionDir, 'after', COMMON_MODULE), helper);
      changes.push({mode, file: input + '/' + COMMON_MODULE, before: pin(old), after: pin(updated), unchanged_lifecycle: lifecyclePin});
      for (const file of [helper, lifecycle]) {
        const check = spawnSync(process.execPath, ['--check', file], {cwd: ROOT, windowsHide: true, encoding: 'utf8'});
        syntax.push({file: path.relative(ROOT, file), status: check.status, signal: check.signal, stdout: check.stdout, stderr: check.stderr});
      }
    }
    writeJSON(path.join(revisionDir, 'syntax.json'), syntax);
    const after = verifyTrees(expectedTrees(baseline, true, updated));
    const result = {
      schema_version: 'H-TRACE-01-STATIC-BUILD-0.2', actual_runs: 0,
      complete: after.issues.length === 0 && syntax.every(row => row.status === 0),
      previous_build: 'records/implementation-input-build-v01/result.json',
      common_helper_byte_identical: samePin(hashFile(withinRoot('inputs/00-M/' + COMMON_MODULE)), hashFile(withinRoot('inputs/00-D/' + COMMON_MODULE))),
      changes, file_count: after.file_count, files_syntax_checked: syntax.length, issues: after.issues,
    };
    if (!result.complete || !result.common_helper_byte_identical) throw new Error('Static observer revision did not verify');
    writeJSON(path.join(revisionDir, 'result.json'), result);
    return result;
  } catch (error) {
    recordAndRethrow(error, () => writeJSON(path.join(revisionDir, 'failure.json'), {error: error.stack, changes}));
  }
}

export function buildInputs() {
  if (fs.existsSync(path.join(buildDir, 'result.json'))) return reviseCommonBoundary();
  const before = inspectInputs();
  if (before.built || !before.complete) throw new Error('Static build requires a complete, unpatched input baseline');
  const {baseline, previous} = readContract();
  assertLocalNode(baseline);
  fs.mkdirSync(buildDir);
  fs.mkdirSync(path.join(buildDir, 'before'));
  fs.mkdirSync(path.join(buildDir, 'after'));
  const changes = [];
  const helper = fs.readFileSync(withinRoot('observer/common-boundary.mjs'));
  const toCheck = new Set();
  try {
    for (const mode of ['M', 'D']) {
      const relative = 'inputs/00-' + mode;
      const filename = withinRoot(relative + '/' + LIFECYCLE);
      const original = fs.readFileSync(filename);
      const changed = Buffer.from(patchLifecycle(original.toString('utf8'), mode));
      fs.writeFileSync(path.join(buildDir, 'before', mode + '.mjs'), original, {flag: 'wx'});
      fs.writeFileSync(path.join(buildDir, 'after', mode + '.mjs'), changed, {flag: 'wx'});
      changes.push({mode, file: relative + '/' + LIFECYCLE, before: pin(original), after: pin(changed), reverse_round_trip: true});
      changes.push({mode, file: relative + '/' + COMMON_MODULE, before: null, after: pin(helper)});
    }
    fs.writeFileSync(path.join(buildDir, 'after', COMMON_MODULE), helper, {flag: 'wx'});
    writeJSON(path.join(buildDir, 'planned-changes.json'), changes);
    for (const mode of ['M', 'D']) {
      const relative = 'inputs/00-' + mode;
      const filename = withinRoot(relative + '/' + LIFECYCLE);
      if (!samePin(hashFile(filename), changes.find(change => change.file === relative + '/' + LIFECYCLE).before)) {
        throw new Error('Lifecycle bytes changed after inspection: ' + mode);
      }
      fs.copyFileSync(path.join(buildDir, 'after', COMMON_MODULE), withinRoot(relative + '/' + COMMON_MODULE), fs.constants.COPYFILE_EXCL);
      fs.copyFileSync(path.join(buildDir, 'after', mode + '.mjs'), filename);
      toCheck.add(relative + '/' + LIFECYCLE).add(relative + '/' + COMMON_MODULE);
      toCheck.add(previous.files[0].relative_path.replace('00-target', '00-' + mode));
    }
    toCheck.add('inputs/00-D/' + DETAIL_MODULE);
    for (const file of previous.files.filter(f => f.role === 'peer')) toCheck.add(file.relative_path);
    const syntax = [...toCheck].map(file => {
      const check = spawnSync(process.execPath, ['--check', withinRoot(file)], {cwd: ROOT, windowsHide: true, encoding: 'utf8'});
      return {file, status: check.status, signal: check.signal, stdout: check.stdout, stderr: check.stderr, error: check.error?.message ?? null};
    });
    writeJSON(path.join(buildDir, 'syntax.json'), syntax);
    const after = verifyTrees(expectedTrees(baseline, true));
    const result = {
      schema_version: 'H-TRACE-01-STATIC-BUILD-0.1', complete: after.issues.length === 0 && syntax.every(check => check.status === 0),
      actual_runs: 0, files_syntax_checked: syntax.length, parity: before.parity,
      common_helper_byte_identical: samePin(hashFile(withinRoot('inputs/00-M/' + COMMON_MODULE)), hashFile(withinRoot('inputs/00-D/' + COMMON_MODULE))),
      changes, inventory: after,
    };
    if (!result.complete || !result.common_helper_byte_identical) throw new Error('Static input build inventory or syntax failed: ' + JSON.stringify(result));
    writeJSON(path.join(buildDir, 'result.json'), result);
    return result;
  } catch (error) {
    recordAndRethrow(error, () => writeJSON(path.join(buildDir, 'failure.json'), {
      code: 'STATIC_INPUT_BUILD_FAILED', error: error.stack, changes,
    }));
  }
}
