import {STAGE_POLICY,STAGE_VALUES,unknownStageErrors,c03StageErrors} from '../../stage-policy.mjs';
import { isDeepStrictEqual } from 'node:util';
import { asBytes, sha256 } from './artifacts.mjs';
import { RULES } from './rules.mjs';
import { SUMMARY_BASIS_VALUES } from './summary-basis.mjs';

export const CONTRACT_VERSION = STAGE_POLICY.contract_version;
export const SUMMARY_FIELDS = ['goal', 'background', 'expected_result', 'use_context', 'scope_in', 'scope_out', 'key_conditions', 'done_criteria'];
export const STATES = ['clarifying', 'waiting_user', 'ready_for_review', 'on_hold', 'out_of_scope', 'cancelled'];
export const COMPLETIONS = Array.from({ length: 6 }, (_, n) => `F01-C0${n + 1}`);
export const NOTICE_REASONS = ['awaiting_reply', 'user_paused', 'user_cancelled', 'budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable', 'input_incomplete', 'input_over_limit', 'authorization_missing', 'validation_failed', 'validation_unavailable', 'delivery_unconfirmed'];
export const HOLD_REASONS = ['required_answer_unknown', 'conflict_unresolved', 'no_information_gain', 'user_paused', 'budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable', 'input_incomplete', 'input_over_limit', 'authorization_missing'];
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const equal = isDeepStrictEqual;
const schema = {
  text: value => nonempty(value),
  string: value => typeof value === 'string',
  boolean: value => typeof value === 'boolean',
  integer: value => Number.isInteger(value) && value >= 0,
  positive: value => Number.isInteger(value) && value > 0,
  nullableText: value => value === null || nonempty(value)
};
const enumeration = (...values) => value => values.includes(value);
const array = item => ({ array: item });
const nullable = item => ({ nullable: item });
const Ref = { source_id: schema.text, line_start: schema.positive, line_end: schema.positive };
const Refs = array(Ref);
const SummaryItem = { id: schema.text, text: schema.text, basis: enumeration(...SUMMARY_BASIS_VALUES), critical: schema.boolean, refs: Refs, confirmation_refs: Refs };
const Unknown = { requirement_stage: enumeration(...STAGE_VALUES), id: v => typeof v === 'string' && /^N\d+$/.test(v), kind: enumeration('user_decision', 'fact_check', 'assumption', 'conflict'), description: schema.text, status: enumeration('open', 'resolved'), blocking: schema.boolean, affects: array(enumeration(...SUMMARY_FIELDS)), summary_ids: array(schema.text), impact: schema.text, refs: Refs, depends_on: array(schema.text), resolution: { method: enumeration('ask_user', 'use_provided', 'research_later', 'user_decision_later', 'none'), detail: schema.text }, resolved_by: Refs };
const Question = { id: v => typeof v === 'string' && /^Q\d+$/.test(v), unknown_ids: array(schema.text), text: schema.text, purpose: schema.text, prerequisite_ids: array(schema.text), options: array(schema.text), recommendation: schema.nullableText, repeat_reason: schema.nullableText };
const Output = {
  contract_version: enumeration(CONTRACT_VERSION), request_id: schema.text, turn_id: schema.text, base_revision: schema.integer,
  scope: { status: enumeration('supported', 'unclear', 'unsupported'), reason: schema.text, refs: Refs },
  summary: Object.fromEntries(SUMMARY_FIELDS.map(key => [key, array(SummaryItem)])), unknowns: array(Unknown), questions: array(Question),
  completion: array({ id: enumeration(...COMPLETIONS), result: enumeration('met', 'not_met', 'undetermined'), reason: schema.text, refs: Refs, unknown_ids: array(schema.text) }),
  decision: { status: enumeration(...STATES), reason_code: enumeration('needs_user_decision', 'awaiting_reply', 'understanding_sufficient', ...HOLD_REASONS, 'unsupported_scope', 'user_cancelled'), reason: schema.text, refs: Refs, unknown_ids: array(schema.text) },
  next_action: { type: enumeration('ask_user', 'wait', 'handoff', 'hold', 'close'), target_ids: array(schema.text), resume_condition: schema.nullableText },
  change_notes: array({ item_id: schema.text, reason: schema.text, refs: Refs })
};
const Runtime = {
  control: enumeration('none', 'pause', 'cancel'), control_refs: Refs,
  authorization: Object.fromEntries(['clarify', 'next_review', 'external_lookup', 'execute_changes', 'new_sessions'].map(k => [k, schema.boolean])),
  budget: { mode: enumeration('record_only', 'enforced'), policy_id: schema.nullableText, status: enumeration('not_applicable', 'available', 'exhausted', 'unconfigured', 'required_cap_unobservable') }, input_status: enumeration('complete', 'missing', 'over_limit')
};
const Source = { id: schema.text, kind: enumeration('user_message', 'provided_document', 'assistant_message'), synthetic: schema.boolean, locator: schema.text, lines: array({ n: schema.positive, text: schema.string }) };
const Input = {
  contract_version: enumeration(CONTRACT_VERSION), request_id: schema.text, turn_id: schema.text, base_revision: schema.integer,
  event: { kind: enumeration('new_request', 'user_reply', 'user_change', 'resume', 'no_new_input'), source_ids: array(schema.text), reply_to: array(schema.text) },
  sources: array(Source),
  previous: nullable({ revision: schema.positive, effective_status: enumeration(...STATES), accepted_output: Output }),
  question_log: array({ id: v => typeof v === 'string' && /^Q\d+$/.test(v), unknown_ids: array(schema.text), text: schema.text, delivery: enumeration('sent', 'not_sent'), answer_refs: Refs }), runtime: Runtime
};

