import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join, resolve } from 'node:path';
import { createHash } from 'node:crypto';
import { bytes, copy, newInput, ready, clarifying, snapshot, followup, ref, specification } from './fixtures.mjs';

const api = await import('../src/workflow.mjs').catch(() => ({}));
const artifactApi = await import('../src/artifacts.mjs').catch(() => ({}));
const contractApi = await import('../src/contract.mjs').catch(() => ({}));
const displayApi = await import('../src/display.mjs').catch(() => ({}));
const testRoot = fileURLToPath(new URL('.', import.meta.url));
const sha = b => createHash('sha256').update(b).digest('hex');
function harness(t, { output = ready, validator, sink, model, runtimeProvider } = {}) {
  assert.equal(typeof api.createWorkflow, 'function', 'stateful workflow must exist');
  assert.equal(typeof artifactApi.ArtifactStore, 'function', 'append-only artifact store must exist');
  const dir = mkdtempSync(join(testRoot, '.core-test-'));
  t.after(() => { assert.ok(resolve(dir).startsWith(resolve(testRoot) + '\\') || resolve(dir).startsWith(resolve(testRoot) + '/')); rmSync(dir, { recursive: true }); });
  const store = new artifactApi.ArtifactStore(dir);
  let current = snapshot(newInput()); let calls = 0; let deliveries = 0;
  const w = api.createWorkflow({ store,
    model: model ?? (async ({ input }) => { calls++; return { outputBytes: bytes(output(input)), usage: {}, transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0 } }; }),
    validator: validator === undefined ? contractApi.validateModelOutput : validator,
    deliverySink: sink ?? (async () => { deliveries++; return { status: 'sent', kind: 'synthetic_test_sink', detail: 'In-process test collection only; not a user message.' }; }),
    runtimeProvider: runtimeProvider ?? (async () => copy(current))
  });
  return { w, store, dir, calls: () => calls, deliveries: () => deliveries, set: i => { current = snapshot(i); }, setSnapshot: s => { current = s; }, run: (i, options = {}) => w.process(bytes(i), { eventId: `event-${i.turn_id}`, ...options }) };
}
async function seed(t, output = ready) { const h = harness(t, { output }); const i = newInput(); const r = await h.run(i); assert.equal(r.report.automatic.status, 'passed', JSON.stringify(r.report)); assert.equal(r.report.adoption.accepted, true); return { h, i, r }; }
const controlEvent = (control, id = 'UC') => ({ control, eventId: `control-${control}`, sources: [{ id, kind: 'user_message', synthetic: true, locator: 'synthetic direct control', lines: [{ n: 1, text: control === 'pause' ? '잠깐 멈춰' : '이 요청을 취소해' }] }], refs: [ref(id)] });
const expectNotice = (r, state, reason) => { assert.equal(r.kind, 'control_notice'); assert.equal(r.notice.workflow_state, state); assert.equal(r.notice.reason_code, reason); assert.equal(r.notice.new_model_call, false); assert.equal(r.notice.handoff_eligible, false); assert.equal(r.report.adoption.accepted, false); assert.equal(r.report.profile, 'control_notice'); assert.equal('completion' in r.notice, false); };

