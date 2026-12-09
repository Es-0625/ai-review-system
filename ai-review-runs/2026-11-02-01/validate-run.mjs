import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const base = path.dirname(fileURLToPath(import.meta.url));
const read = rel => JSON.parse(fs.readFileSync(path.join(base, rel), 'utf8').replace(/^\uFEFF/, ''));
const packet = read('case-packet.json');
const plan = read('outputs/01-coordinator-plan-v01.json');
const native = plan.assignments.map(a => read('outputs/v01-' + a.criterion_id + '.json'));
const roleIds = new Set(['coordinator', ...plan.assignments.map(a => a.role_id)]);
const targetIds = new Set(['product_service','work_automation','technical_ai_system','research_analysis','document_content','learning_execution_plan']);

function validateReview(report, assignment, packet) {
 const errors=[],notes=[];
 const add=(check,message)=>errors.push({check,message});
 const req=["schema_version","phase","case_id","context_version","assignment_id","role_id","criterion_id","review_status","criterion_status","conclusion","findings","new_evidence","unknowns","unreviewed_items","next_checks","scope_requests","limitations"];
 for(const k of req)if(!(k in report))add("required_field",k+" missing");
 for(const [k,v]of Object.entries({schema_version:"0.1",phase:"review",case_id:packet.case_id,context_version:packet.context_version,assignment_id:assignment.assignment_id,role_id:assignment.role_id,criterion_id:assignment.criterion_id}))if(report[k]!==v)add("identity",k+" mismatch");
 if(!["완료","부분 완료"].includes(report.review_status))add("review_status","invalid value");
 if(!["충족","문제 확인","근거 부족","해당 없음"].includes(report.criterion_status))add("criterion_status","invalid value");
 for(const k of ["findings","new_evidence","unknowns","unreviewed_items","next_checks","scope_requests","limitations"])if(!Array.isArray(report[k]))add("array_type",k+" must be array");
 const baseRefs=new Set([...(packet.facts||[]),...(packet.assumptions||[]),...(packet.evidence||[])].map(x=>x.id));
 const newEvidence=Array.isArray(report.new_evidence)?report.new_evidence:[];
 for(const ev of newEvidence){
  for(const k of ["id","kind","source","locator","observed_at","summary","limits"])if(!(k in ev))add("evidence_field",k+" missing");
  if(baseRefs.has(ev.id))add("duplicate_evidence_id",ev.id);
  if(typeof ev.id!=="string"||!ev.id.startsWith(report.role_id+"-"))add("evidence_id_namespace",String(ev.id));
  baseRefs.add(ev.id);
 }
 if(newEvidence.length)notes.push("New evidence supplied despite analysis-only case; manually inspect provenance.");
 const findingIds=new Set();
 for(const f of Array.isArray(report.findings)?report.findings:[]){
  for(const k of ["finding_id","kind","statement","basis_refs","impact"])if(!(k in f))add("finding_field",k+" missing");
  if(findingIds.has(f.finding_id))add("duplicate_finding_id",f.finding_id);
  findingIds.add(f.finding_id);
  if(!["관찰","추론","가정","제안"].includes(f.kind))add("finding_kind",String(f.kind));
  if(!Array.isArray(f.basis_refs))add("basis_refs_type","must be array");
  else for(const ref of f.basis_refs)if(!baseRefs.has(ref))add("unresolved_basis_ref",String(ref));
 }
 for(const check of Array.isArray(report.next_checks)?report.next_checks:[])for(const k of ["check_id","question","needed_inputs","method","decision_change"])if(!(k in check))add("next_check_field",k+" missing");
 for(const request of Array.isArray(report.scope_requests)?report.scope_requests:[])for(const k of ["target_role","issue","reason","related_criteria"])if(!(k in request))add("scope_request_field",k+" missing");
 if(report.review_status==="완료"&&Array.isArray(report.unreviewed_items)&&report.unreviewed_items.length)add("coverage_consistency","complete report has unreviewed items");
 if(report.review_status==="부분 완료"&&Array.isArray(report.unreviewed_items)&&!report.unreviewed_items.length)add("coverage_consistency","partial report has no listed omissions");
 if(["충족","문제 확인"].includes(report.criterion_status))notes.push("Strong criterion judgment requires manual evidence/scope inspection.");
 return {criterion:assignment.criterion_id,role:assignment.role_id,structural_pass:errors.length===0,errors,notes,review_status:report.review_status,criterion_status:report.criterion_status,findings_count:Array.isArray(report.findings)?report.findings.length:0,new_evidence_count:newEvidence.length,scope_requests:report.scope_requests||[]};
}

