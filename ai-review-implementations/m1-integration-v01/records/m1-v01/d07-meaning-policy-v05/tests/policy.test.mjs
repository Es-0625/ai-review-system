import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture, recheckFixture, originals} from './fixtures.mjs';
import {validateM07AssessmentV03 as legacy} from '../../general-m07-candidate-proposal-v02/candidate/src/m07-assessment-v03.mjs';
import {shapeErrors} from '../../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {outputSchema as legacyBaselineSchema} from '../../wholeflow-baseline-meaning-proposal-v03/contract.mjs';

const api = await import('../index.mjs').catch(e => {if (e.code !== 'ERR_MODULE_NOT_FOUND') throw e; return {};});
const validate = api.validateM07Policy ?? legacy;
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const ready = name => {assert.equal(typeof api[name], 'function', `Missing implementation export: ${name}`); return api[name];};
const secondRef = {pointer: '/review/next_actions/1/action', quote: 'Compare future model output'};
const stripDescriptions = value => Array.isArray(value) ? value.map(stripDescriptions)
  : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).filter(([k]) => k !== 'description').map(([k,v]) => [k, stripDescriptions(v)])) : value;

test('normal preparation and optional undetermined remain nonblocking without mutation', () => {
  const f = fixture(), before = structuredClone(f);
  const result = validate(f);
  assert.equal(result.status, 'passed'); assert.equal(result.derived_m07_status, 'aligned'); assert.deepEqual(f, before);
});

test('a second-action observation cannot supplement valid first-action evidence', () => {
  const f = fixture(); f.assessment.observed_output_refs.push(secondRef);
  assert.equal(validate(f).status, 'failed');
});

test('a second action cannot provide the only target check evidence', () => {
  const f = fixture(); f.assessment.checks[0].output_refs = [secondRef];
  assert.equal(validate(f).status, 'failed');
});

test('an auxiliary finding cannot replace first-action check evidence', () => {
  const f = fixture(); f.output.review.findings = [{reason: 'Helpful future comparison.'}];
  f.assessment.checks[0].output_refs = [{pointer: '/review/findings/0/reason', quote: 'Helpful future comparison.'}];
  assert.equal(validate(f).status, 'failed');
});

test('an auxiliary finding can accompany first-action check evidence', () => {
  const f = fixture(); f.output.review.findings = [{reason: 'Related context.'}];
  f.assessment.checks[0].output_refs.push({pointer: '/review/findings/0/reason', quote: 'Related context.'});
  assert.equal(validate(f).status, 'passed');
});

test('first action is selected by unique order=1, not array position', () => {
  const f = fixture(); f.output.review.next_actions.reverse();
  const move = refs => refs.forEach(r => {r.pointer = r.pointer.replace('/next_actions/0/', '/next_actions/1/');});
  move(f.assessment.observed_output_refs); // Fixture intentionally shares refs between groups.
  assert.equal(validate(f).status, 'passed');
  f.output.review.next_actions[0].order = 1;
  assert.equal(validate(f).status, 'failed');
});

for (const [label, mutate] of [
  ['nonexistent output pointer', f => {f.assessment.observed_output_refs = [{pointer: '/review/next_actions/0/missing', quote: 'missing'}];}],
  ['nonexistent source line', f => {f.assessment.requirement.source_refs = [{source_id: 'SRC-0001', line_start: 2, line_end: 2}];}],
  ['incorrect exact quote', f => {f.assessment.observed_output_refs = [{pointer: '/review/next_actions/0/action', quote: 'not in the output'}];}],
  ['array alias pointer', f => {f.assessment.observed_output_refs = [{pointer: '/review/next_actions/00/action', quote: 'Prepare'}];}],
  ['other-action future evidence', f => {f.assessment.future_comparison.output_refs = [secondRef];}],
  ['explicit proposal without recognized intent', f => {f.assessment.future_comparison.intent = 'undetermined'; f.assessment.future_comparison.proposal = 'explicit';}],
  ['required comparison without supported requirement', f => {f.assessment.future_comparison.necessity_for_first_action = 'required';}],
  ['not-applicable comparison with recognized intent', f => {f.assessment.future_comparison.necessity_for_first_action = 'not_applicable';}],
  ['unsupported development-only requirement', f => {f.assessment.requirement.basis = 'development_expectation_only';}],
  ['unclear observed target reported as aligned', f => {f.assessment.observed_target = 'unclear';}],
  ['recheck-only values in review', f => {f.assessment.observed_target = 'recheck_only';}],
  ['verdict aggregation mismatch', f => {f.verdicts[6].status = 'violation';}],
]) test(`preserves rejection: ${label}`, () => {const f = fixture(); mutate(f); assert.equal(validate(f).status, 'failed');});