function checkShape(value, expected, path, issues) {
  if (typeof expected === 'function') { if (!expected(value)) issues.push(`${path}: invalid type or value`); return; }
  if ('nullable' in expected) { if (value !== null) checkShape(value, expected.nullable, path, issues); return; }
  if ('array' in expected) {
    if (!Array.isArray(value)) { issues.push(`${path}: array required`); return; }
    value.forEach((item, n) => checkShape(item, expected.array, `${path}[${n}]`, issues)); return;
  }
  if (!isObject(value)) { issues.push(`${path}: object required`); return; }
  for (const key of Object.keys(value)) if (!Object.hasOwn(expected, key)) issues.push(`${path}.${key}: undeclared field`);
  for (const [key, child] of Object.entries(expected)) {
    if (!Object.hasOwn(value, key)) issues.push(`${path}.${key}: required field missing`);
    else checkShape(value[key], child, `${path}.${key}`, issues);
  }
}
export function outputShapeErrors(value) {
  const issues = [];
  checkShape(value, Output, 'output', issues);
  return issues;
}
export function parseBytes(value) { return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(asBytes(value))); }
export function validBudget(b) {
  return isObject(b) && Object.keys(b).length === 3 && (b.mode === 'record_only' ? b.status === 'not_applicable' && b.policy_id === null : b.mode === 'enforced' && (b.status === 'unconfigured' ? b.policy_id === null || nonempty(b.policy_id) : ['available', 'exhausted', 'required_cap_unobservable'].includes(b.status) && nonempty(b.policy_id)));
}
export const budgetBlock = runtime => runtime?.budget?.mode === 'enforced' ? ({ exhausted: 'budget_exhausted', unconfigured: 'budget_unconfigured', required_cap_unobservable: 'required_cap_unobservable' }[runtime.budget.status] ?? null) : null;
export function measureInitialIntake(sources) {
  const seen = new Set(); let code_points = 0; let documents = 0;
  for (const source of sources) {
    if (seen.has(source.id)) continue;
    seen.add(source.id);
    if (source.kind === 'provided_document') documents++;
    const content = [...source.lines].sort((a, b) => a.n - b.n).map(line => line.text).join('\n').replace(/\r\n?/g, '\n');
    code_points += [...content].length;
  }
  return { code_points, documents };
}
export function directRefs(refs, sources) {
  if (!Array.isArray(refs) || !Array.isArray(sources) || refs.length === 0) return false;
  const validSources = sources.filter(source => { const issues = []; checkShape(source, Source, 'control.source', issues); return issues.length === 0; });
  const map = new Map(validSources.map(source => [source.id, source]));
  return refs.every(r => {
    const issues = []; checkShape(r, Ref, 'control.ref', issues); if (issues.length) return false;
    const matching = validSources.filter(source => source.id === r.source_id);
    return matching.length > 0 && matching.every(source => equal(source, matching[0])) && map.get(r.source_id)?.kind === 'user_message' && validRef(r, map);
  });
}
function validRef(ref, sources) {
  if (!isObject(ref) || !Number.isInteger(ref.line_start) || !Number.isInteger(ref.line_end) || ref.line_start < 1 || ref.line_start > ref.line_end) return false;
  const lines = new Set(sources.get(ref.source_id)?.lines.map(line => line.n) ?? []);
  if (ref.line_end - ref.line_start + 1 > lines.size) return false;
  for (let n = ref.line_start; n <= ref.line_end; n++) if (!lines.has(n)) return false;
  return true;
}
function allRefs(value, found = []) {
  if (!value || typeof value !== 'object') return found;
  if (Object.hasOwn(value, 'source_id') && Object.hasOwn(value, 'line_start')) found.push(value);
  else for (const item of Object.values(value)) allRefs(item, found);
  return found;
}
const unique = values => new Set(values).size === values.length;
const items = output => Object.values(output.summary).flat();
// Sort Ref values, never deduplicate them; all other SummaryItem properties retain exact equality.
const orderedRefValues = refs => refs.map(r => JSON.stringify([r.source_id, r.line_start, r.line_end])).sort();
const comparableSummaryItem = item => ({ ...item, refs: orderedRefValues(item.refs), confirmation_refs: orderedRefValues(item.confirmation_refs) });
const openBlocking = output => output.unknowns.filter(u => u.status === 'open' && u.blocking);
const criticalProposals = output => items(output).filter(i => i.basis === 'assistant_proposal' && i.critical);
const checkResult = (id, errors, detail = 'Checked structural and recorded relationships; natural-language meaning is not established.') => ({ id, result: errors.length ? 'failed' : 'passed', detail: errors.length ? errors.join('; ') : detail });
export function automaticStatus(checks) {
  if (checks.some(c => c.result === 'failed')) return 'failed';
  if (checks.some(c => c.result === 'unavailable') || !checks.some(c => c.result === 'passed')) return 'unavailable';
  return 'passed';
}
function reportBase(input, inputBytes, outputBytes) {
  return { contract_version: CONTRACT_VERSION, request_id: input?.request_id ?? null, turn_id: input?.turn_id ?? null, base_revision: input?.base_revision ?? 0, event_id: null, input_sha256: sha256(inputBytes), output_sha256: outputBytes === undefined ? null : sha256(outputBytes), profile: 'model_output', automatic: { status: 'unavailable', checks: [] }, semantic: { status: 'not_run', reviewer: null, findings: [] }, adoption: { accepted: false, accepted_revision: null, effective_status: null, reason: 'Not adopted; connector transition has not run.' }, delivery: [], handoff: { eligible: false, reasons: ['Connector gates have not run.'] }, usage_record_ref: null };
}
function inputChecks(input, runtimeSnapshot, state, shapeErrors) {
  const out = []; const v01 = [...shapeErrors];
  if (!validBudget(input?.runtime?.budget)) v01.push('budget must use an explicit allowed mode/policy_id/status combination');
  out.push(checkResult('V01', v01));
  if (shapeErrors.length) {
    for (const id of ['V02', 'V04', 'V12']) out.push({ id, result: 'unavailable', detail: 'Input shape invalid; relationship check cannot run.' });
    return out;
  }
  const sources = new Map(input.sources.map(s => [s.id, s])); const v02 = [];
  if (!unique(input.sources.map(s => s.id))) v02.push('Duplicate Source ID');
  for (const s of input.sources) if (!unique(s.lines.map(l => l.n))) v02.push(`Duplicate source line ${s.id}`);
  if (!unique(input.question_log.map(q => q.id))) v02.push('Duplicate logged question ID');
  for (const r of allRefs(input)) if (!validRef(r, sources)) v02.push(`Unresolvable input Ref ${JSON.stringify(r)}`);
  for (const id of input.event.source_ids) if (!sources.has(id)) v02.push(`Unknown event source ${id}`);
  for (const id of input.event.reply_to) if (!input.question_log.some(q => q.id === id && q.delivery === 'sent')) v02.push(`Reply does not name a delivered question ${id}`);
  if (input.event.kind === 'no_new_input' && (input.event.source_ids.length || input.event.reply_to.length)) v02.push('no_new_input cannot supply new sources or replies');
  if (['user_reply', 'user_change', 'resume'].includes(input.event.kind) && !input.event.source_ids.length) v02.push('Reply/change/resume event requires actual source evidence');
  if (['user_reply', 'resume'].includes(input.event.kind) && input.event.source_ids.some(id => sources.get(id)?.kind !== 'user_message')) v02.push('Reply/resume event must originate in direct user messages');
  out.push(checkResult('V02', v02));
  const v04 = []; const revision = state?.revision;
  if (!state) out.push({ id: 'V04', result: 'unavailable', detail: 'Trusted accepted-state snapshot absent.' });
  else {
    if (input.base_revision !== revision) v04.push('base_revision differs from actual accepted revision');
    if (revision === 0) {
      if (input.previous !== null || input.event.kind !== 'new_request' || input.question_log.length) v04.push('First call requires previous=null, new_request, question_log=[]');
    } else {
      if (!input.previous || input.previous.revision !== revision || input.previous.effective_status !== state.effective_status || !equal(input.previous.accepted_output, state.accepted_output)) v04.push('Previous output or delivered effective status differs from actual accepted record');
      if (state.accepted_output?.request_id !== input.request_id) v04.push('Previous belongs to another request');
      if (input.event.kind === 'new_request') v04.push('Existing request cannot inherit ready as new_request');
      for (const old of state.question_log ?? []) {
        const q = input.question_log.find(x => x.id === old.id);
        if (!q || !equal(q.unknown_ids, old.unknown_ids) || q.text !== old.text || q.delivery !== old.delivery) v04.push(`Question log changed without delivery record: ${old.id}`);
        if (q && (!old.answer_refs.every(r => q.answer_refs.some(a => equal(a, r))) || q.answer_refs.some(r => !old.answer_refs.some(a => equal(a, r)) && (!input.event.reply_to.includes(q.id) || !input.event.source_ids.includes(r.source_id) || sources.get(r.source_id)?.kind !== 'user_message')))) v04.push(`Answer record not bound to current user reply: ${old.id}`);
      }
      for (const q of input.question_log) if (!(state.question_log ?? []).some(old => old.id === q.id)) v04.push(`Unrecorded question ${q.id}`);
    }
    if ((state.used_turn_ids ?? []).includes(input.turn_id)) v04.push('turn_id already invoked for this request');
    out.push(checkResult('V04', v04));
  }
  const v12 = [];
  if (!runtimeSnapshot || !isObject(runtimeSnapshot.runtime) || typeof runtimeSnapshot.mandatory_limits !== 'boolean' || !nonempty(runtimeSnapshot.record_ref)) out.push({ id: 'V12', result: 'unavailable', detail: 'Independent trusted runtime observation and record reference required.' });
  else {
    const runtimeShape = []; checkShape(runtimeSnapshot.runtime, Runtime, 'trusted.runtime', runtimeShape); v12.push(...runtimeShape);
    if (Object.hasOwn(runtimeSnapshot, 'control_sources')) checkShape(runtimeSnapshot.control_sources, array(Source), 'trusted.control_sources', v12);
    if (!equal(input.runtime, runtimeSnapshot.runtime)) v12.push('Supplied runtime differs from trusted runtime observation');
    if (runtimeSnapshot.mandatory_limits && input.runtime.budget.mode !== 'enforced') v12.push('Actual mandatory restriction cannot be downgraded to record_only');
    if (input.runtime.budget.mode === 'enforced' && !runtimeSnapshot.mandatory_limits) v12.push('enforced requires an actual mandatory restriction record');
    if (['external_lookup', 'execute_changes', 'new_sessions'].some(k => input.runtime.authorization[k])) v12.push('F01 cannot receive external lookup, change execution or new-session authorization');
    if (input.runtime.control !== 'none' && !directRefs(input.runtime.control_refs, input.sources)) v12.push('Control requires recorded direct-user evidence');
    if (input.runtime.control === 'none' && input.runtime.control_refs.length) v12.push('No-control runtime cannot claim control refs');
    out.push(checkResult('V12', v12));
  }
  return out;
}
export function validateInput({ inputBytes, runtimeSnapshot, state }) {
  let input; const issues = [];
  try { input = parseBytes(inputBytes); checkShape(input, Input, 'input', issues); } catch (error) { issues.push(`Input JSON/UTF-8: ${error.message}`); }
  const checks = inputChecks(input, runtimeSnapshot, state, issues);
  return { input, automatic: { status: automaticStatus(checks), checks }, input_sha256: sha256(inputBytes) };
}
export function validateModelOutput({ inputBytes, outputBytes, runtimeSnapshot, state }) {
  let input; let output; const inputIssues = []; const outputIssues = [];
  try { input = parseBytes(inputBytes); checkShape(input, Input, 'input', inputIssues); } catch (error) { inputIssues.push(`Input JSON/UTF-8: ${error.message}`); }
  try { output = parseBytes(outputBytes); outputIssues.push(...outputShapeErrors(output)); } catch (error) { outputIssues.push(`Output JSON/UTF-8: ${error.message}`); }
  const report = reportBase(input, inputBytes, outputBytes);
  const checks = inputChecks(input, runtimeSnapshot, state, inputIssues);
  const v01 = checks.find(c => c.id === 'V01');
  if (outputIssues.length) { v01.result = 'failed'; v01.detail += '; ' + outputIssues.join('; '); }
  if (!inputIssues.length && !outputIssues.length) {
    const mismatch = ['contract_version', 'request_id', 'turn_id', 'base_revision'].filter(k => output[k] !== input[k]);
    if (mismatch.length) { v01.result = 'failed'; v01.detail += `; Input/output identity mismatch: ${mismatch.join(', ')}`; }
    const sources = new Map(input.sources.map(s => [s.id, s])); const summary = items(output); const summaryIds = new Set(summary.map(i => i.id)); const unknownMap = new Map(output.unknowns.map(u => [u.id, u])); const blocking = openBlocking(output); const proposals = criticalProposals(output);
    const v02 = [];
    if (!unique([...summary, ...output.unknowns, ...output.questions].map(i => i.id))) v02.push('Output item IDs must be unique');
    for (const r of allRefs(output)) if (!validRef(r, sources)) v02.push(`Unresolvable output Ref ${JSON.stringify(r)}`);
    for (const u of output.unknowns) {
      v02.push(...unknownStageErrors(u, output.summary));
      for (const id of u.summary_ids) if (!summaryIds.has(id)) v02.push(`${u.id}: unknown summary ${id}`);
      for (const id of u.depends_on) if (!unknownMap.has(id)) v02.push(`${u.id}: unknown dependency ${id}`);
      if (u.status === 'open' && u.resolved_by.length || u.status === 'resolved' && !u.resolved_by.length) v02.push(`${u.id}: resolved_by inconsistent`);
    }
    for (const v of [...output.completion, output.decision, ...output.questions]) for (const id of v.unknown_ids) if (!unknownMap.has(id)) v02.push(`Unknown reference ${id}`);
    for (const q of output.questions) for (const id of q.prerequisite_ids) if (!unknownMap.has(id)) v02.push(`Unknown prerequisite ${id}`);
    const previousItems = input.previous ? [...items(input.previous.accepted_output), ...input.previous.accepted_output.unknowns] : [];
    for (const note of output.change_notes) if (!summaryIds.has(note.item_id) && !unknownMap.has(note.item_id) && !previousItems.some(i => i.id === note.item_id)) v02.push(`Unknown change item ${note.item_id}`);
    const prior02 = checks.find(c => c.id === 'V02'); if (v02.length) { prior02.result = 'failed'; prior02.detail += '; ' + v02.join('; '); }
    const v03 = [];
    for (const item of summary) {
      if (item.basis !== 'assistant_proposal' && !item.refs.length) v03.push(`${item.id}: required evidence missing`);
      if (item.basis === 'user_explicit' && !directRefs(item.refs, input.sources)) v03.push(`${item.id}: explicit basis must be direct user source`);
      if (item.basis === 'user_confirmed' ? !directRefs(item.confirmation_refs, input.sources) : item.confirmation_refs.length) v03.push(`${item.id}: confirmation refs inconsistent with basis`);
      if (item.basis === 'assistant_proposal' && item.critical && !blocking.some(u => u.kind === 'assumption' && u.summary_ids.includes(item.id))) v03.push(`${item.id}: critical proposal needs open blocking assumption`);
    }
    checks.push(checkResult('V03', v03));
    const v05 = [];
    if (input.previous) {
      const old = input.previous.accepted_output;
      const noteFor = id => output.change_notes.find(n => n.item_id === id && n.refs.length > 0);
      const newEvidence = (oldItem, note) => note && note.refs.some(r => !allRefs(oldItem).some(oldRef => equal(r, oldRef)));
      for (const u of old.unknowns.filter(u => u.status === 'open')) {
        const next = unknownMap.get(u.id); const note = noteFor(u.id);
        if (!next) v05.push(`${u.id}: previous open unknown removed`);
        else if ((next.status === 'resolved' || ['blocking', 'kind', 'affects', 'summary_ids', 'depends_on', 'requirement_stage'].some(key => !equal(u[key], next[key]))) && (!note || !newEvidence(u, note) || next.status === 'resolved' && !next.resolved_by.length)) v05.push(`${u.id}: resolution/reclassification requires note and new evidence`);
      }
      for (const field of SUMMARY_FIELDS) for (const item of old.summary[field].filter(i => i.critical)) {
        const next = output.summary[field].find(i => i.id === item.id);
        if (!next || !equal(comparableSummaryItem(item), comparableSummaryItem(next))) if (!newEvidence(item, noteFor(item.id))) v05.push(`${item.id}: critical summary changed/moved/removed from ${field} without note and new evidence`);
      }
    }
    checks.push(input.previous ? checkResult('V05', v05) : { id: 'V05', result: 'not_applicable', detail: 'First revision has no previously accepted items to compare.' });
    const v06 = c03StageErrors(output);
    if (output.completion.length !== 6 || COMPLETIONS.some(id => output.completion.filter(c => c.id === id).length !== 1)) v06.push('Exactly one of each completion is required');
    for (const rule of RULES.completion_minimums) {
      const criterion = output.completion.find(c => c.id === rule.id);
      if (criterion?.result !== 'met') continue;
      for (const field of rule.required_summary_fields) if (!output.summary[field].length) v06.push(`${rule.id}=met requires nonempty ${field}`);
      if (rule.forbidden_open_blocking_kind && blocking.some(u => u.kind === rule.forbidden_open_blocking_kind)) v06.push(`Open blocking ${rule.forbidden_open_blocking_kind} forbids ${rule.id}=met`);
      if (rule.forbid_own_open_blocking === true && criterion.unknown_ids.some(id => blocking.some(u => u.id === id))) v06.push(`${rule.id}=met cannot reference its own unresolved blocking requirement`);
      const fields = rule.forbid_declared_open_blocking_fields ?? [];
      const declaredIds = new Set(fields.flatMap(field => output.summary[field].map(item => item.id)));
      for (const item of blocking) {
        if (item.affects.some(field => fields.includes(field)) || item.summary_ids.some(id => declaredIds.has(id))) {
          v06.push(`${rule.id}=met contradicts declared open blocking requirement ${item.id}`);
        }
      }
    }
    if (blocking.length && output.completion.some(c => c.id === 'F01-C04' && c.result === 'met')) v06.push('Open blocking unknown forbids C04=met');
    if (proposals.length && output.completion.some(c => c.id === 'F01-C06' && c.result === 'met')) v06.push('Unconfirmed critical proposal forbids C06=met');
    const currentTasks = output.unknowns.filter(u => u.status === 'open' && !u.blocking);
    const c05 = output.completion.find(c => c.id === 'F01-C05');
    for (const task of currentTasks) {
      if (RULES.nonblocking_task_policy.require_c05_coverage && !c05?.unknown_ids.includes(task.id)) v06.push(`C05 must reference current nonblocking task ${task.id}`);
      if (!RULES.nonblocking_task_policy.allowed_resolution_methods.includes(task.resolution.method)) v06.push(`${task.id}: nonblocking task requires a later verification/resolution method`);
    }
    checks.push(checkResult('V06', v06));
    const v07 = [];
    if (output.decision.status === 'ready_for_review') {
      if (output.scope.status !== 'supported' || output.completion.length !== 6 || output.completion.some(c => c.result !== 'met') || blocking.length || proposals.length || output.questions.length || ['goal', 'expected_result', 'scope_in', 'done_criteria'].some(k => output.summary[k].length === 0)) v07.push('ready requires supported, six met, required summaries, no blocking/proposal/questions');
      checks.push(checkResult('V07', v07));
    } else checks.push({ id: 'V07', result: 'not_applicable', detail: 'Output does not propose ready_for_review.' });
    const v08 = [];
    const visiting = new Set(); const visited = new Set();
    function visit(id) { if (visiting.has(id)) { v08.push(`Dependency cycle at ${id}`); return; } if (visited.has(id)) return; visiting.add(id); for (const dep of unknownMap.get(id)?.depends_on ?? []) visit(dep); visiting.delete(id); visited.add(id); }
    for (const u of output.unknowns) visit(u.id);
    for (const q of output.questions) {
      if (!q.unknown_ids.length || q.unknown_ids.some(id => !blocking.some(u => u.id === id))) v08.push(`${q.id}: questions must target open blocking unknowns`);
      const deps = q.unknown_ids.flatMap(id => unknownMap.get(id)?.depends_on ?? []);
      if (deps.some(id => !q.prerequisite_ids.includes(id)) || q.prerequisite_ids.some(id => unknownMap.get(id)?.status !== 'resolved')) v08.push(`${q.id}: all dependencies must be included and resolved`);
      if (input.question_log.some(old => old.id === q.id)) v08.push(`${q.id}: existing question ID reused; sent and not_sent IDs are both reserved`);
      if (input.question_log.some(old => old.delivery === 'sent' && old.unknown_ids.some(id => q.unknown_ids.includes(id))) && !nonempty(q.repeat_reason)) v08.push(`${q.id}: repeated decision needs new reason/approach`);
    }
    checks.push(checkResult('V08', v08));
    const v09 = [];
    if (output.decision.status === 'waiting_user') {
      const actual = state?.delivery_records ?? [];
      const unanswered = input.question_log.filter(q => q.delivery === 'sent' && q.answer_refs.length === 0 && actual.some(d => d.question_id === q.id && d.status === 'sent' && nonempty(d.record_ref)));
      if (!unanswered.length || output.questions.length || !output.next_action.target_ids.length || output.next_action.target_ids.some(id => !unanswered.some(q => q.id === id))) v09.push('waiting requires actual recorded sent unanswered targets and no new questions');
      checks.push(checkResult('V09', v09));
    } else checks.push({ id: 'V09', result: 'not_applicable', detail: 'Model output does not propose waiting; connector verifies delivery transitions.' });
    const v10 = []; const reason = output.decision.reason_code;
    if (output.decision.status === 'on_hold') {
      if (!nonempty(output.next_action.resume_condition)) v10.push('hold needs resume condition');
      if (['required_answer_unknown', 'conflict_unresolved', 'no_information_gain'].includes(reason) && (!blocking.length || !output.decision.unknown_ids.some(id => blocking.some(u => u.id === id)))) v10.push('Decision/conflict/no-gain hold needs connected open blocking unknown');
      if (['budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable'].includes(reason) && budgetBlock(input.runtime) !== reason) v10.push('Budget hold does not match enforced runtime');
      if (reason === 'input_incomplete' && input.runtime.input_status !== 'missing') v10.push('Input incomplete reason lacks recorded input-missing state');
      if (reason === 'input_over_limit' && input.runtime.input_status !== 'over_limit') v10.push('Input over-limit reason lacks recorded limit state');
      if (reason === 'authorization_missing' && input.runtime.authorization.clarify && input.runtime.authorization.next_review) v10.push('Authorization hold lacks blocked authorization');
    }
    if (reason === 'user_paused' || reason === 'user_cancelled') {
      const control = reason === 'user_paused' ? 'pause' : 'cancel';
      if (!directRefs(output.decision.refs, input.sources) || input.runtime.control !== control && state?.control !== control) v10.push('Pause/cancel must match observed direct-user control; natural-language detection is not automated');
    }
    checks.push(['on_hold', 'cancelled'].includes(output.decision.status) ? checkResult('V10', v10) : { id: 'V10', result: 'not_applicable', detail: 'Output does not propose hold or cancellation.' });
    const v11 = []; const status = output.decision.status; const action = output.next_action;
    const combinations = { clarifying: ['needs_user_decision', 'ask_user'], waiting_user: ['awaiting_reply', 'wait'], ready_for_review: ['understanding_sufficient', 'handoff'], out_of_scope: ['unsupported_scope', 'close'], cancelled: ['user_cancelled', 'close'] };
    if (status === 'on_hold' ? !HOLD_REASONS.includes(reason) || action.type !== 'hold' : reason !== combinations[status][0] || action.type !== combinations[status][1]) v11.push('State/reason/action mismatch');
    if (status !== 'on_hold' && action.resume_condition !== null) v11.push('Only hold has a resume condition');
    if (status === 'clarifying' && (!blocking.length || !output.questions.length || !equal([...action.target_ids].sort(), output.questions.map(q => q.id).sort()))) v11.push('clarifying requires new question targets and blocking decision');
    if (status !== 'clarifying' && output.questions.length) v11.push('Only clarifying may propose new questions');
    if (['ready_for_review', 'out_of_scope', 'cancelled'].includes(status) && action.target_ids.length) v11.push('Terminal action targets must be empty');
    if (status === 'on_hold' && action.target_ids.some(id => !unknownMap.has(id))) v11.push('hold targets must be unknown IDs');
    if (status === 'out_of_scope' && (output.scope.status !== 'unsupported' || !directRefs(output.decision.refs, input.sources))) v11.push('out_of_scope requires unsupported and direct-user evidence');
    if (output.scope.status === 'unsupported' && !['out_of_scope', 'on_hold', 'cancelled'].includes(status)) v11.push('unsupported scope cannot clarify/wait/handoff');
    if (input.runtime.control === 'cancel' && status !== 'cancelled' || input.runtime.control === 'pause' && status !== 'on_hold') v11.push('Control priority violated');
    checks.push(checkResult('V11', v11));
  }
  for (let n = 1; n <= 16; n++) {
    const id = `V${String(n).padStart(2, '0')}`;
    if (!checks.some(c => c.id === id)) checks.push(n === 14 ? { id, result: 'passed', detail: 'Report hashes computed from exact supplied input/output bytes; connector must bind persisted records.' } : n >= 13 ? { id, result: 'not_applicable', detail: 'Connector owns call, delivery and display observations; not performed by this pure contract validator.' } : { id, result: 'unavailable', detail: 'Invalid input/output shape prevents this relationship check.' });
  }
  report.automatic.checks = checks.sort((a, b) => a.id.localeCompare(b.id)); report.automatic.status = automaticStatus(checks);
  return report;
}

