import { performance } from 'node:perf_hooks';
import { isDeepStrictEqual } from 'node:util';
import { asBytes, sha256 } from './artifacts.mjs';
import { CONTRACT_VERSION, automaticStatus, budgetBlock, directRefs, measureInitialIntake, parseBytes, validateControlNotice, validateInput, validateModelOutput } from './contract.mjs';
import { renderDisplay } from './display.mjs';
import { inspectReviewEvidence, reviewBlocks } from './review-status.mjs';
import { buildHandoffPacket, validatePresentation } from './presentation.mjs';
import { consumeCheckpoint, verifyPinnedSource } from './checkpoint.mjs';

const clone = value => structuredClone(value);
const jsonBytes = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const text = value => typeof value === 'string' && value.trim().length > 0;
function initialState(request_id) { return { request_id, revision: 0, accepted_output: null, accepted_review_status: null, effective_status: null, question_log: [], delivery_records: [], workflow_state: null, pending_block: null, pending_change: false, control: 'none', control_generation: 0, event_sequence: 0, pause_sequence: 0, source_observations: [], control_refs: [], control_sources: [], used_turn_ids: [], source_history: [], accepted_record_ref: null }; }
function replaceCheck(report, id, result, detail) {
  const check = report.automatic.checks.find(c => c.id === id);
  if (check) Object.assign(check, { result, detail }); else report.automatic.checks.push({ id, result, detail });
  report.automatic.checks.sort((a, b) => a.id.localeCompare(b.id));
  report.automatic.status = automaticStatus(report.automatic.checks);
}
function unavailableReport(input, inputBytes, outputBytes, reason) {
  return { contract_version: CONTRACT_VERSION, request_id: input.request_id, turn_id: input.turn_id, base_revision: input.base_revision, event_id: null, input_sha256: sha256(inputBytes), output_sha256: sha256(outputBytes), profile: 'model_output', automatic: { status: 'unavailable', checks: Array.from({ length: 16 }, (_, n) => ({ id: `V${String(n + 1).padStart(2, '0')}`, result: 'unavailable', detail: reason })) }, semantic: { status: 'not_run', reviewer: null, findings: [] }, adoption: { accepted: false, accepted_revision: null, effective_status: null, reason: 'Validation unavailable; no adoption.' }, delivery: [], handoff: { eligible: false, reasons: [reason] }, usage_record_ref: null };
}
function normalizeSemantic(value) {
  if (!value) return { status: 'not_run', reviewer: null, findings: [] };
  const knownFailed = value.status === 'failed' || Array.isArray(value.findings) && value.findings.some(f => f?.result === 'failed');
  if (knownFailed) return { status: 'failed', reviewer: text(value.reviewer) ? value.reviewer : null, findings: Array.isArray(value.findings) ? clone(value.findings.filter(f => f && /^M0[1-8]$/.test(f.id) && f.result === 'failed' && Array.isArray(f.refs) && text(f.detail))) : [] };
  if (!['passed', 'failed', 'not_run', 'unavailable'].includes(value.status) || !Array.isArray(value.findings)) return { status: 'unavailable', reviewer: null, findings: [] };
  const findings = value.findings.filter(f => f && /^M0[1-8]$/.test(f.id) && ['passed', 'failed', 'undetermined'].includes(f.result) && Array.isArray(f.refs) && text(f.detail));
  if (findings.some(f => f.result === 'failed')) return { status: 'failed', reviewer: text(value.reviewer) ? value.reviewer : null, findings: clone(findings) };
  const complete = findings.length === 8 && new Set(findings.map(f => f.id)).size === 8 && findings.every(f => f.result === 'passed') && text(value.reviewer);
  const status = value.status === 'passed' && !complete || findings.length !== value.findings.length ? 'unavailable' : value.status;
  return { status, reviewer: text(value.reviewer) ? value.reviewer : null, findings: clone(findings) };
}
function usageRecord(response, elapsedMs, error) {
  const result = { adapter_invocations: 1, actual_model_calls: null, elapsed_ms: elapsedMs, input_tokens: null, output_tokens: null, cached_input_tokens: null, total_tokens: null, cost_usd: null, unavailable_reasons: {}, transport_kind: response?.transport?.kind ?? 'unknown', error: error ? { message: error.message, code: error.code ?? null } : null };
  for (const key of ['input_tokens', 'output_tokens', 'cached_input_tokens', 'total_tokens', 'cost_usd']) {
    const value = response?.usage?.[key];
    if (typeof value === 'number' && Number.isFinite(value) && value >= 0) result[key] = value;
    else result.unavailable_reasons[key] = response?.usage?.unavailable_reasons?.[key] ?? 'Adapter did not provide an observed value; not estimated as zero.';
  }
  const actualCalls = response?.transport?.actual_model_calls;
  if (Number.isInteger(actualCalls) && actualCalls >= 0) result.actual_model_calls = actualCalls;
  else result.unavailable_reasons.actual_model_calls = 'Adapter invocation was observed; actual provider model-call count is unavailable.';
  return result;
}

