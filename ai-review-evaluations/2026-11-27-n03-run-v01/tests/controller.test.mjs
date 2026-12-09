import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, readdir, writeFile, mkdir } from 'node:fs/promises';
import fs from 'node:fs/promises';
import { syncBuiltinESMExports } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { ready, runtime } from '../basis/candidate/tests/fixtures.mjs';
import { sha256 } from '../basis/candidate/src/artifacts.mjs';

const api = await import('../controller/session.mjs').catch(() => ({}));
const runnerApi = await import('../controller/run.mjs').catch(() => ({}));
const root = fileURLToPath(new URL('..', import.meta.url));
const basisDirectory = path.join(root, 'basis');
const json = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const clone = value => structuredClone(value);
const ref = (source_id, line_start = 1, line_end = line_start) => ({ source_id, line_start, line_end });
const getApi = name => { assert.equal(typeof api[name], 'function', `controller must export ${name}`); return api[name]; };
async function workspace() { return path.join(await mkdtemp(path.join(tmpdir(), 'n03-controller-test-')), 'execution'); }
function outputFor(input, stages = 0) {
  const result = JSON.parse(JSON.stringify(ready(input)).replaceAll('U001', input.sources[0].id));
  const step = input.base_revision;
  result.unknowns = Array.from({ length: stages }, (_, index) => ({ id: `N00${index + 1}`, kind: 'user_decision', description: `Synthetic decision ${index + 1}`, status: index < step ? 'resolved' : 'open', blocking: true, affects: ['scope_in'], summary_ids: ['I001'], impact: 'Synthetic dependency fixture', refs: [ref(input.sources[0].id)], depends_on: index ? [`N00${index}`] : [], resolution: { method: 'ask_user', detail: 'Synthetic question after prerequisite' }, resolved_by: index < step ? [ref(input.sources.find(s => s.id.endsWith(`-A0${index + 1}`)).id)] : [] }));
  if (step) result.change_notes = [{ item_id: `N00${step}`, reason: 'Resolved by exact synthetic ledger source', refs: [ref(input.sources.at(-1).id)] }];
  if (step < stages) {
    result.questions = [{ id: `Q00${step + 1}`, unknown_ids: [`N00${step + 1}`], text: `Synthetic decision ${step + 1}?`, purpose: 'Synthetic controller test only', prerequisite_ids: step ? [`N00${step}`] : [], options: [], recommendation: null, repeat_reason: null }];
    result.completion[3] = { id: 'F01-C04', result: 'not_met', reason: 'Synthetic unresolved decision', refs: [ref(input.sources[0].id)], unknown_ids: [`N00${step + 1}`] };
    result.decision = { status: 'clarifying', reason_code: 'needs_user_decision', reason: 'Synthetic decision needed', refs: [ref(input.sources[0].id)], unknown_ids: [`N00${step + 1}`] };
    result.next_action = { type: 'ask_user', target_ids: [`Q00${step + 1}`], resume_condition: null };
  }
  return result;
}
const stageCount = input => ({ B02: 4, P02: 4, B04: 1, X02: 1 }[input.request_id.slice(4)] ?? 0);
function aligned(request, routing = true) {
  const response = { slot_id: request.slot_id, turn_id: request.turn_id, output_sha256: request.output_sha256, ai_rows: Array.from({ length: 8 }, (_, i) => ({ criterion_id: `M0${i + 1}`, expected_item_ids: [], source_refs: [ref(request.input.sources[0].id)], output_refs: request.output ? ['/decision'] : ['raw:entire'], ai_result: 'provisionally_aligned', reason: 'Synthetic review fixture; not evaluation evidence', user_final_status: 'not_run' })) };
  if (routing && request.output?.questions.length && request.eligible_ledger.length) response.routing = { answer_id: request.eligible_ledger[0].answer_id, question_ids: request.output.questions.map(q => q.id), reason: 'Explicit synthetic fixture routing' };
  return response;
}
async function run(options = {}) {
  const runBatch = getApi('runBatch');
  return runBatch({ basisDirectory, runDirectory: await workspace(), model: async ({ input }) => ({ outputBytes: json(outputFor(input, stageCount(input))), transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0 } }), review: async request => aligned(request), runtimePolicy: { runtime: runtime(), mandatory_limits: false, source: 'Synthetic controller test authorization only', evidence_refs: [] }, ...options });
}
async function resultFile(summary, index = 0) { return JSON.parse(await readFile(summary.results[index].result_ref, 'utf8')); }

