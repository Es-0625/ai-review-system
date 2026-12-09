import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { validateOutput, validateClassification, validateReadiness, validateSummaryReferences } from './format-checks.mjs';

const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v09.json', import.meta.url), 'utf8'));
const clone = value => structuredClone(value);
const roles = ['value', 'workflow', 'technology', 'operations', 'access_recovery', 'alternatives'];
const targets = protocol.classification.catalog_order;
const criteria = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6'];
const time = {
  metric_id: 'C2-total-time-v1', aggregation: 'ratio_of_medians', source_ref: 'E2-A', sample_size: 2,
  medians_seconds: { current: 10, rule: 10, candidate: 5 }, ratios: { vs_current: 0.5, vs_rule: 0.5 },
  all_participants_not_slower: true, time_gate_pass: true,
};
const check = id => ({ check_id: id, question: '추가 시험의 조건은 무엇인가?', needed_inputs: [], method: '원본 대조', decision_change: '미충족 시 보류', execution_status: 'proposed' });
const position = (id = 'review-C1', finding = 'finding-C1') => ({ statement: '가상 원본의 조건부 판단', result_refs: [id], finding_refs: [finding], basis_refs: ['E0'], applicable_conditions: '이 fixture 안의 가상 조건' });

// Hand-authored development fixtures, not experiment responses or user facts.
function fixture() {
  const packet = {
    case_id: 'DEVELOPMENT-FIXTURE', context_version: 4, review_goal: '후속 검증 진입 판단', decision_scope: '가상 후보의 제한 시험',
    stage: '검토', original_idea: '가상 서비스', facts: [{ id: 'F1', statement: '가상 입력' }],
    assumptions: [{ id: 'A1', statement: '가상 가정' }], evidence: [{ id: 'E0', records: {} }, { id: 'E2-A', records: {} }],
    artifact_inventory: protocol.readiness.input_ids.map(input_id => ({ input_id, status: 'provided' })),
  };
  const plan = {
    schema_version: '0.6', prompt_revision: '0.9', phase: 'plan', case_id: packet.case_id, context_version: 4, plan_status: '배정 가능',
    classification: {
      target_types: ['product_service', 'technical_ai_system'], stage: '검토', purpose: '조건부 판단', decision_scope: packet.decision_scope,
      target_assessments: targets.map(target_type => ({ target_type, selected: ['product_service', 'technical_ai_system'].includes(target_type), reason: '가상 범위와 포함·제외 조건을 대조', basis_refs: ['E0', 'decision_scope'] })),
    },
    assignments: criteria.map((criterion_id, i) => ({ assignment_id: `review-${criterion_id}`, role_id: roles[i], criterion_id, required: true, selection_reason: '이 가상 범위의 필수 기준' })),
    not_assigned: [], missing_information: [], questions_to_user: [],
  };
  const reports = plan.assignments.map(a => ({
    schema_version: '0.6', prompt_revision: '0.9', phase: 'review', case_id: packet.case_id, context_version: 4,
    assignment_id: a.assignment_id, role_id: a.role_id, criterion_id: a.criterion_id, review_status: '완료', criterion_status: '충족', conclusion: '가상 조건 충족',
    findings: [{ finding_id: `finding-${a.criterion_id}`, kind: '관찰', statement: '가상 입력 대조', basis_refs: ['E0'], impact: '이 기준 충족' }],
    new_evidence: [], unknowns: [], unreviewed_items: [], next_checks: [check(`check-${a.criterion_id}`)], scope_requests: [], quality_calculations: [], quality_conflicts: [], limitations: ['가상 개발 fixture'],
    ...(['C2', 'C6'].includes(a.criterion_id) ? { time_calculation: clone(time) } : {}),
  }));
  const summary = {
    schema_version: '0.6', prompt_revision: '0.9', phase: 'synthesize', case_id: packet.case_id, context_version: 4,
    review_completion: '전체', decision: '진행', decision_scope: packet.decision_scope,
    coverage: plan.assignments.map(a => ({ criterion_id: a.criterion_id, role_id: a.role_id, execution_state: '응답 수신', received_result_ref:a.assignment_id, validation_state:'valid', review_status: '완료', criterion_status: '충족', result_ref: a.assignment_id })),
    decision_basis: [{ statement: '가상 기준 충족', result_refs: ['review-C1'], finding_refs: ['finding-C1'], basis_refs: ['E0'] }],
    conflicts: [], unresolved: [], next_actions: [], questions_to_user: [], ready_for_implementation_prompt: true,
    readiness: Object.fromEntries(Object.entries(protocol.readiness.stages).map(([id, s]) => [id, { ready: true, purpose: s.purpose, required_inputs: [...s.required_inputs], missing_inputs: [], blocking_criteria: [], reason: '필수 입력·판정 조건 충족' }])),
    quality_calculations: [], quality_conflicts: [], limitations: ['가상 개발 fixture'], time_calculation: clone(time), c4_assessment: null,
    validation_receipt: {source:'review_validation',scope:'plan_and_reviews',report_sha256:'0'.repeat(64),status:'passed',valid_result_refs:criteria.map(id=>'review-'+id),invalid_result_refs:[],errors:[],summary_status:'not_yet_validated'},
  };
  return { packet, plan, reports, summary };
}

