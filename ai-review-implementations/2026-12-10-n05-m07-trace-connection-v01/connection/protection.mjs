import fs from 'node:fs';
import path from 'node:path';
import {ROOT, readContract, schedule} from '../observer/md-config.mjs';
import {expectedInstalledInputs} from '../observer/build-inputs.mjs';
import {hash, hashFile, inventoryTree, readJSON, safeResolve, stable} from '../observer/vendor/io.mjs';
import {ACTUAL_PLAN_SHA256, SOURCE_PINS_PATH, readPinnedJSON} from './config.mjs';
import {SOURCE_PINS_SHA256} from './pin-contract.mjs';
import {RELEASE_SELECTOR_SOURCE} from './authority.mjs';

const relativeName = filename => path.relative(ROOT, filename).split(path.sep).join('/');
const sortPins = rows => rows.sort((a, b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
const noGenerated = () => ({files: [], directories: []});

function sourceAnchors() {
  const canonical = [
    ['connection/pin-contract.mjs', '// Fixed digest of plan/connection-source-pins.json. Generated after local source edits.\n' +
      `export const SOURCE_PINS_SHA256 = '${SOURCE_PINS_SHA256}';\n`],
    ['connection/release-selector.mjs', RELEASE_SELECTOR_SOURCE],
  ];
  const pins = canonical.map(([path, text]) => ({path, bytes: Buffer.byteLength(text), sha256: hash(text)}));
  const observedLock = regularPin(safeResolve(ROOT, SOURCE_PINS_PATH));
  if (observedLock.sha256 !== SOURCE_PINS_SHA256) throw new Error('Fixed source inventory anchor mismatch');
  pins.push({path: SOURCE_PINS_PATH, ...observedLock});
  const checked = verifyPinnedFiles(ROOT, pins);
  if (!checked.complete) throw new Error('Fixed preparation source anchor bytes differ: ' + JSON.stringify(checked.issues));
  return pins;
}

function regularPin(file) {
  if (!fs.lstatSync(file).isFile()) throw new Error('Regular protected file required: ' + file);
  return hashFile(file);
}

function capture(file, name) {
  try { return {path: name, ...regularPin(file())}; } catch (error) {
    return {path: name, error: error.code ?? error.message};
  }
}

function compare(expected, pins) {
  const byPath = new Map(expected.map(pin => [pin.path, pin]));
  const issues = [];
  for (const pin of pins) {
    if (stable(pin) !== stable(byPath.get(pin.path))) {
      issues.push({code: pin.error ? 'PROTECTED_FILE_UNAVAILABLE' : 'PROTECTED_FILE_CHANGED', path: pin.path,
        ...(pin.error ? {error: pin.error} : {})});
    }
    byPath.delete(pin.path);
  }
  for (const name of byPath.keys()) issues.push({code: 'PROTECTED_FILE_MISSING', path: name});
  return {complete: issues.length === 0, pins, issues};
}

export function verifyPinnedFiles(root, expected) {
  return compare(expected, expected.map(({path: name}) => capture(() => safeResolve(root, name), name)));
}

function generatedBases(cell) {
  if (!cell) return [];
  if (!schedule.some(slot => stable(slot) === stable(cell))) throw new Error('Fixed actual slot is required for generated records');
  return [
    `inputs/00-${cell.mode}/records/live-connection-v01/latency-tests`,
    'inputs/10-peers/records/live-connection-v01/latency-tests',
    'inputs/10-peers/records/latency-v01/isolated',
  ];
}

function pinnedDirectories(fixed) {
  return new Set(fixed.flatMap(({path: filename}) => {
    const pieces = filename.split('/');
    return pieces.slice(3).map((_, at) => pieces.slice(0, at + 3).join('/'));
  }));
}

export function checkInputInventory({fixed, currentFiles, currentDirectories, treeIssues, prior = noGenerated(), cell, fixedDirectories}) {
  const frozenDirectories = fixedDirectories ?? pinnedDirectories(fixed);
  const previousDirectories = new Set(prior.directories);
  const fixedByPath = new Set(fixed.map(pin => pin.path));
  const knownFiles = new Set([...fixedByPath, ...prior.files.map(pin => pin.path)]);
  const knownDirectories = new Set([...frozenDirectories, ...previousDirectories]);
  const foldedKnownDirectories = new Set([...knownDirectories].map(name => name.toLowerCase()));
  const checked = compare([...fixed, ...prior.files], currentFiles.filter(pin => knownFiles.has(pin.path)));
  const issues = [...checked.issues, ...treeIssues];
  const currentDirectorySet = new Set(currentDirectories);
  for (const directory of knownDirectories) {
    if (!currentDirectorySet.has(directory)) issues.push({code: 'PROTECTED_DIRECTORY_MISSING', path: directory});
  }

  const bases = generatedBases(cell);
  function isNewCasePath(name, directory) {
    for (const base of bases) {
      if (directory && name === base) return true;
      if (!name.startsWith(base + '/')) continue;
      const components = name.slice(base.length + 1).split('/');
      const caseName = components[0];
      const caseRoot = base + '/' + caseName;
      if ((directory || components.length > 1) && /^case-[a-zA-Z0-9-]+$/.test(caseName) &&
          currentDirectorySet.has(caseRoot) && !foldedKnownDirectories.has(caseRoot.toLowerCase())) return true;
    }
    return false;
  }

  const added = noGenerated();
  for (const row of currentFiles) {
    if (knownFiles.has(row.path)) continue;
    if (isNewCasePath(row.path, false)) added.files.push(row);
    else issues.push({code: 'UNEXPECTED_INPUT_FILE', path: row.path});
  }
  for (const directory of currentDirectorySet) {
    if (knownDirectories.has(directory)) continue;
    if (isNewCasePath(directory, true)) added.directories.push(directory);
    else issues.push({code: 'UNEXPECTED_INPUT_DIRECTORY', path: directory});
  }
  const generated = {files: sortPins([...prior.files, ...added.files]), directories: [...prior.directories, ...added.directories].sort()};
  return {complete: issues.length === 0, issues, pins: currentFiles.filter(pin => fixedByPath.has(pin.path)), generated,
    added: {files: sortPins(added.files), directories: added.directories.sort()},
    observed_generated: {files: sortPins(currentFiles.filter(pin => !fixedByPath.has(pin.path))),
      directories: currentDirectories.filter(directory => !frozenDirectories.has(directory)).sort()}};
}

// The before and after observations belong to one open slot. A complete after
// observation becomes immutable only after the slot's closure has been accepted.
export function createOutputTracker(scan) {
  let accepted = noGenerated(), active;
  return Object.freeze({
    begin(cell) {
      if (active) throw new Error('One generated-output protection slot is already active');
      const before = scan(accepted, null);
      if (!before.complete) throw new Error('Actual pre-spawn protection gate failed: ' + JSON.stringify(before.issues));
      const id = Object.freeze({});
      active = id;
      let after, latest;
      const current = () => {
        if (active !== id) throw new Error('Current generated-output protection slot required');
      };
      return Object.freeze({
        before,
        captureAfter() {
          current();
          if (after) throw new Error('Post-slot protection is already recorded');
          after = scan(accepted, cell);
          return after;
        },
        recheck() {
          current();
          if (!after) throw new Error('Post-slot protection must precede closure checks');
          latest = scan(after.generated, null);
          return latest;
        },
        accept() {
          current();
          if (!after?.complete || !latest?.complete) throw new Error('Complete after and closure protection are required before accepting outputs');
          accepted = structuredClone(after.generated);
          active = undefined;
        },
      });
    },
    captureFinal() { return scan(accepted, null); },
  });
}

export function loadProtection(authority) {
  const lock = readPinnedJSON(SOURCE_PINS_PATH, SOURCE_PINS_SHA256);
  if (lock.schema_version !== 'M07-MD-CONNECTION-SOURCE-PINS-0.1' || lock.plan_sha256 !== ACTUAL_PLAN_SHA256 ||
      lock.root !== ROOT || lock.files.length !== lock.count || lock.count < 60) {
    throw new Error('Complete fixed preparation source inventory is required');
  }
  const source = verifyPinnedFiles(ROOT, lock.files);
  if (!source.complete) throw new Error('Fixed preparation source read/bytes failed: ' + JSON.stringify(source.issues));
  const inputGroups = expectedInstalledInputs();
  const inputPins = inputGroups.flatMap(group => group.files.map(pin => ({...pin, path: group.relative_root + '/' + pin.path})));
  const {baseline} = readContract();
  const references = baseline.external_dependencies.map(({record_ref, bytes, sha256}) => ({
    file: path.normalize(record_ref), path: relativeName(path.normalize(record_ref)), bytes, sha256,
  }));
  if (inputPins.length !== 16590 || references.length !== 12) throw new Error('Complete installed inputs and twelve explicit references are required');
  const anchors = sourceAnchors();
  const releasePins = [];
  if (authority.execution_authorized) {
    const name = 'plan/actual-md-release.json';
    const file = safeResolve(ROOT, name);
    const release = readJSON(file);
    const releasePin = regularPin(file);
    if (releasePin.sha256 !== authority.release_sha256) throw new Error('Actual release pin changed during protection preparation');
    releasePins.push({path: name, ...releasePin});
    for (const {path: record, bytes, sha256} of Object.values(release.records)) releasePins.push({path: record, bytes, sha256});
  }
  const sourcePins = [...lock.files, ...anchors, ...releasePins];
  const expected = sortPins([...sourcePins, ...inputPins, ...references.map(({file, ...pin}) => pin)]);
  if (new Set(expected.map(row => row.path.toLowerCase())).size !== expected.length) throw new Error('Duplicate fixed protected paths');
  const fixedDirectories = pinnedDirectories(inputPins);
  function scan(prior = noGenerated(), cell = null) {
    const sourceState = verifyPinnedFiles(ROOT, sourcePins);
    const referenceState = compare(references.map(({file, ...pin}) => pin), references.map(row => capture(() => row.file, row.path)));
    const currentFiles = [], currentDirectories = [], treeIssues = [];
    for (const group of inputGroups) {
      const tree = inventoryTree(safeResolve(ROOT, group.relative_root));
      treeIssues.push(...tree.issues.map(issue => ({...issue, input: group.id})));
      currentFiles.push(...tree.files.map(pin => ({...pin, path: group.relative_root + '/' + pin.path})));
      currentDirectories.push(...tree.directories.map(name => group.relative_root + '/' + name));
    }
    const inputs = checkInputInventory({fixed: inputPins, currentFiles, currentDirectories, treeIssues, prior, cell, fixedDirectories});
    const pins = sortPins([...sourceState.pins, ...referenceState.pins, ...inputs.pins]);
    const issues = [...sourceState.issues, ...referenceState.issues, ...inputs.issues];
    return {...inputs, pins, complete: issues.length === 0, issues, input_count: inputPins.length,
      source_count: sourcePins.length, reference_count: references.length};
  }
  return {expected, capture: () => scan(), createRunTracker: () => createOutputTracker(scan)};
}
