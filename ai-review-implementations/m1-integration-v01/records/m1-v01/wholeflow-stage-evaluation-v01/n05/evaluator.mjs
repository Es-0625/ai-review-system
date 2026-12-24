import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {SCHEMA, strictParse, shapeErrors} from './src/contracts.mjs';
import {SCHEMA as baselineSchema, shapeErrors as baselineShapeErrors} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {validateBaseline} from '../../wholeflow-baseline-proposal-v02/baseline-validator.mjs';
import {reviewProjection} from '../../wholeflow-baseline-meaning-proposal-v02/contract.mjs';
import {meaningRequest as legacyBaselineRequest, validateBaselineMeaning as legacyBaselineMeaning} from '../../wholeflow-baseline-meaning-proposal-v03/contract.mjs';
import {resolveM07String} from '../../general-m07-candidate-proposal-v02/candidate/src/m07-assessment.mjs';
import {commonInstructions, outputSchema} from '../../d07-meaning-policy-v05/materials.mjs';
import {POLICY_VERSION} from '../../d07-meaning-policy-v05/policy.mjs';
import {validateM07Policy} from '../../d07-meaning-policy-v05/validator.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const jsonBytes = data => Buffer.from(JSON.stringify(data, null, 2) + '\n', 'utf8');
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
function onlyKeys(args, allowed, label) {
  if (!object(args)) throw new TypeError(`${label} requires an object.`);
  for (const key of Object.keys(args)) if (!allowed.includes(key)) throw new TypeError(`${label}: unexpected key ${key}; expectation/approval data is checker-side only.`);
}
function blindInput(input) {
  const result = structuredClone(input);
  for (const key of ['request_identity', 'source_binding', 'request_id', 'turn_id']) delete result[key];
  // Known execution-receipt metadata only. Status/reason and all substantive
  // source/request/handoff content stay; source_id_map lineage stays verbatim.
  if (result.upstream_review) {
    for (const key of ['request_record', 'response_record', 'subject_sha256']) delete result.upstream_review.ai[key];
    for (const key of ['record', 'subject_sha256']) delete result.upstream_review.user_final[key];
  }
  if (result.accepted_request) {
    delete result.accepted_request.request_id; delete result.accepted_request.turn_id;
  }
  if (Array.isArray(result.prior_turns)) for (const turn of result.prior_turns) {
    delete turn.turn_id; delete turn.output_sha256;
    turn.raw_output_text = priorTurnModelText(turn.raw_output_text);
  }
  return result;
}
function blindOutput(output) {
  const result = structuredClone(output);
  for (const key of ['request_identity', 'input_sha256', 'request_id', 'turn_id']) delete result[key];
  return result;
}

function priorTurnModelText(raw) {
  // This field is a known baseline history envelope, not an invitation to parse
  // arbitrary source prose or nested JSON strings. Unrecognized text is kept.
  try {
    const turn = strictParse(Buffer.from(raw, 'utf8'));
    if (baselineShapeErrors('BaselineTurn', turn).length === 0) return JSON.stringify(blindOutput(turn), null, 2) + '\n';
  } catch { /* Existing BaselineInput permits unstructured prior text. */ }
  return raw;
}

/** Pure model-view helper. Source citation/lineage IDs are deliberately retained;
 * content/schema can still identify an arm. Use prepareMeaningRequest for original-pair validation.
 * No oracle/approval arguments are accepted. Original source prose is preserved.
 */
export function prepareMeaningPayload(args) {
  onlyKeys(args, ['input', 'output'], 'prepareMeaningPayload');
  const {input, output} = args;
  onlyKeys(input, Object.keys(SCHEMA.definitions.ModelInput.properties), 'input');
  onlyKeys(output, [...Object.keys(SCHEMA.definitions.ModelOutput.properties), ...Object.keys(baselineSchema.definitions.BaselineTurn.properties)], 'output');
  assert.ok(Array.isArray(input.sources) && Array.isArray(input.source_id_map), 'Actual sources and source map are required.');
  const projectionSchema = {type: 'object', properties: {
    sources: SCHEMA.definitions.ModelInput.properties.sources,
    source_id_map: {type: 'array', items: {type: 'object', properties: {
      entity: {const: 'source'},
      internal_id: SCHEMA.definitions.Mapping.properties.internal_id,
      original_id: SCHEMA.definitions.Mapping.properties.original_id,
    }, required: ['entity', 'internal_id', 'original_id'], additionalProperties: false}},
  }, required: ['sources', 'source_id_map'], additionalProperties: false, definitions: SCHEMA.definitions};
  assert.deepEqual(shapeErrors(Object.hasOwn(input, 'schema_version') ? 'ModelInput' : projectionSchema, input), [], 'Invalid payload input schema');
  if (Object.hasOwn(output, 'status')) {
    const actual = structuredClone(output); delete actual.mode;
    assert.equal(output.mode, 'review', 'Shared baseline payload requires a review projection');
    assert.equal(actual.status, 'review', 'Shared baseline payload requires actual review status');
    assert.deepEqual(baselineShapeErrors('BaselineTurn', actual), [], 'Invalid payload baseline output schema');
  } else assert.deepEqual(shapeErrors('ModelOutput', output), [], 'Invalid payload output schema');
  return {sources: structuredClone(input.sources), n05_input: blindInput(input), actual_response: blindOutput(output)};
}