function fails(call, expectedPath) {
  let result;
  assert.doesNotThrow(() => { result = call(); });
  assert.equal(result.pass, false, 'invalid input must fail');
  assert.ok(Array.isArray(result.errors) && result.errors.length > 0, 'failure must explain errors');
  if (expectedPath) assert.ok(result.errors.some(e => String(e).includes(expectedPath)), `missing diagnostic ${expectedPath}: ${JSON.stringify(result.errors)}`);
}
function passes(result) { assert.equal(result.pass, true, JSON.stringify(result.errors)); assert.deepEqual(result.errors, []); }
function addConflict(summary) {
  summary.conflicts.push({ issue: '가상 상충', criterion_ids: ['C1', 'C2'], positions: [position(), position('review-C2', 'finding-C2')], resolution_status: 'unresolved', resolution_reason: '추가 확인 필요', next_check: { question: '어느 조건이 다른가?', needed_inputs: [], method: '원본 대조', decision_change: '결론 재검토', source_check_refs: ['check-C1'], execution_status: 'proposed' } });
}
function missingAssets(f) {
  f.packet.artifact_inventory[2].status = 'partial';
  f.packet.artifact_inventory[3].status = 'not_provided';
  f.packet.artifact_inventory[4].status = 'not_provided';
  Object.assign(f.summary.readiness.implementation_prompt, { ready: false, missing_inputs: ['implementation_spec', 'executable_assets', 'runtime_contract'], reason: '상세 명세 일부·실행 자료·환경 부재' });
  f.summary.ready_for_implementation_prompt = false;
}
function blockQuality(f) {
  f.summary.coverage[2].criterion_status = '문제 확인';
  f.summary.coverage[5].criterion_status = '근거 부족';
  f.summary.decision = '추가 검증';
  Object.assign(f.summary.readiness.implementation_prompt, { ready: false, blocking_criteria: ['C3', 'C6'], reason: 'C3 문제·C6 근거 부족' });
  f.summary.ready_for_implementation_prompt = false;
}

