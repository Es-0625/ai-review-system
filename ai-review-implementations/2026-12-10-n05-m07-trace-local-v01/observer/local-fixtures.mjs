import fs from 'node:fs';
import path from 'node:path';
import {hashFile, readJSON, safeResolve, stable} from './vendor/io.mjs';
import {ROOT, readContract, schedule} from './md-config.mjs';

export const scenarios = Object.freeze([
  'normal', 'target_exit7', 'insufficient', 'skip', 'cancel', 'missing', 'duplicate',
  'preservation', 'detail_missing',
]);
export const canaryName = 'preservation-canary.txt';
const scenariosFirstSlot = new Set(scenarios.filter(name => name !== 'normal' && name !== 'detail_missing'));
const runtime = new URL('./local-fixture-runtime.mjs', import.meta.url).href;
const uuid = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/;
const localRoot = path.join(ROOT, 'records');

export function activeScenario(suite, cell_id) {
  if (scenariosFirstSlot.has(suite) && cell_id === 'H01-M1') return suite;
  if (suite === 'detail_missing' && cell_id === 'H02-D1') return suite;
  return 'normal';
}

export function fixtureSource(id) {
  return '// Authored local Node test fixture.\n' +
    'import {runAuthoredFile} from ' + JSON.stringify(runtime) + ';\n' +
    'await runAuthoredFile(' + JSON.stringify(id) + ');\n';
}

export function fixtureFiles(directory, contract) {
  return contract.files.map(file => ({
    ...file, entry: path.join(directory, 'fixtures', file.role === 'target' ? '00-target' : '10-peers', 'candidate/test', file.id + '.test.mjs'),
  }));
}

export function pathsFor(directory) {
  const target = path.join(directory, 'fixtures/00-target');
  return {
    lifecycle: path.join(target, 'candidate/test/m07-latency-test-lifecycle.mjs'),
    minimal: path.join(target, 'candidate/test/authored-minimal-lifecycle.mjs'),
    common: path.join(target, 'common-boundary.mjs'),
    detail: path.join(target, 'diagnostic-trace.mjs'),
    commonLog: path.join(directory, 'common-events.jsonl'),
    trace: path.join(directory, 'target-trace'),
    identity: path.join(directory, 'target-identity.json'),
    barrier: path.join(directory, 'fixture-barriers'),
    native: path.join(directory, 'native-reports'),
    canary: path.join(directory, 'fixtures', canaryName),
  };
}

export function validateFixtureLaunch(config, configPath) {
  const {contract} = readContract();
  const cell = schedule.find(row => row.cell_id === config?.cell?.cell_id);
  if (config?.kind !== 'h-trace-01-authored-local-only' || !cell ||
      stable(config.cell) !== stable(cell) || !scenarios.includes(config.suite) ||
      activeScenario(config.suite, cell.cell_id) !== config.scenario ||
      !uuid.test(config.nonce) || !Number.isSafeInteger(config.observer_pid) || config.observer_pid <= 0) {
    throw new Error('A fixed authored H-TRACE-01 local slot is required');
  }
  const relative = path.relative(localRoot, config.run_directory).split(path.sep).join('/');
  const stub = 'implementation-authored-';
  if (!relative.startsWith(stub) || !uuid.test(relative.slice(stub.length)) ||
      safeResolve(localRoot, relative) !== config.run_directory) {
    throw new Error('Local run must be a unique immediate records child');
  }
  const session = safeResolve(config.run_directory, config.suite);
  const directory = safeResolve(session, cell.cell_id);
  const expectedFiles = fixtureFiles(directory, contract);
  if (config.directory !== directory || configPath !== path.join(directory, 'synthetic-config.json') ||
      stable(config.files) !== stable(expectedFiles)) throw new Error('Only fixed local fixture paths are allowed');
  const claim = readJSON(safeResolve(session, 'sequence-claim.json'));
  if (claim.observer_pid !== config.observer_pid || claim.suite !== config.suite ||
      claim.actual_execution_allowed !== false) throw new Error('Local fixture claim is not bound to this observer');

  for (const file of expectedFiles) {
    safeResolve(directory, path.relative(directory, file.entry).split(path.sep).join('/'));
    if (fs.readFileSync(file.entry, 'utf8') !== fixtureSource(file.id)) {
      throw new Error('Refusing to execute modified authored fixture source');
    }
  }
  const target = path.join(ROOT, 'inputs', '00-' + cell.mode);
  const expectedCopies = {
    lifecycle: path.join(target, 'candidate/test/m07-latency-test-lifecycle.mjs'),
    common: path.join(ROOT, 'observer/common-boundary.mjs'),
  };
  if (cell.mode === 'D') expectedCopies.detail = path.join(target, 'diagnostic-trace.mjs');
  if (config.scenario === 'detail_missing') {
    expectedCopies.minimal = path.join(ROOT, 'inputs/00-M/candidate/test/m07-latency-test-lifecycle.mjs');
  }
  const paths = pathsFor(directory);
  for (const [key, source] of Object.entries(expectedCopies)) {
    safeResolve(directory, path.relative(directory, paths[key]).split(path.sep).join('/'));
    if (stable(hashFile(paths[key])) !== stable(hashFile(source))) {
      throw new Error('Refusing to load modified fixture dependency: ' + key);
    }
  }
  return config;
}

export function readFixtureLaunch() {
  const filename = process.env.M07_MD_LOCAL_CONFIG;
  if (!filename) throw new Error('Fixed local fixture configuration required');
  return validateFixtureLaunch(readJSON(filename), filename);
}
