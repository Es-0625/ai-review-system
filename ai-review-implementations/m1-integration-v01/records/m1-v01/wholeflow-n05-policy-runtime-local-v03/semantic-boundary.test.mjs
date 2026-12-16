import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync, mkdtempSync, readFileSync, writeFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {ArtifactStore, readArtifact, jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {prepareMeaningPayload, validateM07Policy, POLICY_VERSION} from '../d07-meaning-policy-v05/index.mjs';
import {inspectSemantic} from '../wholeflow-n05-policy-runtime-proposal-v03/semantic.mjs';

const local = import.meta.dirname, r = resolve(local, '..'), workspace = resolve(r, '../../../..');
const seed = JSON.parse(readFileSync(new URL('./fixture-seed.json', import.meta.url)));
const base = join(local, 'fixtures'); mkdirSync(base, {recursive: true});
function fixture({payloadChange, policyVersion = POLICY_VERSION, wireChange, mutateRaw = false} = {}) {
  const directory = mkdtempSync(join(base, 'case-')), store = new ArtifactStore(join(directory, 'records')), roots = [workspace];
  const inputBytes = readArtifact(seed.input, {roots}), outputBytes = readArtifact(seed.output, {roots}), rawBytes = readArtifact(seed.raw_meaning, {roots});
  const input = JSON.parse(inputBytes), output = JSON.parse(outputBytes), raw = JSON.parse(rawBytes);
  const inputRef = store.writeBytes('original-input', inputBytes, 'json'), outputRef = store.writeBytes('original-output', outputBytes, 'json');
  const subjects = {model_input: inputRef, raw_model_output: outputRef, published_report: null};
  const payload = prepareMeaningPayload({input, output}); payloadChange?.(payload);
  const dataRef = store.writeBytes('model-payload', jsonBytes(payload), 'json'), rawRef = store.writeBytes('raw-meaning', rawBytes, 'json');
  const requestIdentity = input.request_identity;
  const requestRef = store.append('request', {schema_version: 'N05-SEMANTIC-REQUEST-0.3', rubric_version: 'N05-MEANING-0.3',
    request_identity: requestIdentity, subjects, data_artifact: dataRef, execution_mode: 'simulation', policy_version: policyVersion});
  // These are explicitly authored local wire records, never altered live receipts or authority.
  const wire = {kind: 'synthetic_app_server_transport', status: 'completed', received_input_sha256: dataRef.sha256,
    output_sha256: rawRef.sha256, actual_model_calls: 0, simulated_model_calls: 1, turn_start_dispatch_count: 1};
  wireChange?.(wire);
  const wireRef = store.append('synthetic-wire', wire);
  const checked = validateM07Policy({input, output, assessment: raw.m07_assessment, verdicts: raw.verdicts});
  assert.equal(checked.status, 'passed');
  const validationRef = store.append('validation', {schema_version: 'N05-M07-VALIDATION-0.2', subjects, raw_response: rawRef, ...checked});
  const actorRef = store.append('actor', {schema_version: 'N05-ACTOR-0.3', actor: 'ai', source_kind: 'local_fixture',
    request_identity: requestIdentity, input_sha256: inputRef.sha256, output_sha256: outputRef.sha256, report_sha256: null,
    request_sha256: requestRef.sha256, verdicts: raw.verdicts, m07_assessment: raw.m07_assessment,
    raw_response: rawRef, transport_record: wireRef, assessment_validation: validationRef,
    actual_model_calls: 0, simulated_model_calls: 1});
  const recordRef = store.append('meaning-record', {schema_version: 'N05-SEMANTIC-0.3', record_kind: 'execution',
    request_identity: requestIdentity, actor: 'ai', rubric_version: 'N05-MEANING-0.3', subjects,
    verdicts: raw.verdicts, m07_assessment: raw.m07_assessment, actor_record: actorRef});
  if (mutateRaw) writeFileSync(rawRef.record_ref, '{}\n');
  return {payload, inspect: () => inspectSemantic({request_identity: requestIdentity, inputRef, outputRef, roots,
    evidence: {ai: {request: requestRef, response: recordRef}}, trustedActors: [actorRef]})};
}
async function rejects(options, reason = /원입력 내용\/대상 불일치/) {
  const result = await fixture(options).inspect();
  assert.equal(result.check.status, 'failed'); assert.equal(result.status.ai.status, 'unavailable');
  assert.equal(result.status.user_final.status, 'not_run'); assert.match(result.check.reason, reason);
}

test('current POLv04 exact projection accepts bound synthetic evidence', async () => {
  const f = fixture(), result = await f.inspect();
  assert.equal(result.check.status, 'passed'); assert.equal(result.status.ai.status, 'provisionally_aligned');
  assert.equal(result.status.user_final.status, 'not_run');
  assert.equal(f.payload.n05_input.accepted_request.request_id, undefined);
  assert.equal(f.payload.n05_input.upstream_review.ai.request_record, undefined);
  assert.equal(f.payload.n05_input.upstream_review.ai.status, 'provisionally_aligned');
});
test('changed source prose in a receipt-bound payload is rejected', async () => {
  await rejects({payloadChange: p => {p.sources[0].lines[0].text += ' altered';}});
});
test('changed accepted condition in a receipt-bound payload is rejected', async () => {
  await rejects({payloadChange: p => {p.n05_input.accepted_request.summary.key_conditions[0].text += ' altered';}});
});
test('changed first action in a receipt-bound payload is rejected', async () => {
  await rejects({payloadChange: p => {p.actual_response.review.next_actions.find(action => action.order === 1).action += ' altered';}});
});
test('changed upstream AI status in a receipt-bound payload is rejected', async () => {
  await rejects({payloadChange: p => {p.n05_input.upstream_review.ai.status = 'violation';}});
});
test('changed upstream AI reason in a receipt-bound payload is rejected', async () => {
  await rejects({payloadChange: p => {p.n05_input.upstream_review.ai.reason += ' altered';}});
});
test('additional oracle data outside the exact projection is rejected', async () => {
  await rejects({payloadChange: p => {p.oracle = {expected: 'aligned'};}});
});
test('an old policy version cannot select a legacy projection fallback', async () => {
  await rejects({policyVersion: 'D07-MEANING-POLICY-0.1'}, /정책 버전 불일치/);
});
test('mutated saved raw response bytes fail their original hash binding', async () => {
  await rejects({mutateRaw: true}, /SHA-256/);
});
test('a changed raw output hash in the transport receipt is rejected', async () => {
  await rejects({wireChange: wire => {wire.output_sha256 = '0'.repeat(64);}}, /원전송 입력\/출력 불일치/);
});
test('a changed model payload hash in the transport receipt is rejected', async () => {
  await rejects({wireChange: wire => {wire.received_input_sha256 = '0'.repeat(64);}}, /원전송 입력\/출력 불일치/);
});
