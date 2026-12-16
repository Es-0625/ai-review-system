// One fixed 156-position run. The controller stops after the first invalid/unavailable outcome.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve} from 'node:path';
import {ArtifactStore, readArtifact} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {prepareWholeflowEnvironment} from './wholeflow-environment-proposal-v12/environment.mjs';
import {runPairSchedule} from './wholeflow-controller-proposal-v14/runner.mjs';
import {saveWholeflowReport} from './wholeflow-report-proposal-v09/report.mjs';
import {inspectMeaningAdoption} from './wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectCheckerAlignment} from './wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs';

const r = import.meta.dirname, directory = join(r, 'wholeflow-baseline-contract-actual-v03');
const coordinates = JSON.parse(fs.readFileSync(join(directory, 'coordinates.json'))), args = coordinates.args, roots = args.roots;
assert.equal(process.argv.length, 2, 'This fixed driver accepts no scope overrides');
assert.equal(args.executionMode, 'live'); assert.equal(coordinates.planned_conversations, 156);
const adoptionStore = new ArtifactStore(join(directory, 'adoption-gate-records'));
try {
  for (const ref of Object.values(coordinates.provenance)) if (ref?.record_ref) readArtifact(ref, {roots});
  assert.equal(coordinates.provenance.execution_driver.record_ref, resolve(import.meta.filename));
  const adoption = await inspectMeaningAdoption(coordinates.provenance.meaning_adoption.record_ref);
  assert.deepEqual(adoption.adoptionRef, coordinates.provenance.meaning_adoption);
  assert.deepEqual(adoption.prerequisiteRef, coordinates.provenance.meaning_adoption_prerequisites);
  assert.deepEqual(adoption.boundaryRef, coordinates.provenance.meaning_adoption_boundary);
  assert.deepEqual(adoption.refs.summary, coordinates.provenance.meaning_actual_summary);
  assert.deepEqual(adoption.refs.root_review, coordinates.provenance.meaning_root_reason_review);
  // Recheck exact input/checker continuity after the asynchronous adoption boundary.
  const alignment = inspectCheckerAlignment();
  assert.deepEqual(alignment.prerequisiteRef, coordinates.provenance.checker_alignment_prerequisite);
  assert.deepEqual(alignment.boundaryRef, coordinates.provenance.checker_alignment_boundary);
  assert.deepEqual(alignment, JSON.parse(readArtifact(coordinates.provenance.checker_alignment_result, {roots})));
  const nextPlan = JSON.parse(readArtifact(alignment.planRef, {roots}));
  const actualPlan = JSON.parse(readArtifact(args.planRef, {roots}));
  assert.deepEqual(actualPlan.preparation_source, alignment.planRef);
  assert.deepEqual(actualPlan.cases, nextPlan.cases); assert.deepEqual(actualPlan.schedule, nextPlan.schedule);
} catch (error) {
  adoptionStore.append('adoption-gate-failure', {status: 'unavailable', message: error.message,
    actual_model_calls: 0, actual_probe_calls: 0, M1_complete: false, R3_B: 'undetermined',
    user_final: 'not_run', approval_expanded: false});
  throw error;
}
const reportContract = JSON.parse(readArtifact(coordinates.provenance.report_contract, {roots}));
for (const ref of reportContract.files) readArtifact(ref, {roots});
for (const ref of [reportContract.local_plan, reportContract.local_summary, reportContract.local_stdout]) readArtifact(ref, {roots});
const store = new ArtifactStore(join(directory, 'driver-records'));
fs.writeFileSync(join(directory, 'driver-started.json'), JSON.stringify({started_at: new Date().toISOString(), planned_conversations: 156,
  automatic_retries: 0}, null, 2) + '\n', {flag: 'wx'});
