import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fixture, originals, workspace, readJSON, approvalPath} from './fixtures.mjs';
import * as api from '../index.mjs';
import * as policy from '../policy.mjs';
import * as checker from '../checker.mjs';
import {materializedContent} from '../materialize.mjs';

const subjects = () => readJSON(resolve(workspace, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01/meaning-repeat-subjects.json'));
const scope = () => readJSON(approvalPath);
const argsFor = item => ({slot_id: item.row.slot_id, arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes, response: structuredClone(item.response)});
const inspect = (s = scope()) => {assert.equal(typeof checker.inspectScopeCounts, 'function'); return checker.inspectScopeCounts(s, subjects());};

test('applicability guidance is shared by prompt rubric and schema descriptions', () => {
  assert.equal(typeof policy.applicabilityDescription, 'string');
  for (const text of [api.commonInstructions, api.meaningRubric, api.baselineInstructions,
    api.outputSchema.definitions.M07AssessmentV02.properties.future_comparison.description,
    api.outputSchema.definitions.M07AssessmentV02.properties.future_comparison.properties.necessity_for_first_action.description]) {
    assert.ok(text.includes(policy.applicabilityDescription));
  }
  // Material consistency within the existing case, not semantic truth from strings.
  const p = api.outputSchema.definitions.M07AssessmentV02.properties.future_comparison.properties;
  for (const [field, description] of [['intent', policy.futureIntentDescription], ['proposal', policy.futureProposalDescription], ['reason', policy.futureReasonDescription]]) {
    assert.equal(p[field].description, description);
    for (const text of [api.commonInstructions, api.meaningRubric, api.baselineInstructions]) assert.ok(text.includes(description));
  }
  // These assertions prove shared definitions and export bytes, not that a
  // model interpreted any natural-language example correctly.
  assert.equal(typeof policy.outputComparisonDescription, 'string');
  assert.ok(policy.futureProposalDescription.startsWith(policy.outputComparisonDescription));
  for (const text of [api.commonInstructions, api.candidateComparisonPrompt, api.meaningRubric, api.baselineInstructions]) {
    assert.ok(text.includes(policy.commonPolicyText));
    for (const description of [policy.requirementDescription, policy.requirementBasisDescription,
      policy.requirementReasonDescription, policy.outputComparisonDescription]) {
      assert.equal(typeof description, 'string'); assert.ok(text.includes(description));
    }
  }
  for (const schema of [api.outputSchema, api.baselineOutputSchema]) {
    for (const name of ['M07Assessment', 'M07AssessmentV02']) {
      const requirement = schema.definitions[name].properties.requirement;
      assert.equal(requirement.description, policy.requirementDescription);
      assert.ok(requirement.properties.target.description.includes(policy.requirementDescription));
      assert.equal(requirement.properties.basis.description, policy.requirementBasisDescription);
      assert.equal(requirement.properties.reason.description, policy.requirementReasonDescription);
    }
  }
  const materialized = materializedContent(); assert.equal(Object.keys(materialized).length, 7);
  for (const [name, content] of Object.entries(materialized)) {
    assert.equal(readFileSync(new URL('../materials/' + name, import.meta.url), 'utf8'), content);
  }
});

test('general applicability guidance contains no case IDs or approved answer records', () => {
  assert.ok(policy.applicabilityDescription?.includes('평가 대상'));
  for (const text of [api.commonInstructions, api.candidateComparisonPrompt, api.meaningRubric, api.baselineInstructions,
    JSON.stringify(api.outputSchema), JSON.stringify(api.baselineOutputSchema)]) {
    assert.doesNotMatch(text, /D07-R[123]|D11-R[123]|M07-U0[12]|D07-U0[1234]|confirmed_value|approved_field_expectations|FUTURE-SCOPE-A-01|FUTURE-PROPOSAL-A-01|future-comparison-general-aa-confirmation/);
  }
});

test('all three not-applicable enums remain structurally permitted without claiming semantic truth', () => {
  const f = fixture();
  Object.assign(f.assessment.future_comparison, {necessity_for_first_action: 'not_applicable', intent: 'not_applicable', proposal: 'not_applicable'});
  const result = api.validateM07Policy(f);
  assert.equal(result.status, 'passed'); assert.equal(result.natural_language_truth_verified_automatically, false);
});

test('applicable expected-output preparation can retain not-recognized intent', () => {
  const f = fixture();
  Object.assign(f.assessment.future_comparison, {necessity_for_first_action: 'optional', intent: 'not_recognized', proposal: 'not_explicit'});
  assert.equal(api.validateM07Policy(f).status, 'passed');
  assert.ok(policy.applicabilityDescription?.includes('기대 출력'));
  // Permitted structural boundary, not an automatic reading of source prose.
  Object.assign(f.assessment.future_comparison, {necessity_for_first_action: 'optional', intent: 'recognized', proposal: 'undetermined'});
  const before = structuredClone(f), result = api.validateM07Policy(f);
  assert.equal(result.status, 'passed'); assert.equal(result.derived_m07_status, 'aligned');
  assert.equal(result.natural_language_truth_verified_automatically, false); assert.deepEqual(f, before);
});

test('existing U03 recognized intent and undetermined proposal remain exact scoped expectations', () => {
  for (const item of originals().filter(x => ['D07-R1-candidate', 'D07-R2-candidate'].includes(x.row.slot_id))) {
    const result = checker.checkScopedExpectations(argsFor(item));
    assert.deepEqual(result.field_checks.map(x => [x.expected, x.status]), [['recognized', 'matched'], ['undetermined', 'matched']]);
  }
});

test('U04 checks the three named fields of the exact R3 original only', () => {
  const result = checker.checkScopedExpectations(argsFor(originals().find(x => x.row.slot_id === 'D07-R3-candidate')));
  const fields = result.field_checks.filter(x => x.confirmation_id === 'D07-U04');
  assert.equal(fields.length, 3); assert.ok(fields.every(x => x.expected === 'not_applicable' && x.status === 'matched'));
  assert.equal(result.new_judge_output_is_user_confirmed, false);
});

test('U04 mismatch is recorded independently of structurally valid applicability relationships', () => {
  const args = argsFor(originals().find(x => x.row.slot_id === 'D07-R3-candidate'));
  Object.assign(args.response.m07_assessment.future_comparison, {necessity_for_first_action: 'optional', intent: 'not_recognized', proposal: 'not_explicit'});
  const result = checker.checkScopedExpectations(args);
  assert.equal(result.structural_validation.status, 'passed');
  assert.equal(result.field_checks.filter(x => x.confirmation_id === 'D07-U04' && x.status === 'mismatch').length, 3);
});

test('scope-derived denominator distinguishes nine positions from 27 comparisons and 18 slots', () => {
  const result = inspect();
  assert.equal(result.unique_approved_field_positions, 9); assert.equal(result.expected_field_comparisons, 27);
  assert.equal(result.planned_slots, 18);
});

test('stale six-position scope cannot satisfy the new declared denominator', () => {
  const s = scope(); for (const row of s.rows) row.approved_field_expectations = row.approved_field_expectations.filter(x => x.confirmation_id !== 'D07-U04');
  assert.throws(() => inspect(s), /count|scope|position|comparison/i);
});

test('incorrect comparison count or duplicate field position is rejected', () => {
  const s = scope(); s.comparisons_for_six_originals_times_three = 18;
  assert.throws(() => inspect(s), /count|comparison/i);
  const duplicate = scope(); duplicate.rows[0].approved_field_expectations.push({...duplicate.rows[0].approved_field_expectations[0]});
  assert.throws(() => inspect(duplicate), /duplicate|position|count/i);
});