test('AC01 saves exact bytes before parse, real hashes, actual validator and immutable adapter input', async t => {
  let supplied;
  const i = newInput(); const raw = Buffer.from('  ' + JSON.stringify(i) + '\n');
  const h = harness(t, { model: async ({ input, inputBytes }) => { supplied = Buffer.from(inputBytes); input.sources[0].lines[0].text = 'adapter mutation'; inputBytes.fill(65); return { outputBytes: Buffer.from('\n' + JSON.stringify(ready(i)) + '  '), transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0 } }; } });
  const r = await h.w.process(raw, { eventId: 'exact-bytes' });
  assert.equal(r.report.adoption.accepted, true, JSON.stringify(r.report)); assert.deepEqual(supplied, raw);
  assert.deepEqual(readFileSync(r.artifacts.input.record_ref), raw);
  assert.equal(r.report.input_sha256, sha(raw)); assert.equal(r.report.output_sha256, sha(readFileSync(r.artifacts.output.record_ref)));
  assert.equal(r.state.accepted_output.summary.goal[0].text, ready(i).summary.goal[0].text);
  assert.equal(r.report.semantic.status, 'not_run'); assert.match(r.display, /AI 잠정 대조: 미실시/); assert.match(r.display, /사용자 최종 확인: 미실시/);
});
test('C01 unanswered delivered question waits with no extra call, revision or retransmission', async t => {
  const { h, i, r } = await seed(t, clarifying); assert.equal(r.state.effective_status, 'waiting_user'); assert.equal(r.output.decision.status, 'clarifying');
  const j = followup(i, r.state, 'no_new_input'); h.set(j); const next = await h.run(j); expectNotice(next, 'waiting', 'awaiting_reply'); assert.equal(h.calls(), 1); assert.equal(h.deliveries(), 1); assert.equal(next.state.revision, 1);
});
test('C02 pause latch persists across documents for ready and clarifying; explicit resume rechecks gates', async t => {
  for (const output of [ready, clarifying]) {
    const { h, i, r } = await seed(t, output); await h.w.control(i.request_id, controlEvent('pause'));
    const j = followup(i, r.state, 'user_change'); j.sources.at(-1).kind = 'provided_document'; h.set(j);
    expectNotice(await h.run(j), 'held', 'user_paused'); assert.equal(h.calls(), 1);
    j.turn_id = 'T003'; j.event.kind = 'resume'; j.sources.push({ id: 'RESUME-AFTER-DOC', kind: 'user_message', synthetic: true, locator: 'synthetic fresh resume after document', lines: [{ n: 1, text: '이어서 해줘.' }] }); j.event.source_ids = ['RESUME-AFTER-DOC']; j.runtime.budget = { mode: 'enforced', status: 'exhausted', policy_id: 'SYN-RESTRICTION' }; h.set(j);
    expectNotice(await h.run(j), 'held', 'budget_exhausted'); assert.equal(h.calls(), 1);
    j.turn_id = 'T004'; j.runtime.budget = { mode: 'record_only', status: 'not_applicable', policy_id: null }; h.set(j); await h.run(j); assert.equal(h.calls(), 2);
  }
});
test('C03 cancellation is irreversible in request ID; a new ID starts independently', async t => {
  const { h, i, r } = await seed(t); await h.w.control(i.request_id, controlEvent('cancel'));
  const j = followup(i, r.state, 'resume'); h.set(j); expectNotice(await h.run(j), 'cancelled', 'user_cancelled'); assert.equal(h.calls(), 1);
  const fresh = newInput('REQ-SYN-002'); h.set(fresh); const result = await h.run(fresh); assert.equal(result.report.adoption.accepted, true); assert.equal(h.calls(), 2); assert.equal(h.w.getState(i.request_id).revision, 1);
});
test('C04 blocking request exhausted; C06 unconfigured; C07 unobservable all stop before adapter', async t => {
  for (const [status, reason, policy_id] of [['exhausted', 'budget_exhausted', 'LIMIT'], ['unconfigured', 'budget_unconfigured', null], ['required_cap_unobservable', 'required_cap_unobservable', 'LIMIT']]) {
    const h = harness(t, { output: clarifying }); const i = newInput(); i.runtime.budget = { mode: 'enforced', status, policy_id }; h.set(i);
    const r = await h.run(i); expectNotice(r, 'held', reason); assert.equal(h.calls(), 0); assert.equal(r.state.accepted_output, null);
  }
});
test('C04 actual accepted blocking unknown remains unresolved when later enforced budget exhausts', async t => {
  const { h, i, r } = await seed(t, clarifying); const j = followup(i, r.state, 'no_new_input'); j.runtime.budget = { mode: 'enforced', policy_id: 'SYN-LIMIT', status: 'exhausted' }; h.set(j);
  const result = await h.run(j); expectNotice(result, 'held', 'budget_exhausted'); assert.equal(result.state.accepted_output.unknowns[0].status, 'open'); assert.equal(result.state.effective_status, 'waiting_user'); assert.equal(h.calls(), 1);
});
test('C05 later budget and next_review authorization gates preserve accepted ready', async t => {
  for (const reason of ['budget_exhausted', 'authorization_missing']) {
    const { h, i, r } = await seed(t); const j = followup(i, r.state, 'no_new_input');
    if (reason === 'budget_exhausted') j.runtime.budget = { mode: 'enforced', policy_id: 'LIMIT', status: 'exhausted' }; else j.runtime.authorization.next_review = false;
    h.set(j); const next = await h.run(j); expectNotice(next, 'held', reason); assert.equal(next.notice.last_accepted_f01_status, 'ready_for_review'); assert.equal(next.state.revision, 1); assert.equal(h.calls(), 1);
  }
});
test('resolved runtime-only block can reuse unchanged ready while pending changed goals remain separate', async t => {
  const { h, i, r } = await seed(t); const blocked = followup(i, r.state, 'no_new_input'); blocked.runtime.budget = { mode: 'enforced', policy_id: 'SYN-LIMIT', status: 'exhausted' }; h.set(blocked); expectNotice(await h.run(blocked), 'held', 'budget_exhausted');
  const allowed = copy(blocked); allowed.turn_id = 'T003'; allowed.runtime.budget = { mode: 'record_only', policy_id: null, status: 'not_applicable' }; h.set(allowed); const result = await h.run(allowed); assert.equal(result.kind, 'reuse'); assert.equal(result.state.workflow_state, 'active'); assert.equal(result.report.handoff.eligible, true); assert.equal(h.calls(), 1);
});
test('C08 missing previous and C10 missing clarify authorization block before adapter', async t => {
  for (const kind of ['missing', 'authorization']) {
    const h = harness(t); const i = newInput(); if (kind === 'missing') { i.base_revision = 1; i.runtime.input_status = 'missing'; } else i.runtime.authorization.clarify = false;
    h.set(i); expectNotice(await h.run(i), 'held', kind === 'missing' ? 'input_incomplete' : 'authorization_missing'); assert.equal(h.calls(), 0);
  }
});
test('C09 initial intake counts Unicode codepoints, LF and unique original source IDs: exact boundary and overflows', async t => {
  assert.equal(typeof contractApi.measureInitialIntake, 'function');
  assert.deepEqual(contractApi.measureInitialIntake([{ id: 'U', kind: 'user_message', lines: [{ n: 1, text: '😀\r\n가' }] }, { id: 'U', kind: 'user_message', lines: [{ n: 1, text: '😀\r\n가' }] }]), { code_points: 3, documents: 0 });
  for (const [points, docs, blocked] of [[12000, 5, false], [12001, 5, true], [12000, 6, true]]) {
    const h = harness(t); const i = newInput(); i.sources[0].lines[0].text = '😀'.repeat(points);
    for (let n = 0; n < docs; n++) i.sources.push({ id: `D${n}`, kind: 'provided_document', synthetic: true, locator: 'synthetic intake boundary', lines: [] });
    h.set(i); const r = await h.run(i); if (blocked) { expectNotice(r, 'held', 'input_over_limit'); assert.equal(h.calls(), 0); } else { assert.equal(h.calls(), 1); assert.equal(r.report.adoption.accepted, true); }
  }
});
test('C11 failed, unknown and throwing deliveries never become waiting; accepted understanding retained', async t => {
  for (const sink of [async () => ({ status: 'not_sent', kind: 'synthetic_test_sink', detail: 'failed' }), async () => null, async () => { throw new Error('sink unavailable'); }]) {
    const h = harness(t, { output: clarifying, sink }); const r = await h.run(newInput()); expectNotice(r, 'held', 'delivery_unconfirmed'); assert.equal(r.state.revision, 1); assert.equal(r.state.effective_status, 'clarifying'); assert.equal(r.modelReport.delivery[0].status, 'not_sent');
  }
});
test('question ID from failed delivery cannot be reused by resumed model output', async t => {
  const h = harness(t, { output: clarifying, sink: async () => ({ status: 'not_sent', kind: 'synthetic_test_sink' }) }); const i = newInput(); const first = await h.run(i); expectNotice(first, 'held', 'delivery_unconfirmed');
  const resumed = followup(i, first.state, 'resume'); h.set(resumed); const result = await h.run(resumed);
  expectNotice(result, 'held', 'validation_failed'); assert.equal(result.modelReport.automatic.checks.find(c => c.id === 'V08').result, 'failed'); assert.equal(result.state.revision, 1); assert.equal(result.state.question_log.length, 1);
});
test('C12 pause between validation and delivery suppresses sink', async t => {
  let h; let calls = 0;
  h = harness(t, { output: clarifying, validator: async args => { const r = contractApi.validateModelOutput(args); await h.w.control(args.input.request_id, controlEvent('pause')); return r; }, sink: async () => { calls++; return { status: 'sent', kind: 'synthetic_test_sink' }; } });
  const r = await h.run(newInput()); expectNotice(r, 'held', 'user_paused'); assert.equal(calls, 0); assert.equal(r.state.effective_status, null); assert.equal(r.modelReport.delivery[0].status, 'not_sent');
});
test('a new pause arriving during resumed call cannot be cleared by that earlier resume event', async t => {
  let h;
  h = harness(t, { validator: async args => { const r = contractApi.validateModelOutput(args); if (args.input.turn_id === 'T002') await h.w.control(args.input.request_id, { ...controlEvent('pause', 'UC-LATE'), eventId: 'new-pause-after-resume' }); return r; } });
  const i = newInput(); const first = await h.run(i); await h.w.control(i.request_id, controlEvent('pause'));
  const j = followup(i, first.state, 'resume'); h.set(j); const r = await h.run(j);
  expectNotice(r, 'held', 'user_paused'); assert.equal(r.state.revision, 1); assert.equal(r.state.control, 'pause'); assert.equal(h.calls(), 2);
});
test('Q1 consumed resume evidence cannot release a later pause or trigger another call without a pause', async t => {
  const { h, i, r } = await seed(t); await h.w.control(i.request_id, controlEvent('pause', 'PAUSE1'));
  const resume1 = followup(i, r.state, 'resume'); resume1.sources.at(-1).id = 'RESUME1'; resume1.event.source_ids = ['RESUME1']; h.set(resume1); const accepted = await h.run(resume1); assert.equal(accepted.report.adoption.accepted, true);
  await h.w.control(i.request_id, { ...controlEvent('pause', 'PAUSE2'), eventId: 'pause-2' });
  const replay = copy(resume1); replay.turn_id = 'T003'; replay.base_revision = accepted.state.revision; replay.previous = { revision: accepted.state.revision, effective_status: accepted.state.effective_status, accepted_output: copy(accepted.state.accepted_output) }; replay.question_log = copy(accepted.state.question_log); h.set(replay);
  const blocked = await h.run(replay); expectNotice(blocked, 'held', 'user_paused'); assert.equal(h.calls(), 2); assert.equal(blocked.state.revision, 2);
  const fresh = copy(replay); fresh.turn_id = 'T004'; fresh.sources.push({ id: 'RESUME2', kind: 'user_message', synthetic: true, locator: 'synthetic later resume', lines: [{ n: 1, text: '두 번째 중단 이후 다시 재개해.' }] }); fresh.event.source_ids = ['RESUME2']; h.set(fresh); const allowed = await h.run(fresh); assert.equal(allowed.report.adoption.accepted, true); assert.equal(allowed.state.control, 'none'); assert.equal(h.calls(), 3);
  const duplicate = copy(fresh); duplicate.turn_id = 'T005'; duplicate.base_revision = allowed.state.revision; duplicate.previous = { revision: allowed.state.revision, effective_status: allowed.state.effective_status, accepted_output: copy(allowed.state.accepted_output) }; h.set(duplicate); const reused = await h.run(duplicate); assert.equal(reused.kind, 'reuse'); assert.equal(h.calls(), 3);
});
test('Q1 unconsumed pending resume survives another gate but becomes stale after a newer pause', async t => {
  for (const laterPause of [false, true]) {
    const { h, i, r } = await seed(t); await h.w.control(i.request_id, controlEvent('pause', 'PAUSE1'));
    const resume = followup(i, r.state, 'resume'); resume.runtime.budget = { mode: 'enforced', policy_id: 'SYN-LIMIT', status: 'exhausted' }; h.set(resume); expectNotice(await h.run(resume), 'held', 'budget_exhausted'); assert.equal(h.calls(), 1);
    if (laterPause) await h.w.control(i.request_id, { ...controlEvent('pause', 'PAUSE2'), eventId: 'pause-2-after-pending-resume' });
    const retry = copy(resume); retry.turn_id = 'T003'; retry.runtime.budget = { mode: 'record_only', policy_id: null, status: 'not_applicable' }; h.set(retry); const result = await h.run(retry);
    if (laterPause) { expectNotice(result, 'held', 'user_paused'); assert.equal(h.calls(), 1); } else { assert.equal(result.report.adoption.accepted, true); assert.equal(h.calls(), 2); }
  }
});
test('Q1 a direct source observed before pause cannot be relabeled as a fresh resume afterward', async t => {
  const { h, i, r } = await seed(t); const blocked = followup(i, r.state, 'user_change'); blocked.runtime.budget = { mode: 'enforced', policy_id: 'SYN-LIMIT', status: 'exhausted' }; h.set(blocked); expectNotice(await h.run(blocked), 'held', 'budget_exhausted');
  await h.w.control(i.request_id, controlEvent('pause', 'NEW-PAUSE'));
  const oldSourceResume = copy(blocked); oldSourceResume.turn_id = 'T003'; oldSourceResume.event.kind = 'resume'; oldSourceResume.runtime.budget = { mode: 'record_only', policy_id: null, status: 'not_applicable' }; h.set(oldSourceResume);
  expectNotice(await h.run(oldSourceResume), 'held', 'user_paused'); assert.equal(h.calls(), 1);
});
test('Q2 malformed source containers and entries persist input failure instead of throwing or reviving ready', async t => {
  for (const malformed of [{ malformed: true }, null, 'invalid source collection', [null], [{ id: 'BROKEN', kind: 'user_message', lines: null }]]) {
    const { h, i, r } = await seed(t); const bad = followup(i, r.state, 'user_change'); bad.sources = malformed; h.set(bad); const failed = await h.run(bad);
    expectNotice(failed, 'held', 'input_incomplete'); assert.equal(failed.inputReport.automatic.status, 'failed'); assert.equal(h.calls(), 1); assert.equal(failed.state.pending_block.reason_code, 'input_incomplete'); assert.deepEqual(readFileSync(failed.artifacts.input.record_ref), bytes(bad));
    const idle = followup(i, failed.state, 'no_new_input'); idle.turn_id = 'T003'; h.set(idle); const held = await h.run(idle); expectNotice(held, 'held', 'input_incomplete'); assert.equal(held.report.handoff.eligible, false); assert.equal(h.calls(), 1);
  }
});
test('Q2 malformed trusted control sources are recorded while valid independent pause/cancel retain priority', async t => {
  for (const malformed of [{ bad: true }, [null], [{ id: 'UC', kind: 'user_message', lines: null }]]) {
    const { h, i, r } = await seed(t); const changed = followup(i, r.state, 'user_change'); h.setSnapshot({ ...snapshot(changed), control_sources: malformed }); const result = await h.run(changed);
    expectNotice(result, 'held', 'input_incomplete'); assert.equal(result.inputReport.automatic.checks.find(c => c.id === 'V12').result, 'failed'); assert.equal(h.calls(), 1);
  }
  for (const control of ['pause', 'cancel']) {
    const { h, i, r } = await seed(t); const changed = followup(i, r.state, 'user_change'); const observed = snapshot(changed); changed.sources = { malformed: true }; const direct = controlEvent(control); observed.runtime.control = control; observed.runtime.control_refs = direct.refs; observed.control_sources = direct.sources; h.setSnapshot(observed);
    const result = await h.run(changed); expectNotice(result, control === 'pause' ? 'held' : 'cancelled', control === 'pause' ? 'user_paused' : 'user_cancelled'); assert.equal(result.inputReport.automatic.status, 'failed'); assert.equal(h.calls(), 1);
  }
});
test('Q3 display labels notice-format and model-output checks separately, including unresolved-failure reuse', async t => {
  for (const status of ['failed', 'unavailable']) {
    let calls = 0;
    const h = harness(t, { model: async ({ input }) => ({ outputBytes: ++calls === 1 || status === 'unavailable' ? bytes(ready(input)) : 'not-json' }), validator: status === 'unavailable' ? args => args.input.base_revision === 0 ? contractApi.validateModelOutput(args) : null : undefined });
    const input = newInput(); const first = await h.run(input); assert.match(first.display, /F01 출력 자동 검사: passed/);
    const changed = followup(input, first.state, 'user_change'); h.set(changed); const result = await h.run(changed);
    assert.match(result.display, /상태 안내 형식 검사: passed/); assert.ok(result.display.includes(`F01 출력 자동 검사: ${status}`)); assert.doesNotMatch(result.display, /^자동 검사: passed$/m);
    const idle = followup(input, result.state, 'no_new_input'); idle.turn_id = 'T003'; h.set(idle); const repeated = await h.run(idle);
    assert.match(repeated.display, /상태 안내 형식 검사: passed/); assert.ok(repeated.display.includes(`F01 출력 자동 검사: ${status}`)); assert.equal(calls, 2); assert.equal(repeated.state.pending_block.model_automatic_status, status);
  }
});
test('C13 record_only allows ready with unknown usage null plus reasons and no invented cap', async t => {
  const { h, r } = await seed(t); assert.equal(r.report.handoff.eligible, true); assert.equal(h.calls(), 1); assert.equal(r.usage.input_tokens, null); assert.equal(r.usage.cost_usd, null); assert.ok(r.usage.unavailable_reasons.input_tokens); assert.ok(r.usage.unavailable_reasons.cost_usd); assert.equal(r.usage.actual_model_calls, 0);
});
test('C14 mandatory restriction downgrade and absent trusted snapshot cannot call', async t => {
  const h = harness(t); const i = newInput(); h.setSnapshot({ ...snapshot(i), mandatory_limits: true });
  const r = await h.run(i); expectNotice(r, 'held', 'input_incomplete'); assert.equal(h.calls(), 0); assert.equal(r.inputReport.automatic.checks.find(c => c.id === 'V12').result, 'failed');
  const h2 = harness(t, { runtimeProvider: async () => null }); expectNotice(await h2.run(i), 'held', 'input_incomplete'); assert.equal(h2.calls(), 0);
});
test('F01/F02/F03/F12 malformed or invalid raw output preserved with no adoption or delivery', async t => {
  for (const mutate of [o => JSON.stringify(o).slice(0, -1), o => { delete o.completion; return JSON.stringify(o); }, o => { o.summary.goal[0].refs[0].source_id = 'ABSENT'; return JSON.stringify(o); }, o => { o.next_action.type = 'ask_user'; return JSON.stringify(o); }]) {
    const i = newInput(); const raw = mutate(ready(i)); const h = harness(t, { model: async () => ({ outputBytes: raw }) }); const r = await h.run(i);
    expectNotice(r, 'held', 'validation_failed'); assert.equal(r.state.revision, 0); assert.equal(h.deliveries(), 0); assert.equal(readFileSync(r.artifacts.output.record_ref, 'utf8'), raw);
  }
});
test('F04 actual failed checker report; F05 missing; F06 exception never accepted', async t => {
  for (const [reason, validator] of [ ['validation_failed', args => { const r = contractApi.validateModelOutput(args); r.automatic.checks.find(c => c.id === 'V02').result = 'failed'; r.automatic.status = 'failed'; return r; }], ['validation_unavailable', async () => null], ['validation_unavailable', async () => { throw new Error('injected checker unavailability'); }] ]) {
    const h = harness(t, { validator }); const r = await h.run(newInput()); expectNotice(r, 'held', reason); assert.equal(r.state.revision, 0); assert.equal(h.deliveries(), 0);
  }
});
test('validator status failed or unavailable is never promoted to passed by inconsistent check rows', async t => {
  for (const status of ['failed', 'unavailable']) {
    const h = harness(t, { validator: args => { const report = contractApi.validateModelOutput(args); report.automatic.status = status; return report; } });
    const r = await h.run(newInput()); assert.equal(r.kind, 'control_notice'); assert.equal(r.state.revision, 0); assert.equal(r.modelReport.handoff.eligible, false);
  }
});
test('F07 model error and F08 adapter timeout use execution_failure without invented notice enum or JSON failure', async t => {
  for (const code of ['MODEL_ERROR', 'ETIMEDOUT']) {
    const h = harness(t, { model: async () => { throw Object.assign(new Error(code), { code }); } }); const r = await h.run(newInput());
    assert.equal(r.kind, 'execution_failure'); assert.equal(r.executionFailure.code, code); assert.equal(r.report, null); assert.equal(r.notice, undefined); assert.equal(r.state.revision, 0); assert.equal(r.artifacts.output, undefined); assert.equal(h.deliveries(), 0);
  }
});
test('failed transport retains observed usage, upstream record and exact partial output without model validation', async t => {
  const partial = Buffer.from([0xff, 0x00, 0x7b, 0x22]); let checks = 0;
  const h = harness(t, { model: async () => { throw Object.assign(new Error('synthetic transport failure after usage event'), { code: 'SYNTHETIC_TRANSPORT_FAILURE', usage: { input_tokens: 123, output_tokens: 7, total_tokens: 130 }, transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0, record_ref: 'synthetic:upstream-failed-turn' }, outputBytes: partial }); }, validator: () => { checks++; throw new Error('must not validate transport failure'); } });
  const result = await h.run(newInput()); assert.equal(result.kind, 'execution_failure'); assert.equal(checks, 0); assert.equal(result.usage.input_tokens, 123); assert.equal(result.usage.output_tokens, 7); assert.equal(result.usage.total_tokens, 130); assert.equal(result.usage.cost_usd, null); assert.equal(result.usage.actual_model_calls, 0);
  assert.deepEqual(readFileSync(result.artifacts.partialOutput.record_ref), partial);
  assert.equal(JSON.parse(readFileSync(result.artifacts.transport.record_ref)).record_ref, 'synthetic:upstream-failed-turn'); assert.equal(result.executionFailure.transport_record_ref, result.artifacts.transport.record_ref); assert.equal(result.report, null);
});
test('F09 cancel in-flight prevents late output adoption and delivery but preserves exact late bytes', async t => {
  let release; let started; const start = new Promise(r => { started = r; }); const gate = new Promise(r => { release = r; }); const i = newInput(); const raw = bytes(ready(i));
  const h = harness(t, { model: async () => { started(); await gate; return { outputBytes: raw }; } });
  const pending = h.run(i); await start; await h.w.control(i.request_id, controlEvent('cancel')); release(); const r = await pending;
  expectNotice(r, 'cancelled', 'user_cancelled'); assert.equal(r.state.revision, 0); assert.deepEqual(readFileSync(r.artifacts.output.record_ref), raw); assert.equal(h.deliveries(), 0);
});
test('cancel priority is preserved even when late output fails validation', async t => {
  let release; let started; const start = new Promise(r => { started = r; }); const gate = new Promise(r => { release = r; }); const i = newInput();
  const h = harness(t, { model: async () => { started(); await gate; return { outputBytes: 'malformed late response' }; } });
  const pending = h.run(i); await start; await h.w.control(i.request_id, controlEvent('cancel')); release(); const r = await pending;
  expectNotice(r, 'cancelled', 'user_cancelled'); assert.equal(r.modelReport.automatic.status, 'failed');
});
test('F10 report with another real output hash fails V14', async t => {
  const h = harness(t, { validator: args => { const other = ready(args.input); other.decision.reason = '다른 원출력'; return contractApi.validateModelOutput({ ...args, outputBytes: bytes(other) }); } });
  const r = await h.run(newInput()); expectNotice(r, 'held', 'validation_failed'); assert.equal(r.modelReport.automatic.checks.find(c => c.id === 'V14').result, 'failed'); assert.equal(r.state.revision, 0);
});
test('F11 subsequent removal of open blocking is rejected and keeps previous state', async t => {
  const h = harness(t, { output: input => input.base_revision === 0 ? clarifying(input) : ready(input) }); const i = newInput(); const r = await h.run(i); const j = followup(i, r.state); h.set(j);
  const rejected = await h.run(j); expectNotice(rejected, 'held', 'validation_failed');
  assert.equal(rejected.modelReport.automatic.checks.find(c => c.id === 'V05').result, 'failed'); assert.equal(rejected.modelReport.adoption.accepted, false); assert.equal(h.w.getState(i.request_id).revision, 1); assert.equal(h.deliveries(), 1);
});
test('F13 all four invalid budget mutations block with V01 and do not default mode', async t => {
  const mutations = [b => { delete b.mode; }, b => { b.status = 'available'; }, b => { b.policy_id = 'FALSE'; }, b => { b.status = 'not_applicable'; }];
  for (const [index, mutate] of mutations.entries()) {
    const h = harness(t); const i = newInput(); if (index === 3) i.runtime.budget = { mode: 'enforced', status: 'available', policy_id: 'LIMIT' };
    assert.equal(contractApi.validateInput({ inputBytes: bytes(i), runtimeSnapshot: snapshot(i), state: h.w.getState(i.request_id) }).automatic.status, 'passed');
    mutate(i.runtime.budget); h.set(i); const r = await h.run(i); expectNotice(r, 'held', 'input_incomplete'); assert.equal(r.inputReport.automatic.checks.find(c => c.id === 'V01').result, 'failed'); assert.equal(h.calls(), 0);
  }
});
test('known semantic failed blocks; unavailable and not_run never claim passed', async t => {
  for (const status of ['failed', 'unavailable', 'not_run']) {
    const h = harness(t); const semantic = { status, reviewer: status === 'not_run' ? null : 'synthetic review', findings: status === 'failed' ? [{ id: 'M01', result: 'failed', refs: [ref()], detail: 'known synthetic semantic failure' }] : [] };
    const r = await h.run(newInput(), { semantic }); if (status === 'failed') { expectNotice(r, 'held', 'validation_failed'); assert.equal(r.state.revision, 0); } else { assert.equal(r.report.adoption.accepted, true); assert.equal(r.report.semantic.status, status); }
  }
});
test('known semantic failure remains blocking even if its finding record is malformed', async t => {
  const h = harness(t); const semantic = { status: 'failed', reviewer: 'synthetic reviewer', findings: [{ id: 'M01', result: 'failed', refs: null, detail: 'known mismatch' }] };
  const r = await h.run(newInput(), { semantic }); expectNotice(r, 'held', 'validation_failed'); assert.equal(r.state.revision, 0); assert.equal(r.modelReport.semantic.status, 'failed');
  assert.deepEqual(JSON.parse(readFileSync(r.artifacts.semanticObservation.record_ref, 'utf8')).supplied, semantic);
});
test('ready followed by failed changed-goal validation stays held on no input without stale handoff/display', async t => {
  const h = harness(t, { model: async ({ input }) => ({ outputBytes: input.base_revision === 0 ? bytes(ready(input)) : 'malformed changed-goal response' }) });
  const i = newInput(); const first = await h.run(i); const changed = followup(i, first.state, 'user_change'); h.set(changed); const bad = await h.run(changed); expectNotice(bad, 'held', 'validation_failed');
  const idle = copy(changed); idle.turn_id = 'T003'; idle.event = { kind: 'no_new_input', source_ids: [], reply_to: [] }; idle.previous = { revision: bad.state.revision, effective_status: bad.state.effective_status, accepted_output: copy(bad.state.accepted_output) }; idle.question_log = copy(bad.state.question_log); h.set(idle);
  const result = await h.run(idle); expectNotice(result, 'held', 'validation_failed'); assert.equal(result.state.revision, 1); assert.equal(result.report.handoff.eligible, false); assert.match(result.display, /이전 유효 요약/); assert.doesNotMatch(result.display, /다음 검토를 시작할 만큼|전달할 수 있습니다/);
});
test('ready followed by changed-goal transport failure remains execution-held on no input', async t => {
  let calls = 0; const h = harness(t, { model: async ({ input }) => { calls++; if (input.base_revision) throw Object.assign(new Error('synthetic changed-goal transport error'), { code: 'SYNTHETIC_ERROR' }); return { outputBytes: bytes(ready(input)) }; } });
  const i = newInput(); const first = await h.run(i); const changed = followup(i, first.state, 'user_change'); h.set(changed); const failed = await h.run(changed); assert.equal(failed.kind, 'execution_failure');
  const idle = copy(changed); idle.turn_id = 'T003'; idle.event = { kind: 'no_new_input', source_ids: [], reply_to: [] }; h.set(idle); const result = await h.run(idle);
  assert.equal(result.kind, 'execution_failure'); assert.equal(result.executionFailure.code, 'SYNTHETIC_ERROR'); assert.equal(result.report, null); assert.equal(calls, 2); assert.match(result.display, /이전 유효 요약/); assert.doesNotMatch(result.display, /다음 검토를 시작할 만큼|전달할 수 있습니다/);
});
test('changed goal blocked before call cannot inherit old ready handoff when budget later clears without new assessment', async t => {
  const { h, i, r } = await seed(t); const changed = followup(i, r.state, 'user_change'); changed.runtime.budget = { mode: 'enforced', policy_id: 'SYN-LIMIT', status: 'exhausted' }; h.set(changed); expectNotice(await h.run(changed), 'held', 'budget_exhausted');
  const idle = copy(changed); idle.turn_id = 'T003'; idle.event = { kind: 'no_new_input', source_ids: [], reply_to: [] }; idle.runtime.budget = { mode: 'record_only', policy_id: null, status: 'not_applicable' }; h.set(idle); const result = await h.run(idle);
  assert.equal(result.state.workflow_state, 'held'); assert.notEqual(result.report?.handoff?.eligible, true); assert.equal(h.calls(), 1); assert.match(result.display, /이전 유효 요약/); assert.doesNotMatch(result.display, /다음 검토를 시작할 만큼|전달할 수 있습니다/);
});
test('last allowed call may adopt ready after budget exhaustion but handoff remains blocked', async t => {
  let count = 0; const i = newInput(); i.runtime.budget = { mode: 'enforced', policy_id: 'LIMIT', status: 'available' };
  const h = harness(t, { runtimeProvider: async () => { const s = snapshot(i); if (++count > 1) s.runtime.budget.status = 'exhausted'; return s; } });
  const r = await h.run(i); assert.equal(r.state.accepted_output.decision.status, 'ready_for_review'); assert.equal(r.state.revision, 1); assert.equal(r.modelReport.handoff.eligible, false); expectNotice(r, 'held', 'budget_exhausted');
});
test('workflow rejects concurrent events for same request while allowing synchronous control latch', async t => {
  let release; let started; const start = new Promise(r => { started = r; }); const gate = new Promise(r => { release = r; }); const i = newInput();
  const h = harness(t, { model: async () => { started(); await gate; return { outputBytes: bytes(ready(i)) }; } });
  const pending = h.run(i); await start; await assert.rejects(h.run(i), /in.flight|concurrent/i); release(); await pending;
});
test('no new input reuses ready and getState copies cannot mutate accepted state', async t => {
  const { h, i, r } = await seed(t); const j = followup(i, r.state, 'no_new_input'); h.set(j); const next = await h.run(j);
  assert.equal(next.kind, 'reuse'); assert.equal(h.calls(), 1); const changed = h.w.getState(i.request_id); changed.accepted_output.summary.goal[0].text = 'tamper'; assert.notEqual(h.w.getState(i.request_id).accepted_output.summary.goal[0].text, 'tamper');
});
test('empty claimed user reply is blocked; old source repeated as a change does not trigger model', async t => {
  const { h, i, r } = await seed(t, clarifying); const j = followup(i, r.state, 'no_new_input'); j.event.kind = 'user_reply'; h.set(j);
  expectNotice(await h.run(j), 'held', 'input_incomplete'); assert.equal(h.calls(), 1);
  // Repeating an old source does not resolve the immediately preceding input failure.
  j.event.kind = 'user_change'; j.event.source_ids = ['U001']; j.turn_id = 'T003'; h.set(j); const old = await h.run(j); expectNotice(old, 'held', 'input_incomplete'); assert.equal(h.calls(), 1);
});
test('original source content cannot be overwritten in followup input', async t => {
  const { h, i, r } = await seed(t); const j = followup(i, r.state, 'user_change'); j.sources[0].lines[0].text = 'changed original'; h.set(j);
  const result = await h.run(j); expectNotice(result, 'held', 'input_incomplete'); assert.equal(result.inputReport.automatic.checks.find(c => c.id === 'V04').result, 'failed'); assert.equal(h.calls(), 1);
});
test('control notice hashes bind the actual stored event and notice bytes', async t => {
  const h = harness(t); const i = newInput(); i.runtime.authorization.clarify = false; h.set(i); const r = await h.run(i);
  assert.equal(r.report.input_sha256, sha(readFileSync(r.artifacts.controlEvent.record_ref))); assert.equal(r.report.output_sha256, sha(readFileSync(r.artifacts.notice.record_ref)));
});
test('explicit control immediately records valid notice without needing a subsequent process call', async t => {
  const { h, i } = await seed(t); const r = await h.w.control(i.request_id, controlEvent('pause'));
  expectNotice(r, 'held', 'user_paused'); assert.equal(h.w.getState(i.request_id).workflow_state, 'held'); assert.equal(h.calls(), 1);
  const bad = controlEvent('cancel'); bad.sources[0].kind = 'provided_document'; assert.throws(() => h.w.control(i.request_id, bad), /direct user/);
});
test('display deterministic and preserves adopted question/options/conditions; invalid drafts excluded', async t => {
  const { r } = await seed(t, clarifying); assert.equal(typeof displayApi.renderDisplay, 'function'); const a = displayApi.renderDisplay({ state: r.state, report: r.report }); const b = displayApi.renderDisplay({ state: copy(r.state), report: copy(r.report) }); assert.equal(a, b);
  assert.ok(a.includes(r.output.questions[0].text)); assert.ok(a.includes('분류 후보')); assert.ok(a.includes('로컬 처리와 원문 보존'));
  const h = harness(t, { model: async () => ({ outputBytes: '{"secret-invalid-draft":"SHOULD_NOT_DISPLAY"}' }) }); const bad = await h.run(newInput()); assert.doesNotMatch(bad.display, /SHOULD_NOT_DISPLAY/); assert.match(bad.display, /검사 실패/);
});
test('artifact files immutable across state updates and synthetic delivery never claims actual user send', async t => {
  const { h, i, r } = await seed(t, clarifying); const before = new Map(readdirSync(h.dir).map(f => [f, sha(readFileSync(join(h.dir, f)))]));
  const j = followup(i, r.state, 'no_new_input'); h.set(j); await h.run(j); for (const [f, hash] of before) assert.equal(sha(readFileSync(join(h.dir, f))), hash);
  const delivery = JSON.parse(readFileSync(r.report.delivery[0].record_ref, 'utf8')); assert.equal(delivery.kind, 'synthetic_test_sink'); assert.equal(delivery.actual_user_delivery, false);
});
test('fixture mapping contains all fourteen controls and thirteen failure groups, no fabricated E counts', () => {
  assert.equal(specification.controls.length, 14); assert.equal(specification.failures.length, 13); assert.equal(new Set([...specification.controls, ...specification.failures].map(c => c.fixture_id)).size, 27);
});
test('four dependent decisions run five legitimate adapter calls without fixed question/call cap', async t => {
  const h = harness(t, { output: input => {
    const step = input.base_revision; const result = ready(input);
    result.unknowns = Array.from({ length: 4 }, (_, index) => ({ id: `N00${index + 1}`, kind: 'user_decision', description: `가상 결정 ${index + 1}`, status: index < step ? 'resolved' : 'open', blocking: true, affects: ['scope_in'], summary_ids: ['I001'], impact: '다음 결정의 범위가 달라짐', refs: [ref()], depends_on: index ? [`N00${index}`] : [], resolution: { method: 'ask_user', detail: '선행 답 이후 선택 질문' }, resolved_by: index < step ? [ref(`U00${index + 2}`)] : [] }));
    if (step) result.change_notes = [{ item_id: `N00${step}`, reason: '실제 합성 답변으로 결정 해소', refs: [ref(`U00${step + 1}`)] }];
    if (step < 4) {
      result.questions = [{ id: `Q00${step + 1}`, unknown_ids: [`N00${step + 1}`], text: `가상 결정 ${step + 1}의 선택은?`, purpose: '다음 결정의 범위를 정한다.', prerequisite_ids: step ? [`N00${step}`] : [], options: [], recommendation: null, repeat_reason: null }];
      result.completion[3] = { id: 'F01-C04', result: 'not_met', reason: '선행 결정 미해결', refs: [ref()], unknown_ids: [`N00${step + 1}`] };
      result.decision = { status: 'clarifying', reason_code: 'needs_user_decision', reason: '현재 순서의 결정 필요', refs: [ref()], unknown_ids: [`N00${step + 1}`] };
      result.next_action = { type: 'ask_user', target_ids: [`Q00${step + 1}`], resume_condition: null };
    }
    return result;
  } });
  let input = newInput(); let result = await h.run(input);
  for (let n = 1; n <= 4; n++) {
    assert.equal(result.kind, 'model_output', JSON.stringify(result.modelReport)); assert.equal(result.state.effective_status, 'waiting_user');
    const sourceId = `U00${n + 1}`; const next = copy(input); next.turn_id = `T00${n + 1}`; next.base_revision = result.state.revision; next.previous = { revision: result.state.revision, effective_status: result.state.effective_status, accepted_output: copy(result.state.accepted_output) };
    next.sources.push({ id: sourceId, kind: 'user_message', synthetic: true, locator: 'synthetic decision ledger', lines: [{ n: 1, text: `가상 결정 ${n}의 실제 시험 답변` }] }); next.event = { kind: 'user_reply', source_ids: [sourceId], reply_to: [`Q00${n}`] }; next.question_log = copy(result.state.question_log); next.question_log.find(q => q.id === `Q00${n}`).answer_refs = [ref(sourceId)];
    h.set(next); result = await h.run(next); input = next;
  }
  assert.equal(result.kind, 'model_output', JSON.stringify(result.modelReport)); assert.equal(result.state.effective_status, 'ready_for_review'); assert.equal(h.calls(), 5); assert.equal(h.deliveries(), 4); assert.equal(result.state.revision, 5);
});