const abort = new AbortController();
process.once('SIGINT', () => abort.abort(new Error('Operator interrupted actual whole conversation evaluation')));
let environment = null, evaluation = null, report = null, savedReport = null, failure = null;
let reportValidation = {status: 'not_run', reason: 'No final report has been checked'};
function inspectFinalReport() {
  assert.ok(report?.json && report?.markdown && report?.report, 'A saved JSON and Markdown report are required');
  savedReport = JSON.parse(readArtifact(report.json, {roots}));
  assert.ok(readArtifact(report.markdown, {roots}).length > 0, 'Saved Markdown report is empty');
  assert.deepEqual(savedReport, report.report, 'Saved and returned reports differ');
  const observed = JSON.parse(readArtifact(evaluation.artifact, {roots}));
  assert.deepEqual(observed, evaluation.result, 'Saved and returned evaluations differ');
  const plan = JSON.parse(readArtifact(args.planRef, {roots}));
  assert.equal(plan.schedule.length, 156);
  assert.equal(observed.schema_version, 'M1-WHOLEFLOW-PAIR-RESULT-0.1');
  assert.equal(observed.status, 'valid', 'The evaluation contains incomplete observations');
  assert.deepEqual(observed.plan, args.planRef);
  assert.equal(savedReport.schema_version, 'M1-WHOLEFLOW-REPORT-0.1');
  assert.deepEqual(savedReport.evaluation, evaluation.artifact);
  assert.deepEqual(savedReport.plan, args.planRef);
  assert.equal(savedReport.execution_mode, args.executionMode);
  assert.equal(savedReport.planned_conversations, 156);
  for (const value of [observed, savedReport]) {
    assert.equal(value.user_final, 'not_run'); assert.equal(value.approval_expanded, false);
    assert.equal(value.R3_B, 'undetermined'); assert.equal(value.M1_complete, false);
    assert.equal(value.rows.length, 156);
    assert.equal(new Set(value.rows.map(row => row.slot_id)).size, 156);
  }
  const states = ['valid', 'invalid', 'unavailable', 'not_run', 'missing_record'];
  const counts = Object.fromEntries(states.map(status => [status, savedReport.rows.filter(row => row.status === status).length]));
  assert.deepEqual(savedReport.counts, counts, 'Report counts disagree with its final rows');
  assert.deepEqual(counts, {valid: 156, invalid: 0, unavailable: 0, not_run: 0, missing_record: 0}, 'Every final report row must be valid');
  for (let index = 0; index < 156; index++) {
    const expected = plan.schedule[index], row = savedReport.rows[index], original = observed.rows[index];
    for (const key of ['slot_id', 'case_id', 'repeat', 'arm']) {
      assert.equal(original[key], expected[key], 'Evaluation schedule identity mismatch');
      assert.equal(row[key], expected[key], 'Report schedule identity mismatch');
    }
    assert.equal(original.status, 'valid'); assert.equal(row.recorded_status, original.status);
    assert.deepEqual(row.conversation, original.conversation);
    assert.equal(row.actual_model_calls, original.actual_model_calls);
    assert.ok(row.actual_model_calls === null || Number.isSafeInteger(row.actual_model_calls) && row.actual_model_calls >= 0);
    assert.equal(row.evidence_error, null); assert.deepEqual(row.validity_errors, []);
    assert.equal(row.user_final, 'not_run'); assert.equal(row.approval_expanded, false);
  }
  const calls = savedReport.rows.every(row => Number.isSafeInteger(row.actual_model_calls))
    ? savedReport.rows.reduce((total, row) => total + row.actual_model_calls, 0) : null;
  assert.equal(savedReport.actual_model_calls, calls); assert.equal(observed.actual_model_calls, calls);
  assert.equal(savedReport.expectation_coverage.planned_conversations, 156);
  assert.equal(savedReport.expectation_coverage.compared_conversations, 156);
  assert.equal(savedReport.expectation_coverage.excluded_conversations, 0);
  assert.deepEqual(savedReport.expectation_coverage.excluded_by_status, {invalid: 0, unavailable: 0, not_run: 0, missing_record: 0});
  return {status: 'passed', report: report.json, valid_conversations: 156, counts};
}
try {
  console.log(JSON.stringify({phase: 'environment_probe_start', model_turn_permitted: false}));
  environment = await prepareWholeflowEnvironment({...args, signal: abort.signal});
  store.append('environment-return', environment);
  console.log(JSON.stringify({phase: 'environment_probe_complete', status: environment.result.status, actual_model_calls: environment.result.actual_model_calls}));
  if (environment.result.status === 'passed') {
    console.log(JSON.stringify({phase: 'whole_conversation_start', planned: 156, automatic_retries: 0}));
    evaluation = await runPairSchedule({...args, environmentRef: environment.result.proof, signal: abort.signal});
    store.append('evaluation-return', evaluation);
    for (const ref of reportContract.files) readArtifact(ref, {roots});
    reportValidation = {status: 'pending', reason: 'Report creation and final row validation are in progress'};
    report = saveWholeflowReport({evaluationRef: evaluation.artifact, roots, directory: join(directory, 'report-records')});
    store.append('report-return', {json: report?.json ?? null, markdown: report?.markdown ?? null});
    reportValidation = inspectFinalReport();
    store.append('report-validation', reportValidation);
  }
} catch (error) {
  failure = {code: error.code ?? null, message: error.message, inspection: error.inspection ?? null};
  if (reportValidation.status === 'pending') reportValidation = {status: 'failed', reason: error.message};
  store.append('driver-failure', failure);
}
const calls = environment?.result.actual_model_calls === 0 && evaluation ? evaluation.result.actual_model_calls :
  !evaluation && environment?.result.status !== 'passed' ? environment?.result.actual_model_calls ?? null : null;
const observationsCompleted = evaluation?.result?.status === 'valid' && Array.isArray(evaluation.result.rows)
  && evaluation.result.rows.length === 156 && evaluation.result.rows.every(row => row.status === 'valid');
const executionCompleted = !failure && observationsCompleted && reportValidation.status === 'passed';
const summary = {schema_version: 'M1-WHOLEFLOW-ACTUAL-DRIVER-0.1',
  status: executionCompleted ? 'valid' : 'unavailable',
  planned_conversations: 156, environment: environment?.artifact ?? null, evaluation: evaluation?.artifact ?? null,
  report: report ? {json: report.json ?? null, markdown: report.markdown ?? null} : null, counts: savedReport?.counts ?? null,
  actual_model_calls: calls, automatic_retries: 0, failure,
  evaluation_status: evaluation?.result?.status ?? null,
  evaluation_observations_completed: observationsCompleted,
  report_validation: reportValidation, execution_completed: executionCompleted,
  R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false};
fs.writeFileSync(join(directory, 'driver-summary.json'), JSON.stringify(summary, null, 2) + '\n', {flag: 'wx'});
console.log(JSON.stringify({phase: 'driver_terminal', status: summary.status, counts: summary.counts, actual_model_calls: calls, M1_complete: false}));
process.exitCode = summary.execution_completed ? 0 : 1;