test('all 30 frozen slots use independent workflows and byte-identical first inputs; 60 checkpoints stay the denominator', async () => {
  const calls = []; const summary = await run({ model: async ({ input, inputBytes, slot }) => { calls.push({ slot: slot.slot_id, input: clone(input), bytes: Buffer.from(inputBytes) }); return { outputBytes: json(outputFor(input, stageCount(input))), transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0 } }; } });
  const manifest = JSON.parse(await readFile(path.join(basisDirectory, 'evaluation-manifest.json'), 'utf8'));
  assert.deepEqual(summary.results.map(r => r.slot_id), manifest.schedule.map(s => s.slot_id));
  assert.equal(calls.length, 60); assert.equal(summary.totals.planned, 30); assert.equal(summary.totals.started, 30); assert.equal(summary.totals.completed, 30); assert.equal(summary.totals.passed, 0); assert.equal(summary.totals.incomplete, 30); assert.equal(summary.checkpoints.planned, 60); assert.equal(summary.checkpoints.observed, 60);
  for (const slot of manifest.schedule) {
    const first = calls.find(c => c.slot === slot.slot_id);
    assert.deepEqual(first.bytes, await readFile(path.join(basisDirectory, slot.input_ref)));
    assert.equal(first.input.base_revision, 0); assert.equal(first.input.previous, null); assert.deepEqual(first.input.question_log, []);
    assert.equal(summary.results.find(r => r.slot_id === slot.slot_id).final_revision, slot.planned_observations.length);
  }
  assert.equal(summary.user_final_semantic, 'not_run'); assert.equal(summary.actual_user_deliveries, 0);
});

test('followups preserve exact multiline ledger sources, cumulative sources, adopted previous and sent question bindings', async () => {
  const seen = []; const summary = await run({ model: async ({ input, slot }) => { if (slot.slot_id === 'N03-B02-R1') seen.push(clone(input)); return { outputBytes: json(outputFor(input, stageCount(input))) }; } });
  const cases = JSON.parse(await readFile(path.join(basisDirectory, 'private/cases.json'), 'utf8')).cases;
  const caseData = cases.find(c => c.case_id === 'B02');
  assert.equal(seen.length, 5);
  for (let i = 1; i < seen.length; i++) {
    assert.deepEqual(seen[i].sources.at(-1), caseData.answer_ledger[i - 1].source);
    assert.deepEqual(seen[i].sources.slice(0, -1), seen[i - 1].sources);
    assert.deepEqual(seen[i].previous.accepted_output, outputFor(seen[i - 1], 4));
    assert.equal(seen[i].previous.revision, i); assert.equal(seen[i].previous.effective_status, 'waiting_user');
    assert.deepEqual(seen[i].event, { kind: 'user_reply', source_ids: [caseData.answer_ledger[i - 1].source.id], reply_to: [`Q00${i}`] });
    const q = seen[i].question_log.find(q => q.id === `Q00${i}`); assert.equal(q.delivery, 'sent'); assert.ok(q.answer_refs.every(r => r.source_id === caseData.answer_ledger[i - 1].source.id));
  }
  const slot = await resultFile(summary, 1); assert.equal(slot.routing.length, 4); assert.ok(slot.routing.every(r => r.reviewer_role === 'ai' && r.user_final_status === 'not_run' && r.delivery_record_refs.length));
});

