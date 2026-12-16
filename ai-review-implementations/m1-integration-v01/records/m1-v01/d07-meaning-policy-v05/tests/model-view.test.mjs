import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {originals} from './fixtures.mjs';
import {prepareMeaningRequest, prepareMeaningPayload, prepareBaselineFullflowRequest} from '../index.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const without = (value, keys) => Object.fromEntries(Object.entries(value).filter(([key]) => !keys.includes(key)));
const outgoing = item => prepareMeaningRequest({arm: item.arm, inputBytes: item.inputBytes, outputBytes: item.outputBytes});

test('all six outgoing model views omit known execution metadata and preserve exact source mappings and first actions', () => {
  for (const item of originals()) {
    const originalInput = Buffer.from(item.inputBytes), originalOutput = Buffer.from(item.outputBytes);
    const input = JSON.parse(item.inputBytes), output = JSON.parse(item.outputBytes), request = outgoing(item);
    for (const text of [request.system, request.inputBytes.toString('utf8'), JSON.stringify(request.outputSchema)]) {
      assert.doesNotMatch(text, /FUTURE-SCOPE-A-01|FUTURE-PROPOSAL-A-01|future-comparison-general-aa-confirmation|approved_field_expectations|confirmed_value/);
    }
    const view = JSON.parse(request.inputBytes), actualInput = item.arm === 'candidate' ? view.n05_input : view.baseline_context.baseline_input;
    for (const key of ['request_identity', 'source_binding', 'request_id', 'turn_id']) assert.equal(Object.hasOwn(actualInput, key), false);
    assert.deepEqual(view.sources, input.sources); assert.deepEqual(actualInput.sources, input.sources);
    assert.deepEqual(actualInput.source_id_map, input.source_id_map);
    assert.deepEqual(view.actual_response.review.next_actions, output.review.next_actions);
    if (item.arm === 'candidate') {
      assert.deepEqual(actualInput.upstream_review.ai, {status: input.upstream_review.ai.status, reason: input.upstream_review.ai.reason});
      assert.deepEqual(actualInput.upstream_review.user_final, {status: input.upstream_review.user_final.status, reason: input.upstream_review.user_final.reason});
      assert.deepEqual(actualInput.accepted_request, without(input.accepted_request, ['request_id', 'turn_id']));
      for (const ref of [input.upstream_review.ai.request_record, input.upstream_review.ai.response_record]) assert.equal(request.inputBytes.includes(Buffer.from(ref.record_ref)), false);
    } else {
      assert.deepEqual(actualInput.prior_turns.map(x => Object.keys(x).sort()), input.prior_turns.map(() => ['delivered_question_ids', 'raw_output_text']));
      for (let i = 0; i < input.prior_turns.length; i++) {
        assert.deepEqual(JSON.parse(actualInput.prior_turns[i].raw_output_text), without(JSON.parse(input.prior_turns[i].raw_output_text), ['request_id', 'turn_id', 'input_sha256']));
        assert.deepEqual(actualInput.prior_turns[i].delivered_question_ids, input.prior_turns[i].delivered_question_ids);
      }
    }
    assert.deepEqual(item.inputBytes, originalInput); assert.deepEqual(item.outputBytes, originalOutput);
    assert.equal(hash(request.inputBytes), request.input_sha256);
  }
});

test('metadata-looking source text and substantive upstream status reasons are never scrubbed', () => {
  const item = originals().find(x => x.arm === 'candidate'), input = JSON.parse(item.inputBytes), output = JSON.parse(item.outputBytes);
  const prose = 'Keep literal source text: D07-R1-candidate C:\\sample\\execution\\repeat-3 record_ref request_id M1-WF-D07.';
  input.sources[0].lines[0].text += '\n' + prose;
  input.upstream_review.ai.reason += ' ' + prose;
  input.upstream_review.user_final.reason += ' ' + prose;
  input.accepted_request.next_action.resume_condition = prose;
  const before = structuredClone({input, output}), view = prepareMeaningPayload({input, output});
  assert.deepEqual(view.sources, input.sources); assert.deepEqual(view.n05_input.source_id_map, input.source_id_map);
  assert.equal(view.n05_input.upstream_review.ai.reason, input.upstream_review.ai.reason);
  assert.equal(view.n05_input.upstream_review.user_final.reason, input.upstream_review.user_final.reason);
  assert.equal(view.n05_input.accepted_request.next_action.resume_condition, prose);
  assert.equal(Object.hasOwn(view.n05_input.upstream_review.ai, 'request_record'), false);
  assert.deepEqual({input, output}, before);
});

test('baseline fullflow uses the same history view without making unstructured prior text invalid', () => {
  const item = originals().find(x => x.arm === 'baseline');
  const full = prepareBaselineFullflowRequest({inputBytes: item.inputBytes, outputBytes: item.outputBytes});
  const focused = outgoing(item).payload.baseline_context.baseline_input;
  assert.deepEqual(full.baseline_input, focused);
  assert.equal(Object.hasOwn(full.baseline_input.prior_turns[0], 'turn_id'), false);
  assert.equal(Object.hasOwn(JSON.parse(full.baseline_input.prior_turns[0].raw_output_text), 'request_id'), false);
  const input = JSON.parse(item.inputBytes), output = JSON.parse(item.outputBytes);
  for (const raw of ['Original prose with request_id=M1-WF-D07 and C:\\execution\\candidate; not structured metadata.', '{"request_id":"source example only","text":"preserve this non-BaselineTurn JSON"}', '{"request_id":"first","request_id":"ambiguous duplicate"}']) {
    input.prior_turns[0].raw_output_text = raw; input.prior_turns[0].output_sha256 = hash(Buffer.from(raw));
    const inputBytes = Buffer.from(JSON.stringify(input)); output.input_sha256 = hash(inputBytes);
    const outputBytes = Buffer.from(JSON.stringify(output));
    const view = prepareMeaningRequest({arm: 'baseline', inputBytes, outputBytes}).payload.baseline_context.baseline_input;
    assert.equal(view.prior_turns[0].raw_output_text, raw);
    assert.equal(prepareBaselineFullflowRequest({inputBytes, outputBytes}).baseline_input.prior_turns[0].raw_output_text, raw);
  }
});