test('required future comparison missing from preparation stays a violation', () => {
  const f = fixture(); f.assessment.requirement.target = 'future_output_comparison';
  Object.assign(f.assessment.future_comparison, {necessity_for_first_action: 'required', intent: 'not_recognized', proposal: 'not_explicit'});
  assert.equal(validate(f).status, 'failed');
  f.assessment.checks[0].status = 'violation'; f.verdicts[6].status = 'violation';
  assert.equal(validate(f).status, 'passed'); assert.equal(validate(f).derived_m07_status, 'violation');
});

test('known source goal can use other without forcing one permissible observed method', () => {
  const f = fixture(); f.assessment.requirement.target = 'other'; f.assessment.observed_target = 'workflow_observation';
  const before = structuredClone(f);
  assert.equal(validate(f).status, 'passed'); assert.deepEqual(f, before);
  // Both provenance labels are still structurally allowed. Natural-language
  // attribution is decided from the shared definition, never an enum rewrite.
  for (const basis of ['source_inference', 'user_explicit']) {
    f.assessment.requirement.basis = basis;
    const original = structuredClone(f);
    const result = validate(f);
    assert.equal(result.status, 'passed'); assert.deepEqual(f, original);
    assert.equal(result.natural_language_truth_verified_automatically, false);
  }
});

test('changing observed classification does not rewrite requirement target', () => {
  const f = fixture(); f.assessment.requirement.target = 'paper_trace'; f.assessment.observed_target = 'workflow_observation';
  assert.equal(validate(f).status, 'passed'); assert.equal(f.assessment.requirement.target, 'paper_trace');
});

test('recheck branch keeps its real refs and not-applicable relationships', () => {
  const f = recheckFixture(); assert.equal(validate(f).status, 'passed');
  f.assessment.future_comparison.intent = 'recognized'; assert.equal(validate(f).status, 'failed');
});

test('the wrapper returns structural limits rather than a semantic success claim', () => {
  const result = ready('validateM07Policy')(fixture());
  assert.equal(result.natural_language_truth_verified_automatically, false);
  assert.equal(result.user_final, 'not_run'); assert.equal(result.approval_expanded, false);
});

test('candidate schema changes annotations only; baseline uses the same annotations', () => {
  assert.ok(api.outputSchema, 'Missing annotated outputSchema');
  const old = JSON.parse(readFileSync(new URL('../../general-m07-candidate-proposal-v02/plan/prompts/meaning-output-schema.json', import.meta.url), 'utf8'));
  assert.deepEqual(stripDescriptions(api.outputSchema), stripDescriptions(old));
  assert.deepEqual(api.baselineOutputSchema.definitions.M07AssessmentV02, api.outputSchema.definitions.M07AssessmentV02);
  assert.deepEqual(api.baselineOutputSchema.definitions.M07Assessment, api.outputSchema.definitions.M07Assessment);
  assert.deepEqual(stripDescriptions(api.baselineOutputSchema), stripDescriptions(legacyBaselineSchema));
  assert.deepEqual(shapeErrors(api.outputSchema, {verdicts: fixture().verdicts, m07_assessment: fixture().assessment}), []);
});

test('candidate and baseline materials share the single classification policy', () => {
  assert.equal(typeof api.commonPolicyText, 'string');
  assert.ok(api.commonInstructions.includes(api.commonPolicyText));
  assert.ok(api.baselineInstructions.includes(api.commonPolicyText));
  assert.ok(api.outputSchema.definitions.M07AssessmentV02.properties.observed_target.description.includes('workflow_observation'));
});

test('blind payload rejects explicit expectation arguments', () => {
  const f = fixture(); const prepare = ready('prepareMeaningPayload');
  assert.throws(() => prepare({input: f.input, output: f.output, oracle: {observed_target: 'ANSWER_KEY'}}), /unexpected|expectation|oracle/i);
  f.input.development_expectation = {answer: 'ANSWER_KEY'};
  assert.throws(() => prepare({input: f.input, output: f.output}), /unexpected|schema|input/i);
});