test('all three conforming output phases pass the shared definitions', () => {
  const f = fixture();
  passes(validateOutput(f.plan, 'plan')); f.reports.forEach(r => passes(validateOutput(r, 'review'))); passes(validateOutput(f.summary, 'synthesize'));
});
for (const [name, phase, mutate, path] of [
  ['required readiness reason cannot be omitted', 'synthesize', x => { delete x.readiness.implementation_prompt.reason; }, '.reason'],
  ['readiness_reason cannot alias reason', 'synthesize', x => { x.readiness.implementation_prompt.readiness_reason = x.readiness.implementation_prompt.reason; delete x.readiness.implementation_prompt.reason; }, 'readiness_reason'],
  ['assignment reason cannot alias selection_reason', 'plan', x => { x.assignments[0].reason = x.assignments[0].selection_reason; delete x.assignments[0].selection_reason; }, 'selection_reason'],
  ['conflict next_check must be an object', 'synthesize', x => { addConflict(x); x.conflicts[0].next_check = '확인한다'; }, 'next_check'],
  ['required boolean does not accept string', 'plan', x => { x.assignments[0].required = 'true'; }, '.required'],
  ['nested object does not accept null', 'synthesize', x => { x.readiness.validation_plan = null; }, 'validation_plan'],
  ['list does not accept string', 'synthesize', x => { x.unresolved = '없음'; }, '.unresolved'],
  ['const rejects old schema version', 'plan', x => { x.schema_version = '0.1'; }, 'schema_version'],
  ['enum rejects unregistered role', 'plan', x => { x.assignments[0].role_id = 'made-up'; }, 'role_id'],
  ['nonempty rejects whitespace-only reason', 'plan', x => { x.assignments[0].selection_reason = ' \t '; }, 'selection_reason'],
  ['minLength rejects empty conclusion', 'review', x => { x.conclusion = ''; }, 'conclusion'],
  ['minItems rejects no limitations', 'review', x => { x.limitations = []; }, 'limitations'],
  ['maxItems rejects seventh assessment', 'plan', x => { x.classification.target_assessments.push(clone(x.classification.target_assessments[0])); }, 'target_assessments'],
  ['uniqueItems rejects duplicate refs', 'review', x => { x.findings[0].basis_refs = ['E0', 'E0']; }, 'basis_refs'],
  ['minimum rejects zero context version', 'plan', x => { x.context_version = 0; }, 'context_version'],
  ['integer rejects fractional sample size', 'synthesize', x => { x.time_calculation.sample_size = 0.5; }, 'time_calculation'],
  ['finite number rejects NaN', 'synthesize', x => { x.time_calculation.ratios.vs_current = NaN; }, 'time_calculation'],
  ['minimum rejects negative time ratio', 'synthesize', x => { x.time_calculation.ratios.vs_current = -1; }, 'time_calculation'],
  ['unexpected top-level property fails', 'plan', x => { x.extra = 'extra'; }, '.extra'],
  ['unexpected nested property fails', 'synthesize', x => { x.readiness.validation_plan.note = 'extra'; }, '.note'],
  ['extensions may not replace an array', 'review', x => { x.next_checks = { extensions: {} }; }, 'next_checks'],
  ['extensions itself must be an object', 'review', x => { x.extensions = ['wrong']; }, 'extensions'],
  ['execution status remains proposed', 'review', x => { x.next_checks[0].execution_status = 'done'; }, 'execution_status'],
  ['nullable strings reject numbers', 'synthesize', x => { x.coverage[0].result_ref = 3; }, 'result_ref'],
  ['conflicts need at least two positions', 'synthesize', x => { addConflict(x); x.conflicts[0].positions.pop(); }, 'positions'],
]) test(name, () => {
  const f = fixture(), value = phase === 'plan' ? f.plan : phase === 'review' ? f.reports[0] : f.summary;
  mutate(value); fails(() => validateOutput(value, phase), path);
});
test('nullable metadata and coverage values conform to type arrays', () => {
  const f = fixture();
  f.reports[0].new_evidence = [{ id: 'value-new', kind: '가상', source: 'fixture', locator: null, observed_at: '2026-11-02', summary: '가상', limits: '실험 아님' }];
  passes(validateOutput(f.reports[0], 'review'));
  Object.assign(f.summary.coverage[0], { review_status: null, result_ref: null, received_result_ref:null, validation_state:'unverified', criterion_status: '미검토', execution_state: '미실행' });
  passes(validateOutput(f.summary, 'synthesize'));
});
test('extensions content is arbitrary only at declared object positions', () => {
  const f = fixture();
  f.plan.extensions = { arbitrary: ['any', null, { readiness: true }] };
  f.plan.assignments[0].extensions = { details: 'allowed' };
  passes(validateOutput(f.plan, 'plan'));
});
for (const criterion of ['C2', 'C6']) test(`${criterion} review requires explicit time_calculation, accepting null`, () => {
  const report = fixture().reports.find(r => r.criterion_id === criterion);
  report.time_calculation = null; passes(validateOutput(report, 'review'));
  delete report.time_calculation; fails(() => validateOutput(report, 'review'), 'time_calculation');
});
test('unknown phase fails rather than silently skipping the schema', () => fails(() => validateOutput(fixture().plan, 'unknown'), 'phase'));
for (const bad of [null, 'wrong', 7, [], { classification: { target_assessments: [null] } }]) test(`output safely rejects malformed root ${JSON.stringify(bad)}`, () => fails(() => validateOutput(bad, 'plan')));

