import { readFileSync } from 'node:fs';

export const copy = value => structuredClone(value);
export const bytes = value => Buffer.from(JSON.stringify(value), 'utf8');
export const ref = (source_id = 'U001', line_start = 1, line_end = line_start) => ({ source_id, line_start, line_end });
export const runtime = () => ({ control: 'none', control_refs: [], authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false }, budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete' });
export function newInput(request_id = 'REQ-SYN-001') {
  return { contract_version: 'F01-CONTRACT-0.3', request_id, turn_id: 'T001', base_revision: 0, event: { kind: 'new_request', source_ids: ['U001'], reply_to: [] }, sources: [{ id: 'U001', kind: 'user_message', synthetic: true, locator: 'synthetic unit-test source', lines: [{ n: 1, text: '개인 메모 분류 후보를 검토해줘. 로컬에서 원문을 보존해. 문제점과 근거, 미확인과 다음 검증을 연결한 보고서가 완료 기준이야.' }] }], previous: null, question_log: [], runtime: runtime() };
}
export const snapshot = input => ({ runtime: copy(input.runtime), record_ref: 'synthetic:test-runtime-observation', mandatory_limits: input.runtime.budget.mode === 'enforced' });
export const initialState = () => ({ revision: 0, accepted_output: null, effective_status: null, question_log: [], delivery_records: [], workflow_state: null, control: 'none', control_refs: [], control_sources: [], used_turn_ids: [] });
export function ready(input = newInput()) {
  const item = (id, text) => ({ id, text, basis: 'user_explicit', critical: true, refs: [ref()], confirmation_refs: [] });
  return { contract_version: input.contract_version, request_id: input.request_id, turn_id: input.turn_id, base_revision: input.base_revision, scope: { status: 'supported', reason: '개인 업무 자동화 검토', refs: [ref()] }, summary: { goal: [item('G001', '개인 메모 분류 후보를 검토한다.')], background: [], expected_result: [item('R001', '문제점·근거·미확인·다음 검증을 연결한 보고서')], use_context: [], scope_in: [item('I001', '개인 메모 분류 후보 검토')], scope_out: [], key_conditions: [item('K001', '로컬 처리와 원문 보존')], done_criteria: [item('D001', '문제점·근거·미확인·다음 검증을 연결하면 완료')] }, unknowns: [], questions: [], completion: Array.from({ length: 6 }, (_, i) => ({ id: `F01-C0${i + 1}`, result: 'met', reason: '가상 원문에 명시됨', refs: [ref()], unknown_ids: [] })), decision: { status: 'ready_for_review', reason_code: 'understanding_sufficient', reason: '목표와 필수 조건이 명확함', refs: [ref()], unknown_ids: [] }, next_action: { type: 'handoff', target_ids: [], resume_condition: null }, change_notes: [] };
}
export function unknown(id = 'N001', depends_on = []) {
  return { id, kind: 'user_decision', description: '업무 범위 선택', status: 'open', blocking: true, affects: ['scope_in'], summary_ids: ['I001'], impact: '선택에 따라 검토 범위가 달라짐', refs: [ref()], depends_on, resolution: { method: 'ask_user', detail: '사용자에게 범위를 묻는다.' }, resolved_by: [] };
}
export function clarifying(input = newInput()) {
  const result = ready(input);
  result.unknowns = [unknown()];
  result.questions = [{ id: 'Q001', unknown_ids: ['N001'], text: '검토할 업무 범위는 무엇인가요?', purpose: '검토 범위를 정하기 위해 묻습니다.', prerequisite_ids: [], options: ['분류 후보', '검색 후보'], recommendation: null, repeat_reason: null }];
  result.completion[3] = { id: 'F01-C04', result: 'not_met', reason: '범위 선택 미해결', refs: [ref()], unknown_ids: ['N001'] };
  result.decision = { status: 'clarifying', reason_code: 'needs_user_decision', reason: '범위 선택 필요', refs: [ref()], unknown_ids: ['N001'] };
  result.next_action = { type: 'ask_user', target_ids: ['Q001'], resume_condition: null };
  return result;
}
export function followup(input, state, kind = 'user_reply') {
  const result = copy(input);
  result.turn_id = `T${String(Number(input.turn_id.slice(1)) + 1).padStart(3, '0')}`;
  result.base_revision = state.revision;
  result.previous = { revision: state.revision, effective_status: state.effective_status, accepted_output: copy(state.accepted_output) };
  result.event = { kind, source_ids: kind === 'no_new_input' ? [] : ['U002'], reply_to: kind === 'user_reply' ? state.question_log.filter(q => q.delivery === 'sent' && q.answer_refs.length === 0).map(q => q.id) : [] };
  result.question_log = copy(state.question_log);
  if (kind !== 'no_new_input') result.sources.push({ id: 'U002', kind: 'user_message', synthetic: true, locator: 'synthetic followup', lines: [{ n: 1, text: '분류 후보로 정할게. 이어서 해줘.' }] });
  for (const q of result.question_log) if (result.event.reply_to.includes(q.id)) q.answer_refs.push(ref('U002'));
  return result;
}
export const specification = JSON.parse(readFileSync(new URL('../basis/n01-evaluation-v02/control-and-fault-cases.json', import.meta.url), 'utf8'));
