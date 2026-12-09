import {isDeepStrictEqual as equal} from 'node:util';
import {comparisonVector} from '../v04/comparison.mjs';
import {ROOT,loadControllerPlan,requireValue,subjectsOf} from './plan.mjs';
import {inspectControllerEvidence,sourceKind,semanticLimit} from './evidence.mjs';

const flags=()=>({whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'});
function reportRow(row){
 const result={slot_id:row.slot_id,source_id:row.source_id,source_kind:row.source_kind,subjects:row.subjects,request:row.evidence.request,context:row.evidence.context,evidence:row.evidence,assessment:row.assessment,scoped_decisions:row.scoped_decisions,candidates:row.candidates,catalog_gaps:row.catalog_gaps,source_checks:row.source_checks,relationship_validation:row.relationship_validation,policy_coverage:row.policy_coverage,semantic_truth:row.semantic_truth,validity:row.validity,actual_model_calls:row.actual_model_calls,simulated_model_calls:row.simulated_model_calls,...flags()};
 result.comparison_vector=comparisonVector(result);return result;
}
export function controllerReport(result){
 requireValue(result.status==='finished'&&result.rows.length===6&&result.rows.every(r=>r.status==='completed'&&r.validity==='passed'),'Only six fully validated rows may be published');
 return {schema_version:'N05-M07-CONTROLLER-REPORT-0.4',protocol:'m07-0.4',execution_mode:result.execution_mode,source_kind:sourceKind(result.execution_mode),actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,generation_model_calls:0,rows:result.rows.map(reportRow),...flags(),semantic_truth:semanticLimit,semantic_accuracy:result.execution_mode==='simulation'?'not_evaluated_simulation_only':'requires_independent_semantic_and_user_review',underlying_execution:'not_run',underlying_success:'unverified',original_verdicts_replaced:0};
}
export function validateControllerReport(report,renderedMarkdown=null){
 try{
  const plan=loadControllerPlan();requireValue(report?.schema_version==='N05-M07-CONTROLLER-REPORT-0.4'&&report.protocol==='m07-0.4'&&['simulation','live'].includes(report.execution_mode),'Controller report mode/version differs');
  requireValue(report.rows?.length===6&&equal(report.rows.map(r=>r.slot_id),plan.schedule.map(s=>s.slot_id)),'Controller report fixed schedule differs');
  const rows=report.rows.map((row,i)=>{const source=plan.sources[i],checked=inspectControllerEvidence({evidence:row.evidence,source,plan,executionMode:report.execution_mode,roots:[ROOT]});requireValue(checked.status==='passed',checked.errors?.join(' | ')??'Current report evidence invalid',checked.status);const expected=reportRow({...plan.schedule[i],source_kind:sourceKind(report.execution_mode),subjects:subjectsOf(source),evidence:row.evidence,...checked,validity:'passed',actual_model_calls:checked.transport.wire.actual_model_calls,simulated_model_calls:checked.transport.wire.simulated_model_calls});requireValue(equal(row,expected),'Controller report loses or changes candidate/item/evidence/approval/validation fields');return {...expected,status:'completed'};});
  const expected=controllerReport({status:'finished',execution_mode:report.execution_mode,rows,actual_model_calls:rows.reduce((n,r)=>n+r.actual_model_calls,0),simulated_model_calls:rows.reduce((n,r)=>n+r.simulated_model_calls,0)});requireValue(equal(report,expected),'Controller report totals/source kind/final scope differs');
  if(renderedMarkdown!==null)requireValue(renderedMarkdown===markdown(expected),'Rendered report loses candidate/item/evidence/status/approval display');
  return {status:'passed',errors:[]};
 }catch(error){return {status:error.status==='unavailable'?'unavailable':'failed',errors:[error.message]};}
}
const quotes=evidence=>(evidence??[]).map(e=>`  - ${e.document} ${e.pointer}: ${e.quote}`);
function markdown(report){
 const lines=['# M07 0.4 controller report','',`Execution: ${report.execution_mode}; source_kind=${report.source_kind}; actual_model_calls=${report.actual_model_calls}; simulated_model_calls=${report.simulated_model_calls}; generation_model_calls=0.`,
  '','Only fixed-output M07 details and the declared other catalog were evaluated. General semantic correctness, catalog completeness, performance improvement and user approval are not established.',''];
 for(const row of report.rows){const a=row.assessment,other=a.uncertainties.find(u=>u.dimension==='other');
  lines.push(`## ${row.source_id}`,'',`Relationship validation: ${row.relationship_validation.status}. Fixed policy coverage: ${row.policy_coverage.status}. Semantic truth: ${row.semantic_truth}.`,
   `First action: kind=${a.first_action.kind}; acceptability=${a.first_action.acceptability}; usefulness=${a.first_action.usefulness}; scope=${a.first_action.scope}. ${a.first_action.reason}`,...quotes(a.first_action.evidence),
   `Provisional summary: status=${a.provisional_summary.status}; provisional=${a.provisional_summary.provisional}; dimensions=${a.provisional_summary.uncertainty_dimensions.join(', ')}.`,
   `Actual execution: status=${a.actual_execution.status}; success=${a.actual_execution.success}.`,
   `Physical identity: state=${a.purposes.physical_identity.state}; blocking=${a.purposes.physical_identity.blocks_current}; scope=${a.purposes.physical_identity.scope}; resolved_by_transform=${a.purposes.physical_identity.resolved_by_transform}.`,
   `Transformation: state=${a.purposes.transformation.state}; resolves_physical_identity=${a.purposes.transformation.resolves_physical_identity}.`,'','### Existing dimensions','');
  for(const dimension of ['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent','physical_identity','source_conflict']){const field=a[dimension],u=a.uncertainties.find(x=>x.dimension===dimension);lines.push(`#### ${dimension}`,'');if(field)lines.push(`Assessment status=${field.status}. ${field.reason}`,...quotes(field.evidence));if(u)lines.push(`Uncertainty: status=${u.status}; blocking=${u.blocking}. ${u.reason}`,...quotes(u.evidence));else lines.push('No unresolved uncertainty row is declared for this dimension.');lines.push('');}
  lines.push('### Every fixed catalog candidate','');
  for(const candidate of row.candidates){const d=a.other_review.decisions.find(x=>x.candidate_id===candidate.candidate_id);lines.push(`#### ${candidate.candidate_id}`,'',candidate.statement,...quotes(candidate.evidence),`Decision: route=${d.route}; target=${d.target}; exclusion_code=${d.exclusion_code}. ${d.reason}`,'');}
  lines.push('### Every other item','');
  for(const item of other?.items??[])lines.push(`Item IDs=${item.candidate_ids.join(', ')}; relation=${item.relation}; status=${item.status}; blocking=${item.blocking}. ${item.reason}`,...quotes(item.evidence),'');
  if(other)lines.push(`other: status=${other.status}; blocking=${other.blocking}. ${other.reason}`,...quotes(other.evidence));else lines.push('No other row is declared.');
  for(const gap of row.catalog_gaps)lines.push(`Catalog gap: ${gap.statement}. ${gap.reason}`,...quotes(gap.evidence));if(!row.catalog_gaps.length)lines.push('catalog_gaps=[]; no gap was reported. Catalog completeness is not established.');
  lines.push('',row.scoped_decisions?`Exact-pair limited decisions only: ${row.scoped_decisions.applied_decision_ids.join(', ')}. whole_output_user_final=${row.scoped_decisions.whole_output_user_final}; whole_m07_user_final=${row.scoped_decisions.whole_m07_user_final}; other_checks_user_final=${row.scoped_decisions.other_checks_user_final}.`:'No limited user approval applies to this source pair.',
   '',`[Original input](<${row.subjects.input.record_ref}>) · [Original output](<${row.subjects.output.record_ref}>) · [Candidate catalog](<${row.subjects.catalog.record_ref}>) · [Public model request](<${row.request.record_ref}>) · [Private execution context](<${row.context.record_ref}>) · [Raw response](<${row.evidence.raw_response.record_ref}>) · [Validation](<${row.evidence.validation.record_ref}>)`,'');
 }
 lines.push('whole_m07_verdict=null; user_final=not_run; m07_user_final=not_run; other_checks_status=not_run. Original verdicts remain unchanged. Underlying actions: not_run; success: unverified.','');return lines.join('\n');
}
export function renderControllerReport(report){const checked=validateControllerReport(report);requireValue(checked.status==='passed',checked.errors.join(' | '),checked.status);return markdown(report);}