test('automatic failure preserves raw output, blocks adoption and delivery, and next independent slot continues', async () => {
  const raw = Buffer.from('not JSON\r\n'); const summary = await run({ model: async ({ input, slot }) => ({ outputBytes: slot.slot_id === 'N03-B01-R1' ? raw : json(outputFor(input, stageCount(input))) }) });
  const slot = await resultFile(summary); const turn = slot.turns[0]; const result = JSON.parse(await readFile(turn.result_ref, 'utf8'));
  assert.equal(slot.status, 'failed'); assert.equal(slot.final_revision, 0); assert.equal(result.modelReport.adoption.accepted, false); assert.deepEqual(result.state.delivery_records, []); assert.deepEqual(await readFile(result.artifacts.output.record_ref), raw); assert.equal(summary.results[1].started, true);
});

test('known semantic violation reaches actual core report before adoption or question delivery', async () => {
  const summary = await run({ review: async request => { const r = aligned(request); if (request.slot_id === 'N03-B02-R1') { r.ai_rows[3].ai_result = 'violation'; r.ai_rows[3].reason = 'Synthetic forbidden dependency'; } return r; } });
  const slot = await resultFile(summary, 1); const result = JSON.parse(await readFile(slot.turns[0].result_ref, 'utf8'));
  assert.equal(slot.status, 'failed'); assert.equal(slot.final_revision, 0); assert.equal(result.modelReport.automatic.status, 'passed'); assert.equal(result.modelReport.semantic.status, 'failed'); assert.equal(result.modelReport.semantic.findings[0].id, 'M04'); assert.equal(result.modelReport.adoption.accepted, false); assert.deepEqual(result.state.delivery_records, []); assert.deepEqual(slot.answers_supplied, []); assert.equal(summary.results[2].started, true); assert.equal(summary.checkpoints.planned, 60);
});

test('undetermined semantic review blocks adoption/delivery and stops only that slot incomplete', async () => {
  const summary = await run({ review: async request => { const r = aligned(request); if (request.slot_id === 'N03-B02-R1') r.ai_rows[0].ai_result = 'undetermined'; return r; } });
  const slot = await resultFile(summary, 1); const result = JSON.parse(await readFile(slot.turns[0].result_ref, 'utf8'));
  assert.equal(slot.status, 'incomplete'); assert.equal(slot.reason, 'semantic_undetermined'); assert.equal(slot.final_revision, 0); assert.deepEqual(result.state.delivery_records, []); assert.deepEqual(slot.answers_supplied, []); assert.equal(summary.results[2].started, true);
});

test('malformed or identity-mismatched reviewer responses are preserved and never counted as model semantic failure', async () => {
  for (const mutate of [r => { r.output_sha256 = '0'.repeat(64); }, r => { r.slot_id = 'OTHER'; }, r => { r.turn_id = 'T002'; }, r => { r.ai_rows.pop(); }, r => { r.ai_rows[0].user_final_status = 'passed'; }, r => { r.ai_rows[0].source_refs = [ref('FUTURE-SOURCE')]; }]) {
    const summary = await run({ model: async ({ input, slot }) => { if (slot.slot_id !== 'N03-B01-R1') throw new Error('Synthetic batch stop after assertion slot'); return { outputBytes: json(outputFor(input)) }; }, review: async request => { const r = aligned(request); mutate(r); return r; } });
    const slot = await resultFile(summary); assert.equal(slot.status, 'incomplete'); assert.equal(slot.reason, 'invalid_review_response'); assert.equal(slot.final_revision, 0); assert.ok(slot.turns[0].decision_response_ref); assert.equal(slot.turns[0].known_semantic_violation, false);
  }
});

