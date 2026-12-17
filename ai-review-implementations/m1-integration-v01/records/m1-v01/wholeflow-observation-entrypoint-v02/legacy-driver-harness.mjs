// Test-only sealed module harness. It never imports a production environment/model/runtime module.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {createHash} from 'node:crypto';

const here = import.meta.dirname, records = path.resolve(here, '..');
export const driverPath = path.join(records, 'execute-baseline-contract-wholeflow-v03.mjs');
const preparePath = path.join(records, 'prepare-baseline-contract-wholeflow-v03.mjs');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const json = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const limits = {M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false};

export async function executeSyntheticScenario(scenario) {
  const base = path.join(here, 'fixtures'); fs.mkdirSync(base, {recursive: true});
  const owned = fs.mkdtempSync(path.join(base, scenario + '-')), r = path.join(owned, 'virtual-records');
  const directory = path.join(r, 'wholeflow-baseline-contract-actual-v03'), files = new Map(), logs = [], invocations = [];
  let serial = 0;
  const put = (file, bytes) => {
    file = path.resolve(file); const data = Buffer.isBuffer(bytes) ? bytes : Buffer.from(bytes);
    files.set(file, data); return {record_ref: file, sha256: sha(data), bytes: data.length};
  };
  const record = (name, value) => put(path.join(r, 'synthetic-records', String(++serial).padStart(6, '0') + '-' + name + '.json'), json(value));
  const readArtifact = ref => {
    assert.ok(ref && typeof ref.record_ref === 'string', 'Synthetic descriptor required');
    const bytes = files.get(path.resolve(ref.record_ref)); assert.ok(bytes, 'Unbound synthetic read: ' + ref.record_ref);
    assert.equal(sha(bytes), ref.sha256); assert.equal(bytes.length, ref.bytes); return Buffer.from(bytes);
  };
  const executionDriver = put(driverPath, fs.readFileSync(driverPath));
  const preparationScript = put(preparePath, fs.readFileSync(preparePath));
  const schedule = [];
  for (let repeat = 1; repeat <= 3; repeat++) for (let index = 0; index < 26; index++)
    for (const arm of (repeat + index) % 2 ? ['candidate', 'baseline'] : ['baseline', 'candidate']) {
      const case_id = 'MOCK-' + String(index + 1).padStart(2, '0');
      schedule.push({case_id, repeat, arm, slot_id: case_id + '-R' + repeat + '-' + arm});
    }
  const cases=Array.from({length:26},(_,i)=>({case_id:'MOCK-'+String(i+1).padStart(2,'0')}));
  const nextPlanRef=record('checker-input-plan',{schedule,cases,synthetic_only:true});
  const planRef = record('plan', {schedule,cases,preparation_source:nextPlanRef,synthetic_only: true});
  const evaluationRows = schedule.map((slot, index) => ({...slot, status: scenario === 'partial' && index > 0 ? 'not_run' : 'valid',
    conversation: record('conversation', {synthetic_only: true, slot_id: slot.slot_id}),
    actual_model_calls: scenario === 'partial' && index > 0 ? 0 : slot.arm === 'candidate' ? 7 : 5}));
  const evaluationValue = {schema_version: 'M1-WHOLEFLOW-PAIR-RESULT-0.1', execution_mode: 'live', plan: planRef,
    status: scenario === 'partial' ? 'incomplete' : 'valid', rows: evaluationRows,
    actual_model_calls: evaluationRows.reduce((total, row) => total + row.actual_model_calls, 0), ...limits};
  const evaluationRef = record('evaluation', evaluationValue);
  const reportRows = evaluationRows.map(row => ({...structuredClone(row), recorded_status: row.status,
    evidence_error: null, validity_errors: [], turns: [], reviews: [], user_final: 'not_run', approval_expanded: false}));
  if (scenario === 'row-unavailable') reportRows[9].status = 'unavailable';
  if (scenario === 'row-invalid') reportRows[9].status = 'invalid';
  if (scenario === 'missing-row') reportRows.pop();
  if (scenario === 'duplicate-slot') reportRows.at(-1).slot_id = reportRows[0].slot_id;
  const states = ['valid', 'invalid', 'unavailable', 'not_run', 'missing_record'];
  const counts = Object.fromEntries(states.map(status => [status, reportRows.filter(row => row.status === status).length]));
  const reportValue = {schema_version: 'M1-WHOLEFLOW-REPORT-0.1', evaluation: evaluationRef, plan: planRef,
    execution_mode: 'live', planned_conversations: 156, counts, rows: reportRows,
    actual_model_calls: evaluationValue.actual_model_calls,
    expectation_coverage: {planned_conversations: 156, compared_conversations: counts.valid,
      excluded_conversations: reportRows.length - counts.valid,
      excluded_by_status: Object.fromEntries(states.slice(1).map(status => [status, counts[status]]))}, ...limits};
  if (scenario === 'counts-mismatch') {reportValue.counts.valid = 155; reportValue.counts.unavailable = 1;}
  const savedReportValue = structuredClone(reportValue);
  if (scenario === 'saved-divergence') savedReportValue.expectation_coverage.compared_conversations = 155;
  const reportRef = record('report', savedReportValue);
  const markdownRef = put(path.join(r, 'synthetic-records/report.md'), Buffer.from('Synthetic local report only. No actual execution.\n'));
  const meaningAdoption = record('synthetic-adoption-not-authority', {synthetic_only: true});
  const adoptionPrerequisite = record('synthetic-prerequisite-not-authority', {synthetic_only: true});
  const adoptionBoundary = record('synthetic-boundary-source', {synthetic_only: true});
  const meaningSummary = record('synthetic-raw-summary', {exact_approved_field_match: false, next_stage_ready: false});
  const meaningReview = record('synthetic-root-review', {synthetic_only: true});
  const reporterContract = record('synthetic-report-contract', {files: [record('synthetic-reporter-source', {})],
    local_plan: record('synthetic-report-plan', {}), local_summary: record('synthetic-report-proof', {}),
    local_stdout: put(path.join(r, 'synthetic-records/report-proof.tap'), Buffer.from('Synthetic dependency only.\n'))});
  const alignmentPrerequisite=record('synthetic-alignment-prerequisite',{});
  const alignmentBoundary=record('synthetic-alignment-boundary',{});
  const alignment={status:'passed',prerequisiteRef:alignmentPrerequisite,boundaryRef:alignmentBoundary,planRef:nextPlanRef};
  const alignmentResult=record('synthetic-alignment-check',alignment);
  const coordinates = {planned_conversations: 156,
    args: {roots: [r], executionMode: 'live', planRef, directory: path.join(directory, 'execution'),
      environmentDirectory: path.join(directory, 'environment')},
    provenance: {execution_driver: executionDriver, preparation_script: preparationScript,
      checker_alignment_prerequisite:alignmentPrerequisite,checker_alignment_boundary:alignmentBoundary,checker_alignment_result:alignmentResult,
      meaning_adoption: meaningAdoption, meaning_adoption_prerequisites: adoptionPrerequisite,
      meaning_adoption_boundary: adoptionBoundary, meaning_actual_summary: meaningSummary,
      meaning_root_reason_review: meaningReview, report_contract: reporterContract}};
  put(path.join(directory, 'coordinates.json'), json(coordinates));
  if (scenario === 'binding-change') put(adoptionPrerequisite.record_ref, json({tampered: true}));
  if (scenario === 'boundary-change') put(adoptionBoundary.record_ref, json({tampered: true}));
  const fakeProcess = {argv: ['node', driverPath], exitCode: undefined, once(event) {assert.equal(event, 'SIGINT');}};
  const context = vm.createContext({Buffer, AbortController, process: fakeProcess,
    console: {log: message => logs.push(String(message))}});
  const inContext = vm.runInContext('(value) => JSON.parse(JSON.stringify(value))', context);
  class ArtifactStore {
    constructor(location) {this.location = path.resolve(location);}
    append(kind, value) {return put(path.join(this.location, String(++serial).padStart(6, '0') + '-' + kind + '.json'), json(value));}
  }
  const fakeFs = {
    readFileSync(file) {const bytes = files.get(path.resolve(file)); assert.ok(bytes, 'Unexpected filesystem read: ' + file); return Buffer.from(bytes);},
    writeFileSync(file, data, options) {
      file = path.resolve(file); assert.ok(file.startsWith(directory + path.sep), 'Write outside owned virtual run');
      assert.equal(options?.flag, 'wx'); assert.equal(files.has(file), false, 'No duplicate synthetic run'); put(file, Buffer.from(data));
    },
  };
  const modules = new Map([
    ['./wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs',{inspectCheckerAlignment:()=>{
      invocations.push('synthetic_checker_alignment');readArtifact(alignmentPrerequisite);return inContext(alignment);}}],
    ['node:fs', {default: fakeFs}], ['node:assert/strict', {default: assert}], ['node:path', {join: path.join, resolve: path.resolve}],
    ['./general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs', {ArtifactStore, readArtifact}],
    ['./wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs', {inspectMeaningAdoption: async adoptionPath => {
      invocations.push('synthetic_adoption_verification'); assert.equal(adoptionPath, meaningAdoption.record_ref);
      if (scenario === 'gate-refusal') throw new Error('Synthetic fresh adoption gate refusal');
      if (scenario === 'alignment-refusal') put(alignmentPrerequisite.record_ref,json({tampered_during_adoption:true}));
      return inContext({adoptionRef: meaningAdoption, prerequisiteRef: adoptionPrerequisite,
        boundaryRef: adoptionBoundary, refs: {summary: meaningSummary, root_review: meaningReview}});
    }}],
    ['./wholeflow-environment-proposal-v12/environment.mjs', {prepareWholeflowEnvironment: async () => {
      invocations.push('synthetic_environment'); return inContext({artifact: record('synthetic-environment', {}),
        result: {status: 'passed', actual_model_calls: 0, proof: record('synthetic-environment-proof', {})}});
    }}],
    ['./wholeflow-controller-proposal-v14/runner.mjs', {runPairSchedule: async () => {
      invocations.push('synthetic_evaluation'); return inContext({artifact: evaluationRef, result: evaluationValue});
    }}],
    ['./wholeflow-report-proposal-v09/report.mjs', {saveWholeflowReport: async () => {
      invocations.push('synthetic_report');
      if (scenario === 'report-error') throw new Error('Synthetic report generation exception');
      if (scenario === 'missing-report') return null;
      return inContext({report: reportValue, json: reportRef, markdown: markdownRef});
    }}],
  ]);
  const source = fs.readFileSync(driverPath, 'utf8');
  const module = new vm.SourceTextModule(source, {context, identifier: driverPath,
    initializeImportMeta(meta) {meta.filename = driverPath; meta.dirname = r;},
    importModuleDynamically() {throw new Error('No dynamic module or production runtime is permitted in this harness');}});
  const linked = [];
  await module.link(specifier => {
    assert.ok(modules.has(specifier), 'Production/non-allowlisted import is forbidden: ' + specifier);
    linked.push(specifier); const exports = modules.get(specifier);
    return new vm.SyntheticModule(Object.keys(exports), function () {
      for (const [name, value] of Object.entries(exports)) this.setExport(name, value);
    }, {context, identifier: 'test-only:' + specifier});
  });
  let error = null;
  try {await module.evaluate();} catch (caught) {error = {name: caught.name, message: caught.message};}
  const summaryBytes = files.get(path.join(directory, 'driver-summary.json'));
  const summary = summaryBytes ? JSON.parse(summaryBytes) : null;
  const snapshots = [];
  for (const [file, data] of files) if (file.startsWith(directory + path.sep)) {
    const destination = path.join(owned, 'captured', path.relative(directory, file));
    fs.mkdirSync(path.dirname(destination), {recursive: true}); fs.writeFileSync(destination, data, {flag: 'wx'});
    snapshots.push({virtual_path: file, saved_path: destination, sha256: sha(data), bytes: data.length});
  }
  const result = {scenario, source: executionDriver, preparation_source: preparationScript, linked_imports: linked,
    exact_source_executed_without_rewriting: true, real_runtime_modules_loaded: 0,
    actual_model_calls: 0, actual_probe_calls: 0, actual_auth_reads: 0, real_actual_folder_created: false,
    exit_code: fakeProcess.exitCode, error, summary, invocations, logs, snapshots,
    mock_observed_model_calls: evaluationValue.actual_model_calls, expected_evaluation: evaluationRef,
    expected_report: reportRef, original_mock_evaluation: evaluationValue, original_mock_report: savedReportValue};
  fs.writeFileSync(path.join(owned, 'scenario-result.json'), json(result), {flag: 'wx'});
  return result;
}