/** Runtime observations, model adapter, validator and delivery sink are separate injected capabilities. */
export function createWorkflow({ store, model, validator = validateModelOutput, deliverySink, runtimeProvider, checkpoint }) {
  if (!store || typeof store.append !== 'function' || typeof store.writeBytes !== 'function') throw new TypeError('Append-only artifact store is required.');
  if (typeof model !== 'function') throw new TypeError('A model adapter is required.');
  if (typeof runtimeProvider !== 'function') throw new TypeError('An independent trusted runtimeProvider is required.');
  const states = new Map(); const locks = new Set(); const controllers = new Map(); const latestReports = new Map();
  const stateFor = requestId => { if (!states.has(requestId)) states.set(requestId, initialState(requestId)); return states.get(requestId); };
  const saveState = state => store.append('state', state);
  const recovery = checkpoint === undefined ? null : consumeCheckpoint(checkpoint);
  if (recovery) {
    states.set(recovery.state.request_id, recovery.state); latestReports.set(recovery.state.request_id, recovery.report);
    recovery.consumed = false;
    store.append('continuation-restoration', recovery.provenance); saveState(recovery.state);
  }
  function recordPresentation(context, artifacts) {
    const display = renderDisplay(context), handoffPacket = buildHandoffPacket(context);
    const checked = validatePresentation({ ...context, display, handoffPacket });
    if (checked.status !== 'passed') throw new Error('Deterministic presentation projection mismatch');
    artifacts.handoffPacket = store.append('handoff-packet', handoffPacket);
    artifacts.presentationCheck = store.append('presentation-check', checked);
    artifacts.display = store.writeBytes('display', display, 'txt');
    return { display, handoff_packet: handoffPacket, presentation_check: checked };
  }
  function rememberSources(state, sources, eventKind, sequence) {
    if (!Array.isArray(sources)) return;
    for (const source of sources) {
      if (!source || !text(source.id) || !Array.isArray(source.lines)) continue;
      for (const line of source.lines) {
        if (!line || !Number.isInteger(line.n) || line.n < 1 || typeof line.text !== 'string') continue;
        if (!state.source_observations.some(old => old.source_id === source.id && old.line === line.n)) state.source_observations.push({ source_id: source.id, line: line.n, source_kind: source.kind ?? null, event_kind: eventKind ?? null, first_sequence: sequence });
      }
    }
  }
  function freshResumeEvidence(input, state) {
    return input.event.kind === 'resume' && input.event.source_ids.length > 0 && input.event.source_ids.every(id => input.sources.some(source => source.id === id && source.kind === 'user_message')) && input.event.source_ids.some(id => {
      const source = input.sources.find(item => item.id === id);
      return source.lines.some(line => {
        const seen = state.source_observations.find(item => item.source_id === id && item.line === line.n);
        const consumed = state.source_history.some(old => old.id === id && old.lines.some(prior => prior.n === line.n));
        return !consumed && seen?.source_kind === 'user_message' && seen.event_kind === 'resume' && seen.first_sequence > state.pause_sequence;
      });
    });
  }
  async function observe(input, phase) {
    let supplied;
    try { supplied = await runtimeProvider({ requestId: input.request_id, turnId: input.turn_id, phase, state: clone(stateFor(input.request_id)) }); }
    catch (error) { supplied = { observation_error: error.message }; }
    const snapshot = supplied ? clone(supplied) : null;
    const artifact = store.append('runtime-observation', { phase, request_id: input.request_id, turn_id: input.turn_id, observed: snapshot });
    return { snapshot, artifact };
  }
  function latchObservedControl(input, snapshot, state, { allowResume = false, controlGeneration, freshResume = false } = {}) {
    const runtime = snapshot?.runtime; const sources = [...Array.isArray(input.sources) ? input.sources : [], ...Array.isArray(snapshot?.control_sources) ? snapshot.control_sources : []];
    if (runtime && ['pause', 'cancel'].includes(runtime.control) && directRefs(runtime.control_refs ?? [], sources)) {
      if (state.control !== 'cancel') {
        if (state.control !== runtime.control || !isDeepStrictEqual(state.control_refs, runtime.control_refs)) {
          state.control_generation++; if (runtime.control === 'pause') state.pause_sequence = state.event_sequence;
          rememberSources(state, snapshot.control_sources, 'control', state.event_sequence);
        }
        state.control = runtime.control; state.control_refs = clone(runtime.control_refs); state.control_sources = clone(sources);
      }
    }
    if (allowResume && freshResume && state.control_generation === controlGeneration && state.control === 'pause' && input.event?.kind === 'resume' && runtime?.control === 'none') {
      state.control = 'none'; state.control_refs = []; state.control_sources = [];
    }
  }
  function gate(input, snapshot, state, { afterCall = false } = {}) {
    if (state.control === 'cancel') return 'user_cancelled';
    if (state.control === 'pause') return 'user_paused';
    const rt = snapshot?.runtime;
    if (!rt) return 'input_incomplete';
    const budget = budgetBlock(rt); if (budget) return budget;
    if (rt.input_status === 'missing') return 'input_incomplete';
    if (rt.input_status === 'over_limit') return 'input_over_limit';
    if (!rt.authorization?.clarify) return 'authorization_missing';
    if (!rt.authorization?.next_review && (afterCall || state.accepted_output?.decision.status === 'ready_for_review' && input.event?.kind === 'no_new_input')) return 'authorization_missing';
    return null;
  }
  function recordNotice({ input, state, eventId, reason, artifacts, inputReport, modelReport, usage, output }) {
    const workflow_state = reason === 'awaiting_reply' ? 'waiting' : reason === 'user_cancelled' ? 'cancelled' : 'held';
    const messages = { awaiting_reply: '필수 답변을 기다리는 중입니다.', user_paused: '사용자 중단에 따라 현재 단계는 보류입니다.', user_cancelled: '현재 요청을 취소하고 후속 작업을 중지했습니다.', budget_exhausted: '실제 필수 실행 제한에 도달하여 실행을 보류했습니다.', budget_unconfigured: '적용할 필수 실행 제한의 설정이 부족하여 실행을 보류했습니다.', required_cap_unobservable: '필수 실행 제한 준수를 확인할 수 없어 실행을 보류했습니다.', input_incomplete: '필수 입력 또는 실제 실행 기록을 확인할 수 없어 보류했습니다.', input_over_limit: '입력 자료가 적용 범위를 넘어 자동 절단 없이 보류했습니다.', authorization_missing: '현재 필요한 실행 권한이 없어 보류했습니다.', validation_failed: '검사 실패로 새 결과의 채택과 전달을 차단했습니다.', validation_unavailable: '검사를 완료할 수 없어 새 결과의 채택과 전달을 차단했습니다.', delivery_unconfirmed: '질문 전달을 확인할 수 없어 응답 대기로 전환하지 않았습니다.' };
    const resume = { user_paused: '사용자의 명시적인 재개 지시와 현재 권한·예산·입력 확인', budget_exhausted: '실제 필수 제한이 해소된 새 실행 기록', budget_unconfigured: '실제 필수 제한의 설정과 필요한 값 확보', required_cap_unobservable: '필수 제한 준수를 확인할 수 있는 관측 기록 확보', input_incomplete: '누락·불일치 입력 및 실제 이전 상태·실행 기록 확보', input_over_limit: '사용자가 원본을 보존하며 입력 범위를 조정', authorization_missing: '해당 단계의 명시적인 실행 권한 확보', validation_failed: '검사 사유를 확인한 뒤 별도 유효 회차를 준비', validation_unavailable: '실제 검사 경로와 원본 결합을 확인', delivery_unconfirmed: '전달 문제를 확인하고 별도로 전달 여부를 결정' };
    const record_refs = [...new Set([...Object.values(artifacts).flatMap(a => a?.record_ref ? [a.record_ref] : []), ...state.pending_block?.record_refs ?? []])];
    const event = { event_id: eventId, request_id: input.request_id, reason_code: reason, sources: ['user_paused', 'user_cancelled'].includes(reason) ? clone(state.control_sources) : clone(input.sources ?? []), record_refs };
    const eventBytes = jsonBytes(event);
    artifacts.controlEvent = store.writeBytes('control-event', eventBytes, 'json');
    record_refs.push(artifacts.controlEvent.record_ref);
    const notice = { contract_version: CONTRACT_VERSION, request_id: input.request_id, event_id: eventId, workflow_state, last_accepted_revision: state.revision, last_accepted_f01_status: state.accepted_output?.decision.status ?? null, reason_code: reason, refs: ['user_paused', 'user_cancelled'].includes(reason) ? clone(state.control_refs) : [], record_refs: [...record_refs], message: messages[reason], resume_condition: workflow_state === 'held' ? resume[reason] : null, new_model_call: false, handoff_eligible: false };
    const noticeBytes = jsonBytes(notice); artifacts.notice = store.writeBytes('control-notice', noticeBytes, 'json');
    const report = validateControlNotice({ notice, event, inputBytes: eventBytes, outputBytes: noticeBytes, state, recordRefs: record_refs });
    report.usage_record_ref = artifacts.usage?.record_ref ?? null;
    if (modelReport) report.semantic = clone(modelReport.semantic);
    else if (state.pending_block?.semantic) report.semantic = clone(state.pending_block.semantic);
    report.last_model_review_status = clone(modelReport?.review_status ?? state.pending_block?.review_status ?? null);
    artifacts.noticeReport = store.append('control-report', report);
    const modelAutomaticStatus = modelReport?.automatic?.status ?? state.pending_block?.model_automatic_status ?? null;
    if (['validation_failed', 'validation_unavailable', 'delivery_unconfirmed', 'input_incomplete', 'input_over_limit'].includes(reason)) state.pending_block = { kind: 'control_notice', reason_code: reason, record_refs: [artifacts.notice.record_ref, artifacts.noticeReport.record_ref], semantic: clone(report.semantic), review_status: clone(report.last_model_review_status), model_automatic_status: modelAutomaticStatus };
    state.workflow_state = workflow_state; artifacts.state = saveState(state);
    const view = recordPresentation({ state, report, notice, modelReport }, artifacts); const { display } = view;
    return { kind: 'control_notice', input: clone(input), output: output ? clone(output) : undefined, notice, report, modelReport, inputReport, usage, state: clone(state), display, artifacts, ...view };
  }
  function persistReport(report, artifacts) { artifacts.modelReport = store.append('model-report', report); }
  async function process(inputValue, { eventId, semantic } = {}) {
    const inputBytes = asBytes(inputValue); let input;
    try { input = parseBytes(inputBytes); } catch { input = null; }
    if (!input || !text(input.request_id)) {
      const artifacts = { input: store.writeBytes('input', inputBytes, 'json') };
      const inputReport = validateInput({ inputBytes, runtimeSnapshot: null, state: initialState(null) }); artifacts.inputReport = store.append('input-check', inputReport);
      return { kind: 'input_failure', inputReport, state: null, display: '입력 JSON과 요청 ID를 확인할 수 없어 모델을 호출하지 않았습니다.', artifacts };
    }
    if (recovery && input.event?.kind !== 'no_new_input' && stateFor(recovery.state.request_id).pending_block) {
      if (recovery.consumed) throw new Error('Continuation attempt already consumed; no additional attempt is authorized.');
      if (sha256(inputBytes) !== recovery.inputSha256) throw new Error('Continuation is bound to one exact pending input.');
    }
    if (locks.has(input.request_id)) throw new Error(`Concurrent in-flight event rejected for request ${input.request_id}`);
    locks.add(input.request_id);
    const state = stateFor(input.request_id); const artifacts = { input: store.writeBytes('input', inputBytes, 'json') }; const id = eventId ?? `${input.request_id}:${input.turn_id}:observed`;
    try {
      artifacts.event = store.append('input-event', { event_id: id, request_id: input.request_id, input_ref: artifacts.input.record_ref, input_sha256: artifacts.input.sha256, event: input.event ?? null });
      const eventSequence = ++state.event_sequence;
      rememberSources(state, input.sources, input.event?.kind, eventSequence);
      const controlGeneration = state.control_generation;
      const before = await observe(input, 'before_call'); artifacts.runtimeBefore = before.artifact;
      latchObservedControl(input, before.snapshot, state);
      const inputReport = validateInput({ inputBytes, runtimeSnapshot: before.snapshot, state: clone(state) });
      if (inputReport.automatic.status === 'passed') {
        const changes = [];
        for (const source of input.sources) {
          const old = state.source_history.find(s => s.id === source.id);
          if (old && (old.kind !== source.kind || old.synthetic !== source.synthetic || source.lines.some(line => old.lines.some(prior => prior.n === line.n && prior.text !== line.text)))) changes.push(`Original source changed: ${source.id}`);
        }
        if (changes.length) { inputReport.automatic.checks.find(c => c.id === 'V04').result = 'failed'; inputReport.automatic.checks.find(c => c.id === 'V04').detail = changes.join('; '); inputReport.automatic.status = 'failed'; }
      }
      artifacts.inputReport = store.append('input-check', inputReport);
      const hasFreshResume = inputReport.automatic.status === 'passed' && freshResumeEvidence(input, state);
      latchObservedControl(input, before.snapshot, state, { allowResume: inputReport.automatic.status === 'passed', controlGeneration, freshResume: hasFreshResume });
      const hasFreshSourceLines = inputReport.automatic.status === 'passed' && input.event.source_ids.some(sourceId => {
        const source = input.sources.find(s => s.id === sourceId); const old = state.source_history.find(s => s.id === sourceId);
        return source && (!old || source.lines.some(line => !old.lines.some(prior => prior.n === line.n && prior.text === line.text)));
      });
      if (state.revision > 0 && input.event?.kind === 'user_change' && hasFreshSourceLines) state.pending_change = true;
      let reason = gate(input, before.snapshot, state);
      if (['user_cancelled', 'user_paused'].includes(reason)) return recordNotice({ input, state, eventId: id, reason, artifacts, inputReport });
      if (inputReport.automatic.status !== 'passed') return recordNotice({ input, state, eventId: id, reason: 'input_incomplete', artifacts, inputReport });
      if (input.base_revision === 0) {
        const intake = measureInitialIntake(input.sources); artifacts.intake = store.append('initial-intake', intake);
        if (intake.code_points > 12000 || intake.documents > 5) reason = 'input_over_limit';
      }
      if (reason) return recordNotice({ input, state, eventId: id, reason, artifacts, inputReport });
      if (input.event.kind === 'no_new_input' || ['user_reply', 'user_change'].includes(input.event.kind) && !hasFreshSourceLines || input.event.kind === 'resume' && !hasFreshResume) {
        if (state.pending_block?.kind === 'control_notice') return recordNotice({ input, state, eventId: id, reason: state.pending_block.reason_code, artifacts, inputReport });
        if (state.pending_block?.kind === 'execution_failure') {
          const executionFailure = clone(state.pending_block.execution_failure); state.workflow_state = 'held';
          artifacts.reuse = store.append('blocked-reuse', { request_id: input.request_id, event_id: id, new_model_call: false, unresolved_failure_refs: clone(state.pending_block.record_refs) });
          const view = recordPresentation({ state, executionFailure }, artifacts); const { display } = view;
          return { kind: 'execution_failure', input: clone(input), executionFailure, report: null, inputReport, state: clone(state), display, artifacts, ...view, reused_failure: true };
        }
        if (state.pending_change) {
          state.workflow_state = 'held'; artifacts.reuse = store.append('blocked-reuse', { request_id: input.request_id, event_id: id, new_model_call: false, reason: 'Changed input has not received a valid new assessment.', handoff_eligible: false });
          const view = recordPresentation({ state, report: null }, artifacts); const { display } = view; artifacts.state = saveState(state);
          return { kind: 'reuse', input: clone(input), report: null, inputReport, handoff: { eligible: false, reasons: ['Changed input needs a valid new assessment.'] }, state: clone(state), display, artifacts, ...view };
        }
        if (state.question_log.some(q => q.delivery === 'sent' && !q.answer_refs.length) && state.effective_status === 'waiting_user') return recordNotice({ input, state, eventId: id, reason: 'awaiting_reply', artifacts, inputReport });
        state.workflow_state = state.effective_status === 'on_hold' ? 'held' : state.effective_status === 'cancelled' ? 'cancelled' : 'active';
        const report = clone(latestReports.get(input.request_id) ?? null);
        if (report) {
          report.review_status = await inspectReviewEvidence({ report });
          if (state.control !== 'none') return recordNotice({ input, state, eventId: id, reason: state.control === 'cancel' ? 'user_cancelled' : 'user_paused', artifacts, inputReport, modelReport: report });
          if (reviewBlocks(report.review_status)) return recordNotice({ input, state, eventId: id, reason: report.review_status.ai.status === 'violation' ? 'validation_failed' : 'validation_unavailable', artifacts, inputReport, modelReport: report });
        }
        if (report) report.handoff = { eligible: state.control === 'none' && state.effective_status === 'ready_for_review' && report.automatic.status === 'passed' && report.semantic.status !== 'failed' && before.snapshot.runtime.authorization.next_review, reasons: state.effective_status === 'ready_for_review' ? [] : ['Current state is not ready_for_review.'] };
        const view = recordPresentation({ state, report }, artifacts); const { display } = view; artifacts.state = saveState(state);
        artifacts.reuse = store.append('reuse', { request_id: input.request_id, revision: state.revision, new_model_call: false, reason: 'No new answer, change or explicit resume; existing accepted record reused.' });
        return { kind: 'reuse', input, report, inputReport, state: clone(state), display, artifacts, ...view };
      }
      const validationState = clone(state);
      if (recovery && !recovery.consumed) {
        if (sha256(inputBytes) !== recovery.inputSha256) throw new Error('Continuation pending input binding mismatch.');
        await verifyPinnedSource(recovery.source);
        recovery.consumed = true;
        artifacts.continuationAttempt = store.append('continuation-attempt', { attempt_id: recovery.attemptId, input_sha256: recovery.inputSha256, original_failure_refs: clone(state.pending_block.record_refs), automatic_retries: 0 });
      }
      state.question_log = clone(input.question_log);
      for (const source of input.sources) {
        const old = state.source_history.find(s => s.id === source.id);
        if (!old) state.source_history.push(clone(source)); else for (const line of source.lines) if (!old.lines.some(l => l.n === line.n)) old.lines.push(clone(line));
      }
      state.used_turn_ids.push(input.turn_id);
      const controller = new AbortController(); controllers.set(input.request_id, controller);
      artifacts.call = store.append('model-invocation', { request_id: input.request_id, turn_id: input.turn_id, purpose: input.event.kind, input_ref: artifacts.input.record_ref, runtime_ref: artifacts.runtimeBefore.record_ref, adapter_invocations: 1, automatic_retries: 0 });
      const started = performance.now(); let response; let modelError;
      try { response = await model({ inputBytes: Buffer.from(inputBytes), input: clone(input), signal: controller.signal }); if (response?.outputBytes === undefined || response?.outputBytes === null) throw new Error('Model adapter returned no output bytes.'); }
      catch (error) { modelError = error instanceof Error ? error : new Error(String(error)); }
      if (response?.outputBytes !== undefined && response?.outputBytes !== null) artifacts.output = store.writeBytes('raw-output', response.outputBytes, 'txt');
      else if (modelError?.outputBytes !== undefined) artifacts.partialOutput = store.writeBytes('partial-output', modelError.outputBytes, 'txt');
      const adapterObservation = response ?? { transport: modelError?.transport, usage: modelError?.usage };
      if (adapterObservation.transport) artifacts.transport = store.append('adapter-observation', adapterObservation.transport);
      const usage = usageRecord(adapterObservation, performance.now() - started, modelError); artifacts.usage = store.append('usage', usage);
      if (modelError) {
        const executionFailure = { request_id: input.request_id, turn_id: input.turn_id, code: modelError.code ?? 'MODEL_ADAPTER_ERROR', message: modelError.message, input_record_ref: artifacts.input.record_ref, raw_output_record_ref: artifacts.output?.record_ref ?? artifacts.partialOutput?.record_ref ?? null, transport_record_ref: artifacts.transport?.record_ref ?? null, automatic_retries: 0, validation: 'not_run', adoption: false, handoff_eligible: false };
        artifacts.executionFailure = store.append('execution-failure', executionFailure);
        state.pending_block = { kind: 'execution_failure', execution_failure: clone(executionFailure), record_refs: [artifacts.executionFailure.record_ref] };
        if (state.control === 'cancel' || state.control === 'pause') return recordNotice({ input, state, eventId: id, reason: state.control === 'cancel' ? 'user_cancelled' : 'user_paused', artifacts, inputReport, usage });
        state.workflow_state = 'held'; artifacts.state = saveState(state); const view = recordPresentation({ state, executionFailure }, artifacts); const { display } = view;
        return { kind: 'execution_failure', input, executionFailure, report: null, usage, state: clone(state), display, artifacts, ...view };
      }
      const outputBytes = asBytes(response.outputBytes); let output;
      try { output = parseBytes(outputBytes); } catch { output = undefined; }
      let suppliedReport; let checkerError;
      try { suppliedReport = typeof validator === 'function' ? await validator({ inputBytes: Buffer.from(inputBytes), outputBytes: Buffer.from(outputBytes), input: clone(input), runtimeSnapshot: clone(before.snapshot), state: clone(validationState) }) : null; }
      catch (error) { checkerError = String(error?.message ?? error); }
      artifacts.checkerObservation = store.append('checker-observation', { checker_ran: typeof validator === 'function', returned_report: suppliedReport ?? null, error: checkerError ?? null });
      const reportShapeValid = suppliedReport && suppliedReport.automatic && Array.isArray(suppliedReport.automatic.checks) && suppliedReport.automatic.checks.length === 16 && new Set(suppliedReport.automatic.checks.map(c => c.id)).size === 16 && suppliedReport.automatic.checks.every(c => /^V(0[1-9]|1[0-6])$/.test(c.id) && ['passed', 'failed', 'unavailable', 'not_applicable'].includes(c.result) && text(c.detail)) && ['passed', 'failed', 'unavailable'].includes(suppliedReport.automatic.status);
      let report = reportShapeValid ? clone(suppliedReport) : unavailableReport(input, inputBytes, outputBytes, checkerError ?? 'Checker did not return a complete valid report.');
      if (reportShapeValid && report.automatic.status !== automaticStatus(report.automatic.checks)) replaceCheck(report, 'V14', 'failed', 'Reported automatic status disagrees with its actual check rows; cannot promote failed/unavailable to passed.');
      const requiredChecks = ['V01', 'V02', 'V03', 'V04', 'V06', 'V08', 'V11', 'V12'];
      if (reportShapeValid && requiredChecks.some(id => report.automatic.checks.find(c => c.id === id)?.result === 'not_applicable')) replaceCheck(report, 'V14', 'failed', 'A required model-output check was declared not_applicable.');
      const binding = report.contract_version === CONTRACT_VERSION && report.profile === 'model_output' && report.event_id === null && report.request_id === input.request_id && report.turn_id === input.turn_id && report.base_revision === input.base_revision && report.input_sha256 === artifacts.input.sha256 && report.output_sha256 === artifacts.output.sha256;
      if (!binding) replaceCheck(report, 'V14', 'failed', 'Report identity/version or exact persisted input/output hashes do not match.');
      else if (report.automatic.checks.find(c => c.id === 'V14').result !== 'failed') replaceCheck(report, 'V14', reportShapeValid ? 'passed' : 'unavailable', reportShapeValid ? 'Actual checker report bound to persisted input/output bytes, identity and version.' : 'Raw byte hashes known, but no completed checker report exists.');
      report.review_status = await inspectReviewEvidence({ report, inputBytes, outputBytes });
      const suppliedSemantic = semantic ?? report.semantic;
      artifacts.semanticObservation = store.append('semantic-observation', { source: semantic === undefined ? 'checker_or_not_run_default' : 'caller', supplied: suppliedSemantic });
      report.semantic = normalizeSemantic(suppliedSemantic); report.adoption = { accepted: false, accepted_revision: null, effective_status: null, reason: 'No transition adopted yet.' }; report.delivery = []; report.handoff = { eligible: false, reasons: ['No accepted ready transition yet.'] }; report.usage_record_ref = artifacts.usage.record_ref;
      replaceCheck(report, 'V13', 'passed', 'One adapter invocation followed recorded valid new-input/runtime gates; no automatic retries.');
      // A report claiming passed with failed/unavailable checks cannot bypass aggregation.
      report.automatic.status = automaticStatus(report.automatic.checks);
      if (report.automatic.status !== 'passed' || report.semantic.status === 'failed' || reviewBlocks(report.review_status)) {
        replaceCheck(report, 'V15', 'passed', 'Failed/unavailable or known semantic-failed output was neither adopted nor delivered.');
        replaceCheck(report, 'V16', 'passed', 'Only a control notice and clearly labeled previous valid summary are displayed.');
        report.adoption.reason = 'Automatic validation or known semantic failure blocks adoption.'; persistReport(report, artifacts);
        const controlReason = state.control === 'cancel' ? 'user_cancelled' : state.control === 'pause' ? 'user_paused' : null;
        return recordNotice({ input, state, eventId: id, reason: controlReason ?? (report.automatic.status === 'unavailable' || ['unavailable', 'undetermined'].includes(report.review_status.ai.status) ? 'validation_unavailable' : 'validation_failed'), artifacts, inputReport, modelReport: report, usage, output });
      }
      const after = await observe(input, 'before_adoption'); artifacts.runtimeAfter = after.artifact; latchObservedControl(input, after.snapshot, state);
      reason = gate(input, after.snapshot, state, { afterCall: output?.decision?.status === 'ready_for_review' });
      const postCheck = validateInput({ inputBytes: jsonBytes({ ...input, runtime: after.snapshot?.runtime }), runtimeSnapshot: after.snapshot, state: validationState });
      if (postCheck.automatic.status !== 'passed' && !['user_cancelled', 'user_paused'].includes(reason)) reason = 'input_incomplete';
      const canPreserveReady = output.decision.status === 'ready_for_review' && ['budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable', 'authorization_missing'].includes(reason) && state.control === 'none';
      if (reason && !canPreserveReady) {
        for (const q of output.questions) { const d = store.append('delivery', { question_id: q.id, status: 'not_sent', kind: 'not_attempted', actual_user_delivery: false, reason }); report.delivery.push({ question_id: q.id, status: 'not_sent', record_ref: d.record_ref }); }
        replaceCheck(report, 'V15', 'passed', 'Latest runtime/control blocked adoption and transmission.'); replaceCheck(report, 'V16', 'passed', 'Control notice displays observed block and prior accepted summary only.'); report.adoption.reason = reason; persistReport(report, artifacts);
        return recordNotice({ input, state, eventId: id, reason, artifacts, inputReport, modelReport: report, usage, output });
      }
      state.revision++; state.accepted_output = clone(output); state.accepted_review_status = clone(report.review_status); state.effective_status = output.decision.status; state.pending_block = null; state.pending_change = false; state.workflow_state = output.decision.status === 'on_hold' ? 'held' : output.decision.status === 'cancelled' ? 'cancelled' : 'active';
      artifacts.acceptance = store.append('acceptance', { request_id: input.request_id, turn_id: input.turn_id, revision: state.revision, input_ref: artifacts.input.record_ref, output_ref: artifacts.output.record_ref, checker_ref: artifacts.checkerObservation.record_ref, input_sha256: artifacts.input.sha256, output_sha256: artifacts.output.sha256 }); state.accepted_record_ref = artifacts.acceptance.record_ref;
      report.adoption = { accepted: true, accepted_revision: state.revision, effective_status: state.effective_status, reason: 'Actual automatic checks passed; known semantic failures absent. Semantic status is separate.' };
      if (output.decision.status === 'clarifying') {
        const deliveryRuntime = await observe(input, 'before_delivery'); artifacts.runtimeDelivery = deliveryRuntime.artifact; latchObservedControl(input, deliveryRuntime.snapshot, state); reason = gate(input, deliveryRuntime.snapshot, state);
        const deliveryCheck = validateInput({ inputBytes: jsonBytes({ ...input, runtime: deliveryRuntime.snapshot?.runtime }), runtimeSnapshot: deliveryRuntime.snapshot, state: validationState });
        if (deliveryCheck.automatic.status !== 'passed' && !['user_cancelled', 'user_paused'].includes(reason)) reason = 'input_incomplete';
        let sent; let sinkError;
        if (!reason) {
          try { sent = typeof deliverySink === 'function' ? await deliverySink({ requestId: input.request_id, turnId: input.turn_id, questions: clone(output.questions), input: clone(input), output: clone(output), signal: controller.signal }) : null; }
          catch (error) { sinkError = String(error?.message ?? error); }
        }
        artifacts.deliveryAttempt = store.append('delivery-attempt', { response: sent ?? null, error: sinkError ?? null, blocked_reason: reason });
        const confirmed = sent?.status === 'sent' && (sent.kind === 'synthetic_test_sink' || sent.kind === 'user_delivery' && text(sent.record_ref));
        for (const q of output.questions) {
          const status = confirmed ? 'sent' : 'not_sent';
          const data = { request_id: input.request_id, turn_id: input.turn_id, question_id: q.id, text: q.text, options: clone(q.options), recommendation: q.recommendation, status, kind: sent?.kind ?? (reason ? 'not_attempted' : 'unconfirmed_sink'), actual_user_delivery: confirmed && sent.kind === 'user_delivery', upstream_record_ref: sent?.record_ref ?? null, detail: sent?.detail ?? sinkError ?? reason ?? 'No confirmed delivery response.' };
          const record = store.append('delivery', data); report.delivery.push({ question_id: q.id, status, record_ref: record.record_ref }); state.delivery_records.push({ ...data, record_ref: record.record_ref }); state.question_log.push({ id: q.id, unknown_ids: clone(q.unknown_ids), text: q.text, delivery: status, answer_refs: [] });
        }
        if (state.control === 'cancel' || state.control === 'pause') reason = state.control === 'cancel' ? 'user_cancelled' : 'user_paused';
        if (!reason && !confirmed) reason = 'delivery_unconfirmed';
        if (!reason && confirmed) { state.effective_status = 'waiting_user'; state.workflow_state = 'waiting'; report.adoption.effective_status = 'waiting_user'; }
      }
      report.handoff = { eligible: output.decision.status === 'ready_for_review' && !reason && state.control === 'none' && after.snapshot?.runtime?.authorization?.next_review === true && budgetBlock(after.snapshot.runtime) === null, reasons: reason ? [reason] : output.decision.status === 'ready_for_review' ? [] : ['Current accepted state is not ready_for_review.'] };
      replaceCheck(report, 'V15', 'passed', 'waiting is set only after recorded sink confirmation; handoff uses current authorization, budget and control gates.'); replaceCheck(report, 'V16', 'passed', 'Display deterministically uses accepted fields and actual validation/delivery status, without another model call.');
      persistReport(report, artifacts); latestReports.set(input.request_id, clone(report));
      if (reason) return recordNotice({ input, state, eventId: id, reason, artifacts, inputReport, modelReport: report, usage, output });
      artifacts.state = saveState(state); const view = recordPresentation({ state, report }, artifacts); const { display } = view;
      return { kind: 'model_output', input: clone(input), output: clone(output), report, inputReport, usage, state: clone(state), display, artifacts, ...view };
    } finally { controllers.delete(input.request_id); locks.delete(input.request_id); }
  }
  function control(requestId, { control, refs, sources, eventId }) {
    if (!['pause', 'cancel'].includes(control) || !Array.isArray(refs) || !Array.isArray(sources) || !directRefs(refs, sources) || !text(eventId)) throw new TypeError('Control requires direct user sources, valid refs, event ID and pause/cancel.');
    const state = stateFor(requestId);
    const eventSequence = ++state.event_sequence;
    rememberSources(state, sources, 'control', eventSequence);
    if (state.control !== 'cancel') { state.control = control; state.control_generation++; if (control === 'pause') state.pause_sequence = eventSequence; state.control_refs = clone(refs); state.control_sources = clone(sources); }
    controllers.get(requestId)?.abort(new Error(`User ${state.control}`));
    const artifact = store.append('user-control', { request_id: requestId, event_id: eventId, control: state.control, refs: clone(refs), sources: clone(sources) });
    return Promise.resolve(recordNotice({ input: { request_id: requestId, sources: clone(sources) }, state, eventId, reason: state.control === 'cancel' ? 'user_cancelled' : 'user_paused', artifacts: { control: artifact } }));
  }
  return { process, control, getState: requestId => clone(stateFor(requestId)) };
}
