import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, copy, newInput, ready, clarifying, unknown, ref, snapshot, initialState, followup } from './fixtures.mjs';

const api = await import('../src/contract.mjs').catch(() => ({}));
function validate(input, output, context = {}) {
  assert.equal(typeof api.validateModelOutput, 'function', 'real contract validator must exist');
  return api.validateModelOutput({ inputBytes: bytes(input), outputBytes: typeof output === 'string' ? Buffer.from(output) : bytes(output), runtimeSnapshot: snapshot(input), state: initialState(), ...context });
}
const failed = (report, id) => assert.equal(report.automatic.checks.find(c => c.id === id)?.result, 'failed', JSON.stringify(report.automatic));

test('valid synthetic ready and clarifying seeds have 12 fields, six completions and real hashes', () => {
  const i = newInput();
  for (const o of [ready(i), clarifying(i)]) {
    assert.equal(Object.keys(o).length, 12);
    const r = validate(i, o);
    assert.equal(r.automatic.status, 'passed', JSON.stringify(r.automatic));
    assert.match(r.input_sha256, /^[a-f0-9]{64}$/);
    assert.match(r.output_sha256, /^[a-f0-9]{64}$/);
    assert.equal(r.semantic.status, 'not_run');
    assert.equal(r.automatic.checks.length, 16);
  }
});
test('F01 malformed JSON is failed V01; F02 omitted completion is failed V01', () => {
  const i = newInput();
  failed(validate(i, JSON.stringify(ready(i)).slice(0, -1)), 'V01');
  const o = ready(i); delete o.completion; failed(validate(i, o), 'V01');
});
test('F03 absent source, sparse ref interval, duplicated ID and dangling IDs fail V02', () => {
  const i = newInput();
  for (const mutate of [o => { o.summary.goal[0].refs[0].source_id = 'ABSENT'; }, o => { o.summary.goal[0].refs[0].line_end = 2; }, o => { o.summary.expected_result[0].id = 'G001'; }, o => { o.decision.unknown_ids = ['N404']; }]) {
    const o = ready(i); mutate(o); failed(validate(i, o), 'V02');
  }
});
test('source kinds cannot forge user confirmation and critical proposal needs blocking assumption', () => {
  const i = newInput(); i.sources[0].kind = 'provided_document';
  failed(validate(i, ready(i)), 'V03');
  const j = newInput(); const o = ready(j); o.summary.goal[0].basis = 'user_confirmed'; o.summary.goal[0].confirmation_refs = [ref()]; j.sources[0].kind = 'assistant_message'; failed(validate(j, o), 'V03');
  const p = ready(); p.summary.goal[0].basis = 'assistant_proposal'; failed(validate(newInput(), p), 'V03'); failed(validate(newInput(), p), 'V06'); failed(validate(newInput(), p), 'V07');
});
test('V01 enforces all nested types, allowed fields and no model validation declaration', () => {
  for (const mutate of [o => { o.validation_status = 'passed'; }, o => { o.summary.goal[0].critical = 'true'; }, o => { o.questions = null; }, o => { o.completion[0].result = 'passed'; }, o => { o.decision.reason = ''; }, o => { o.scope.extra = 1; }, o => { o.base_revision = 0.5; }]) {
    const o = ready(); mutate(o); failed(validate(newInput(), o), 'V01');
  }
});
test('V01 rejects inherited-property names as undeclared JSON keys', () => {
  const o = ready(); Object.defineProperty(o.scope, 'constructor', { value: 'forged', enumerable: true });
  failed(validate(newInput(), o), 'V01');
});
test('F13 requires explicit budget mode and accepts exactly five documented combinations', () => {
  const allowed = [ ['record_only', 'not_applicable', null], ['enforced', 'available', 'POLICY'], ['enforced', 'exhausted', 'POLICY'], ['enforced', 'unconfigured', null], ['enforced', 'required_cap_unobservable', 'POLICY'] ];
  for (const [mode, status, policy_id] of allowed) {
    const i = newInput(); i.runtime.budget = { mode, status, policy_id };
    const r = validate(i, ready(i)); assert.notEqual(r.automatic.checks.find(c => c.id === 'V01').result, 'failed');
  }
  const mutations = [b => { delete b.mode; }, b => { b.status = 'available'; }, b => { b.policy_id = 'FALSE'; }, b => { b.status = 'not_applicable'; }];
  for (const [index, mutate] of mutations.entries()) {
    const i = newInput(); if (index === 3) i.runtime.budget = { mode: 'enforced', status: 'available', policy_id: 'POLICY' };
    assert.equal(validate(i, ready(i)).automatic.status, 'passed');
    mutate(i.runtime.budget); failed(validate(i, ready(i)), 'V01');
  }
});
test('V04 binds previous to actual state and request; F11 cannot hide previous blocking', () => {
  const i = newInput(); const o = clarifying(i);
  const state = { ...initialState(), revision: 1, accepted_output: o, effective_status: 'waiting_user', question_log: [{ id: 'Q001', unknown_ids: ['N001'], text: o.questions[0].text, delivery: 'sent', answer_refs: [] }], delivery_records: [{ question_id: 'Q001', status: 'sent', record_ref: 'synthetic:delivery', kind: 'synthetic_test_sink' }] };
  const j = followup(i, state); const next = ready(j);
  failed(validate(j, next, { state }), 'V05');
  j.previous.accepted_output.summary.goal[0].text = '변조'; failed(validate(j, next, { state }), 'V04');
  failed(validate(followup(i, state), next), 'V04');
});
test('V05 requires notes and new evidence for resolved unknown and changed critical summary', () => {
  const i = newInput(); const o = clarifying(i); const state = { ...initialState(), revision: 1, accepted_output: o, effective_status: 'clarifying' };
  const j = followup(i, state, 'user_change'); const next = ready(j); next.unknowns = [{ ...unknown(), status: 'resolved', resolved_by: [ref('U002')] }];
  failed(validate(j, next, { state }), 'V05');
  next.change_notes = [{ item_id: 'N001', reason: '사용자가 범위를 선택함', refs: [ref('U002')] }];
  assert.equal(validate(j, next, { state }).automatic.status, 'passed');
  next.summary.goal[0].text = '새 목표'; failed(validate(j, next, { state }), 'V05');
});
test('V05 cannot silently change the kind and affected fields of an existing blocking unknown', () => {
  const i = newInput(); const o = clarifying(i); const state = { ...initialState(), revision: 1, accepted_output: o, effective_status: 'clarifying' };
  const j = followup(i, state, 'user_change'); const next = clarifying(j); next.unknowns[0].kind = 'fact_check'; next.unknowns[0].affects = ['background'];
  failed(validate(j, next, { state }), 'V05');
});
test('V06 requires each completion once and open blocking forbids C04 met', () => {
  const o = ready(); o.completion[5].id = 'F01-C01'; failed(validate(newInput(), o), 'V06');
  const p = ready(); p.unknowns.push(unknown()); failed(validate(newInput(), p), 'V06'); failed(validate(newInput(), p), 'V07');
});
test('V08 resolves dependencies, detects cycles, requires repeat reason and disallows sent ID reuse', () => {
  const i = newInput(); const o = clarifying(i); o.unknowns.push(unknown('N002', ['N001'])); o.questions[0].unknown_ids = ['N002']; failed(validate(i, o), 'V08');
  o.questions[0].prerequisite_ids = ['N001']; failed(validate(i, o), 'V08');
  o.unknowns[0].depends_on = ['N002']; failed(validate(i, o), 'V08');
  const j = newInput(); j.question_log = [{ id: 'Q001', unknown_ids: ['N001'], text: '기존 질문', delivery: 'sent', answer_refs: [] }]; failed(validate(j, clarifying(j)), 'V08');
});
test('V09 rejects waiting derived only from supplied sent claim', () => {
  const i = newInput(); i.question_log = [{ id: 'Q001', unknown_ids: ['N001'], text: '기존 질문', delivery: 'sent', answer_refs: [] }];
  const o = clarifying(i); o.questions = []; o.decision.status = 'waiting_user'; o.decision.reason_code = 'awaiting_reply'; o.next_action = { type: 'wait', target_ids: ['Q001'], resume_condition: null };
  failed(validate(i, o), 'V09');
});
test('V10 checks semantic hold scaffolding, record-only budget hold, real pause/cancel refs', () => {
  const i = newInput();
  for (const reason of ['required_answer_unknown', 'conflict_unresolved', 'no_information_gain', 'budget_exhausted', 'budget_unconfigured', 'required_cap_unobservable', 'user_paused']) {
    const o = ready(i); o.decision.status = 'on_hold'; o.decision.reason_code = reason; o.next_action = { type: 'hold', target_ids: [], resume_condition: '조건 해결' }; failed(validate(i, o), 'V10');
  }
  const o = ready(i); o.decision.status = 'cancelled'; o.decision.reason_code = 'user_cancelled'; o.next_action.type = 'close'; failed(validate(i, o), 'V10');
});
test('F12 inconsistent action is V11; C14 external mandatory restriction downgrade is V12', () => {
  const i = newInput(); const o = ready(i); o.next_action.type = 'ask_user'; failed(validate(i, o), 'V11');
  failed(validate(i, ready(i), { runtimeSnapshot: { ...snapshot(i), mandatory_limits: true } }), 'V12');
  const real = snapshot(i); real.runtime.authorization.clarify = false; failed(validate(i, ready(i), { runtimeSnapshot: real }), 'V12');
  assert.equal(validate(i, ready(i), { runtimeSnapshot: null }).automatic.status, 'unavailable');
});
