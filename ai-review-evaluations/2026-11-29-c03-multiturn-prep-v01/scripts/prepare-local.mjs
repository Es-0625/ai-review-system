/** Preparation only: recorded output replay and input/control checks. No live adapter import. */
import assert from 'node:assert/strict';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ArtifactStore, sha256 } from '../basis/candidate/src/artifacts.mjs';
import { createWorkflow } from '../basis/candidate/src/workflow.mjs';
import { validateInput, validateModelOutput } from '../basis/candidate/src/contract.mjs';
import { buildFollowup, verifyExecutionFreeze } from '../controller/legacy-session.mjs';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const clone = value => structuredClone(value);
const bytes = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const load = async file => JSON.parse(await readFile(file, 'utf8'));
const save = async (file, value) => writeFile(file, bytes(value), { flag: 'wx' });
const label = process.argv[2];
assert.match(label ?? '', /^[a-z0-9]+(?:-[a-z0-9]+)*$/u);
const RUN = path.join(ROOT, 'records', label);
await mkdir(RUN);
const plan = await load(path.join(ROOT, 'data/multiturn-plan.json'));
const freezePath = path.join(ROOT, 'records/preparation-freeze.json');
const freezeSha = sha256(await readFile(freezePath));
const outcomes = [];
const controls = [];
const probes = [];
let replayInvocations = 0;

function trusted(runtime, recordRef) {
  return { runtime: clone(runtime), record_ref: recordRef, mandatory_limits: false };
}

function deliveredBinding(state) {
  const questions = state.question_log.filter(q => q.delivery === 'sent' && !q.answer_refs.length);
  assert.ok(questions.length > 0, 'No delivered unanswered question');
  const bindings = questions.map(log => {
    const q = state.accepted_output.questions.find(item => item.id === log.id);
    assert.ok(q, 'Question missing from accepted output');
    const receipt = state.delivery_records.find(d => d.request_id === state.request_id &&
      d.turn_id === state.accepted_output.turn_id && d.question_id === q.id && d.status === 'sent');
    assert.ok(receipt?.record_ref, 'Actual delivery receipt missing');
    assert.equal(log.text, q.text);
    assert.equal(receipt.text, q.text);
    assert.deepEqual(receipt.options, q.options, 'Delivered option order changed');
    assert.equal(receipt.recommendation, q.recommendation);
    return { question_id: q.id, question_sha256: sha256(bytes(q)),
      options_sha256: sha256(bytes(q.options)), receipt_ref: receipt.record_ref,
      receipt_sha256: sha256(bytes(receipt)), actual_user_delivery: false };
  });
  return bindings;
}

function buildEvent(prior, state, { turnId, kind, source, reply = false, extraSources = [] }) {
  const qids = reply ? deliveredBinding(state).map(b => b.question_id) : [];
  const refs = source ? source.lines.map(l => ({ source_id: source.id, line_start: l.n, line_end: l.n })) : [];
  return {
    contract_version: prior.contract_version, request_id: prior.request_id, turn_id: turnId,
    base_revision: state.revision, event: { kind, source_ids: source ? [source.id] : [], reply_to: qids },
    sources: [...clone(prior.sources), ...clone(extraSources), ...(source ? [clone(source)] : [])],
    previous: { revision: state.revision, effective_status: state.effective_status, accepted_output: clone(state.accepted_output) },
    question_log: state.question_log.map(q => ({ ...clone(q), answer_refs: qids.includes(q.id) ? [...clone(q.answer_refs), ...refs] : clone(q.answer_refs) })),
    runtime: clone(prior.runtime)
  };
}

function arrivedOnly(input, seed, allowedSources) {
  assert.deepEqual(input.sources, [...clone(seed.sources), ...clone(allowedSources)], 'Unexpected future/changed source');
}

async function observeProbe(id, operation) {
  const result = await operation();
  probes.push({ id, status: 'passed', ...result });
}

async function negativeInputProbe(id, base, state, snapshot, mutate, expectedCheck) {
  await observeProbe(id, async () => {
    const changed = clone(base); mutate(changed);
    const report = validateInput({ inputBytes: bytes(changed), state, runtimeSnapshot: snapshot });
    await save(path.join(RUN, id + '.input.json'), changed);
    await save(path.join(RUN, id + '.report.json'), report);
    assert.equal(report.automatic.status, 'failed');
    assert.equal(report.automatic.checks.find(c => c.id === expectedCheck)?.result, 'failed');
    return { kind: 'expected_rejection', rejecting_check: expectedCheck, observed_automatic: report.automatic.status };
  });
}

