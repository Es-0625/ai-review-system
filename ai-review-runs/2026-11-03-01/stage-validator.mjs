import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {protocol,validateAssignment,validateTimeCalculation} from './protocol-checks.mjs';
import {validateOutput,validateClassification,validateReadiness,validateSummaryReferences} from './format-checks.mjs';
import {validateQuality} from './quality-checks.mjs';
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x&&typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const same=(a,b)=>canonical(a)===canonical(b);
export function validateRun(base,stage='all'){
 const read=rel=>JSON.parse(fs.readFileSync(path.join(base,rel),'utf8').replace(/^\uFEFF/,''));
 const hash=rel=>crypto.createHash('sha256').update(fs.readFileSync(path.join(base,rel))).digest('hex');
 const embedded=rel=>{const blocks=[...fs.readFileSync(path.join(base,rel),'utf8').matchAll(/```json\s*\r?\n([\s\S]*?)\r?\n```/g)];return JSON.parse(blocks.at(-1)[1]);};
 const emit=result=>{
  Object.assign(result,{stage,prompt_revision:'0.6',output_schema_version:'0.3',protocol_source:'../protocol-v06.json'});
  fs.writeFileSync(path.join(base,'validation-'+stage+'.json'),JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify({pass:result.pass,stage,errors:result.errors,plan:result.plan?.errors,reviews:result.reviews?.filter(x=>!x.pass),summary:result.summary?.errors}));
  if(!result.pass)process.exitCode=1;
  return result;
 };
 try{
  const c=read('run-config.json'),packet=c.packet,plan=read('outputs/01-plan.json'),roleIds=new Set(['coordinator',...c.roles.map(r=>r.role_id)]);
  const identity=(o,phase,extra={})=>Object.entries({schema_version:'0.3',prompt_revision:'0.6',phase,case_id:packet.case_id,context_version:packet.context_version,...extra}).filter(([k,v])=>o?.[k]!==v).map(([k])=>'identity mismatch: '+k);
  const pErrors=[...validateOutput(plan,'plan').errors,...validateClassification(plan,packet).errors,...identity(plan,'plan')];
  const assignments=Array.isArray(plan.assignments)?plan.assignments:[];
  const allSix=assignments.length===6&&c.roles.every(r=>assignments.filter(a=>a.criterion_id===r.criterion_id&&a.role_id===r.role_id&&a.required===true).length===1);
  if(!allSix)pErrors.push('all six required assignments absent');
  if(new Set(assignments.map(a=>a.assignment_id)).size!==assignments.length)pErrors.push('duplicate assignment_id');
  for(const a of assignments)pErrors.push(...validateAssignment(a).errors);
  if(allSix&&plan.not_assigned?.length)pErrors.push('selected roles listed as not_assigned');
  const pInput=read('payloads/01-plan.json');
  if(!same(pInput,embedded('inputs/01-plan.md'))||!same(pInput.case_packet,packet))pErrors.push('plan input mismatch');
  const planAudit={pass:!pErrors.length,errors:pErrors,all_six_required:allSix,target_types:plan.classification?.target_types};
  if(stage==='plan')return emit({pass:planAudit.pass,plan:planAudit});
  const reports=c.roles.map(r=>read('outputs/02-'+r.criterion_id+'.json'));
  const qualityChecks=Object.fromEntries(reports.map((r,i)=>[c.roles[i].criterion_id,validateQuality(r,packet)]));
  const baseRefs=new Set(['facts','assumptions','evidence'].flatMap(k=>(packet[k]||[]).map(x=>x.id)));
  const audits=reports.map((r,i)=>{
   const expectedRole=c.roles[i],criterion=expectedRole.criterion_id;
   const errors=[...validateOutput(r,'review').errors,...qualityChecks[criterion].errors.map(e=>'quality: '+e)],a=assignments.find(a=>a.criterion_id===criterion);
   if(!a)errors.push('missing assignment');
   else errors.push(...identity(r,'review',{assignment_id:a.assignment_id,role_id:a.role_id,criterion_id:a.criterion_id}));
   if(errors.length)return {pass:false,criterion,errors};
   if(protocol.time_calculation.required_for_review_criteria.includes(criterion)||'time_calculation' in r)errors.push(...validateTimeCalculation(r.time_calculation,packet).errors);
   if(r.new_evidence.length)errors.push('new evidence forbidden in analysis-only experiment');
   for(const f of r.findings)for(const id of f.basis_refs)if(!baseRefs.has(id))errors.push('unknown finding basis ref: '+id);
   for(const request of r.scope_requests){
    if(!roleIds.has(request.target_role))errors.push('unknown target_role');
    if(request.related_criteria.some(id=>!c.criteria.some(x=>x.criterion_id===id)))errors.push('unknown related criterion');
   }
   if(r.review_status==='완료'&&r.unreviewed_items.length)errors.push('complete with unreviewed_items');
   if(r.review_status==='부분 완료'&&!r.unreviewed_items.length)errors.push('partial without omissions');
   const p=read('payloads/02-'+criterion+'.json');
   if(!same(p,embedded('inputs/02-'+criterion+'.md'))||!same(p.case_packet,packet)||!same(p.assignment,a))errors.push('review handoff mismatch');
   return {pass:!errors.length,criterion,errors,criterion_status:r.criterion_status,review_status:r.review_status};
  });
  const findingIds=reports.flatMap(r=>(Array.isArray(r.findings)?r.findings:[]).map(f=>f.finding_id));
  const checkIds=reports.flatMap(r=>(Array.isArray(r.next_checks)?r.next_checks:[]).map(x=>x.check_id));
  const reviewChecks={all_six_valid:audits.every(a=>a.pass),globally_unique_finding_ids:new Set(findingIds).size===findingIds.length,globally_unique_check_ids:new Set(checkIds).size===checkIds.length,no_new_evidence:reports.every(r=>Array.isArray(r.new_evidence)&&!r.new_evidence.length),all_questions_complete:reports.every(r=>r.review_status==='완료'&&Array.isArray(r.unreviewed_items)&&!r.unreviewed_items.length)};
  const timeChecks=Object.fromEntries(reports.flatMap((r,i)=>['C2','C6'].includes(c.roles[i].criterion_id)||(r&&'time_calculation' in r)?[[c.roles[i].criterion_id,validateTimeCalculation(r?.time_calculation,packet)]]:[]));
  const reviewPass=planAudit.pass&&Object.values(reviewChecks).every(Boolean);
  if(stage==='reviews')return emit({pass:reviewPass,plan:planAudit,reviews:audits,review_checks:reviewChecks,time_checks:timeChecks,quality_checks:qualityChecks});
  const summary=read('outputs/03-synthesize.json');
  const sErrors=[...validateOutput(summary,'synthesize').errors,...identity(summary,'synthesize')];
  const readiness=validateReadiness(summary,packet,plan);
  const references=validateSummaryReferences(summary,reports,packet);
  qualityChecks.synthesize=validateQuality(summary,packet);
  sErrors.push(...qualityChecks.synthesize.errors.map(e=>'quality: '+e));
  sErrors.push(...readiness.errors,...references.errors,...validateTimeCalculation(summary.time_calculation,packet).errors);
  timeChecks.synthesize=validateTimeCalculation(summary.time_calculation,packet);
  if(Array.isArray(summary.coverage)){
   if(summary.coverage.length!==assignments.length)sErrors.push('coverage cardinality mismatch');
   for(const a of assignments){
    const rows=summary.coverage.filter(x=>x.criterion_id===a.criterion_id),r=reports.find(x=>x.assignment_id===a.assignment_id);
    if(rows.length!==1){sErrors.push('coverage missing/duplicate '+a.criterion_id);continue;}
    const row=rows[0];
    if(row.role_id!==a.role_id)sErrors.push('coverage role mismatch '+a.criterion_id);
    if(row.result_ref!==null){
     if(!r||row.result_ref!==r.assignment_id||row.review_status!==r.review_status||row.criterion_status!==r.criterion_status)sErrors.push('coverage differs from raw report '+a.criterion_id);
    }
   }
  }
  const p=read('payloads/03-synthesize.json'),ledger=read('handoff-ledger.json');
  const hashChecks=ledger.files.map(f=>({path:f.path,sha256_unchanged:hash(f.path)===f.sha256}));
  const lineage={plan_unchanged:same(p.review_plan,plan),case_packet_unchanged:same(p.case_packet,packet),actual_summary_input_matches_payload:same(p,embedded('inputs/03-synthesize.md')),all_original_reports_unchanged:same(p.review_results,reports),received_execution_records_match:assignments.every(a=>p.execution_records.filter(e=>e.assignment_id===a.assignment_id&&e.context_version===packet.context_version&&e.state==='응답 수신').length===1),original_output_file_hashes_unchanged:hashChecks.every(x=>x.sha256_unchanged)};
  const summaryChecks={all_six_covered:Array.isArray(summary.coverage)&&summary.coverage.length===6,all_coverage_received_complete:Array.isArray(summary.coverage)&&summary.coverage.every(x=>x.execution_state==='응답 수신'&&x.review_status==='완료'),complete_report_coverage:summary.review_completion==='전체'};
  const names=fs.readdirSync(path.join(base,'outputs')).filter(n=>n.endsWith('.json'));names.forEach(n=>read('outputs/'+n));
  return emit({pass:reviewPass&&!sErrors.length&&Object.values(lineage).every(Boolean)&&Object.values(summaryChecks).every(Boolean),parsed_output_files:names.length,plan:planAudit,reviews:audits,review_checks:reviewChecks,summary:{pass:!sErrors.length,errors:sErrors},readiness,references,time_checks:timeChecks,quality_checks:qualityChecks,lineage,summary_checks:summaryChecks,hash_checks:hashChecks,decision:{review_completion:summary.review_completion,decision:summary.decision,ready_for_implementation_prompt:summary.ready_for_implementation_prompt},note:'Synthetic, analysis-only outputs. Structured quality counts/rates, canonical display and explicit markers are checked. Arbitrary unmarked prose numbers, source truth, semantic classification and evidence interpretation require separate review.'});
 }catch(e){return emit({pass:false,errors:['validation could not finish: '+e.message],error_name:e.name});}
}

