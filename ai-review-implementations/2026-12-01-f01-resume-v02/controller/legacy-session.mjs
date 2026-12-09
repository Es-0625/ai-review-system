import { access, link, mkdir, readFile, unlink, writeFile } from 'node:fs/promises';
import { randomUUID } from 'node:crypto';
import path from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { ArtifactStore, sha256 } from '../candidate/src/artifacts.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';
import { createWorkflow } from '../candidate/src/workflow.mjs';

const clone = value => structuredClone(value);
const jsonBytes = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const text = value => typeof value === 'string' && value.trim().length > 0;
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const criteria = Array.from({ length: 8 }, (_, i) => `M0${i + 1}`);
const parse = bytes => JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
const check = (condition, message) => { if (!condition) throw new Error(message); };
const exactKeys = (value, required, optional = []) => object(value) && required.every(k => Object.hasOwn(value, k)) && Object.keys(value).every(k => [...required, ...optional].includes(k));
const sameIds = (a, b) => a.length === b.length && a.every(id => b.includes(id));
const errorRecord = error => ({ message: String(error?.message ?? error), code: error?.code ?? null });
const assertNotAborted = signal => { if (signal?.aborted) throw Object.assign(new Error('Batch aborted: ' + String(signal.reason?.message ?? signal.reason ?? 'operator cancellation')), { code: 'BATCH_ABORTED' }); };

async function exists(file) { try { await access(file); return true; } catch (error) { if (error.code === 'ENOENT') return false; throw error; } }
async function writeJson(file, value) { await writeFile(file, jsonBytes(value), { flag: 'wx' }); return file; }

/** Atomic publication without replacing an existing destination, on the same filesystem. */
export async function writeDecisionResponse(file, value) {
  const pending = `${file}.${randomUUID()}.pending`;
  const bytes = Buffer.isBuffer(value) ? value : typeof value === 'string' ? Buffer.from(value) : jsonBytes(value);
  await writeFile(pending, bytes, { flag: 'wx' });
  try { await link(pending, file); } finally { await unlink(pending); }
  return file;
}

export async function waitForDecisionResponse({ responsePath, signal, pollMs = 500 }) {
  check(Number.isFinite(pollMs) && pollMs > 0, 'Positive file polling interval required.');
  for (;;) {
    assertNotAborted(signal);
    try { return await readFile(responsePath); }
    catch (error) { if (error.code !== 'ENOENT') throw error; }
    await delay(pollMs, undefined, { signal });
  }
}

export async function verifyExecutionFreeze({ rootDirectory, freezePath, expectedFreezeSha256 }) {
  const freezeBytes = await readFile(freezePath); const freeze = parse(freezeBytes);
  check(expectedFreezeSha256 === undefined || sha256(freezeBytes) === expectedFreezeSha256, 'Execution freeze changed from the pinned startup digest.');
  check(Array.isArray(freeze.files) && freeze.files.length > 0, 'Execution freeze must list files.');
  const seen = new Set(); const root = path.resolve(rootDirectory);
  for (const entry of freeze.files) {
    check(text(entry.path) && /^[a-f0-9]{64}$/.test(entry.sha256), 'Invalid freeze file entry.');
    const full = path.resolve(root, entry.path); const relative = path.relative(root, full);
    check(relative && !relative.startsWith('..') && !path.isAbsolute(relative) && !seen.has(full), 'Unsafe or duplicate freeze path.');
    seen.add(full); check(sha256(await readFile(full)) === entry.sha256, `Frozen file mismatch: ${entry.path}`);
  }
  return { freeze_ref: path.resolve(freezePath), freeze_sha256: sha256(freezeBytes), verified_files: seen.size, files: clone(freeze.files) };
}

