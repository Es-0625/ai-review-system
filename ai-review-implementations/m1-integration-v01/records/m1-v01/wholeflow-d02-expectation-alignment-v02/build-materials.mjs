// One-shot local artifact derivation. No runtime selection or actual preparation.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve} from 'node:path';
import {readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), workspace = resolve(r, '../../../..');
const roots = [workspace], p = join(workspace, 'ai-review-runs/m1-completion-v01');
const read = file => JSON.parse(fs.readFileSync(file));
const desc = file => readPath(file, {roots}).descriptor;
const save = (file, value) => fs.writeFileSync(file, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});
const scopeChange = {json_pointer: '/provenance/original_checkpoints/0/scope', old: 'supported', new: 'unclear'};
const oldPlanRef = desc(join(r, 'wholeflow-input-contract-v02/records/000002-input-contract-candidate.json'));
const oldPlan = read(oldPlanRef.record_ref), originalConfirmations = oldPlan.cases.filter(c => c.kind === 'equivalent_expression')
  .map(c => ({case_id: c.case_id, confirmation: c.equivalence_confirmation}));
fs.mkdirSync(join(here, 'cases'));
fs.mkdirSync(join(here, 'comparison-fixtures'));
const cases = {};
for (const id of ['D02', 'P02']) {
  const original = oldPlan.cases.find(c => c.case_id === id).data;
  const bytes = fs.readFileSync(original.record_ref), text = bytes.toString('utf8');
  const marker = text.indexOf('"original_checkpoints": [');
  assert.ok(marker > 0);
  const index = text.indexOf('"scope": "supported"', marker);
  assert.ok(index > marker);
  let revised = text.slice(0, index) + text.slice(index).replace('"scope": "supported"', '"scope": "unclear"');
  const originalData = JSON.parse(text), expected = structuredClone(originalData);
  assert.equal(expected.provenance.original_checkpoints[0].checkpoint_id, 'initial');
  assert.equal(expected.provenance.original_checkpoints[0].scope, 'supported');
  expected.provenance.original_checkpoints[0].scope = 'unclear';
  assert.equal(originalData.mandatory_semantics[1].item_id, id + '-initial-STATE');
  assert.equal(originalData.schedule.checkpoints[0].mandatory_semantics[1].item_id, id + '-initial-STATE');
  const oldDescription = originalData.mandatory_semantics[1].description;
  assert.equal(originalData.schedule.checkpoints[0].mandatory_semantics[1].description, oldDescription);
  assert.ok(oldDescription.startsWith('이 단계의 기존 개발 기획 기대: '));
  assert.equal(oldDescription.split('"scope": "supported"').length, 2);
  const newDescription = oldDescription.replace('이 단계의 기존 개발 기획 기대: ', '이 단계의 현재 검사 기대: ')
    .replace('"scope": "supported"', '"scope": "unclear"');
  assert.equal(revised.split(JSON.stringify(oldDescription)).length, 3);
  revised = revised.replaceAll(JSON.stringify(oldDescription), JSON.stringify(newDescription));
  expected.schedule.checkpoints[0].mandatory_semantics[1].description = newDescription;
  expected.mandatory_semantics[1].description = newDescription;
  const changes = [scopeChange,
    {json_pointer: '/schedule/checkpoints/0/mandatory_semantics/1/description', old: oldDescription, new: newDescription},
    {json_pointer: '/mandatory_semantics/1/description', old: oldDescription, new: newDescription}];
  assert.deepEqual(JSON.parse(revised), expected);
  const file = join(here, 'cases', id + '.json');
  fs.writeFileSync(file, revised, {flag: 'wx'});
  assert.equal(Buffer.byteLength(text) - Buffer.byteLength(revised), 2 + 2 * (Buffer.byteLength(oldDescription) - Buffer.byteLength(newDescription)));
  cases[id] = {original, next: desc(file), permitted_changes: changes};
  save(join(here, 'comparison-fixtures', id + '-schedule.json'), expected.schedule);
}
const originalConfirmation = originalConfirmations.find(c => c.case_id === 'P02').confirmation;
const continuity = {...read(originalConfirmation.record_ref), case_sha256: cases.P02.next.sha256,
  binding_kind: 'checker_only_derivation', original_confirmation: originalConfirmation,
  original_case: cases.P02.original, new_case: cases.P02.next, permitted_changes: cases.P02.permitted_changes,
  no_new_user_confirmation: true};