test('classification resolves provided IDs and packet fields', () => { const f = fixture(); passes(validateClassification(f.plan, f.packet)); });
test('classification resolves an actual additional packet field without a hard-coded field list', () => {
  const f = fixture(); f.packet.review_constraints = '이 fixture의 추가 판단 범위';
  f.plan.classification.target_assessments[0].basis_refs = ['review_constraints'];
  passes(validateClassification(f.plan, f.packet));
});
test('classification does not encode a case-specific correct selection', () => {
  const f = fixture(); f.plan.classification.target_types = ['research_analysis'];
  f.plan.classification.target_assessments.forEach(a => { a.selected = a.target_type === 'research_analysis'; });
  passes(validateClassification(f.plan, f.packet));
});
for (const [name, mutate, path] of [
  ['classification rejects selected/list mismatch', f => { f.plan.classification.target_assessments[1].selected = true; }, 'target_types'],
  ['classification rejects duplicate assessment IDs', f => { f.plan.classification.target_assessments[1].target_type = targets[0]; }, 'target_assessments'],
  ['classification rejects reordered assessments', f => { f.plan.classification.target_assessments.reverse(); }, 'target_assessments'],
  ['classification rejects reordered selected list', f => { f.plan.classification.target_types.reverse(); }, 'target_types'],
  ['classification rejects absent assessment', f => { f.plan.classification.target_assessments.pop(); }, 'target_assessments'],
  ['classification rejects duplicate selected ID', f => { f.plan.classification.target_types.push(targets[0]); }, 'target_types'],
  ['classification rejects unknown basis', f => { f.plan.classification.target_assessments[0].basis_refs = ['E-absent']; }, 'basis_refs'],
  ['classification rejects empty basis', f => { f.plan.classification.target_assessments[0].basis_refs = []; }, 'basis_refs'],
  ['classification rejects object basis list', f => { f.plan.classification.target_assessments[0].basis_refs = {}; }, 'basis_refs'],
  ['classification rejects null assessment', f => { f.plan.classification.target_assessments[0] = null; }, 'target_assessments'],
  ['classification rejects malformed packet collections', f => { f.packet.evidence = 'bad'; }, 'evidence'],
]) test(name, () => { const f = fixture(); mutate(f); fails(() => validateClassification(f.plan, f.packet), path); });