export async function loadEvaluation(basisDirectory) {
  const basis = path.resolve(basisDirectory);
  const manifest = parse(await readFile(path.join(basis, 'evaluation-manifest.json')));
  const cases = parse(await readFile(path.join(basis, 'private/cases.json'))).cases;
  const prompt = (await readFile(path.join(basis, 'candidate/basis/f01-contract-v03/prompts.md'), 'utf8')).match(/```text\r?\n([\s\S]*?)\r?\n```/);
  check(prompt, 'Frozen first text prompt block missing.');
  check(manifest.schedule.length === 30 && manifest.counts.planned_normal_path_checkpoints === 60, 'Expected frozen N03 30-slot / 60-checkpoint plan.');
  check(new Set(manifest.schedule.map(s => s.slot_id)).size === 30, 'Duplicate evaluation slot.');
  const initialInputs = new Map();
  for (const slot of manifest.schedule) {
    check(/^[A-Za-z0-9-]+$/.test(slot.slot_id), 'Unsafe slot ID.');
    const caseData = cases.find(c => c.case_id === slot.case_id);
    check(caseData && sameIds(caseData.checkpoints.map(c => c.checkpoint_id), slot.planned_observations.map(c => c.checkpoint_id)), 'Case/checkpoint manifest mismatch.');
    if (!initialInputs.has(slot.input_ref)) initialInputs.set(slot.input_ref, await readFile(path.join(basis, slot.input_ref)));
    const input = parse(initialInputs.get(slot.input_ref));
    check(input.request_id === slot.model_visible_request_id && input.base_revision === 0 && input.previous === null, 'Initial input identity/state mismatch.');
  }
  check(manifest.schedule.reduce((n, s) => n + s.planned_observations.length, 0) === 60, 'Planned denominator mismatch.');
  return { basisDirectory: basis, manifest, cases, instructions: prompt[1], initialInputs };
}

export function eligibleAnswers(caseData, suppliedAnswers) {
  return caseData.answer_ledger.filter(a => !suppliedAnswers.includes(a.answer_id) && a.requires_answers.every(id => suppliedAnswers.includes(id))).map(clone);
}

function pointerExists(output, pointer) {
  if (pointer === 'raw:entire') return true;
  if (typeof pointer !== 'string' || !pointer.startsWith('/') || /~(?![01])/u.test(pointer)) return false;
  let value = output;
  for (const part of pointer.slice(1).split('/').map(p => p.replaceAll('~1', '/').replaceAll('~0', '~'))) {
    if (value === null || typeof value !== 'object' || !Object.hasOwn(value, part)) return false;
    value = value[part];
  }
  return true;
}

/** Structural checks bind evidence. They do not assess the meaning of any answer or question. */
export function validateReviewResponse(request, response) {
  check(exactKeys(response, ['slot_id', 'turn_id', 'output_sha256', 'ai_rows'], ['routing']), 'Invalid review response fields.');
  for (const key of ['slot_id', 'turn_id', 'output_sha256']) check(response[key] === request[key], `Review ${key} binding mismatch.`);
  check(Array.isArray(response.ai_rows) && response.ai_rows.length === 8 && new Set(response.ai_rows.map(r => r?.criterion_id)).size === 8, 'Exactly eight distinct M01-M08 review rows required.');
  const expectedIds = request.current_checkpoint.mandatory_semantics.map(e => e.item_id);
  for (const row of response.ai_rows) {
    check(exactKeys(row, ['criterion_id', 'expected_item_ids', 'source_refs', 'output_refs', 'ai_result', 'reason', 'user_final_status']), 'Invalid review row fields.');
    check(criteria.includes(row.criterion_id) && ['provisionally_aligned', 'violation', 'undetermined'].includes(row.ai_result) && row.user_final_status === 'not_run' && text(row.reason), 'Invalid AI review criterion/status/reason; user final review is not_run.');
    check(Array.isArray(row.expected_item_ids) && new Set(row.expected_item_ids).size === row.expected_item_ids.length && row.expected_item_ids.every(id => expectedIds.includes(id)), 'Unknown expected item ID.');
    check(Array.isArray(row.source_refs), 'Source refs must be an array.');
    for (const r of row.source_refs) {
      const source = request.input.sources.find(s => s.id === r?.source_id);
      check(exactKeys(r, ['source_id', 'line_start', 'line_end']) && source && Number.isInteger(r.line_start) && r.line_start > 0 && Number.isInteger(r.line_end) && r.line_end >= r.line_start, 'Invalid source reference.');
      check(source.lines.filter(l => l.n >= r.line_start && l.n <= r.line_end).length === r.line_end - r.line_start + 1, 'Source reference range does not exist in arrived sources.');
    }
    check(Array.isArray(row.output_refs) && row.output_refs.every(p => pointerExists(request.output, p)), 'Invalid output reference pointer.');
  }
  if (Object.hasOwn(response, 'routing')) {
    const r = response.routing;
    check(exactKeys(r, ['answer_id', 'question_ids', 'reason']) && text(r.answer_id) && text(r.reason) && Array.isArray(r.question_ids) && r.question_ids.length > 0 && new Set(r.question_ids).size === r.question_ids.length && r.question_ids.every(text), 'Invalid routing fields.');
    check(request.eligible_ledger.some(a => a.answer_id === r.answer_id), 'Routing answer unavailable, already supplied, or future prerequisite unresolved.');
    check(request.output?.decision?.status === 'clarifying' && r.question_ids.every(id => request.output.questions.some(q => q.id === id)) && !r.question_ids.some(id => request.state.question_log.some(q => q.id === id)), 'Routing contains missing or stale proposed question IDs.');
  }
  return clone(response);
}