async function run() {
  assert.equal(plan.current_scope, 'preparation_and_local_recorded_seed_replay_only');
  assert.equal(plan.schedule.length, 33);
  for (const slot of plan.schedule) {
    await verifyExecutionFreeze({ rootDirectory: ROOT, freezePath, expectedFreezeSha256: freezeSha });
    const caseData = plan.cases.find(c => c.case_id === slot.case_id);
    const folder = path.join(RUN, slot.slot_id);
    await mkdir(folder);
    const store = new ArtifactStore(path.join(folder, 'events'));
    const inputBytes = await readFile(path.join(ROOT, slot.seed_ref, 'input.raw.json'));
    const outputBytes = await readFile(path.join(ROOT, slot.seed_ref, 'output.raw.json'));
    const input = JSON.parse(inputBytes);
    const policy = store.append('local-runtime-policy', { runtime: input.runtime, mode: 'record_only',
      synthetic_domain_authorization: true, actual_model_calls: 0, source: 'Local preparation request; recorded bytes only' });
    const snapshot = trusted(input.runtime, policy.record_ref);
    let slotCalls = 0;
    const workflow = createWorkflow({ store, runtimeProvider: () => clone(snapshot),
      model: async args => {
        slotCalls++; replayInvocations++;
        assert.equal(slotCalls, 1, 'No follow-up model response is fabricated in preparation');
        assert.equal(sha256(args.inputBytes), sha256(inputBytes), 'Recorded output must match its exact seed input');
        return { outputBytes, transport: { kind: 'recorded_output_replay', actual_model_calls: 0 } };
      },
      deliverySink: async ({ requestId, turnId, questions }) => {
        const receipt = store.append('local-synthetic-sink', { request_id: requestId, turn_id: turnId,
          questions, status: 'sent', actual_user_delivery: false, kind: 'synthetic_test_sink' });
        return { status: 'sent', kind: 'synthetic_test_sink', record_ref: receipt.record_ref,
          detail: 'Local preparation receiver, not a real user delivery.' };
      }
    });
    const first = await workflow.process(inputBytes, { eventId: slot.slot_id + '-seed' });
    await save(path.join(folder, 'seed-result.json'), first);
    assert.equal(first.kind, 'model_output');
    assert.equal(first.report.automatic.status, 'passed');
    assert.equal(first.report.adoption.accepted, true);
    assert.equal(first.state.effective_status, 'waiting_user');
    assert.equal(first.report.semantic.status, 'not_run');
    const binding = deliveredBinding(first.state);
    await save(path.join(folder, 'delivered-binding.json'), { output_sha256: sha256(outputBytes), binding });
    let state = first.state;
    let next = null;
    let arrived = [];
    async function controlCheck(result, reason) {
      assert.equal(result.kind, 'control_notice');
      assert.equal(result.notice.reason_code, reason);
      assert.equal(result.report.automatic.status, 'passed');
      assert.equal(result.notice.new_model_call, false);
      assert.equal(result.notice.handoff_eligible, false);
      assert.equal(result.state.revision, 1);
      assert.equal(result.state.delivery_records.length, first.state.delivery_records.length);
      assert.equal(slotCalls, 1);
      controls.push({ slot_id: slot.slot_id, reason, observed_model_calls: 0, status: 'passed' });
    }
    if (caseData.kind === 'pause_resume' || caseData.kind === 'cancel_late_reply') {
      const controlAnswer = caseData.answer_ledger[0];
      const isPause = caseData.kind === 'pause_resume';
      const result = await workflow.control(input.request_id, { control: isPause ? 'pause' : 'cancel',
        refs: controlAnswer.source.lines.map(l => ({ source_id: controlAnswer.source.id, line_start: l.n, line_end: l.n })),
        sources: [...input.sources, controlAnswer.source], eventId: slot.slot_id + '-control' });
      await save(path.join(folder, 'control-result.json'), result);
      await controlCheck(result, isPause ? 'user_paused' : 'user_cancelled');
      state = result.state;
      const answer = caseData.answer_ledger[1];
      next = buildEvent(input, state, { turnId: 'T003', kind: isPause ? 'resume' : 'user_reply',
        source: answer.source, reply: true, extraSources: [controlAnswer.source] });
      arrived = [controlAnswer.source, answer.source];
      if (!isPause) {
        await save(path.join(folder, 'late-reply-input.json'), next);
        const late = await workflow.process(bytes(next), { eventId: slot.slot_id + '-late-reply' });
        await save(path.join(folder, 'late-reply-result.json'), late);
        await controlCheck(late, 'user_cancelled');
        assert.deepEqual(late.state.accepted_output, first.state.accepted_output);
        next = null;
      }
    } else if (caseData.kind === 'waiting_then_reply') {
      const waitingInput = buildEvent(input, state, { turnId: 'T002', kind: 'no_new_input' });
      await save(path.join(folder, 'waiting-input.json'), waitingInput);
      const waiting = await workflow.process(bytes(waitingInput), { eventId: slot.slot_id + '-waiting' });
      await save(path.join(folder, 'waiting-result.json'), waiting);
      await controlCheck(waiting, 'awaiting_reply');
      state = waiting.state;
      next = buildEvent(input, state, { turnId: 'T003', kind: 'user_reply', source: caseData.answer_ledger[0].source, reply: true });
      arrived = [caseData.answer_ledger[0].source];
    } else {
      next = buildFollowup({ input, state, answer: caseData.answer_ledger[0],
        questionIds: binding.map(b => b.question_id), suppliedAnswers: [] });
      arrived = [caseData.answer_ledger[0].source];
    }
    if (next) {
      arrivedOnly(next, input, arrived);
      const report = validateInput({ inputBytes: bytes(next), runtimeSnapshot: snapshot, state });
      await save(path.join(folder, 'followup.input.json'), next);
      await save(path.join(folder, 'followup-input-report.json'), report);
      assert.equal(report.automatic.status, 'passed');
      assert.deepEqual(next.previous.accepted_output, state.accepted_output);
      assert.equal(next.base_revision, state.revision);
      assert.ok(next.question_log.filter(q => next.event.reply_to.includes(q.id)).every(q => q.answer_refs.length > 0));
      if (caseData.case_id === 'MT05') {
        const option = first.output.questions[0].options[0];
        assert.equal(option, '도구명으로 보관 위치 찾기');
        await save(path.join(folder, 'ordinal-selection-binding.json'), {
          literal_reply: caseData.answer_ledger[0].source.lines[0].text, index: 0, actual_option: option,
          binding, expected_meaning: '도구명으로 보관 위치 찾기', source: 'Observed delivered seed option, not invented expansion of user text'
        });
      }
    }
    if (caseData.case_id === 'MT02') {
      await save(path.join(folder, 'third-turn-blueprint.json'), {
        status: 'awaiting_actual_second_output', after_answers: ['A1'], answer: caseData.answer_ledger[1],
        required: 'Use the actually accepted second output and newly delivered content question. Never manufacture its state or reuse Q001.',
        expected: caseData.events[2].expected, actual_followup_input_generated: false
      });
    }
    outcomes.push({ slot_id: slot.slot_id, status: 'passed', recorded_seed_replays: slotCalls,
      seed_input_sha256: sha256(inputBytes), seed_output_sha256: sha256(outputBytes),
      local_adopted_revision: first.state.revision, synthetic_delivery: true, actual_user_delivery: false,
      followup_input_materialized: next !== null, followup_input_automatic: next ? 'passed' : 'not_applicable',
      third_turn_blueprint: caseData.case_id === 'MT02', actual_model_calls: 0, live_followup_observation: 'not_run' });

    if (slot.slot_id === 'MT01-R1') {
      await negativeInputProbe('N01-wrong-question', next, state, snapshot, v => v.event.reply_to = ['Q999'], 'V02');
      await negativeInputProbe('N02-stale-revision', next, state, snapshot, v => v.base_revision = 0, 'V04');
      await negativeInputProbe('N03-missing-previous', next, state, snapshot, v => v.previous = null, 'V04');
      await negativeInputProbe('N04-changed-accepted-output', next, state, snapshot, v => v.previous.accepted_output.summary.goal[0].text += ' 변조', 'V04');
      await negativeInputProbe('N05-changed-question-log', next, state, snapshot, v => v.question_log[0].text += ' 변조', 'V04');
      await observeProbe('N06-missing-receipt', async () => {
        const changed = clone(state); changed.delivery_records = [];
        assert.throws(() => buildFollowup({ input, state: changed, answer: caseData.answer_ledger[0], questionIds: ['Q001'], suppliedAnswers: [] }), /receipt/);
        return { kind: 'expected_rejection', guard: 'legacy buildFollowup' };
      });
      await observeProbe('N07-reused-answer', async () => {
        assert.throws(() => buildFollowup({ input, state, answer: caseData.answer_ledger[0], questionIds: ['Q001'], suppliedAnswers: ['A1'] }), /Repeated answer/);
        return { kind: 'expected_rejection', guard: 'legacy buildFollowup' };
      });
      await observeProbe('N08-unarrived-answer', async () => {
        const future = plan.cases.find(c => c.case_id === 'MT02').answer_ledger[1];
        assert.throws(() => buildFollowup({ input, state, answer: future, questionIds: ['Q001'], suppliedAnswers: [] }), /future prerequisite/);
        return { kind: 'expected_rejection', guard: 'legacy buildFollowup' };
      });
      await observeProbe('N09-future-source-leak', async () => {
        const changed = clone(next); changed.sources.push(plan.cases.find(c => c.case_id === 'MT02').answer_ledger[1].source);
        assert.throws(() => arrivedOnly(changed, input, arrived), /Unexpected future/);
        return { kind: 'expected_rejection', guard: 'preparation arrived-source equality; not a core semantic check' };
      });
      const unchanged = clone(first.output); unchanged.turn_id = next.turn_id; unchanged.base_revision = next.base_revision;
      const newRef = { source_id: arrived[0].id, line_start: 1, line_end: 1 };
      const variants = [
        ['P01-V05-unchanged', 'passed', () => {}],
        ['N10-V05-unbacked-summary', 'failed', v => v.summary.goal[0].text += ' 근거 없는 변경'],
        ['N11-V05-missing-unknown', 'failed', v => v.unknowns.shift()],
        ['N12-V05-unbacked-resolution', 'failed', v => { v.unknowns[0].status = 'resolved'; v.unknowns[0].blocking = false; v.unknowns[0].resolved_by = [newRef]; }],
        ['P02-V05-recorded-resolution', 'passed', v => { v.unknowns[0].status = 'resolved'; v.unknowns[0].blocking = false; v.unknowns[0].resolved_by = [newRef]; v.change_notes.push({ item_id: v.unknowns[0].id, reason: '가상 새 답의 장면을 근거로 해소한 구조 검사', refs: [newRef] }); }]
      ];
      for (const [id, expected, mutate] of variants) {
        await observeProbe(id, async () => {
          const candidate = clone(unchanged); mutate(candidate);
          const report = validateModelOutput({ inputBytes: bytes(next), outputBytes: bytes(candidate), runtimeSnapshot: snapshot, state });
          await save(path.join(RUN, id + '.output.json'), candidate);
          await save(path.join(RUN, id + '.report.json'), report);
          assert.equal(report.automatic.checks.find(c => c.id === 'V05').result, expected);
          return { kind: 'isolated_V05_probe', expected_V05: expected, observed_V05: expected,
            aggregate_automatic: report.automatic.status, full_output_validity_claimed: false };
        });
      }
    }
    if (slot.slot_id === 'MT05-R1') {
      await observeProbe('N13-changed-option-order', async () => {
        const changed = clone(first.state); changed.accepted_output.questions[0].options.reverse();
        assert.throws(() => deliveredBinding(changed), /Delivered option order changed/);
        return { kind: 'expected_rejection', guard: 'preparation receipt/accepted-question equality' };
      });
    }
  }
  assert.equal(outcomes.length, 33);
  assert.equal(outcomes.filter(x => x.followup_input_materialized).length, 30);
  assert.equal(controls.length, 12);
  assert.equal(probes.length, 15);
  await verifyExecutionFreeze({ rootDirectory: ROOT, freezePath, expectedFreezeSha256: freezeSha });
  const summary = { date: '2026-11-29', timezone: 'Asia/Seoul', kind: 'local_recorded_seed_preparation', status: 'passed',
    preparation_freeze_sha256: freezeSha, slots_checked: outcomes.length, recorded_seed_adapter_invocations: replayInvocations,
    materialized_followup_inputs: 30, deferred_third_turn_blueprints: 3, control_notices_checked: controls.length,
    local_probes_passed: probes.length, actual_model_calls: 0, actual_user_deliveries: 0, actual_downstream_executions: 0,
    live_followup_observations: 0, live_semantic_correctness: 'not_run', user_final_semantic: 'not_run',
    isolated_V05_warning: 'Only V05 is asserted for five synthetic output variants; their aggregate reports are preserved, not relabeled passed.',
    outcomes, controls, probes };
  await save(path.join(RUN, 'summary.json'), summary);
  console.log(JSON.stringify({ ...summary, outcomes: undefined, controls: undefined, probes: undefined }));
}
try { await run(); }
catch (error) {
  await save(path.join(RUN, 'failure.json'), { status: 'failed', message: error.message, stack: error.stack,
    recorded_seed_adapter_invocations: replayInvocations, outcomes, controls, probes, actual_model_calls: 0 });
  console.error(error); process.exitCode = 1;
}