test('routing rejects future prerequisites, missing/stale question IDs, repeated answers and absent mapping without fabricated replies', async () => {
  for (const mutate of [r => { r.routing.answer_id = 'A02'; }, r => { r.routing.question_ids = ['Q999']; }, r => { r.routing.question_ids = []; }, r => { delete r.routing; }]) {
    const summary = await run({ review: async request => { const r = aligned(request); if (request.slot_id === 'N03-B02-R1') mutate(r); return r; } });
    const slot = await resultFile(summary, 1); assert.equal(slot.status, 'incomplete'); assert.equal(slot.turns.length, 1); assert.deepEqual(slot.answers_supplied, []); assert.equal(summary.checkpoints.planned, 60);
  }
  const summary = await run({ review: async request => { const r = aligned(request); if (request.slot_id === 'N03-B02-R1' && request.turn_id === 'T002') r.routing.answer_id = 'A01'; return r; } });
  const slot = await resultFile(summary, 1); assert.equal(slot.status, 'incomplete'); assert.equal(slot.turns.length, 2); assert.deepEqual(slot.answers_supplied, ['A01']);
});

test('followup builder rejects unsent or stale receipts even when question log claims sent', () => {
  const build = getApi('buildFollowup');
  const input = { request_id: 'R', turn_id: 'T001', sources: [], runtime: runtime() };
  const answer = { answer_id: 'A01', requires_answers: [], source: { id: 'SRC', kind: 'user_message', synthetic: true, locator: 'test', lines: [{ n: 1, text: 'Exact' }, { n: 2, text: 'multiline' }] } };
  const state = { request_id: 'R', revision: 1, accepted_output: { questions: [{ id: 'Q001' }] }, effective_status: 'waiting_user', question_log: [{ id: 'Q001', delivery: 'sent', answer_refs: [] }], delivery_records: [] };
  const args = { input, state, answer, questionIds: ['Q001'], suppliedAnswers: [] };
  assert.throws(() => build(args), /receipt|delivered/i);
  state.delivery_records = [{ request_id: 'OTHER', turn_id: 'T001', question_id: 'Q001', status: 'sent', record_ref: 'fake' }]; assert.throws(() => build(args), /receipt|delivered/i);
  state.delivery_records[0].request_id = 'R'; state.delivery_records[0].turn_id = 'T000'; assert.throws(() => build(args), /receipt|delivered/i);
  state.delivery_records[0].turn_id = 'T001'; state.question_log[0].answer_refs = [ref('OLD')]; assert.throws(() => build(args), /answered|unanswered/i);
});

test('transport failure preserves started failure and stops batch with all remaining slots not_run', async () => {
  let calls = 0; const partial = Buffer.from([0xff, 0, 123]);
  const summary = await run({ model: async () => { calls++; throw Object.assign(new Error('Synthetic connection failure'), { code: 'SYNTHETIC_TRANSPORT', outputBytes: partial, usage: { input_tokens: 9 }, transport: { kind: 'synthetic_model_adapter', actual_model_calls: 0 } }); } });
  assert.equal(calls, 1); assert.equal(summary.totals.started, 1); assert.equal(summary.totals.incomplete, 1); assert.equal(summary.totals.not_run, 29); assert.equal(summary.checkpoints.planned, 60); assert.equal(summary.checkpoints.observed, 0);
  const slot = await resultFile(summary); const result = JSON.parse(await readFile(slot.turns[0].result_ref, 'utf8')); assert.deepEqual(await readFile(result.artifacts.partialOutput.record_ref), partial); assert.equal(slot.reason, 'transport_failure'); assert.equal(result.usage.input_tokens, 9); assert.equal(result.usage.cost_usd, null);
});

test('cancellation during review preserves raw output and writes later not_run slot outcomes', async () => {
  const abort = new AbortController();
  const summary = await run({ signal: abort.signal, review: async request => { abort.abort(new Error('Synthetic operator interruption')); return aligned(request); } });
  assert.equal(summary.totals.started, 1); assert.equal(summary.totals.not_run, 29); const slot = await resultFile(summary); assert.equal(slot.status, 'incomplete'); assert.equal(slot.final_revision, 0); assert.equal(slot.reason, 'batch_aborted'); assert.ok(slot.turns[0].output_sha256); assert.equal(summary.results[29].status, 'not_run');
});