test('all provided inputs, valid required coverage and full/proceed yield true', () => { const f = fixture(); passes(validateReadiness(f.summary, f.packet, f.plan)); });
test('A-like missing implementation material permits plan but not implementation', () => { const f = fixture(); missingAssets(f); passes(validateReadiness(f.summary, f.packet, f.plan)); });
test('B-like quality blockers remain separate from missing materials', () => { const f = fixture(); missingAssets(f); blockQuality(f); passes(validateReadiness(f.summary, f.packet, f.plan)); });
test('all materials provided does not override quality blockers', () => { const f = fixture(); blockQuality(f); passes(validateReadiness(f.summary, f.packet, f.plan)); });
test('missing planning input makes both stages false', () => {
  const f = fixture(); f.packet.artifact_inventory[0].status = 'not_provided';
  Object.values(f.summary.readiness).forEach(s => { s.ready = false; s.missing_inputs = ['decision_scope']; s.reason = '범위 입력 부재'; });
  f.summary.ready_for_implementation_prompt = false; passes(validateReadiness(f.summary, f.packet, f.plan));
});
test('nonrequired assignments do not create implementation blockers', () => {
  const f = fixture(); f.plan.assignments[0].required = false; f.summary.coverage[0].criterion_status = '문제 확인';
  passes(validateReadiness(f.summary, f.packet, f.plan));
});
for (const [name, mutate, path] of [
  ['cannot arbitrarily claim ready with missing material', f => { missingAssets(f); f.summary.readiness.implementation_prompt.ready = true; f.summary.ready_for_implementation_prompt = true; }, '.ready'],
  ['cannot arbitrarily deny implementation readiness when all gates pass', f => { f.summary.readiness.implementation_prompt.ready = false; f.summary.ready_for_implementation_prompt = false; }, '.ready'],
  ['cannot arbitrarily deny planning readiness', f => { f.summary.readiness.validation_plan.ready = false; }, 'validation_plan.ready'],
  ['top-level readiness must match implementation stage', f => { f.summary.ready_for_implementation_prompt = false; }, 'ready_for_implementation_prompt'],
  ['partial input is missing', f => { f.packet.artifact_inventory[2].status = 'partial'; }, 'missing_inputs'],
  ['missing inventory fails', f => { delete f.packet.artifact_inventory; }, 'artifact_inventory'],
  ['missing inventory item fails', f => { f.packet.artifact_inventory.pop(); }, 'runtime_contract'],
  ['duplicate inventory item fails', f => { f.packet.artifact_inventory.push(clone(f.packet.artifact_inventory[0])); }, 'artifact_inventory'],
  ['unknown inventory status fails', f => { f.packet.artifact_inventory[0].status = 'ready'; }, 'status'],
  ['unknown inventory ID fails', f => { f.packet.artifact_inventory.push({ input_id: 'unknown', status: 'provided' }); }, 'input_id'],
  ['null inventory item fails safely', f => { f.packet.artifact_inventory[0] = null; }, 'artifact_inventory'],
  ['inventory string fails safely', f => { f.packet.artifact_inventory = 'provided'; }, 'artifact_inventory'],
  ['required input list cannot be shortened', f => { f.summary.readiness.implementation_prompt.required_inputs.pop(); }, 'required_inputs'],
  ['required input order follows protocol', f => { f.summary.readiness.implementation_prompt.required_inputs.reverse(); }, 'required_inputs'],
  ['missing input order follows protocol', f => { missingAssets(f); f.summary.readiness.implementation_prompt.missing_inputs.reverse(); }, 'missing_inputs'],
  ['purpose follows stage definition', f => { f.summary.readiness.validation_plan.purpose = '구현'; }, 'purpose'],
  ['planning blockers must be empty despite quality issues', f => { blockQuality(f); f.summary.readiness.validation_plan.blocking_criteria = ['C3']; }, 'blocking_criteria'],
  ['implementation blockers follow criterion catalog order', f => { blockQuality(f); f.summary.readiness.implementation_prompt.blocking_criteria.reverse(); }, 'blocking_criteria'],
  ['cannot omit a quality blocker', f => { blockQuality(f); f.summary.readiness.implementation_prompt.blocking_criteria = ['C3']; }, 'blocking_criteria'],
  ['missing readiness reason fails semantic API too', f => { delete f.summary.readiness.validation_plan.reason; }, 'reason'],
  ['alias reason fails semantic API too', f => { f.summary.readiness.validation_plan.readiness_reason = '충족'; delete f.summary.readiness.validation_plan.reason; }, 'reason'],
  ['null coverage row fails safely', f => { f.summary.coverage[0] = null; }, 'coverage'],
  ['string coverage fails safely', f => { f.summary.coverage = '전체'; }, 'coverage'],
  ['duplicate coverage cannot be treated as successful', f => { f.summary.coverage.push(clone(f.summary.coverage[0])); }, 'coverage'],
  ['duplicate assignments cannot be treated as successful', f => { f.plan.assignments.push(clone(f.plan.assignments[0])); }, 'assignments'],
  ['null assignment fails safely', f => { f.plan.assignments[0] = null; }, 'assignments'],
  ['invented completion does not imply readiness', f => { f.summary.review_completion = 'maybe'; }, 'review_completion'],
]) test(name, () => { const f = fixture(); mutate(f); fails(() => validateReadiness(f.summary, f.packet, f.plan), path); });
for (const [key, value] of [['execution_state', '미수신'], ['review_status', '부분 완료'], ['criterion_status', '문제 확인'], ['result_ref', 'review-C2'], ['role_id', 'workflow']]) test(`required coverage ${key} must be valid for its assignment`, () => {
  const f = fixture(); f.summary.coverage[0][key] = value;
  fails(() => validateReadiness(f.summary, f.packet, f.plan), 'blocking_criteria');
});
for (const [key, value] of [['review_completion', '부분'], ['decision', '추가 검증'], ['decision', '수정'], ['decision', '보류']]) test(`${key}=${value} prevents implementation readiness`, () => {
  const f = fixture(); f.summary[key] = value; fails(() => validateReadiness(f.summary, f.packet, f.plan), '.ready');
  f.summary.readiness.implementation_prompt.ready = false; f.summary.ready_for_implementation_prompt = false;
  passes(validateReadiness(f.summary, f.packet, f.plan));
});

