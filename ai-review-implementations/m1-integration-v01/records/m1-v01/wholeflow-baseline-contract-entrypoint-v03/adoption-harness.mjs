// Sealed local harness for exact prepare/boundary source. Never load any production module.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

const here = import.meta.dirname, r = path.dirname(here), boundaryDirectory = path.join(r, 'wholeflow-policy05-entrypoint-local-v01'), workspace = path.resolve(r, '../../../..');
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const descriptor = file => {const bytes = fs.readFileSync(file); return {record_ref: file, sha256: hash(bytes), bytes: bytes.length};};
const json = value => JSON.stringify(value, null, 2) + '\n';
function saveScenario(scenario, value) {
  const base = path.join(here, 'fixtures'); fs.mkdirSync(base, {recursive: true});
  const owned = fs.mkdtempSync(path.join(base, scenario + '-'));
  const result = {...value, scenario, harness: 'sealed_adoption_boundary', actual_model_calls: 0, actual_probe_calls: 0,
    actual_auth_reads: 0, real_runtime_modules_loaded: 0, real_actual_folder_created: false,
    exact_source_executed_without_rewriting: true, snapshots: []};
  fs.writeFileSync(path.join(owned, 'scenario-result.json'), json(result), {flag: 'wx'}); return result;
}
async function syntheticModule(specifier, exports, context) {
  return new vm.SyntheticModule(Object.keys(exports), function () {
    for (const [name, value] of Object.entries(exports)) this.setExport(name, value);
  }, {context, identifier: 'sealed-test:' + specifier});
}

export async function prepareRefusal() {
  const sourcePath = path.join(r, 'prepare-baseline-contract-wholeflow-v03.mjs'), invocations = [];
  const adoption = JSON.parse(fs.readFileSync(path.join(boundaryDirectory, 'adoption-prerequisites.json'))).adoption;
  let writes = 0;
  const forbidden = () => {throw new Error('Unexpected post-gate operation in prepare refusal');};
  const context = vm.createContext({Buffer, process: {argv: ['node', sourcePath, '--meaning-adoption', adoption.record_ref]}});
  const modules = new Map([
    ['node:fs', {default: {readFileSync: forbidden, writeFileSync() {writes++; forbidden();}, mkdirSync() {writes++; forbidden();}}}],
    ['node:assert/strict', {default: assert}], ['node:path', {join: path.join, resolve: path.resolve, isAbsolute: path.isAbsolute}],
    ['./general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs', {ArtifactStore: class {constructor() {forbidden();}}, readPath: forbidden, readArtifact: forbidden}],
    ['./wholeflow-controller-proposal-v10/preflight.mjs', {inspectFormalCore: forbidden, inspectSourceManifest: forbidden, inspectLocalChecks: forbidden, inspectPlan: forbidden}],
    ['./wholeflow-controller-proposal-v14/inspection-worker.mjs', {inspectExecutionAsync: forbidden}],
    ['./wholeflow-dispatch-proposal-v01/runtime.mjs', {verifyRuntimeSelection: forbidden}],
    ['./wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs', {inspectCheckerAlignment: forbidden}],
    ['./wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs', {inspectMeaningAdoption: async value => {
      assert.equal(value, adoption.record_ref); invocations.push('synthetic_adoption_verification');
      throw new Error('Synthetic fresh adoption gate refusal');
    }}],
  ]);
  const module = new vm.SourceTextModule(fs.readFileSync(sourcePath, 'utf8'), {context, identifier: sourcePath,
    initializeImportMeta(meta) {meta.dirname = r; meta.filename = sourcePath;}, importModuleDynamically: forbidden});
  await module.link(specifier => {assert.ok(modules.has(specifier), specifier); return syntheticModule(specifier, modules.get(specifier), context);});
  let error = null; try {await module.evaluate();} catch (caught) {error = {name: caught.name, message: caught.message};}
  return saveScenario('prepare-refusal', {source: descriptor(sourcePath), error, invocations, writes});
}