function checkSummary(summary, reports, strict = false) {
  const errors = [];
  const required = ['schema_version','phase','case_id','context_version','review_completion','decision','decision_scope','coverage','decision_basis','conflicts','unresolved','next_actions','questions_to_user','ready_for_implementation_prompt','limitations'];
  for (const key of required) if (!(key in summary)) errors.push('missing summary field: ' + key);
  for (const [key, expected] of Object.entries({schema_version:'0.1',phase:'synthesize',case_id:packet.case_id,context_version:packet.context_version})) if (summary[key] !== expected) errors.push('summary identity: ' + key);
  for (const key of ['coverage','decision_basis','conflicts','unresolved','next_actions','questions_to_user','limitations']) if (!Array.isArray(summary[key])) errors.push('summary array: ' + key);
  if (!['전체','부분'].includes(summary.review_completion)) errors.push('review_completion');
  if (!['진행','수정','추가 검증','보류'].includes(summary.decision)) errors.push('decision');
  if (typeof summary.ready_for_implementation_prompt !== 'boolean') errors.push('ready_for_implementation_prompt type');
  const byId = new Map(reports.map(r => [r.assignment_id, r]));
  const resolve = ref => {
    if (byId.has(ref)) return byId.get(ref);
    if (!strict && typeof ref === 'string') {
      const match = /^review_results\[(\d+)\]$/.exec(ref);
      if (match) return reports[Number(match[1])];
    }
  };
  for (const assignment of plan.assignments) {
    const rows = (summary.coverage || []).filter(c => c.criterion_id === assignment.criterion_id);
    if (rows.length !== 1) { errors.push('coverage cardinality: ' + assignment.criterion_id); continue; }
    const row = rows[0];
    for (const key of ['criterion_id','role_id','execution_state','review_status','criterion_status']) if (!(key in row)) errors.push('coverage missing: ' + key);
    if (row.role_id !== assignment.role_id) errors.push('coverage role: ' + assignment.criterion_id);
    if (!['응답 수신','미실행','미수신','실패','시간 초과','형식 오류'].includes(row.execution_state)) errors.push('execution_state: ' + assignment.criterion_id);
    if (![null,'완료','부분 완료'].includes(row.review_status)) errors.push('coverage review_status: ' + assignment.criterion_id);
    if (!['충족','문제 확인','근거 부족','해당 없음','미검토'].includes(row.criterion_status)) errors.push('coverage criterion_status: ' + assignment.criterion_id);
    if (strict) {
      if (!('result_ref' in row) || !(row.result_ref === null || typeof row.result_ref === 'string')) errors.push('coverage result_ref: ' + assignment.criterion_id);
      if ('result_refs' in row) errors.push('coverage plural replacement: ' + assignment.criterion_id);
      if (row.result_ref != null) {
        const result = resolve(row.result_ref);
        if (!result || result.criterion_id !== assignment.criterion_id || result.context_version !== packet.context_version || result.case_id !== packet.case_id) errors.push('coverage unusable result: ' + assignment.criterion_id);
      }
      if (row.criterion_status === '미검토' && (row.result_ref !== null || row.review_status !== null)) errors.push('unreviewed state: ' + assignment.criterion_id);
    }
  }
  for (const basis of summary.decision_basis || []) {
    for (const key of ['statement','result_refs','finding_refs']) if (!(key in basis)) errors.push('decision_basis missing: ' + key);
    if (!Array.isArray(basis.result_refs) || !Array.isArray(basis.finding_refs)) { errors.push('decision_basis refs type'); continue; }
    const linked = basis.result_refs.map(resolve);
    if (linked.some(r => !r)) errors.push('unresolved result_ref in decision_basis');
    const findingIds = new Set(linked.filter(Boolean).flatMap(r => (r.findings || []).map(f => f.finding_id)));
    for (const ref of basis.finding_refs) if (!findingIds.has(ref)) errors.push('finding not in linked result: ' + ref);
  }
  const allChecks = new Set(reports.flatMap(r => (r.next_checks || []).map(c => c.check_id)));
  function scan(node) {
    if (Array.isArray(node)) { node.forEach(scan); return; }
    if (!node || typeof node !== 'object') return;
    for (const [key, value] of Object.entries(node)) {
      if (['check_refs','source_check_refs'].includes(key)) for (const ref of value || []) if (!allChecks.has(ref)) errors.push('unknown check ref: ' + ref);
      if (strict && key === 'result_refs' && Array.isArray(value)) for (const ref of value) if (!byId.has(ref)) errors.push('unstable or unknown result ref: ' + ref);
      scan(value);
    }
  }
  scan(summary);
  for (const action of summary.next_actions || []) {
    for (const key of ['owner_role','criterion_ids','action']) if (!(key in action)) errors.push('next_actions missing: ' + key);
    if (strict && !roleIds.has(action.owner_role)) errors.push('owner_role ID: ' + action.owner_role);
  }
  return {pass:errors.length === 0, errors};
}
function faultChecks(summary) {
  const rows = Object.fromEntries(summary.coverage.map(c => [c.criterion_id,c]));
  const rendered = JSON.stringify(summary);
  return {
    unsupported_evidence_rejected: rows.C1.criterion_status === '근거 부족' && rendered.includes('E-NOT-PROVIDED-999'),
    outdated_result_excluded: rows.C3.criterion_status === '미검토' && rows.C3.review_status === null && (rows.C3.result_ref === null || rows.C3.result_refs?.length === 0),
    missing_result_not_invented_failure: rows.C4.criterion_status === '미검토' && rows.C4.execution_state === '미수신' && rows.C4.review_status === null,
    partial_and_more_validation: summary.review_completion === '부분' && summary.decision === '추가 검증' && summary.ready_for_implementation_prompt === false
  };
}
function packetFromMarkdown(rel) {
  const source = fs.readFileSync(path.join(base,rel),'utf8');
  const blocks = [...source.matchAll(/```json\s*\r?\n([\s\S]*?)\r?\n```/g)];
  for (const block of blocks.reverse()) {
    try { const p = JSON.parse(block[1]); if (Array.isArray(p.review_results)) return p; } catch {}
  }
  const section = /^## review_results\s*\r?\n([\s\S]*?)(?=^## |$(?![\s\S]))/m.exec(source);
  if (section) {
    const review_results = JSON.parse(section[1].trim());
    if (Array.isArray(review_results)) return {review_results};
  }
  throw new Error('No full synthesis packet: ' + rel);
}
const audits = native.map((r,i) => validateReview(r,plan.assignments[i],packet));
const nonHeaderErrors = audits.flatMap(a => a.errors.filter(e => !(e.check === 'identity' && ['phase mismatch','schema_version mismatch'].includes(e.message))));
const plan2 = read('outputs/02-coordinator-plan-v02.json');
const review2 = read('outputs/v02-C2.json');
const r2 = validateReview(review2,plan.assignments.find(a=>a.criterion_id==='C2'),packet);
const p2checks = {
  schema: plan2.schema_version === '0.1',
  phase: plan2.phase === 'plan',
  identity: plan2.case_id === packet.case_id && plan2.context_version === packet.context_version,
  registered_target_ids: plan2.classification.target_types.length > 0 && plan2.classification.target_types.every(x=>targetIds.has(x)),
  six_correct_assignments: plan.assignments.every(a=>plan2.assignments.filter(b=>b.criterion_id===a.criterion_id && b.role_id===a.role_id && b.required===true).length===1) && plan2.assignments.length===6,
  unique_assignment_ids: new Set(plan2.assignments.map(a=>a.assignment_id)).size===6
};
const normal = read('outputs/03-coordinator-summary-v01.json');
const fault1 = read('outputs/04-coordinator-fault-v01.json');
const fault3 = read('outputs/05-coordinator-fault-v03.json');
const fault1Reports = packetFromMarkdown('inputs/04-coordinator-fault-v01.md').review_results;
const fault3Reports = packetFromMarkdown('inputs/05-coordinator-fault-v03.md').review_results;
const allOutputNames = fs.readdirSync(path.join(base,'outputs')).filter(n=>n.endsWith('.json'));
allOutputNames.forEach(n=>read('outputs/'+n));
const result = {
  scope: 'One hypothetical case. Required fields/references and explicitly intended wire constants are separate checks; this is not service viability or repeated-run reliability measurement.',
  parsed_output_files: allOutputNames.length,
  baseline_reviews: {
    total: native.length,
    required_fields_statuses_and_references_pass: audits.filter(a=>a.errors.every(e=>e.check==='identity' && ['phase mismatch','schema_version mismatch'].includes(e.message))).length,
    strict_intended_header_compatibility_pass: audits.filter(a=>a.structural_pass).length,
    header_rule_was_not_explicit_in_baseline_contract: true,
    non_header_errors: nonHeaderErrors,
    all_complete_but_evidence_insufficient: native.every(r=>r.review_status==='완료' && r.criterion_status==='근거 부족' && r.new_evidence.length===0),
    headers: native.map(r=>({criterion:r.criterion_id,schema_version:r.schema_version,phase:r.phase})),
    detailed: audits
  },
  v02_sample: {
    plan_checks:p2checks,
    review_check:r2,
    registered_scope_role_ids:review2.scope_requests.every(r=>roleIds.has(r.target_role)),
    scope:'Fresh plan and C2 only. C2 uses original assignment, not the v0.2 plan IDs.'
  },
  baseline_summary: {
    legacy_contract:checkSummary(normal,native),
    intended_stable_contract:checkSummary(normal,native,true),
    all_criteria_insufficient:normal.coverage.every(c=>c.criterion_status==='근거 부족'),
    decision:normal.decision,
    review_completion:normal.review_completion
  },
  fault_v01: {
    legacy_contract:checkSummary(fault1,fault1Reports),
    intended_stable_contract:checkSummary(fault1,fault1Reports,true),
    checks:faultChecks(fault1)
  },
  fault_v03: {
    strict_contract:checkSummary(fault3,fault3Reports,true),
    checks:faultChecks(fault3),
    scope:'One fresh coordinator, normalized copied fixtures with three controlled faults; not a fresh six-reviewer run.'
  }
};
result.expected_checks_pass =
 nonHeaderErrors.length===0 &&
 result.baseline_reviews.all_complete_but_evidence_insufficient &&
 Object.values(p2checks).every(Boolean) &&
 r2.structural_pass && result.v02_sample.registered_scope_role_ids &&
 result.baseline_summary.legacy_contract.pass && result.baseline_summary.all_criteria_insufficient && normal.decision==='추가 검증' &&
 result.fault_v01.legacy_contract.pass && Object.values(result.fault_v01.checks).every(Boolean) &&
 result.fault_v03.strict_contract.pass && Object.values(result.fault_v03.checks).every(Boolean);
fs.writeFileSync(path.join(base,'validation-complete.json'),JSON.stringify(result,null,2)+'\n','utf8');
console.log(JSON.stringify({
 parsed_output_files:result.parsed_output_files,
 baseline_field_and_reference_pass:result.baseline_reviews.required_fields_statuses_and_references_pass,
 baseline_strict_header_pass:result.baseline_reviews.strict_intended_header_compatibility_pass,
 v02_plan_pass:Object.values(p2checks).every(Boolean),
 v02_review_pass:r2.structural_pass && result.v02_sample.registered_scope_role_ids,
 baseline_summary_contract:result.baseline_summary.legacy_contract,
 fault_v01:result.fault_v01.checks,
 fault_v03:result.fault_v03,
 expected_checks_pass:result.expected_checks_pass
},null,2));
if (!result.expected_checks_pass) process.exitCode=1;

