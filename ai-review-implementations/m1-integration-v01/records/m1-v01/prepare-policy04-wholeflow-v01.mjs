// Prepare the unchanged 26-case / 156-position comparison only after root adopts actual18.
// Preparation itself makes no environment/authentication/probe/model calls.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve, isAbsolute} from 'node:path';
import {ArtifactStore, readPath, readArtifact} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore, inspectSourceManifest, inspectLocalChecks, inspectPlan} from './wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExecutionAsync} from './wholeflow-controller-proposal-v12/inspection-worker.mjs';
import {verifyRuntimeSelection} from './wholeflow-dispatch-proposal-v01/runtime.mjs';
import {collectRun} from './d07-meaning-driver-v05/execution.mjs';

const r = import.meta.dirname, root = resolve(r, '../..'), workspace = resolve(root, '../..'), roots = [workspace];
const read = path => JSON.parse(fs.readFileSync(path));
const descriptor = path => readPath(path, {roots}).descriptor;
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const save = (path, value) => fs.writeFileSync(path, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});
const unchangedLimits = value => {
  assert.equal(value.user_final, 'not_run'); assert.equal(value.approval_expanded, false);
  assert.equal(value.R3_B, 'undetermined'); assert.equal(value.M1_complete, false);
};
function inspectReferencedFiles(value) {
  if (!value || typeof value !== 'object') return;
  if (Object.hasOwn(value, 'record_ref')) {readArtifact(value, {roots}); return;}
  for (const child of Object.values(value)) inspectReferencedFiles(child);
}
async function inspectMeaningAdoption(path) {
  assert.ok(isAbsolute(path), '--meaning-adoption requires an absolute JSON path');
  const adoptionRef = descriptor(path), adoption = decoded(adoptionRef);
  assert.equal(adoption.schema_version, 'M1-D07-MEANING-ADOPTION-0.1');
  assert.equal(adoption.status, 'adopted_for_development_comparison');
  assert.equal(adoption.scope, 'policy_for_next_fixed_development_comparison_not_user_final_or_M1');
  unchangedLimits(adoption);
  const runDirectory = resolve(r, 'd07-meaning-driver-v05/runs/actual18-001');
  assert.equal(adoption.actual_run_directory, runDirectory);
  const refs = adoption.refs;
  assert.ok(refs && typeof refs === 'object');
  const fixedPaths = {
    run_completion: join(runDirectory, 'execution/completion.json'), run_summary: join(runDirectory, 'execution/summary.json'),
    run_index: join(runDirectory, 'execution/result-index.json'), run_plan: join(runDirectory, 'plan.json'),
    run_freeze: join(runDirectory, 'freeze.json'),
    policy_implementation: join(r, 'd07-meaning-policy-v04/implementation-manifest.json'),
    driver_implementation: join(r, 'd07-meaning-driver-v05/implementation-manifest.json'),
  };
  for (const [key, expectedPath] of Object.entries(fixedPaths)) assert.deepEqual(refs[key], descriptor(expectedPath), key);
  for (const key of ['approved_scope', 'comparison', 'root_reason_review']) assert.ok(refs[key]?.record_ref, key);
  for (const ref of Object.values(refs)) readArtifact(ref, {roots});
  const completion = decoded(refs.run_completion), index = decoded(refs.run_index), plan = decoded(refs.run_plan), freeze = decoded(refs.run_freeze);
  assert.deepEqual(completion.index, refs.run_index); assert.deepEqual(completion.summary, refs.run_summary);
  assert.deepEqual(index.freeze, refs.run_freeze); assert.deepEqual(freeze.plan, refs.run_plan);
  assert.deepEqual(plan.expectations, refs.approved_scope);
  readArtifact(plan.approval, {roots}); readArtifact(plan.subjects, {roots});
  for (const ref of freeze.files) readArtifact(ref, {roots});
  // These reviewed implementation manifests use paths relative to their exact version directory.
  const implementationBases = {policy_implementation: join(r, 'd07-meaning-policy-v04'),
    driver_implementation: join(r, 'd07-meaning-driver-v05')};
  for (const [key, base] of Object.entries(implementationBases)) for (const file of decoded(refs[key]).files) {
    const current = descriptor(resolve(base, file.path));
    assert.deepEqual(current, {record_ref: resolve(base, file.path), sha256: file.sha256, bytes: file.bytes});
    assert.ok(freeze.files.some(bound => JSON.stringify(bound) === JSON.stringify(current)), 'Implementation source absent from frozen actual18');
  }
  for (const base of Object.values(implementationBases)) {
    const pins = descriptor(join(base, 'source-pins.json'));
    assert.ok(freeze.files.some(bound => JSON.stringify(bound) === JSON.stringify(pins)), 'Source pins absent from frozen actual18');
  }
  assert.equal(plan.policy_version, 'D07-MEANING-POLICY-0.4');
  assert.equal(plan.schema_version, 'D07-MEANING-DRIVER-0.5');
  const summary = await collectRun({runDirectory});
  assert.deepEqual(summary, decoded(refs.run_summary));
  unchangedLimits(summary); assert.equal(summary.execution_mode, 'live');
  assert.equal(summary.status, 'completed_observations_pending_root_review'); assert.equal(summary.final_adoption, true);
  assert.deepEqual(summary.counts, {planned: 18, attempted: 18, valid: 18, invalid: 0, unavailable: 0, not_run: 0});
  assert.equal(summary.actual_model_calls, 18); assert.equal(summary.simulated_model_calls, 0);
  assert.equal(plan.planned_slots, 18); assert.equal(plan.repetitions_per_identical_original, 3);
  assert.equal(plan.unique_originals, 6); assert.equal(plan.automatic_retry, 0); assert.equal(plan.slots.length, 18);
  assert.equal(index.checkpoints.length, 18); assert.equal(summary.slots.length, 18);
  assert.deepEqual(summary.slots.map(slot => slot.slot_id), plan.slots.map(slot => slot.slot_id));
  assert.deepEqual(summary.field_comparison_counts, {expected: 27, observed: 27, matched: 27, mismatched: 0, not_evaluated: 0});
  assert.equal(summary.field_checks.length, 27); assert.ok(summary.field_checks.every(check => check.status === 'matched'));
  assert.equal(summary.exact_approved_field_match, true); assert.equal(summary.repeat_stability.length, 6);
  assert.ok(summary.repeat_stability.every(group => group.valid_repeats === 3 &&
    ['requirement_stable', 'observed_stable', 'future_stable', 'verdicts_stable'].every(key => group[key] === true)));
  assert.equal(new Set(summary.field_checks.map(check => check.original_slot_id + ':' + check.field)).size, 9);
  assert.deepEqual(adoption.declarations, {planned_slots: 18, valid_slots: 18, approved_positions: 9,
    planned_field_comparisons: 27, matched_field_comparisons: 27, stable_groups: 6, repetitions: 3, automatic_retry: 0});
  const review = decoded(refs.root_reason_review);
  assert.equal(review.status, 'consistent_with_existing_U01_scope');
  assert.equal(review.review_kind, 'AI_source_comparison_of_existing_scoped_user_permission');
  unchangedLimits(review); assert.ok(review.refs && Object.keys(review.refs).length > 0);
  inspectReferencedFiles(review.refs); inspectReferencedFiles(decoded(refs.comparison));
  // This separate root record does not edit the driver's deliberately false next_stage_ready.
  assert.equal(summary.next_stage_ready, false);
  return {adoptionRef, refs};
}