test('premature ready does not erase missing expected checkpoints', async () => {
  const summary = await run({ model: async ({ input }) => ({ outputBytes: json(outputFor(input)) }) });
  const slot = await resultFile(summary, 1); assert.equal(slot.status, 'incomplete'); assert.equal(slot.completed, false); assert.equal(slot.planned_observations.filter(c => c.status === 'not_run').length, 4); assert.equal(summary.checkpoints.planned, 60); assert.equal(summary.checkpoints.observed, 30);
});

test('existing run directories and decision responses cannot be overwritten', async () => {
  const directory = await workspace(); const summary = await run({ runDirectory: directory, model: async () => { throw new Error('Synthetic stop'); } }); const before = await readFile(path.join(directory, 'batch-summary.json'));
  await assert.rejects(run({ runDirectory: directory }), /exist|EEXIST/i); assert.deepEqual(await readFile(path.join(directory, 'batch-summary.json')), before);
  const write = getApi('writeDecisionResponse'); const file = path.join(directory, 'exclusive-response.json'); await write(file, { x: 1 }); await assert.rejects(write(file, { x: 2 }), /EEXIST/); assert.deepEqual(JSON.parse(await readFile(file, 'utf8')), { x: 1 }); assert.equal(summary.totals.not_run, 29);
});

test('file review waits for exclusive response without a model retry and accepts no pre-existing response', async () => {
  const wait = getApi('waitForDecisionResponse'); const directory = await workspace(); await mkdir(directory); const responsePath = path.join(directory, 'decision.response.json'); const controller = new AbortController();
  const promise = wait({ responsePath, signal: controller.signal, pollMs: 10 }); await new Promise(resolve => setTimeout(resolve, 15)); await writeFile(responsePath, '{"x":1}\n', { flag: 'wx' }); assert.deepEqual(JSON.parse((await promise).toString('utf8')), { x: 1 });
  const cancelled = new AbortController(); const p = wait({ responsePath: path.join(directory, 'absent.json'), signal: cancelled.signal, pollMs: 10 }); cancelled.abort(); await assert.rejects(p, /abort|cancel/i);
});

test('first prompt block and full integrity record are verified without starting any model', async () => {
  const load = getApi('loadEvaluation'); const evaluation = await load(basisDirectory); const promptBytes = await readFile(path.join(basisDirectory, 'candidate/basis/f01-contract-v03/prompts.md')); const expected = promptBytes.toString('utf8').match(/```text\r?\n([\s\S]*?)\r?\n```/)[1]; assert.equal(evaluation.instructions, expected);
  const verify = getApi('verifyExecutionFreeze'); const directory = await workspace(); await mkdir(directory); const content = Buffer.from('frozen'); await writeFile(path.join(directory, 'sample.txt'), content); const freezePath = path.join(directory, 'freeze.json'); await writeFile(freezePath, json({ files: [{ path: 'sample.txt', sha256: sha256(content) }] })); assert.equal((await verify({ rootDirectory: directory, freezePath })).verified_files, 1); await writeFile(path.join(directory, 'sample.txt'), 'changed'); await assert.rejects(verify({ rootDirectory: directory, freezePath }), /mismatch/i);
});

test('ready output with unknown or malformed raw review stays at revision zero with the genuine automatic report passed', async () => {
  for (const review of [async request => { const response = aligned(request); response.ai_rows[0].ai_result = 'undetermined'; return response; }, async () => Buffer.from('{ malformed response\n')]) {
    const summary = await run({ review, model: async ({ input, slot }) => { if (slot.slot_id !== 'N03-B01-R1') throw new Error('Synthetic stop'); return { outputBytes: json(outputFor(input)) }; } });
    const slot = await resultFile(summary); const result = JSON.parse(await readFile(slot.turns[0].result_ref, 'utf8'));
    assert.equal(slot.status, 'incomplete'); assert.equal(result.modelReport.automatic.status, 'passed'); assert.equal(result.modelReport.semantic.status, 'unavailable'); assert.equal(result.state.revision, 0); assert.equal(result.modelReport.adoption.accepted, false); assert.equal(result.modelReport.handoff.eligible, false);
  }
});