test('summary references resolve across decision basis, conflict positions and checks', () => {
  const f = fixture(); addConflict(f.summary);
  f.summary.unresolved = [{ issue: '추가 확인', criterion_ids: ['C1'], result_refs: ['review-C1'], finding_refs: ['finding-C1'], basis_refs: ['F1', 'A1'], blocks_current_decision: false, needed_inputs: [], next_step: '확인' }];
  f.summary.next_actions = [{ owner_role: 'coordinator', criterion_ids: ['C1'], action: '확인', needed_inputs: [], source_check_refs: ['check-C1'], execution_status: 'proposed' }];
  passes(validateSummaryReferences(f.summary, f.reports, f.packet));
});
test('summary can resolve real review new-evidence IDs', () => {
  const f = fixture(); f.reports[0].new_evidence.push({ id: 'value-new', kind: '가상', source: 'fixture', locator: null, observed_at: null, summary: '가상', limits: '실험 아님' });
  f.summary.decision_basis[0].basis_refs = ['value-new']; passes(validateSummaryReferences(f.summary, f.reports, f.packet));
});
test('v0.9 adoption references in extensions remain subject to validation', () => {
  const f = fixture(); addConflict(f.summary);
  const ignored = { result_refs: 'wrong type', finding_refs: ['fake'], basis_refs: ['fake'], source_check_refs: ['fake'], nested: { result_ref: 'fake' } };
  f.summary.extensions = clone(ignored); f.summary.decision_basis[0].extensions = clone(ignored);
  f.summary.conflicts[0].positions[0].extensions = clone(ignored); f.reports[0].extensions = clone(ignored);
  fails(()=>validateSummaryReferences(f.summary, f.reports, f.packet),'finding_refs');
});
for (const [name, mutate, path] of [
  ['summary rejects unknown result ID', f => { f.summary.decision_basis[0].result_refs = ['unknown']; }, 'result_refs'],
  ['summary rejects legacy positional alias', f => { f.summary.decision_basis[0].result_refs = ['review_results[0]']; }, 'result_refs'],
  ['summary finding must belong to a linked result', f => { f.summary.decision_basis[0].finding_refs = ['finding-C2']; }, 'finding_refs'],
  ['summary finding cannot omit result linkage', f => { f.summary.decision_basis[0].result_refs = []; }, 'finding_refs'],
  ['summary rejects unknown basis ID', f => { f.summary.decision_basis[0].basis_refs = ['fake']; }, 'basis_refs'],
  ['summary checks conflict position linkage', f => { addConflict(f.summary); f.summary.conflicts[0].positions[0].finding_refs = ['finding-C3']; }, 'finding_refs'],
  ['summary checks unresolved linkage', f => { f.summary.unresolved = [{ issue: '미해결', criterion_ids: ['C1'], result_refs: ['review-C1'], finding_refs: ['finding-C3'], basis_refs: [], blocks_current_decision: false, needed_inputs: [], next_step: '확인' }]; }, 'finding_refs'],
  ['summary checks conflict check references', f => { addConflict(f.summary); f.summary.conflicts[0].next_check.source_check_refs = ['fake']; }, 'source_check_refs'],
  ['summary checks action check references', f => { f.summary.next_actions = [{ owner_role: 'coordinator', criterion_ids: ['C1'], action: '확인', needed_inputs: [], source_check_refs: ['fake'], execution_status: 'proposed' }]; }, 'source_check_refs'],
  ['summary rejects unknown coverage result', f => { f.summary.coverage[0].result_ref = 'fake'; }, 'result_ref'],
  ['summary rejects coverage result from another criterion', f => { f.summary.coverage[0].result_ref = 'review-C2'; }, 'coverage'],
  ['summary rejects stale source context', f => { f.reports[0].context_version = 3; }, 'context_version'],
  ['summary rejects source status mismatch', f => { f.reports[0].criterion_status = '근거 부족'; }, 'coverage'],
  ['summary rejects duplicate result IDs', f => { f.reports.push(clone(f.reports[0])); }, 'assignment_id'],
  ['summary rejects duplicate finding IDs across sources', f => { f.reports[1].findings[0].finding_id = 'finding-C1'; }, 'finding_id'],
  ['summary rejects duplicate check IDs across sources', f => { f.reports[1].next_checks[0].check_id = 'check-C1'; }, 'check_id'],
  ['summary rejects malformed reports list', f => { f.reports = 'bad'; }, 'reports'],
  ['summary rejects null source safely', f => { f.reports[0] = null; }, 'reports'],
  ['summary rejects null finding safely', f => { f.reports[0].findings[0] = null; }, 'findings'],
  ['summary rejects string finding refs safely', f => { f.summary.decision_basis[0].finding_refs = 'finding-C1'; }, 'finding_refs'],
  ['summary rejects malformed check refs safely', f => { addConflict(f.summary); f.summary.conflicts[0].next_check.source_check_refs = {}; }, 'source_check_refs'],
  ['summary rejects null conflict safely', f => { f.summary.conflicts = [null]; }, 'conflicts'],
  ['summary rejects malformed packet safely', f => { f.packet = null; }, 'packet'],
]) test(name, () => { const f = fixture(); mutate(f); fails(() => validateSummaryReferences(f.summary, f.reports, f.packet), path); });
test('all semantic APIs reject malformed roots without throwing', () => {
  const f = fixture();
  for (const bad of [null, [], 3, 'bad']) {
    fails(() => validateClassification(bad, f.packet));
    fails(() => validateReadiness(bad, f.packet, f.plan));
    fails(() => validateReadiness(f.summary, bad, f.plan));
    fails(() => validateReadiness(f.summary, f.packet, bad));
    fails(() => validateSummaryReferences(bad, f.reports, f.packet));
  }
});