const cli = process.argv.slice(2);
assert.equal(cli.length, 2, 'Usage: node prepare-policy04-wholeflow-v01.mjs --meaning-adoption <absolute JSON path>');
assert.equal(cli[0], '--meaning-adoption');
const adoption = await inspectMeaningAdoption(cli[1]);
const formalCore = {root, planDirectory: join(r, 'formal-plan-09'), runDirectory: join(r, 'formal-run-09')};
const formal = inspectFormalCore(formalCore);
const input = read(join(r, 'wholeflow-input-contract-v02/summary.json'));
assert.equal(input.status, 'passed'); assert.equal(input.planned_conversations, 156); assert.equal(input.R02_confirmations, 4);
const planned = inspectPlan(input.input_contract_candidate, roots);
assert.equal(planned.preparation_only, true); assert.equal(planned.execution_authority, false);
assert.equal(planned.cases.length, 26); assert.equal(planned.schedule.length, 156);
assert.equal(planned.cases.filter(item => item.kind === 'equivalent_expression').length, 4);
const sourceManifestRef = read(join(r, 'wholeflow-policy04-source-freeze-v01/descriptor.json'));
const sourceInspection = inspectSourceManifest(sourceManifestRef, roots);
const localSummary = read(join(r, 'wholeflow-policy04-local-proof-v01/summary.json'));
assert.equal(localSummary.status, 'passed'); assert.deepEqual(localSummary.source_manifest, sourceManifestRef);
assert.equal(sourceInspection.files, localSummary.source_files);
const localProofRef = localSummary.proof;
assert.equal(inspectLocalChecks(localProofRef, sourceManifestRef, roots).checks, 8);
const localProof = decoded(localProofRef), reporterCheck = localProof.checks.find(check => check.role === 'controller');
assert.equal(localProof.additional_boundary_checks.length, 1);
const boundaryCheck = localProof.additional_boundary_checks[0], boundaryPlan = decoded(boundaryCheck.plan), boundarySummary = decoded(boundaryCheck.summary);
assert.equal(boundarySummary.status, 'passed'); assert.equal(boundarySummary.exit_code, 0); assert.equal(boundarySummary.source_unchanged, true);
assert.equal(boundarySummary.complete_fixed_suite, true); assert.equal(boundaryPlan.expected_tests, 11);
assert.equal(boundaryPlan.repetitions, 1); assert.equal(boundaryPlan.automatic_retry, false);
assert.deepEqual(boundarySummary.counts, {tests: 11, suites: 0, pass: 11, fail: 0, cancelled: 0, skipped: 0, todo: 0});
assert.equal(boundarySummary.actual_model_calls, 0); readArtifact(boundaryCheck.stdout, {roots});
assert.deepEqual(boundarySummary.artifacts['plan.json'], boundaryCheck.plan);
assert.deepEqual(boundarySummary.artifacts['stdout.tap'], boundaryCheck.stdout);
for (const [path, digest] of Object.entries(boundaryPlan.source_sha256)) assert.equal(descriptor(path).sha256, digest);
for (const role of ['conversation', 'controller']) assert.deepEqual(localProof.checks.find(check => check.role === role).additional_checks, [boundaryCheck]);
const reportPlan = decoded(reporterCheck.plan), reportSummary = decoded(reporterCheck.summary);
assert.equal(reportPlan.expected_tests, 55); assert.equal(reportSummary.counts.tests, 55);
const reporterFiles = [join(r, 'wholeflow-report-proposal-v07/report.mjs'), join(r, 'wholeflow-report-proposal-v04/expectations.mjs')].map(descriptor);
for (const file of reporterFiles) assert.equal(reportPlan.source_sha256[file.record_ref], file.sha256);
const reporterContract = {schema_version: 'M1-WHOLEFLOW-REPORT-CONTRACT-0.1', files: reporterFiles,
  local_plan: reporterCheck.plan, local_summary: reporterCheck.summary, local_stdout: reporterCheck.stdout,
  consistency_scope: 'structured judgments; natural-language equivalence needs separate comparison',
  accuracy_scope: 'AI provisional comparison; user final required', missing_outcomes_remain_in_denominator: true,
  correction_unit: 'criterion_violation_rows_not_unique_errors', user_final: 'not_run', approval_expanded: false};