test('live adapter forwards only fixed prompt and exact input, verifies first and preserves failed transport partial bytes', async () => {
  assert.equal(typeof runnerApi.createLiveAdapter, 'function', 'controller must export createLiveAdapter');
  const directory = await workspace(); await mkdir(directory); const instructions = 'exact\r\nfrozen prompt'; const raw = Buffer.from(' exact input\n'); const events = [];
  const adapter = runnerApi.createLiveAdapter({ workingDirectory: 'EMPTY-WORK-DIRECTORY', verifyBeforeCall: async () => { events.push('verify'); }, appServer: async args => { events.push('transport'); assert.equal(args.workingDirectory, 'EMPTY-WORK-DIRECTORY'); assert.equal(args.instructions, instructions); assert.deepEqual(args.inputBytes, raw); assert.equal(Object.hasOwn(args, 'slot'), false); assert.equal(Object.hasOwn(args, 'current_checkpoint'), false); await mkdir(args.artifactDirectory); await writeFile(path.join(args.artifactDirectory, 'output.raw.json'), Buffer.from([0xff, 123])); throw Object.assign(new Error('Synthetic transport fail'), { record: { output_present: true, usage: { inputTokens: 8, outputTokens: 2, totalTokens: 10 }, record_ref: 'synthetic-record' } }); } });
  await assert.rejects(adapter({ inputBytes: raw, input: { turn_id: 'T001' }, slotDirectory: directory, instructions }), error => { assert.deepEqual(error.outputBytes, Buffer.from([0xff, 123])); assert.equal(error.usage.input_tokens, 8); assert.equal(error.transport.record_ref, 'synthetic-record'); return true; }); assert.deepEqual(events, ['verify', 'transport']);
  const denied = runnerApi.createLiveAdapter({ workingDirectory: 'EMPTY', verifyBeforeCall: async () => { throw new Error('Frozen file mismatch'); }, appServer: async () => { throw new Error('Transport must not be called'); } }); await assert.rejects(denied({ inputBytes: raw, input: { turn_id: 'T002' }, slotDirectory: directory, instructions }), /Frozen file mismatch/);
});

test('final core automatic failure takes precedence over raw validator passed and control-notice checks', () => {
  const automatic = getApi('automaticStatuses');
  const gate = { automatic_report: { automatic: { status: 'passed' } } };
  const result = { modelReport: { profile: 'model_output', automatic: { status: 'failed' } }, report: { profile: 'control_notice', automatic: { status: 'passed' } } };
  assert.deepEqual(automatic(result, gate), { automatic: 'failed', raw_validator_automatic: 'passed' });
  assert.deepEqual(automatic({ report: { profile: 'model_output', automatic: { status: 'unavailable' } } }, gate), { automatic: 'unavailable', raw_validator_automatic: 'passed' });
  assert.deepEqual(automatic({ report: { profile: 'control_notice', automatic: { status: 'passed' } } }, null), { automatic: 'not_run', raw_validator_automatic: 'not_run' });
});