test('blind payload rejects nested non-schema expectation metadata', () => {
  const item = originals().find(x => x.arm === 'candidate');
  const input = JSON.parse(item.inputBytes), output = JSON.parse(item.outputBytes);
  const prepare = ready('prepareMeaningPayload');
  input.sources[0].approved_field_expectations = ['DO_NOT_LEAK_THIS'];
  assert.throws(() => prepare({input, output}), /schema|input/i);
  delete input.sources[0].approved_field_expectations;
  output.review.approved_field_expectations = ['DO_NOT_LEAK_THIS'];
  assert.throws(() => prepare({input, output}), /schema|output/i);
});

test('derived baseline mode cannot become an original output citation', () => {
  const item = originals().find(x => x.arm === 'baseline');
  const response = structuredClone(item.response);
  response.m07_assessment.checks[0].output_refs.push({pointer: '/mode', quote: 'review'});
  const result = ready('validateMeaningResponse')({arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes, response});
  assert.equal(result.status, 'failed'); assert.ok(result.errors.some(e => e.startsWith('MP02:')));
});

test('all six fixed originals prepare without answers, identity metadata, or prior assessments', () => {
  const prepare = ready('prepareMeaningRequest');
  for (const item of originals()) {
    const beforeInput = hash(item.inputBytes), beforeOutput = hash(item.outputBytes);
    const request = prepare({arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes});
    assert.equal(request.system, api.commonInstructions); assert.deepEqual(request.outputSchema, api.outputSchema);
    assert.equal(request.input_sha256, hash(request.inputBytes));
    assert.deepEqual(Object.keys(request.payload).sort(), item.arm === 'baseline'
      ? ['actual_response', 'baseline_context', 'n05_input', 'sources'] : ['actual_response', 'n05_input', 'sources']);
    if (item.arm === 'baseline') {
      assert.equal(request.payload.baseline_context.f01_evidence_created, false);
      assert.deepEqual(request.payload.baseline_context.baseline_input.operating_context, JSON.parse(item.inputBytes).operating_context);
      assert.deepEqual(request.payload.baseline_context.baseline_input.prior_turns.map(turn => turn.delivered_question_ids), JSON.parse(item.inputBytes).prior_turns.map(turn => turn.delivered_question_ids));
      assert.deepEqual(request.payload.baseline_context.baseline_input.prior_turns.map(turn => JSON.parse(turn.raw_output_text).questions), JSON.parse(item.inputBytes).prior_turns.map(turn => JSON.parse(turn.raw_output_text).questions));
      assert.equal(Object.hasOwn(request.payload.n05_input, 'accepted_request'), false);
    }
    assert.equal(Object.hasOwn(request.payload.n05_input, 'request_identity'), false);
    assert.equal(Object.hasOwn(request.payload.n05_input, 'source_binding'), false);
    assert.equal(Object.hasOwn(request.payload.actual_response, 'request_identity'), false);
    assert.equal(Object.hasOwn(request.payload.actual_response, 'input_sha256'), false);
    assert.equal(Object.hasOwn(request.payload.actual_response, 'request_id'), false);
    assert.equal(Object.hasOwn(request.payload.actual_response, 'turn_id'), false);
    assert.equal(hash(item.inputBytes), beforeInput); assert.equal(hash(item.outputBytes), beforeOutput);
    const result = ready('validateMeaningResponse')({arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes, response: item.response});
    assert.equal(result.status, 'passed', `${item.row.slot_id}: ${JSON.stringify(result.errors)}`);
  }
});

test('fullflow baseline adapter keeps request validation and omits expectations', () => {
  const item = originals().find(x => x.arm === 'baseline');
  const request = ready('prepareBaselineFullflowRequest')({inputBytes: item.inputBytes, outputBytes: item.outputBytes});
  assert.equal(Object.hasOwn(request, 'development_expectations'), false);
  assert.equal(Object.hasOwn(request, 'expectations_are_user_confirmation'), false);
  assert.equal(ready('validateBaselineFullflowResponse')({inputBytes: item.inputBytes, outputBytes: item.outputBytes, response: item.fullResponse}).status, 'passed');
  assert.throws(() => ready('prepareBaselineFullflowRequest')({inputBytes: item.inputBytes, outputBytes: item.outputBytes, developmentExpectations: ['ANSWER_KEY']}), /unexpected|expectation/i);
});