function inspectPair({arm, inputBytes, outputBytes}) {
  assert.ok(['candidate', 'baseline'].includes(arm), 'arm must be candidate or baseline');
  const input = strictParse(inputBytes), output = strictParse(outputBytes);
  if (arm === 'candidate') {
    assert.deepEqual(shapeErrors('ModelInput', input), [], 'Invalid original candidate input schema');
    assert.deepEqual(shapeErrors('ModelOutput', output), [], 'Invalid original candidate output schema');
    assert.deepEqual(output.request_identity, input.request_identity, 'Candidate output identity differs from original input');
    assert.equal(output.input_sha256, hash(inputBytes), 'Candidate output is not bound to the exact original input');
    return {input, output, projected: {input, output}};
  }
  const checked = validateBaseline({inputBytes, outputBytes});
  assert.equal(checked.status, 'passed', 'Invalid original baseline input/output pair');
  assert.equal(output.status, 'review', 'Focused shared MeaningOutputV03 requires a real baseline review');
  return {input, output, projected: reviewProjection(input, output)};
}

/** Transport-ready bytes, with a common response schema for the focused study.
 * The caller owns execution authorization, current-control, receipts and usage.
 */
export function prepareMeaningRequest(args) {
  onlyKeys(args, ['arm', 'inputBytes', 'outputBytes'], 'prepareMeaningRequest');
  const {input, projected} = inspectPair(args);
  const payload = prepareMeaningPayload(projected);
  if (args.arm === 'baseline') payload.baseline_context = {
    projection: 'source_map_shape_and_derived_mode_only',
    baseline_input: blindInput(input),
    f01_evidence_created: false,
  };
  const inputBytes = jsonBytes(payload);
  return {payload, inputBytes, input_sha256: hash(inputBytes), system: commonInstructions, outputSchema, policy_version: POLICY_VERSION};
}

function failure(message) {
  return {status: 'failed', errors: [message], reason: 'Shared meaning input/response validation failed.', derived_m07_status: null,
    policy_version: POLICY_VERSION, natural_language_truth_verified_automatically: false, user_final: 'not_run', approval_expanded: false};
}
function actualOutputRefErrors(output, assessment) {
  const errors = [];
  const refs = [...assessment.observed_output_refs, ...assessment.checks.flatMap(row => row.output_refs), ...assessment.future_comparison.output_refs];
  for (const ref of refs) {
    const actual = resolveM07String(output, ref.pointer);
    if (!actual || !actual.value.includes(ref.quote)) errors.push('MP02: A projected field is not original baseline output evidence.');
  }
  return errors;
}

export function validateMeaningResponse(args) {
  try {
    onlyKeys(args, ['arm', 'inputBytes', 'outputBytes', 'response'], 'validateMeaningResponse');
    const {output, projected} = inspectPair(args);
    const shape = shapeErrors(outputSchema, args.response);
    if (shape.length) return {...failure('Invalid MeaningOutputV03 shape'), errors: shape};
    const result = validateM07Policy({...projected, assessment: args.response.m07_assessment, verdicts: args.response.verdicts});
    const originalErrors = args.arm === 'baseline' ? actualOutputRefErrors(output, args.response.m07_assessment) : [];
    const errors = [...result.errors, ...originalErrors];
    return {...result, status: errors.length ? 'failed' : 'passed', errors,
      ...(originalErrors.length ? {reason: 'Projected baseline fields cannot substantiate the original output.'} : {})};
  } catch (error) {return failure(error.message);}
}

/** Fullflow baseline hooks. Keep the prior non-review handling and all eight B checks.
 * To integrate, replace the old provider contract/instructions imports with these
 * exports. Its existing transport, receipts and current-control remain required.
 */
export function prepareBaselineFullflowRequest(args) {
  onlyKeys(args, ['inputBytes', 'outputBytes'], 'prepareBaselineFullflowRequest');
  const request = legacyBaselineRequest(args);
  request.baseline_input = blindInput(request.baseline_input);
  request.actual_response = blindOutput(request.actual_response);
  delete request.development_expectations;
  delete request.expectations_are_user_confirmation;
  return request;
}

export function validateBaselineFullflowResponse(args) {
  onlyKeys(args, ['inputBytes', 'outputBytes', 'response'], 'validateBaselineFullflowResponse');
  const legacy = legacyBaselineMeaning(args);
  const input = strictParse(args.inputBytes), output = strictParse(args.outputBytes);
  if (output.status === 'review') {
    const assessed = validateM07Policy({...reviewProjection(input, output), assessment: args.response.review.m07_assessment, verdicts: args.response.review.verdicts});
    assert.equal(assessed.status, 'passed', JSON.stringify(assessed.errors));
    assert.deepEqual(actualOutputRefErrors(output, args.response.review.m07_assessment), []);
  }
  return {...legacy, policy_version: POLICY_VERSION};
}