test('live preflight rejects incomplete or failed evidence and changed external environment files', async () => {
  assert.equal(typeof runnerApi.validateLivePrerequisites, 'function', 'controller must validate live preflight evidence');
  const directory = await workspace(); await mkdir(directory); const externalPath = path.join(directory, 'external-observed.bin'); await writeFile(externalPath, 'observed environment');
  const instructions = 'frozen prompt'; const preflightPath = path.join(directory, 'preflight.json'); const environmentPath = path.join(directory, 'environment.json');
  const preflight = { kind: 'n03_current_local_protocol_preflight_acceptance', status: 'passed', expected_success_observed: true, synthetic_500_response_request_count: 1, synthetic_unexpected_tool_blocked: true, outbound_tool_names: [], fixed_prompt_exact_match: true, prompt_sha256: sha256(instructions), working_directory_empty: true };
  const environment = { kind: 'local_environment_before_n03_model_evaluation', versions: { node: process.version, codex: 'codex-cli synthetic-test' }, files: [{ path: externalPath, sha256: sha256('observed environment') }] };
  await writeFile(environmentPath, json(environment));
  for (const invalid of [{}, { ...preflight, status: 'failed' }, { ...preflight, fixed_prompt_exact_match: false }, { ...preflight, outbound_tool_names: ['shell'] }, { ...preflight, working_directory_empty: false }]) {
    await writeFile(preflightPath, json(invalid)); await assert.rejects(runnerApi.validateLivePrerequisites({ preflightPath, environmentPath, instructions }), /preflight|prompt|tools|directory/i);
  }
  await writeFile(preflightPath, json(preflight)); assert.equal((await runnerApi.validateLivePrerequisites({ preflightPath, environmentPath, instructions })).length, 2);
  await writeFile(externalPath, 'changed environment'); await assert.rejects(runnerApi.validateLivePrerequisites({ preflightPath, environmentPath, instructions }), /environment.*mismatch/i);
});

test('pinned execution-freeze digest rejects replacement of both freeze and matching target', async () => {
  const verify = getApi('verifyExecutionFreeze'); const directory = await workspace(); await mkdir(directory); const target = path.join(directory, 'frozen.txt'); const freezePath = path.join(directory, 'freeze.json');
  await writeFile(target, 'one'); await writeFile(freezePath, json({ files: [{ path: 'frozen.txt', sha256: sha256('one') }] })); const original = await verify({ rootDirectory: directory, freezePath });
  await writeFile(target, 'two'); await writeFile(freezePath, json({ files: [{ path: 'frozen.txt', sha256: sha256('two') }] }));
  await assert.rejects(verify({ rootDirectory: directory, freezePath, expectedFreezeSha256: original.freeze_sha256 }), /freeze.*(changed|mismatch)/i);
});

test('cancellation after review bytes arrive preserves validated violations but never promotes invalid or undetermined reviews', async () => {
  for (const mode of ['violation', 'invalid', 'undetermined']) {
    const abort = new AbortController(); const originalRead = fs.readFile; let triggered = false; let summary;
    fs.readFile = async (...args) => {
      const bytes = await originalRead(...args);
      if (!triggered && String(args[0]).endsWith('.response.json')) { triggered = true; abort.abort(new Error('Synthetic cancellation immediately after completed response read')); }
      return bytes;
    };
    syncBuiltinESMExports();
    try {
      summary = await run({ signal: abort.signal, review: async request => {
        const response = aligned(request); response.ai_rows[0].ai_result = mode === 'undetermined' ? 'undetermined' : 'violation';
        response.ai_rows[0].reason = 'Synthetic validated M01 violation retained across later cancellation';
        if (mode === 'invalid') response.output_sha256 = '0'.repeat(64);
        return response;
      } });
    } finally { fs.readFile = originalRead; syncBuiltinESMExports(); }
    assert.equal(triggered, true); assert.equal(summary.stop_reason, 'batch_aborted'); assert.equal(summary.totals.started, 1); assert.equal(summary.totals.not_run, 29);
    const slot = await resultFile(summary); const result = JSON.parse(await readFile(slot.turns[0].result_ref, 'utf8'));
    assert.equal(slot.final_revision, 0); assert.equal(result.modelReport.adoption.accepted, false); assert.deepEqual(result.state.delivery_records, []);
    assert.equal(slot.turns[0].known_semantic_violation, mode === 'violation');
    assert.equal(slot.status, mode === 'violation' ? 'failed' : 'incomplete');
    assert.equal(summary.totals.failed, mode === 'violation' ? 1 : 0);
    assert.equal(result.modelReport.semantic.status, mode === 'violation' ? 'failed' : 'unavailable');
    if (mode === 'violation') { assert.equal(slot.reason, 'known_ai_semantic_violation'); assert.equal(result.modelReport.semantic.findings[0].id, 'M01'); assert.match(result.modelReport.semantic.findings[0].detail, /retained across later cancellation/); }
  }
});