export async function boundaryScenario(scenario) {
  const sourcePath = path.join(boundaryDirectory, 'adoption-boundary.mjs'), manifestPath = path.join(boundaryDirectory, 'adoption-prerequisites.json');
  const prerequisite = JSON.parse(fs.readFileSync(manifestPath)), files = new Map();
  for (const ref of [...prerequisite.files, descriptor(sourcePath), descriptor(manifestPath)])
    files.set(path.resolve(ref.record_ref), fs.readFileSync(ref.record_ref));
  const context = vm.createContext({Buffer}), inContext = vm.runInContext('(value) => JSON.parse(JSON.stringify(value))', context);
  let verifierCalls = 0;
  const readBytes = file => {const bytes = files.get(path.resolve(file)); assert.ok(bytes, 'Unbound sealed file: ' + file); return Buffer.from(bytes);};
  const virtualDescriptor = file => {file = path.resolve(file); const bytes = readBytes(file); return inContext({record_ref: file, sha256: hash(bytes), bytes: bytes.length});};
  const readArtifact = ref => {
    const bytes = readBytes(path.resolve(workspace, ref.record_ref));
    assert.equal(hash(bytes), ref.sha256, 'Pinned sealed bytes changed'); assert.equal(bytes.length, ref.bytes); return bytes;
  };
  if (scenario === 'gate-source-change') files.set(path.join(prerequisite.gate_directory, 'adoption.mjs'), Buffer.from('tampered gate source'));
  if (scenario === 'gate-proof-change') files.set(prerequisite.required_gate_refs['proof/final-001/stdout.tap'].record_ref, Buffer.from('TAP version 13\n1..0\n'));
  const gateModule = await syntheticModule('reviewed-verifier-stub', {verifyAdoption: async args => {
    verifierCalls++;
    assert.deepEqual(Object.keys(args), ['adoptionPath']); assert.equal(args.adoptionPath, prerequisite.adoption.record_ref);
    const record = JSON.parse(readBytes(args.adoptionPath));
    if (scenario === 'during-verification-change') {
      const target = prerequisite.files.find(ref => ref.record_ref.includes('actual18-001') && ref.record_ref.endsWith('checkpoint.json'));
      assert.ok(target); files.set(target.record_ref, Buffer.from('tampered during verification'));
    }
    return inContext({adoptionRef: {record_ref: path.relative(workspace, args.adoptionPath).replaceAll('\\', '/'),
      sha256: prerequisite.adoption.sha256, bytes: prerequisite.adoption.bytes}, record, refs: record.evidence.refs});
  }}, context);
  await gateModule.link(() => {throw new Error('Stub imports forbidden');}); await gateModule.evaluate();
  const modules = new Map([
    ['node:fs', {default: {realpathSync(file) {assert.ok(files.has(path.resolve(file))); return path.resolve(file);}}}],
    ['node:assert/strict', {default: assert}], ['node:path', {join: path.join, resolve: path.resolve, isAbsolute: path.isAbsolute}],
    ['node:url', {pathToFileURL}],
    ['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs', {
      readPath: file => ({descriptor: virtualDescriptor(file)}), readArtifact}],
  ]);
  const module = new vm.SourceTextModule(fs.readFileSync(sourcePath, 'utf8'), {context, identifier: sourcePath,
    initializeImportMeta(meta) {meta.dirname = boundaryDirectory; meta.filename = sourcePath;},
    importModuleDynamically(specifier) {
      assert.equal(specifier, pathToFileURL(path.join(prerequisite.gate_directory, 'adoption.mjs')).href);
      return gateModule;
    }});
  await module.link(specifier => {assert.ok(modules.has(specifier), specifier); return syntheticModule(specifier, modules.get(specifier), context);});
  await module.evaluate();
  let error = null, value = null;
  try {value = await module.namespace.inspectMeaningAdoption(scenario === 'synthetic-path'
    ? path.join(here, 'fixtures', 'synthetic-adoption.json') : prerequisite.adoption.record_ref);}
  catch (caught) {error = {name: caught.name, message: caught.message};}
  return saveScenario('boundary-' + scenario, {source: descriptor(sourcePath), error, verifier_calls: verifierCalls,
    record: value ? JSON.parse(JSON.stringify(value.record)) : null});
}