/** Apply a previously reviewed routing only after the real frozen workflow confirms delivery. */
export function buildFollowup({ input, state, answer, questionIds, suppliedAnswers, nextTurnId }) {
  check(answer && !suppliedAnswers.includes(answer.answer_id) && answer.requires_answers.every(id => suppliedAnswers.includes(id)), 'Repeated answer or unresolved future prerequisite.');
  check(state.request_id === input.request_id && state.revision > 0 && state.accepted_output && state.effective_status === 'waiting_user', 'Actual accepted waiting state required.');
  check(Array.isArray(questionIds) && questionIds.length > 0 && new Set(questionIds).size === questionIds.length, 'Nonempty distinct question IDs required.');
  const unanswered = state.question_log.filter(q => q.delivery === 'sent' && q.answer_refs.length === 0);
  check(sameIds(questionIds, unanswered.map(q => q.id)), 'Routing must cover the delivered unanswered questions; missing, stale, or already answered question.');
  for (const id of questionIds) {
    check(state.accepted_output.questions.some(q => q.id === id), 'Question is absent from current accepted output.');
    check(state.delivery_records.some(d => d.request_id === input.request_id && d.turn_id === input.turn_id && d.question_id === id && d.status === 'sent' && text(d.record_ref)), 'Actual delivered receipt for current request/turn required.');
  }
  check(!input.sources.some(s => s.id === answer.source.id), 'Answer source already arrived.');
  check(nextTurnId===undefined?/^T\d+$/.test(input.turn_id):/^[A-Za-z0-9][A-Za-z0-9-]*$/.test(input.turn_id)&&/^T\d+$/.test(nextTurnId), 'Invalid prior or next turn ID.');
  const source = clone(answer.source);
  const answerRefs = source.lines.map(l => ({ source_id: source.id, line_start: l.n, line_end: l.n }));
  return {
    contract_version: input.contract_version, request_id: input.request_id,
    turn_id: nextTurnId??`T${String(Number(input.turn_id.slice(1)) + 1).padStart(input.turn_id.length - 1, '0')}`,
    base_revision: state.revision,
    event: { kind: 'user_reply', source_ids: [source.id], reply_to: [...questionIds] },
    sources: [...clone(input.sources), source],
    previous: { revision: state.revision, effective_status: state.effective_status, accepted_output: clone(state.accepted_output) },
    question_log: state.question_log.map(q => ({ ...clone(q), answer_refs: questionIds.includes(q.id) ? [...clone(q.answer_refs), ...clone(answerRefs)] : clone(q.answer_refs) })),
    runtime: clone(input.runtime)
  };
}

