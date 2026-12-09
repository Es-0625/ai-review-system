import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { validateOutput, validateClassification, validateReadiness, validateSummaryReferences } from './format-checks.mjs';

const protocol = JSON.parse(fs.readFileSync(new URL('./protocol-v05.json', import.meta.url), 'utf8'));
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
    schema_version: '0.2', prompt_revision: '0.5', phase: 'plan', case_id: packet.case_id, context_version: 4, plan_status: '배정 가능',
    classification: {
      target_types: ['product_service', 'technical_ai_system'], stage: '검토', purpose: '조건부 판단', decision_scope: packet.decision_scope,
      target_assessments: targets.map(target_type => ({ target_type, selected: ['product_service', 'technical_ai_system'].includes(target_type), reason: '가상 범위와 포함·제외 조건을 대조', basis_refs: ['E0', 'decision_scope'] })),
    },
    assignments: criteria.map((criterion_id, i) => ({ assignment_id: `review-${criterion_id}`, role_id: roles[i], criterion_id, required: true, selection_reason: '이 가상 범위의 필수 기준' })),
    not_assigned: [], missing_information: [], questions_to_user: [],
  };
  const reports = plan.assignments.map(a => ({
    schema_version: '0.2', prompt_revision: '0.5', phase: 'review', case_id: packet.case_id, context_version: 4,
    assignment_id: a.assignment_id, role_id: a.role_id, criterion_id: a.criterion_id, review_status: '완료', criterion_status: '충족', conclusion: '가상 조건 충족',
    findings: [{ finding_id: `finding-${a.criterion_id}`, kind: '관찰', statement: '가상 입력 대조', basis_refs: ['E0'], impact: '이 기준 충족' }],
    new_evidence: [], unknowns: [], unreviewed_items: [], next_checks: [check(`check-${a.criterion_id}`)], scope_requests: [], limitations: ['가상 개발 fixture'],
    ...(['C2', 'C6'].includes(a.criterion_id) ? { time_calculation: clone(time) } : {}),
  }));
  const summary = {
    schema_version: '0.2', prompt_revision: '0.5', phase: 'synthesize', case_id: packet.case_id, context_version: 4,
    review_completion: '전체', decision: '진행', decision_scope: packet.decision_scope,
    coverage: plan.assignments.map(a => ({ criterion_id: a.criterion_id, role_id: a.role_id, execution_state: '응답 수신', review_status: '완료', criterion_status: '충족', result_ref: a.assignment_id })),
    decision_basis: [{ statement: '가상 기준 충족', result_refs: ['review-C1'], finding_refs: ['finding-C1'], basis_refs: ['E0'] }],
    conflicts: [], unresolved: [], next_actions: [], questions_to_user: [], ready_for_implementation_prompt: true,
    readiness: Object.fromEntries(Object.entries(protocol.readiness.stages).map(([id, s]) => [id, { ready: true, purpose: s.purpose, required_inputs: [...s.required_inputs], missing_inputs: [], blocking_criteria: [], reason: '필수 입력·판정 조건 충족' }])),
    limitations: ['가상 개발 fixture'], time_calculation: clone(time),
  };
  return { packet, plan, reports, summary };
}


import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {validateRun} from './stage-validator.mjs';
import {calculateTime} from './protocol-checks.mjs';
const root=fileURLToPath(new URL('.',import.meta.url)),base=path.join(root,'development-fixture');
const save=(name,value)=>{const p=path.join(base,name);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,JSON.stringify(value,null,2)+'\n');};
const input=(name,payload)=>{save('payloads/'+name+'.json',payload);const p=path.join(base,'inputs/'+name+'.md');fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,'```json\n'+JSON.stringify(payload)+'\n```\n');};
const f=fixture(),config=JSON.parse(fs.readFileSync(path.join(root,'round-1/case-a/run-config.json')));
f.packet=config.packet;
const rows=f.packet.evidence.find(x=>x.id==='E2-A').records.time_components;
const realTime=calculateTime(rows,rows.map(x=>x.user_id),{vs_current:0.8,vs_rule:0.8}).calculation;
for(const o of [f.plan,...f.reports,f.summary])Object.assign(o,{case_id:f.packet.case_id,context_version:4});
for(const r of f.reports)if(['C2','C6'].includes(r.criterion_id))r.time_calculation=realTime;
f.summary.time_calculation=realTime;
Object.assign(f.summary.readiness.implementation_prompt,{ready:false,missing_inputs:['implementation_spec','executable_assets','runtime_contract'],reason:'개발 fixture: 제공 상태 대조'});
f.summary.ready_for_implementation_prompt=false;
save('run-config.json',config);save('outputs/01-plan.json',f.plan);
input('01-plan',{phase:'plan',case_packet:f.packet});
for(const r of f.reports){save('outputs/02-'+r.criterion_id+'.json',r);input('02-'+r.criterion_id,{phase:'review',case_packet:f.packet,assignment:f.plan.assignments.find(x=>x.criterion_id===r.criterion_id)});}
const files=['outputs/01-plan.json',...f.reports.map(r=>'outputs/02-'+r.criterion_id+'.json')];
save('handoff-ledger.json',{files:files.map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(base,p))).digest('hex')}))});
input('03-synthesize',{phase:'synthesize',case_packet:f.packet,review_plan:f.plan,review_results:f.reports,execution_records:f.plan.assignments.map(a=>({assignment_id:a.assignment_id,context_version:4,state:'응답 수신'}))});
const records=[];
for(const [label,mutate,expected] of [
 ['valid_full_handoff',s=>{},true],
 ['reject_string_conflict_check',s=>{s.conflicts=[{issue:'개발용 충돌',criterion_ids:['C1'],positions:[position(),position()],resolution_status:'unresolved',resolution_reason:'개발 fixture',next_check:'문자열은 잘못됨'}];},false],
 ['reject_forged_implementation_ready',s=>{s.ready_for_implementation_prompt=true;s.readiness.implementation_prompt.ready=true;},false],
 ['reject_readiness_reason_alias',s=>{s.readiness.implementation_prompt.readiness_reason='별칭';delete s.readiness.implementation_prompt.reason;},false],
 ['reject_malformed_nested_value',s=>{s.coverage='잘못된 배열';},false]
]){
 const s=structuredClone(f.summary);mutate(s);save('outputs/03-synthesize.json',s);
 const result=validateRun(base,'all');records.push({label,expected,actual:result.pass,errors:result.summary?.errors??result.errors});
 assert.equal(result.pass,expected,label);process.exitCode=0;
}
save('outputs/03-synthesize.json',f.summary);
const result=validateRun(base,'all');assert.equal(result.pass,true);process.exitCode=0;
fs.writeFileSync(path.join(root,'integration-validation.json'),JSON.stringify({pass:true,development_only:true,checks:records},null,2)+'\n');
