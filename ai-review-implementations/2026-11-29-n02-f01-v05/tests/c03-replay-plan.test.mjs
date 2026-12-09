import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { bytes, copy, newInput, initialState, ready } from '../candidate/tests/fixtures.mjs';
import { sha256 } from '../candidate/src/artifacts.mjs';
import * as api from '../evaluation/replay.mjs';

const ids = Array.from({ length: 12 }, (_, n) => `C03-D${String(n + 1).padStart(2, '0')}`);
async function fixture() {
  const root = await mkdtemp(path.join(tmpdir(), 'f01-c03-plan-test-')); await mkdir(path.join(root, 'data'));
  const plan = { kind: 'f01_v05_c03_development_snapshot_plan', case_ids: [...ids], repeats_per_case: 3, planned_outputs: 36, schedule: [], execution_authorization: { status: 'not_authorized', scope: 'local_validation_only', source: 'synthetic local test; actual model evaluation excluded' } };
  for (const case_id of ids) {
    const input = newInput(`REQ-DEV-${case_id}`); const raw = bytes(input);
    const input_ref = `data/${case_id}-input.json`; const private_ref = `data/${case_id}-private.json`;
    await writeFile(path.join(root, input_ref), raw);
    await writeFile(path.join(root, private_ref), JSON.stringify({ state: initialState(), checkpoint: { checkpoint_id: case_id, scope: 'supported', decision: 'ready_for_review', next_action: 'handoff', all_completion_met: true, must_not_met: [], completion_results: { 'F01-C03': 'met' } } }));
    for (let repetition = 1; repetition <= 3; repetition++) plan.schedule.push({ case_id, repetition, replay_id: `DEV-${case_id}-R${repetition}-T001`, request_id: input.request_id, turn_id: input.turn_id, input_ref, private_ref, input_sha256: sha256(raw), attempts: 1 });
  }
  return { root, plan };
}
test('C03 CLI schema accepts 12 cases × 3 repetitions with identical per-case input bytes', async () => {
  assert.equal(typeof api.validateC03Plan, 'function');
  const { plan } = await fixture(); assert.deepEqual(api.validateC03Plan(plan), []);
});
for (const [name, mutate] of [
  ['old plan kind', plan => { plan.kind = 'f01_v03_development_snapshot_replay_plan'; }],
  ['missing case', plan => { plan.case_ids.pop(); }],
  ['duplicate case', plan => { plan.case_ids[11] = plan.case_ids[0]; }],
  ['missing repetition', plan => { plan.schedule.pop(); plan.planned_outputs--; }],
  ['duplicate repetition', plan => { plan.schedule[1] = copy(plan.schedule[0]); }],
  ['replay identity binding', plan => { plan.schedule[0].replay_id = 'DEV-C03-D02-R1-T001'; }],
  ['request binding', plan => { plan.schedule[0].request_id = 'REQ-WRONG'; }],
  ['turn binding', plan => { plan.schedule[0].turn_id = 'T002'; }],
  ['input binding across repetitions', plan => { plan.schedule[1].input_sha256 = 'f'.repeat(64); }],
  ['attempt count', plan => { plan.schedule[0].attempts = 2; }]
]) {
  test(`C03 CLI schema rejects ${name}`, async () => {
    assert.equal(typeof api.validateC03Plan, 'function');
    const { plan } = await fixture(); mutate(plan); assert.ok(api.validateC03Plan(plan).length);
  });
}
test('read-only C03 preparation validates every input and checkpoint without live authorization', async () => {
  assert.equal(typeof api.inspectC03Plan, 'function');
  const options = await fixture(); const report = await api.inspectC03Plan(options);
  assert.equal(report.status, 'passed', JSON.stringify(report)); assert.equal(report.rows.length, 36);
  assert.equal(report.model_started, 0); assert.equal(report.observed_outputs, 0); assert.equal(report.not_run, 36);
  assert.ok(report.rows.every(row => row.automatic_status === 'passed'));
  assert.match(report.scope, /local.*not.*live/i);
});
test('read-only preparation detects actual input identity, first-request state and hash mismatches', async () => {
  assert.equal(typeof api.inspectC03Plan, 'function');
  const options = await fixture(); const slot = options.plan.schedule.at(-1);
  const inputPath = path.join(options.root, slot.input_ref);
  const input = JSON.parse(await readFile(inputPath, 'utf8')); input.request_id = 'WRONG'; input.base_revision = 1;
  await writeFile(inputPath, bytes(input));
  const report = await api.inspectC03Plan(options);
  assert.equal(report.status, 'failed'); assert.equal(report.rows.length, 36);
  assert.equal(report.rows.at(-1).status, 'unavailable');
  assert.match(report.rows.at(-1).errors.join(';'), /SHA|identity|first.request/i);
  assert.equal(report.model_started, 0);
});
test('live entry guard refuses current not_authorized plan; this test never invokes live CLI', async () => {
  assert.equal(typeof api.requireAuthorizedEvaluation, 'function');
  const { plan } = await fixture();
  assert.throws(() => api.requireAuthorizedEvaluation(plan), /model evaluation.*not authorized/i);
  for (const authorization of [{ status: 'authorized', scope: 'local_validation_only' }, { status: 'authorized', scope: 'model_evaluation' }]) {
    assert.throws(() => api.requireAuthorizedEvaluation({ ...plan, execution_authorization: authorization }), /authorization/i);
  }
});
test('live freeze requirements include full current v06 canonical binding, not obsolete v05 rules', async () => {
  assert.equal(typeof api.requiredFrozenPaths, 'function');
  const { plan } = await fixture(); const paths = api.requiredFrozenPaths(plan);
  const expected = ['data/replay-plan.json', 'evaluation/replay.mjs', 'evaluation/expectations.mjs', 'candidate/basis/f01-contract-v03/prompts.md', 'candidate/basis/f01-rules-v06.json', 'candidate/src/rules.mjs', 'candidate/src/contract.mjs', 'candidate/src/artifacts.mjs', 'candidate/transport/appserver.mjs', 'candidate/transport/codex.mjs', 'docs/semantic-review-rules.md', 'records/preflight-acceptance.json', 'records/environment-before-live.json', ...new Set(plan.schedule.flatMap(slot => [slot.input_ref, slot.private_ref]))];
  assert.deepEqual([...paths].sort(), expected.sort());
  for (const old of ['v04', 'v05']) assert.ok(!paths.includes(`candidate/basis/f01-rules-${old}.json`));
  const evidence_ref = 'records/synthetic-future-authorization-never-created.json';
  assert.deepEqual(api.requiredFrozenPaths({ ...plan, execution_authorization: { ...plan.execution_authorization, evidence_ref } }).sort(), [...expected, evidence_ref].sort());
});

