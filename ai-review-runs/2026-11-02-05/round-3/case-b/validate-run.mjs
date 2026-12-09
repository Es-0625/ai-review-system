import fs from 'node:fs';
import {protocol,validateAssignment,validateTimeCalculation} from '../protocol-checks.mjs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
const base=path.dirname(fileURLToPath(import.meta.url));
const read=rel=>JSON.parse(fs.readFileSync(path.join(base,rel),'utf8').replace(/^\uFEFF/,''));
const config=read('run-config.json');
const packet=config.packet;
const plan=read('outputs/01-plan.json');
const roleIds=new Set(['coordinator',...config.roles.map(r=>r.role_id)]);
const stage=process.argv[2]||'all';
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x && typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const same=(a,b)=>canonical(a)===canonical(b);
const hash=rel=>crypto.createHash('sha256').update(fs.readFileSync(path.join(base,rel))).digest('hex');
const embeddedPayload=rel=>{
 const source=fs.readFileSync(path.join(base,rel),'utf8');
 const blocks=[...source.matchAll(/```json\s*\r?\n([\s\S]*?)\r?\n```/g)];
 if(!blocks.length)throw new Error('Missing input payload: '+rel);
 return JSON.parse(blocks.at(-1)[1]);
};
const requireFields=(obj,keys,label,errors)=>{for(const k of keys)if(!obj||!(k in obj))errors.push(label+': missing '+k);};
function checkPlan(p) {
 const errors=[],targets=new Set(config.target_catalog.map(t=>t.id));
 requireFields(p,['schema_version','phase','case_id','context_version','plan_status','classification','assignments','not_assigned','missing_information','questions_to_user'],'plan',errors);
 for(const [k,v]of Object.entries({schema_version:'0.1',phase:'plan',case_id:packet.case_id,context_version:packet.context_version}))if(p[k]!==v)errors.push('plan '+k+' mismatch');
 if(!['배정 가능','입력 확인 필요'].includes(p.plan_status))errors.push('plan_status');
 requireFields(p.classification,['target_types','stage','decision_scope'],'classification',errors);
 const ts=p.classification?.target_types;
 if(!Array.isArray(ts)||!ts.length||ts.some(t=>!targets.has(t)))errors.push('unregistered target_types');
 if(Array.isArray(ts)&&new Set(ts).size!==ts.length)errors.push('duplicate target_type');
 for(const k of ['assignments','not_assigned','missing_information','questions_to_user'])if(!Array.isArray(p[k]))errors.push('plan array '+k);
 const assignments=Array.isArray(p.assignments)?p.assignments:[];
 if(new Set(assignments.map(a=>a.assignment_id)).size!==assignments.length)errors.push('duplicate assignment_id');
 for(const a of assignments) {
  errors.push(...validateAssignment(a).errors);
  if(!config.roles.some(r=>r.role_id===a.role_id&&r.criterion_id===a.criterion_id))errors.push('unregistered role/criterion pair');
 }
 const allSix=config.roles.every(r=>assignments.filter(a=>a.criterion_id===r.criterion_id&&a.role_id===r.role_id&&a.required===true).length===1)&&assignments.length===6;
 if(allSix&&p.not_assigned?.length)errors.push('selected all six but not_assigned nonempty');
 return {pass:errors.length===0,errors,all_six_required:allSix,target_types:ts};
}