const continuityFile = join(here, 'P02-confirmation-continuity.json');
save(continuityFile, continuity);
const nextPlan = structuredClone(oldPlan);
for (const id of ['D02', 'P02']) nextPlan.cases.find(c => c.case_id === id).data = cases[id].next;
nextPlan.cases.find(c => c.case_id === 'P02').equivalence_confirmation = desc(continuityFile);
const contract = join(r, 'wholeflow-input-contract-v04');
fs.mkdirSync(contract); fs.mkdirSync(join(contract, 'records'));
const nextPlanFile = join(contract, 'records/000002-input-contract-candidate.json');
save(nextPlanFile, nextPlan);
// This is the real unchanged inspector, on the exact newly written plan.
assert.deepEqual(inspectPlan(desc(nextPlanFile), roots), nextPlan);
const validationFile = join(contract, 'plan-validation.json');
save(validationFile, {status: 'passed', method: 'real inspectPlan on exact new artifact',
  inspector: desc(join(r, 'wholeflow-controller-proposal-v10/preflight.mjs')), plan: desc(nextPlanFile),
  cases: 26, planned_conversations: 156, original_confirmation_refs: originalConfirmations,
  actual_model_calls: 0, actual_probe_calls: 0, real_prepare: false, execution_authority: false});
const oldSummaryFile = join(r, 'wholeflow-input-contract-v02/summary.json');
save(join(contract, 'summary.json'), {...read(oldSummaryFile), input_contract_candidate: desc(nextPlanFile),
  derivation: {source_summary: desc(oldSummaryFile), source_plan: oldPlanRef, validation: desc(validationFile),
    description: 'Next-run checker revision only. Each D02/P02 initial scope and its two STATE descriptions are aligned in exactly three declared fields, plus P02 checker-only confirmation continuity binding. No new user confirmation or output approval.',
    original_confirmation_refs: originalConfirmations, no_new_user_confirmation: true,
    model_output_approval: false, historical_trial_regraded_as_pass: false}});
const rulesFile = join(r, 'general-m07-candidate-proposal-v02/candidate/vendor/basis/f01-rules-v07.json');
const rules = read(rulesFile), originalDriverFile = join(r, 'wholeflow-policy05-actual-v01/driver-summary.json');
const driver = read(originalDriverFile), scoped = join(p, 'whole05-d02-confirmation-v01/confirmation.json');
const raw = join(r, 'wholeflow-policy05-actual-v01/execution/D02-R1-candidate/transports/role-0001-f01_generation/output.raw.json');
const metadata = {schema_version: 'M1-CHECKER-EXPECTATION-ALIGNMENT-0.2',
  scope: 'next_run_checker_revision_only', cases, old_plan: oldPlanRef, next_plan: desc(nextPlanFile),
  old_input_summary: desc(oldSummaryFile), input_summary: desc(join(contract, 'summary.json')),
  P02_continuity: desc(continuityFile), original_confirmations: originalConfirmations,
  rules: desc(rulesFile), rule_evidence: {version: rules.rules_version, json_pointers: ['/scope_rules/0', '/scope_rules/1', '/scope_rules/2'], text: rules.scope_rules},
  reasoning: {
    D02: 'initial_sources[0].lines[0] says the task must still be chosen; no concrete work target/action is given. Subsequent choices explicitly depend on earlier answers.',
    P02: 'initial_sources[0].lines[0] likewise says the work to review has not been chosen. Original expression-equivalence confirmation and all prompt-visible material remain unchanged.',
    later_checkpoints: 'After A01 supplies the task, original supported expectations are retained byte-for-byte.',
    duplicated_descriptive_expectations: 'Current initial STATE descriptions in the schedule and fallback mandatory_semantics both express scope unclear. Exact prior supported descriptions remain only in historical original/v01 refs. These checker representations add no model input or user approval.'},
  previous_version: {result: desc(join(r, 'wholeflow-d02-expectation-alignment-v01/result.json')),
    focused_proof: desc(join(r, 'wholeflow-d02-expectation-alignment-v01/proof/green-001/summary.json')),
    original_red_proof: desc(join(r, 'wholeflow-d02-expectation-alignment-v01/proof/red-001/summary.json')),
    cases: Object.fromEntries(['D02', 'P02'].map(id => [id, desc(join(r, 'wholeflow-d02-expectation-alignment-v01/cases', id + '.json'))]))},
  plan_amendment: desc(join(p, 'm1-completion-continuation-v08/criteria-alignment-amendment-v02.md')),
  historical_scoped_confirmation: desc(scoped), historical_raw_output: desc(raw),
  historical_driver_summary: desc(originalDriverFile), historical_report: driver.report.json,
  historical_counts: driver.counts, historical_model_calls: driver.actual_model_calls,
  historical_expectation: 'supported', historical_mismatch_preserved: true, historical_trial_regraded_as_pass: false,
  no_new_user_confirmation: true, P02_outputs_confirmed: false, future_outputs_confirmed: false,
  preparation_only: true, execution_authority: false, model_visible: false,
  M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false};
save(join(here, 'alignment-metadata.json'), metadata);
console.log(JSON.stringify({status: 'derived_and_plan_inspected', cases: cases,
  metadata: desc(join(here, 'alignment-metadata.json')), actual_model_calls: 0, actual_probe_calls: 0, real_prepare: false}));