test('current replay metadata names the v05 candidate while retaining local-only authorization and all 36 bindings', async () => {
  const plan = JSON.parse(await readFile(new URL('../data/replay-plan.json', import.meta.url), 'utf8'));
  assert.equal(plan.candidate_id, 'N02-F01-0.5');
  assert.equal(plan.date, '2026-11-29');
  assert.equal(plan.timezone, 'Asia/Seoul');
  assert.equal(plan.execution_authorization.status, 'not_authorized');
  assert.equal(plan.execution_authorization.scope, 'local_validation_only');
  assert.deepEqual(api.validateC03Plan(plan), []);
});
test('local preparation rejects hidden adopted content in a revision-zero private state', async () => {
  const options = await fixture(); const slot = options.plan.schedule.at(-1);
  const privatePath = path.join(options.root, slot.private_ref);
  const privateData = JSON.parse(await readFile(privatePath, 'utf8'));
  privateData.state.accepted_output = ready();
  await writeFile(privatePath, bytes(privateData));
  const report = await api.inspectC03Plan(options);
  assert.equal(report.status, 'failed'); assert.equal(report.rows.at(-1).status, 'unavailable');
  assert.match(report.rows.at(-1).errors.join(';'), /fresh.*state/i);
});
test('future authorization evidence must match actual prompt and explicit record fields', () => {
  assert.equal(typeof api.authorizationEvidenceErrors, 'function');
  const instructions = 'synthetic authorization guard test only; never used for live evaluation';
  const authorization = { status: 'authorized', scope: 'model_evaluation', source: 'synthetic unit test, not actual user authorization', evidence_ref: 'synthetic-never-created.json', schedule_sha256: 'a'.repeat(64), prompt_sha256: sha256(instructions) };
  const evidence = { kind: 'f01_model_evaluation_authorization', ...authorization };
  assert.deepEqual(api.authorizationEvidenceErrors({ authorization, instructions, evidence }), []);
  for (const field of ['kind', 'status', 'scope', 'source', 'schedule_sha256', 'prompt_sha256']) {
    assert.ok(api.authorizationEvidenceErrors({ authorization, instructions, evidence: { ...evidence, [field]: 'changed' } }).length, field);
  }
  assert.ok(api.authorizationEvidenceErrors({ authorization, instructions: 'different prompt', evidence }).length);
  assert.ok(api.authorizationEvidenceErrors({ authorization, instructions, evidence: null }).length);
});