const runtimeSelectionSource = descriptor(join(r, 'd07-runtime-observation-v01/selection.json'));
const runtimeSelection = await verifyRuntimeSelection(decoded(runtimeSelectionSource));
assert.equal(runtimeSelection.executable, resolve(decoded(runtimeSelectionSource).executable));
const directory = join(r, 'wholeflow-policy04-actual-v01');
assert.equal(fs.existsSync(directory), false, 'Never reuse a wholeflow actual directory');
fs.mkdirSync(directory);
const store = new ArtifactStore(join(directory, 'records')), reporterRef = store.append('report-contract', reporterContract);
const requestPath = join(directory, 'captured-execution-request.md');
fs.writeFileSync(requestPath, '# Captured execution instruction\n\n1차목표까지 진행하자\n\n기존 각 표현·판정의 승인 범위는 그대로다. 이 실행은 출력 의미, R3-B 또는 M1 완료에 대한 사용자 확인을 대신하지 않는다.\n', {flag: 'wx'});
const requestRef = descriptor(requestPath);
const plan = {...planned, source_manifest: sourceManifestRef, preparation_only: false, execution_authority: true,
  preparation_source: input.input_contract_candidate, report_contract: reporterRef,
  actual_execution_scope: 'fixed_26_development_cases_both_arms_three_repetitions_156_conversations',
  input_approval_scope: 'Existing exact 26 inputs and four R02 expression confirmations unchanged; no output or policy approval expansion'};