function validateReview(report, assignment, packet) {
 const errors=[],notes=[];
 const add=(check,message)=>errors.push({check,message});
 if(protocol.time_calculation.required_for_review_criteria.includes(report.criterion_id)||('time_calculation' in report))for(const message of validateTimeCalculation(report.time_calculation,packet).errors)add('v04_time_calculation',message);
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
  errors.push(...validateTimeCalculation(summary.time_calculation,packet).errors);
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
function emit(result) {
 result.stage=stage;
 result.prompt_revision='0.4';
 result.output_schema_version='0.1';
 result.protocol_source='../protocol-v04.json';
 if(stage!=='plan') {result.time_checks=Object.fromEntries(['C2','C6'].map(id=>[id,validateTimeCalculation(read('outputs/02-'+id+'.json').time_calculation,packet)]));if(stage==='all')result.time_checks.synthesize=validateTimeCalculation(read('outputs/03-synthesize.json').time_calculation,packet);}
 fs.writeFileSync(path.join(base,'validation-'+stage+'.json'),JSON.stringify(result,null,2)+'\n','utf8');
 console.log(JSON.stringify(result,null,2));
 if(!result.pass)process.exitCode=1;
}
const planAudit=checkPlan(plan);
const planInput=read('payloads/01-plan.json');
if(!same(planInput,embeddedPayload('inputs/01-plan.md'))||!same(planInput.case_packet,packet)){
 planAudit.errors.push('plan input/payload/case mismatch');planAudit.pass=false;
}
if(stage==='plan') {
 emit({pass:planAudit.pass&&planAudit.all_six_required,plan:planAudit});
} else {
 const reports=config.roles.map(r=>read('outputs/02-'+r.criterion_id+'.json'));
 const audits=reports.map(r=>{
  const assignment=plan.assignments.find(a=>a.criterion_id===r.criterion_id);
  if(!assignment)return {criterion:r.criterion_id,structural_pass:false,errors:[{check:'assignment',message:'missing plan assignment'}]};
  const a=validateReview(r,assignment,packet);
  for(const request of r.scope_requests||[]) {
   if(!roleIds.has(request.target_role))a.errors.push({check:'scope_target_role',message:String(request.target_role)});
   if(!Array.isArray(request.related_criteria)||request.related_criteria.some(id=>!config.criteria.some(c=>c.criterion_id===id)))a.errors.push({check:'scope_criteria',message:'unknown criterion'});
  }
  if(typeof r.conclusion!=='string'||!r.conclusion.length)a.errors.push({check:'conclusion',message:'nonempty string required'});
  a.structural_pass=a.errors.length===0;
  return a;
 });
 const reviewHandoffs=config.roles.map(role=>{
  const p=read('payloads/02-'+role.criterion_id+'.json');
  const a=plan.assignments.find(x=>x.criterion_id===role.criterion_id);
  return {criterion:role.criterion_id,case_packet_unchanged:same(p.case_packet,packet),assignment_unchanged:same(p.assignment,a),actual_input_matches_payload:same(p,embeddedPayload('inputs/02-'+role.criterion_id+'.md'))};
 });
 const allFindingIds=reports.flatMap(r=>(r.findings||[]).map(f=>f.finding_id));
 const reviewChecks={
  all_six_valid:audits.length===6&&audits.every(a=>a.structural_pass),
  copied_case_and_assignments:reviewHandoffs.every(h=>h.case_packet_unchanged&&h.assignment_unchanged&&h.actual_input_matches_payload),
  globally_unique_finding_ids:new Set(allFindingIds).size===allFindingIds.length,
  no_new_evidence:reports.every(r=>Array.isArray(r.new_evidence)&&r.new_evidence.length===0),
  all_questions_complete:reports.every(r=>r.review_status==='완료'&&r.unreviewed_items.length===0)
 };
 const compactAudits=audits.map(({scope_requests,...a})=>({...a,scope_target_roles:(scope_requests||[]).map(r=>r.target_role)}));
 if(stage==='reviews') {
  emit({pass:planAudit.pass&&planAudit.all_six_required&&Object.values(reviewChecks).every(Boolean),plan:planAudit,reviews:compactAudits,review_checks:reviewChecks,handoffs:reviewHandoffs});
 } else {
  const summary=read('outputs/03-synthesize.json');
  const p=read('payloads/03-synthesize.json');
  const summaryAudit=checkSummary(summary,reports,true);
  const ledger=read('handoff-ledger.json');
  const unchanged=ledger.files.map(f=>({path:f.path,sha256_unchanged:hash(f.path)===f.sha256}));
  const matchingReports=p.review_results.length===reports.length&&reports.every(r=>p.review_results.filter(x=>x.assignment_id===r.assignment_id&&same(x,r)).length===1);
  const executionMatch=plan.assignments.every(a=>p.execution_records.filter(e=>e.assignment_id===a.assignment_id&&e.context_version===packet.context_version&&e.state==='응답 수신').length===1);
  const lineage={
   plan_unchanged:same(p.review_plan,plan),
   actual_summary_input_matches_payload:same(p,embeddedPayload('inputs/03-synthesize.md')),
   case_packet_unchanged:same(p.case_packet,packet),
   all_original_reports_unchanged:matchingReports,
   received_execution_records_match:executionMatch,
   original_output_file_hashes_unchanged:unchanged.every(f=>f.sha256_unchanged)
  };
  const summaryChecks={
   all_six_covered:summary.coverage.length===6&&plan.assignments.every(a=>summary.coverage.filter(row=>row.criterion_id===a.criterion_id&&row.role_id===a.role_id).length===1),
   all_coverage_received_complete:summary.coverage.every(row=>row.execution_state==='응답 수신'&&row.review_status==='완료'),
   complete_report_coverage:summary.review_completion==='전체'
  };
  const outputNames=fs.readdirSync(path.join(base,'outputs')).filter(n=>n.endsWith('.json'));
  outputNames.forEach(n=>read('outputs/'+n));
  emit({pass:planAudit.pass&&planAudit.all_six_required&&Object.values(reviewChecks).every(Boolean)&&summaryAudit.pass&&Object.values(lineage).every(Boolean)&&Object.values(summaryChecks).every(Boolean),
   parsed_output_files:outputNames.length,
   plan:planAudit,reviews:compactAudits,review_checks:reviewChecks,summary:summaryAudit,summary_checks:summaryChecks,handoffs:reviewHandoffs,lineage,hash_checks:unchanged,
   decision:{review_completion:summary.review_completion,decision:summary.decision,ready_for_implementation_prompt:summary.ready_for_implementation_prompt},
   note:'Synthetic evidence case, untouched current outputs. This pass also checks v0.4 assignment fields and time arithmetic against the shared protocol. It does not establish whether the substantive decision matches the predeclared oracle. Decision quality and synthetic-scope preservation require separate review.'});
 }
}