export function validateControlNotice({ notice, event, inputBytes, outputBytes, state, recordRefs = [] }) {
  const errors = [];
  checkShape(notice, { contract_version: enumeration(CONTRACT_VERSION), request_id: schema.text, event_id: schema.text, workflow_state: enumeration('waiting', 'held', 'cancelled'), last_accepted_revision: schema.integer, last_accepted_f01_status: nullable(enumeration(...STATES)), reason_code: enumeration(...NOTICE_REASONS), refs: Refs, record_refs: array(schema.text), message: schema.text, resume_condition: schema.nullableText, new_model_call: enumeration(false), handoff_eligible: enumeration(false) }, 'notice', errors);
  if (notice?.workflow_state === 'held' && !nonempty(notice.resume_condition)) errors.push('held notice requires resume condition');
  if (notice?.last_accepted_revision !== state.revision || notice?.last_accepted_f01_status !== (state.accepted_output?.decision.status ?? null)) errors.push('Notice must preserve actual accepted understanding');
  if (notice?.event_id !== event.event_id || notice?.request_id !== event.request_id) errors.push('Notice is not bound to observed event');
  if (notice?.record_refs?.some(ref => !recordRefs.includes(ref))) errors.push('Notice references unrecorded evidence');
  const expectedState = notice?.reason_code === 'awaiting_reply' ? 'waiting' : notice?.reason_code === 'user_cancelled' ? 'cancelled' : 'held';
  if (notice?.workflow_state !== expectedState) errors.push('Notice state/reason mismatch');
  if (['user_paused', 'user_cancelled'].includes(notice?.reason_code) && !directRefs(notice.refs, event.sources ?? [])) errors.push('Control notice lacks direct-user refs');
  const report = reportBase({ request_id: event.request_id, turn_id: null, base_revision: state.revision }, inputBytes, outputBytes);
  report.profile = 'control_notice'; report.event_id = event.event_id;
  report.automatic.checks = Array.from({ length: 16 }, (_, n) => ({ id: `V${String(n + 1).padStart(2, '0')}`, result: [1, 4, 10, 12, 13, 14, 15, 16].includes(n + 1) ? errors.length ? 'failed' : 'passed' : 'not_applicable', detail: [1, 4, 10, 12, 13, 14, 15, 16].includes(n + 1) ? errors.join('; ') || 'Observed control notice schema, state, evidence and byte binding checked. No model output or understanding adopted.' : 'Control-notice profile has no model summary, unknowns, questions or completions.' }));
  report.automatic.status = automaticStatus(report.automatic.checks); report.adoption.reason = '상태 안내만 기록'; report.handoff.reasons = ['Control notice never authorizes handoff.'];
  return report;
}
