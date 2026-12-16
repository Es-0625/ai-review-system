import test from 'node:test';
import assert from 'node:assert/strict';
import {executeSyntheticScenario} from './driver-harness.mjs';
import {prepareRefusal, boundaryScenario} from './adoption-harness.mjs';
import {prepareScenario} from './prepare-harness.mjs';

function common(result, {completed, observations = true}) {
  assert.equal(result.error, null);
  assert.equal(result.summary.execution_completed, completed);
  assert.equal(result.summary.evaluation_observations_completed, observations);
  assert.equal(result.summary.status, completed ? 'valid' : 'unavailable');
  assert.equal(result.exit_code, completed ? 0 : 1);
  assert.deepEqual(result.summary.evaluation, result.expected_evaluation);
  assert.equal(result.summary.actual_model_calls, result.mock_observed_model_calls);
  assert.equal(result.summary.automatic_retries, 0);
  assert.equal(result.summary.M1_complete, false); assert.equal(result.summary.R3_B, 'undetermined');
  assert.equal(result.summary.user_final, 'not_run'); assert.equal(result.summary.approval_expanded, false);
  assert.equal(result.actual_model_calls, 0); assert.equal(result.actual_probe_calls, 0); assert.equal(result.actual_auth_reads, 0);
  assert.equal(result.real_actual_folder_created, false); assert.equal(result.real_runtime_modules_loaded, 0);
  assert.deepEqual(result.invocations, ['synthetic_adoption_verification', 'synthetic_checker_alignment', 'synthetic_environment', 'synthetic_evaluation', 'synthetic_report']);
  assert.equal(result.summary.report_validation.status, completed ? 'passed' : 'failed');
  if (completed) assert.equal(result.summary.failure, null); else assert.ok(result.summary.failure?.message);
}

test('156 valid observations and a saved consistent report finish with exit zero', async () => {
  const r = await executeSyntheticScenario('success'); common(r, {completed: true});
  assert.equal(r.summary.counts.valid, 156); assert.equal(r.summary.report_validation.valid_conversations, 156);
  assert.equal(r.summary.actual_model_calls, 936); assert.deepEqual(r.summary.report.json, r.expected_report);
});
test('a report exception preserves completed observations but exits nonzero', async () => {
  const r = await executeSyntheticScenario('report-error'); common(r, {completed: false});
  assert.equal(r.summary.evaluation_status, 'valid'); assert.equal(r.summary.report, null);
  assert.match(r.summary.failure.message, /Synthetic report generation exception/);
});
test('a silently unavailable report row blocks success without changing its status', async () => {
  const r = await executeSyntheticScenario('row-unavailable'); common(r, {completed: false});
  assert.equal(r.summary.counts.unavailable, 1); assert.equal(r.summary.counts.valid, 155);
  assert.equal(r.original_mock_report.rows[9].status, 'unavailable'); assert.equal(r.original_mock_evaluation.rows[9].status, 'valid');
});
test('an invalid report row blocks success without promoting its status', async () => {
  const r = await executeSyntheticScenario('row-invalid'); common(r, {completed: false});
  assert.equal(r.summary.counts.invalid, 1); assert.equal(r.original_mock_report.rows[9].status, 'invalid');
});
test('a missing report blocks success and preserves the evaluation', async () => {
  const r = await executeSyntheticScenario('missing-report'); common(r, {completed: false});
  assert.equal(r.summary.report, null); assert.equal(r.summary.counts, null);
  assert.match(r.summary.failure.message, /saved JSON and Markdown report/);
});
test('a partial evaluation preserves not_run rows and exits nonzero', async () => {
  const r = await executeSyntheticScenario('partial'); common(r, {completed: false, observations: false});
  assert.equal(r.summary.evaluation_status, 'incomplete'); assert.equal(r.summary.actual_model_calls, 7);
  assert.equal(r.original_mock_evaluation.rows.filter(row => row.status === 'not_run').length, 155);
});
test('report status counts must equal the saved row counts', async () => {
  const r = await executeSyntheticScenario('counts-mismatch'); common(r, {completed: false});
  assert.match(r.summary.failure.message, /Report counts disagree/);
});
test('a missing report row cannot complete a 156 position run', async () => {
  const r = await executeSyntheticScenario('missing-row'); common(r, {completed: false});
  assert.equal(r.original_mock_report.rows.length, 155);
});
test('a duplicate report slot cannot replace the missing scheduled slot', async () => {
  const r = await executeSyntheticScenario('duplicate-slot'); common(r, {completed: false});
  assert.equal(new Set(r.original_mock_report.rows.map(row => row.slot_id)).size, 155);
});
test('the saved report must match the returned report before success', async () => {
  const r = await executeSyntheticScenario('saved-divergence'); common(r, {completed: false});
  assert.match(r.summary.failure.message, /Saved and returned reports differ/);
  assert.equal(r.original_mock_report.expectation_coverage.compared_conversations, 155);
});