assert.deepEqual(plan.cases, planned.cases); assert.deepEqual(plan.schedule, planned.schedule);
const planRef = store.append('actual-plan', plan); inspectPlan(planRef, roots);
const permissionRef = store.append('permission', {schema_version: 'M1-WHOLEFLOW-LIVE-PERMISSION-0.1', live_evaluation: true, environment_probe: true,
  scope: 'whole_conversation_evaluation', plan: planRef, source_manifest: sourceManifestRef, local_proof: localProofRef,
  user_message: requestRef, authorization_quote: '1차목표까지 진행하자', planned_conversations: 156, repetitions: 3,
  budget_mode: 'record_only', whole_execution_deadline_ms: null, automatic_retries: 0,
  user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined'});
const controlFile = join(directory, 'control.json');
save(controlFile, {schema_version: 'M1-WHOLEFLOW-CONTROL-0.1', action: 'none', authorized: true,
  plan: planRef, permission: permissionRef, source_manifest: sourceManifestRef});
const args = {roots, executionMode: 'live', planRef, sourceManifestRef, permissionRef, controlFile, formalCore, localProofRef,
  runtimeSelection, environmentDirectory: join(directory, 'environment'), directory: join(directory, 'execution')};
const provenance = {formal_candidate_sha256: formal.candidate_sha256,
  formal_proof: descriptor(join(formalCore.runDirectory, 'full-local-proof.json')),
  meaning_adoption: adoption.adoptionRef, meaning_actual_summary: adoption.refs.run_summary, meaning_root_reason_review: adoption.refs.root_reason_review,
  report_contract: reporterRef, preparation_script: descriptor(import.meta.filename),
  execution_driver: descriptor(join(r, 'execute-policy04-wholeflow-v01.mjs')), runtime_selection_source: runtimeSelectionSource,
  input_contract_summary: descriptor(join(r, 'wholeflow-input-contract-v02/summary.json')),
  source_closure: descriptor(join(r, 'wholeflow-policy04-source-freeze-v01/manifest.json')),
  local_proof_summary: descriptor(join(r, 'wholeflow-policy04-local-proof-v01/summary.json'))};
try {
  const inspection = await inspectExecutionAsync(args, {environmentRequired: false});
  const preflight = store.append('preflight', inspection);
  save(join(directory, 'coordinates.json'), {schema_version: 'M1-WHOLEFLOW-ACTUAL-COORDINATES-0.1', args, provenance, preflight,
    planned_conversations: 156, actual_model_calls: 0, environment_checked: false, automatic_retries: 0,
    M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false});
  console.log(JSON.stringify({status: 'prepared', planned_conversations: 156, preflight: 'passed', actual_model_calls: 0, M1_complete: false}));
} catch (error) {
  store.append('preparation-failure', {status: 'unavailable', error: {code: error.code ?? null, message: error.message}, inspection: error.inspection ?? null,
    actual_model_calls: 0, M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false});
  throw error;
}