const defaultRuntime = () => ({ control: 'none', control_refs: [], authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false }, budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete' });

/** Final core checks (including binding/transition checks) govern the outcome. */
export function automaticStatuses(result, gate) {
  const modelReport = result.modelReport ?? (result.report?.profile === 'model_output' ? result.report : null);
  const raw = gate?.automatic_report?.automatic?.status ?? 'not_run';
  return { automatic: modelReport?.automatic?.status ?? raw, raw_validator_automatic: raw };
}

export async function runBatch({ basisDirectory, runDirectory, model, review, signal, runtimePolicy, onProgress = () => {}, integrity = null, pollMs = 500 }) {
  check(typeof model === 'function', 'Explicit model adapter required; runBatch never selects a live model implicitly.');
  check(runtimePolicy && text(runtimePolicy.source) && Array.isArray(runtimePolicy.evidence_refs), 'Explicit runtime policy provenance required.');
  const evaluation = await loadEvaluation(basisDirectory); const directory = path.resolve(runDirectory);
  await mkdir(path.dirname(directory), { recursive: true }); await mkdir(directory);
  await mkdir(path.join(directory, 'decisions')); await mkdir(path.join(directory, 'slots'));
  const policy = { runtime: defaultRuntime(), mandatory_limits: false, ...clone(runtimePolicy) };
  await writeJson(path.join(directory, 'run-start.json'), { kind: 'N03 evaluation execution', started_at: new Date().toISOString(), basis_directory: evaluation.basisDirectory, planned_conversations: 30, planned_normal_path_checkpoints: 60, instructions_sha256: sha256(evaluation.instructions), integrity, runtime_policy: policy, actual_user_delivery: false, actual_downstream_execution: false, automatic_repair_retries: 0, technical_retries: 0, user_final_semantic: 'not_run' });
  const results = []; let stopReason = signal?.aborted ? 'batch_aborted' : null;
  for (const slot of evaluation.manifest.schedule) {
    if (signal?.aborted) stopReason ??= 'batch_aborted';
    const slotDirectory = path.join(directory, 'slots', slot.slot_id); await mkdir(slotDirectory);
    const outcome = { slot_id: slot.slot_id, case_id: slot.case_id, repetition: slot.repetition, status: 'not_run', reason: stopReason ?? null, started: false, completed: false, actual_turns: 0, model_observations: 0, final_revision: 0, answers_supplied: [], routing: [], turns: [], planned_observations: clone(slot.planned_observations), user_final_semantic: 'not_run', actual_user_deliveries: 0, actual_downstream_executions: 0 };
    if (!stopReason) {
      const caseData = evaluation.cases.find(c => c.case_id === slot.case_id);
      const store = new ArtifactStore(path.join(slotDirectory, 'events'));
      const runtimeRecord = store.append('runtime-policy', { ...policy, domain_permissions_are_synthetic_fixture_values: true, actual_user_delivery: false, actual_downstream_execution: false });
      let gate = null; let checkpoint = null; let inputBytes = Buffer.from(evaluation.initialInputs.get(slot.input_ref));
      const workflow = createWorkflow({ store,
        runtimeProvider: async () => {
          assertNotAborted(signal);
          if (gate?.error || gate?.ai_result === 'undetermined') throw new Error('Evaluation semantic review is unresolved; adoption and delivery are not authorized.');
          return { runtime: clone(policy.runtime), mandatory_limits: policy.mandatory_limits, record_ref: runtimeRecord.record_ref };
        },
        model: async args => {
          assertNotAborted(signal); outcome.started = true; outcome.actual_turns++;
          onProgress({ event: 'model_start', slot_id: slot.slot_id, turn_id: args.input.turn_id, checkpoint_id: checkpoint.checkpoint_id });
          return model({ ...args, signal: signal ? AbortSignal.any([args.signal, signal]) : args.signal, slot: clone(slot), slotDirectory, instructions: evaluation.instructions });
        },
        validator: async args => {
          const automaticReport = validateModelOutput(args);
          let output = null; try { output = parse(args.outputBytes); } catch {}
          gate = { automatic_report: clone(automaticReport), response: null, ai_result: 'undetermined', known_violation: false, error: null };
          const stem = path.join(directory, 'decisions', `${slot.slot_id}-${args.input.turn_id}`);
          const requestPath = `${stem}.request.json`; const responsePath = `${stem}.response.json`;
          gate.request_ref = requestPath; gate.response_ref = null;
          const request = { schema_version: 'N03-CONTROLLER-0.1', kind: 'ai_semantic_and_routing_review_request', reviewer_role: 'ai', user_final_status: 'not_run', slot_id: slot.slot_id, case_id: slot.case_id, repetition: slot.repetition, turn_id: args.input.turn_id, checkpoint_id: checkpoint.checkpoint_id, input_sha256: sha256(args.inputBytes), output_sha256: sha256(args.outputBytes), input_bytes_base64: args.inputBytes.toString('base64'), output_bytes_base64: args.outputBytes.toString('base64'), input_text: args.inputBytes.toString('utf8'), output_text: args.outputBytes.toString('utf8'), input: clone(args.input), output, automatic_report: clone(automaticReport), current_checkpoint: clone(checkpoint), state: clone(args.state), answers_supplied: [...outcome.answers_supplied], eligible_ledger: eligibleAnswers(caseData, outcome.answers_supplied), response_path: responsePath };
          try {
            check(!await exists(responsePath), 'Pre-existing review response rejected.');
            await writeDecisionResponse(requestPath, request);
            onProgress({ event: 'await_ai_review', slot_id: slot.slot_id, turn_id: args.input.turn_id, checkpoint_id: checkpoint.checkpoint_id, request_ref: requestPath, response_ref: responsePath });
            if (review) await writeDecisionResponse(responsePath, await review(clone(request), { requestPath, responsePath, signal }));
            const responseBytes = await waitForDecisionResponse({ responsePath, signal, pollMs });
            gate.response_ref = responsePath;
            gate.response_snapshot = store.writeBytes('ai-review-response', responseBytes, 'json');
            const response = validateReviewResponse(request, parse(responseBytes));
            gate.response = response;
            gate.ai_result = response.ai_rows.some(r => r.ai_result === 'violation') ? 'violation' : response.ai_rows.some(r => r.ai_result === 'undetermined') ? 'undetermined' : 'provisionally_aligned';
            // Once a bound response establishes a violation, later cancellation cannot erase it.
            gate.known_violation = gate.ai_result === 'violation';
            store.append('ai-review-decision', { slot_id: slot.slot_id, turn_id: args.input.turn_id, checkpoint_id: checkpoint.checkpoint_id, reviewer_role: 'ai', user_final_status: 'not_run', ai_result: gate.ai_result, response_ref: responsePath, response_sha256: sha256(responseBytes), response });
            assertNotAborted(signal);
          } catch (error) {
            gate.error = errorRecord(error);
            if (await exists(responsePath)) gate.response_ref = responsePath;
            store.append('ai-review-error', { slot_id: slot.slot_id, turn_id: args.input.turn_id, reviewer_role: 'ai', user_final_status: 'not_run', request_ref: requestPath, response_ref: gate.response_ref, error: gate.error });
          }
          if (gate.known_violation) automaticReport.semantic = { status: 'failed', reviewer: 'current-session AI draft; user final not_run', findings: gate.response.ai_rows.filter(r => r.ai_result === 'violation').map(r => ({ id: r.criterion_id, result: 'failed', refs: clone(r.source_refs), detail: r.reason })) };
          else automaticReport.semantic = { status: gate.error || gate.ai_result === 'undetermined' ? 'unavailable' : 'not_run', reviewer: gate.error || gate.ai_result === 'undetermined' ? 'current-session AI review unresolved' : null, findings: [] };
          return automaticReport;
        },
        deliverySink: async ({ requestId, turnId, questions }) => {
          if (signal?.aborted || gate?.error || gate?.ai_result !== 'provisionally_aligned' || gate?.automatic_report.automatic.status !== 'passed') return { status: 'not_sent', kind: 'synthetic_test_sink', detail: 'Unresolved or failed review; synthetic delivery refused.' };
          const receipt = store.append('synthetic-sink', { request_id: requestId, turn_id: turnId, status: 'sent', kind: 'synthetic_test_sink', actual_user_delivery: false, questions, delivered_to: 'local N03 ledger controller', reviewer_role: 'ai', user_final_status: 'not_run' });
          return { status: 'sent', kind: 'synthetic_test_sink', record_ref: receipt.record_ref, detail: 'Synthetic delivery receipt only; no real user transmission.' };
        }
      });
      try {
        for (;;) {
          if (signal?.aborted) { outcome.reason = 'batch_aborted'; stopReason = outcome.reason; break; }
          checkpoint = caseData.checkpoints.find(c => sameIds(c.after_answers, outcome.answers_supplied));
          check(checkpoint, 'No planned checkpoint matches actual supplied answer IDs.');
          gate = null; const input = parse(inputBytes);
          const result = await workflow.process(inputBytes, { eventId: `${slot.slot_id}-${input.turn_id}` });
          const resultRef = await writeJson(path.join(slotDirectory, `${input.turn_id}-result.json`), result);
          const report = result.modelReport ?? (result.report?.profile === 'model_output' ? result.report : null);
          const statuses = automaticStatuses(result, gate); const actualAutomatic = statuses.automatic;
          const knownViolation = gate?.known_violation === true;
          const step = { turn_id: input.turn_id, checkpoint_id: checkpoint.checkpoint_id, kind: result.kind, input_sha256: result.artifacts.input.sha256, output_sha256: result.artifacts.output?.sha256 ?? null, ...statuses, ai_semantic: gate?.ai_result ?? 'not_run', user_final_semantic: 'not_run', known_semantic_violation: knownViolation, adopted: report?.adoption?.accepted ?? false, revision: result.state?.revision ?? 0, effective_status: result.state?.effective_status ?? null, decision_request_ref: gate?.request_ref ?? null, decision_response_ref: gate?.response_ref ?? null, decision_response_snapshot_ref: gate?.response_snapshot?.record_ref ?? null, result_ref: resultRef };
          outcome.turns.push(step); outcome.final_revision = result.state?.revision ?? outcome.final_revision;
          const observation = outcome.planned_observations.find(c => c.checkpoint_id === checkpoint.checkpoint_id);
          Object.assign(observation, { status: result.artifacts.output ? actualAutomatic === 'failed' || knownViolation ? 'failed' : 'incomplete' : 'not_run', automatic: actualAutomatic, ai_semantic: step.ai_semantic, user_final_semantic: 'not_run', actual_turn_id: input.turn_id, output_ref: result.artifacts.output?.record_ref ?? null, result_ref: resultRef });
          if (result.artifacts.output) outcome.model_observations++;
          onProgress({ event: 'turn_result', slot_id: slot.slot_id, ...step });
          if (actualAutomatic === 'failed' || knownViolation) { outcome.status = 'failed'; outcome.reason = actualAutomatic === 'failed' ? 'automatic_validation_failed' : 'known_ai_semantic_violation'; if (signal?.aborted) stopReason = 'batch_aborted'; break; }
          outcome.status = outcome.started ? 'incomplete' : 'not_run';
          if (signal?.aborted) { outcome.reason = 'batch_aborted'; stopReason = outcome.reason; break; }
          if (result.kind === 'execution_failure') { outcome.reason = 'transport_failure'; stopReason = outcome.reason; break; }
          if (gate?.error) { outcome.reason = 'invalid_review_response'; break; }
          if (gate?.ai_result === 'undetermined') { outcome.reason = 'semantic_undetermined'; break; }
          if (result.kind !== 'model_output') {
            outcome.reason = result.notice?.reason_code ?? 'controller_input_failure';
            if (['user_cancelled', 'user_paused', 'budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable', 'authorization_missing', 'input_incomplete', 'input_over_limit'].includes(outcome.reason)) stopReason = outcome.reason;
            break;
          }
          if (result.state.effective_status !== 'waiting_user') {
            outcome.reason = outcome.planned_observations.every(c => c.output_ref) ? 'pending_user_semantic' : 'planned_checkpoints_unreached'; break;
          }
          const routing = gate.response?.routing;
          if (!routing) { outcome.reason = 'protocol_deviation_no_ledger_mapping'; break; }
          const answer = eligibleAnswers(caseData, outcome.answers_supplied).find(a => a.answer_id === routing.answer_id);
          let next;
          try { next = buildFollowup({ input, state: result.state, answer, questionIds: routing.question_ids, suppliedAnswers: outcome.answers_supplied }); }
          catch (error) { outcome.reason = 'protocol_deviation_invalid_ledger_mapping'; store.append('ledger-routing-rejected', { routing, error: errorRecord(error), reviewer_role: 'ai', user_final_status: 'not_run' }); break; }
          const mapping = { slot_id: slot.slot_id, turn_id: input.turn_id, output_sha256: step.output_sha256, answer_id: answer.answer_id, source_id: answer.source.id, source_sha256: sha256(jsonBytes(answer.source)), question_ids: clone(routing.question_ids), reason: routing.reason, reviewer_role: 'ai', user_final_status: 'not_run', decision_response_ref: gate.response_ref, delivery_record_refs: result.state.delivery_records.filter(d => d.turn_id === input.turn_id && routing.question_ids.includes(d.question_id) && d.status === 'sent').map(d => d.record_ref) };
          const mappingRecord = store.append('ledger-routing-applied', mapping); outcome.routing.push({ ...mapping, record_ref: mappingRecord.record_ref });
          outcome.answers_supplied.push(answer.answer_id); inputBytes = jsonBytes(next);
        }
      } catch (error) {
        outcome.status = outcome.status === 'failed' ? 'failed' : outcome.started ? 'incomplete' : 'not_run'; outcome.reason = signal?.aborted ? 'batch_aborted' : 'controller_failure'; outcome.controller_error = errorRecord(error); stopReason = outcome.reason;
        store.append('controller-error', { error: errorRecord(error), actual_model_retry: false });
      }
      outcome.completed = outcome.planned_observations.every(c => c.output_ref !== null);
    }
    const resultRef = path.join(slotDirectory, 'slot-result.json'); outcome.result_ref = resultRef; await writeJson(resultRef, outcome); results.push(outcome);
    onProgress({ event: 'slot_complete', slot_id: slot.slot_id, status: outcome.status, reason: outcome.reason, started: outcome.started, completed: outcome.completed, actual_turns: outcome.actual_turns, result_ref: resultRef });
  }
  const count = status => results.filter(r => r.status === status).length;
  const totals = { planned: 30, started: results.filter(r => r.started).length, completed: results.filter(r => r.completed).length, passed: count('passed'), failed: count('failed'), incomplete: count('incomplete'), not_run: count('not_run'), actual_turns: results.reduce((n, r) => n + r.actual_turns, 0) };
  check(totals.planned === totals.passed + totals.failed + totals.incomplete + totals.not_run && totals.started === totals.passed + totals.failed + totals.incomplete, 'Batch status accounting invariant failed.');
  const summary = { kind: 'N03 evaluation execution summary', run_directory: directory, ended_at: new Date().toISOString(), status: totals.failed ? 'failed' : 'incomplete', stop_reason: stopReason, totals, checkpoints: { planned: 60, observed: results.reduce((n, r) => n + r.model_observations, 0), not_run: 60 - results.reduce((n, r) => n + r.model_observations, 0) }, user_final_semantic: 'not_run', comparison_status: 'not_run', automatic_repair_retries: 0, technical_retries: 0, actual_user_deliveries: 0, actual_downstream_executions: 0, results };
  await writeJson(path.join(directory, 'batch-summary.json'), summary); onProgress({ event: 'batch_complete', run_directory: directory, status: summary.status, totals, checkpoints: summary.checkpoints, stop_reason: stopReason }); return summary;
}