test('execute fresh adoption refusal blocks environment and preserves gate failure', async () => {
  const r = await executeSyntheticScenario('gate-refusal');
  assert.match(r.error.message, /fresh adoption gate refusal/);
  assert.deepEqual(r.invocations, ['synthetic_adoption_verification']);
  assert.equal(r.summary, null);
  assert.ok(r.snapshots.some(x => x.virtual_path.includes('adoption-gate-failure')));
});
test('post-prepare prerequisite byte change blocks execute before environment', async () => {
  const r = await executeSyntheticScenario('binding-change');
  assert.ok(r.error); assert.deepEqual(r.invocations, []); assert.equal(r.summary, null);
  assert.ok(r.snapshots.some(x => x.virtual_path.includes('adoption-gate-failure')));
});
test('post-prepare adoption boundary byte change blocks execute before environment', async () => {
  const r = await executeSyntheticScenario('boundary-change');
  assert.ok(r.error); assert.deepEqual(r.invocations, []); assert.equal(r.summary, null);
});
test('prepare fresh adoption refusal precedes runtime selection and output creation', async () => {
  const r = await prepareRefusal();
  assert.match(r.error.message, /Synthetic fresh adoption gate refusal/);
  assert.deepEqual(r.invocations, ['synthetic_adoption_verification']);
  assert.equal(r.writes, 0); assert.equal(r.real_runtime_modules_loaded, 0);
});
test('pinned boundary accepts bounded adjudication and retains raw false flags', async () => {
  const r = await boundaryScenario('accepted'); assert.equal(r.error, null);
  assert.equal(r.verifier_calls, 1); assert.equal(r.record.original_trial_passed, false);
  assert.deepEqual(r.record.evidence.original_driver_flags,
    {final_adoption: true, exact_approved_field_match: false, next_stage_ready: false});
});
test('pinned boundary refuses a synthetic adoption path before verifier import', async () => {
  const r = await boundaryScenario('synthetic-path');
  assert.match(r.error.message, /Only the real root adoption/); assert.equal(r.verifier_calls, 0);
});
test('pinned boundary rejects changed gate source before verifier import', async () => {
  const r = await boundaryScenario('gate-source-change'); assert.ok(r.error); assert.equal(r.verifier_calls, 0);
});
test('pinned boundary rejects changed completed proof before verifier import', async () => {
  const r = await boundaryScenario('gate-proof-change'); assert.ok(r.error); assert.equal(r.verifier_calls, 0);
});
test('pinned boundary rechecks evidence after asynchronous verification', async () => {
  const r = await boundaryScenario('during-verification-change'); assert.ok(r.error); assert.equal(r.verifier_calls, 1);
});

test('sealed prepare binds the new runtime and proof while retaining the exact 26 case 156 position schedule', async () => {
  const r=await prepareScenario('success');assert.equal(r.error,null,JSON.stringify(r.error));
  assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment','synthetic_runtime_selection','sealed_checker_alignment','synthetic_create_directory','synthetic_preflight']);
  assert.deepEqual(r.prepared_plan.schedule,r.original_schedule);assert.equal(r.prepared_plan.cases.length,26);
  assert.equal(r.prepared_plan.cases.filter(v=>v.kind==='equivalent_expression').length,4);
  assert.equal(r.prepared_plan.budget_mode,'record_only');assert.equal(r.prepared_plan.whole_execution_deadline_ms,null);assert.equal(r.prepared_plan.automatic_retries,0);
  assert.equal(r.coordinates.planned_conversations,156);assert.equal(r.coordinates.M1_complete,false);assert.equal(r.real_actual_folder_created,false);
});
test('sealed prepare rejects changed R02 confirmation count before runtime selection or output creation', async () => {
  const r=await prepareScenario('wrong-r02');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('sealed prepare rejects missing passed local proof before runtime selection or output creation', async () => {
  const r=await prepareScenario('missing-proof');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});

test('sealed prepare rejects an incorrectly rebound next case before runtime or directories', async () => {
 const r=await prepareScenario('wrong-next-case');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('sealed prepare rejects a missing P02 continuity record before runtime or directories', async () => {
 const r=await prepareScenario('missing-continuity');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('sealed prepare rejects a pending scoped confirmation before runtime or directories', async () => {
 const r=await prepareScenario('pending-confirmation');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('sealed prepare rejects expanded scope approval before runtime or directories', async () => {
 const r=await prepareScenario('false-scope-approval');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('sealed prepare detects alignment drift during asynchronous runtime verification before directories', async () => {
 const r=await prepareScenario('during-runtime-change');assert.ok(r.error);assert.deepEqual(r.invocations,['synthetic_adoption_verification','sealed_checker_alignment','synthetic_runtime_selection','sealed_checker_alignment']);assert.equal(r.coordinates,null);
});
test('execute rechecks alignment after adoption and refuses drift before environment', async () => {
 const r=await executeSyntheticScenario('alignment-refusal');assert.ok(r.error);assert.equal(r.summary,null);
 assert.deepEqual(r.invocations,['synthetic_adoption_verification','synthetic_checker_alignment']);
 assert.ok(r.snapshots.some(x=>x.virtual_path.includes('adoption-gate-failure')));
});
