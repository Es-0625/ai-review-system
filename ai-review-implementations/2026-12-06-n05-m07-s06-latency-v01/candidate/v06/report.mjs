import {failureDetails,mergeDiagnostics,combineStatus,requirePassed,diagnosticCounts,readSubjectCallEvidence,unknownSubjectCalls} from './diagnostics.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,EvidenceError} from '../src/artifacts.mjs';
import {strictParse,shapeErrors} from '../src/contracts.mjs';
import {validateReview} from '../src/review-validator.mjs';
import {ROOT,PROTOCOL,loadAssets,loadSubject,readJSON} from './contracts.mjs';
import {inspectCatalog} from './catalog.mjs';
import {validateAssessment} from './validator.mjs';
import {inspectPolicyCoverage} from './coverage.mjs';
import {buildModelRequest} from './model-request.mjs';

const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
const semanticLimit='not_established_by_automatic_checks';
const subjectsOf=s=>({input:s.inputRef,output:s.outputRef,catalog:s.catalogRef,expected:s.expectedRef});
const finalFlags=()=>({whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'});
const refsOf=({requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef=null})=>({request:requestRef,context:contextRef,raw_response:rawRef,validation:validationRef,subject_call_evidence:subjectCallEvidenceRef});
const callsOf=handoff=>({validation_model_calls:0,subject_actual_model_calls:handoff.subject_actual_model_calls??null,subject_call_status:handoff.subject_call_status??'unknown'});

/** Execution-owned private context is stored separately from the model body. */
export function createExecutionContext(sourceId,requestRef){
 const subject=loadSubject(sourceId);
 return {schema_version:PROTOCOL.request,record_kind:'execution_owned_local_context',protocol:{...PROTOCOL},source_id:sourceId,source_kind:'authored_synthetic_answer',subjects:subjectsOf(subject),assets:loadAssets(),request:requestRef,actual_model_calls:0};
}

function inspectRequest({requestRef,contextRef}){
 if(!requestRef||!contextRef)throw new EvidenceError('Required request/execution context is absent','unavailable');
 const context=readJSON(contextRef);
 try{
 const subject=loadSubject(context.source_id),request=readJSON(requestRef);
 requireValue(equal(context,createExecutionContext(context.source_id,requestRef)),'Execution context differs from pinned subject, private expectation, assets or request');
 requireValue(equal(request,buildModelRequest(subject)),'Saved model request differs from canonical source-only body and consumed prompt bytes');
 const {input,output,catalog}=inspectCatalog(subject),inputBytes=readArtifact(subject.inputRef,{roots:[ROOT]}),outputBytes=readArtifact(subject.outputRef,{roots:[ROOT]});
 const structural=validateReview({input,inputBytes,outputBytes,semanticCheck:{status:'passed',reason:'Local structural inspection only; no semantic approval is adopted. Relationship and fixed policy checks follow separately.',evidence_refs:[]}});
 const bad=structural.rows.filter(row=>row.required&&row.status!=='passed');
 if(bad.length)throw new EvidenceError('Saved source structural/binding check failed: '+bad.map(r=>r.check_id+': '+r.reason).join(' | '),bad.some(r=>r.status==='failed')?'failed':'unavailable');
 return {request,context,...subject,input,output,catalog,source_checks:structural.rows};
 }catch(error){error.source_id??=context.source_id;throw error;}
}

/** A diagnostic exists even when parsing, dependencies or validators fail.
 * Only a fully passed result exposes an adopted, normalized assessment. */
export function evaluateLocalEvidence({requestRef=null,contextRef=null,rawRef=null,subjectCallEvidenceRef=null,validationEnabled=true}={}){
 let inspected=null,raw=null,relationship={status:'unavailable',errors:['Relationship validation has not run']},coverage={status:'unavailable',errors:['Fixed policy coverage has not run'],unresolved_candidate_ids:[],catalog_gaps:[],semantic_truth:semanticLimit},catalogGaps=[],status='failed',errors=[],diagnostics=[];
 let accounting=unknownSubjectCalls();
 try{
  if(!rawRef)throw new EvidenceError('Required raw authored answer is absent','unavailable');
  accounting=readSubjectCallEvidence(subjectCallEvidenceRef,rawRef);
  try{raw=strictParse(readArtifact(rawRef,{roots:[ROOT]}));}catch(error){if(error instanceof EvidenceError)throw error;throw new EvidenceError('Invalid raw authored JSON: '+error.message);}
  if(Array.isArray(raw.other_review?.catalog_gaps))catalogGaps=structuredClone(raw.other_review.catalog_gaps);
  inspected=inspectRequest({requestRef,contextRef});
  if(!validationEnabled)throw new EvidenceError('Required local validator is unavailable; raw answer retained without adoption','unavailable');
  coverage=inspectPolicyCoverage({...inspected,assessment:raw});
  relationship=validateAssessment({...inspected,assessment:raw});
  status=[relationship.status,coverage.status].includes('failed')?'failed':[relationship.status,coverage.status].every(x=>x==='passed')?'passed':'unavailable';
  errors=[...relationship.errors,...coverage.errors];
 }catch(error){const failure=failureDetails(error,{sourceId:inspected?.source_id});status=combineStatus([relationship.status,coverage.status,failure.status]);errors=[...new Set([...errors,...(relationship.status==='failed'?relationship.errors:[]),...(coverage.status==='failed'?coverage.errors:[]),...failure.errors])];diagnostics=mergeDiagnostics(coverage.diagnostics,failure.diagnostics);if(relationship.status==='unavailable')relationship={status:failure.status,errors:failure.errors};coverage={...coverage,catalog_gaps:catalogGaps};}
 return {schema_version:PROTOCOL.validation,validator_version:PROTOCOL.validator,request:requestRef,context:contextRef,raw_response:rawRef,subjects:inspected?subjectsOf(inspected):null,status,errors,
  assessment:status==='passed'?relationship.assessment:null,scoped_decisions:status==='passed'?relationship.scoped_decisions:null,
  diagnostics:mergeDiagnostics(coverage.diagnostics,diagnostics),...diagnosticCounts(mergeDiagnostics(coverage.diagnostics,diagnostics)),subject_call_evidence:subjectCallEvidenceRef,...accounting,source_checks:inspected?.source_checks??[],relationship_validation:{status:relationship.status,errors:relationship.errors},policy_coverage:coverage,catalog_gaps:catalogGaps,semantic_truth:relationship.semantic_truth??semanticLimit,actual_model_calls:0};
}

/** Publication rereads exact bytes and reruns both gates. A stored 'passed'
 * label or matching file hash never substitutes for current validation. */
export function inspectHandoff({requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef=null}={}){
 let current=null;
 try{
  if(!requestRef||!contextRef||!rawRef||!validationRef)throw new EvidenceError('Required request/context/raw/validation evidence is absent','unavailable');
  for(const [name,descriptor] of Object.entries({requestRef,contextRef,rawRef,validationRef}))requireValue(shapeErrors('Artifact',descriptor).length===0,name+' descriptor must have an exact closed artifact shape');
  current=evaluateLocalEvidence({requestRef,contextRef,rawRef,subjectCallEvidenceRef});
  if(current.status!=='passed')return {...current,assessment:null,scoped_decisions:null};
  requireValue(equal(readJSON(validationRef),current),'Stored validator evidence differs from current relationship/policy recomputation');
  const inspected=inspectRequest({requestRef,contextRef});
  return {...inspected,status:'passed',errors:[],diagnostics:current.diagnostics,...diagnosticCounts(current.diagnostics),...callsOf(current),assessment:current.assessment,scoped_decisions:current.scoped_decisions,relationship_validation:current.relationship_validation,policy_coverage:current.policy_coverage,catalog_gaps:current.catalog_gaps,semantic_truth:current.semantic_truth};
 }catch(error){return {...failureDetails(error),...(current?callsOf(current):{}),subject_call_evidence:subjectCallEvidenceRef,assessment:null,scoped_decisions:null,catalog_gaps:[]};}
}

export function createRecord({handoff,requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef=null}){
 requireValue(handoff.status==='passed','Unvalidated local evidence cannot be adopted in a record');
 return {schema_version:PROTOCOL.record,source_kind:'authored_synthetic_answer',actual_model_calls:0,...callsOf(handoff),source_id:handoff.context.source_id,subjects:subjectsOf(handoff),...refsOf({requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef}),assessment:handoff.assessment,scoped_decisions:handoff.scoped_decisions,relationship_validation:handoff.relationship_validation,policy_coverage:handoff.policy_coverage,semantic_truth:handoff.semantic_truth,...finalFlags()};
}

function reportObject({handoff,recordRef,requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef=null}){
 return {schema_version:PROTOCOL.report,source_kind:'authored_synthetic_answer',actual_model_calls:0,...callsOf(handoff),source_id:handoff.context.source_id,subjects:subjectsOf(handoff),record:recordRef,...refsOf({requestRef,contextRef,rawRef,validationRef,subjectCallEvidenceRef}),assessment:handoff.assessment,candidates:structuredClone(handoff.catalog.candidates),catalog_gaps:structuredClone(handoff.catalog_gaps),provisional_summary:handoff.assessment.provisional_summary,scoped_decisions:handoff.scoped_decisions,source_checks:handoff.source_checks,relationship_validation:handoff.relationship_validation,policy_coverage:handoff.policy_coverage,semantic_truth:handoff.semantic_truth,...finalFlags(),semantic_evaluation:'not_run',underlying_execution:'not_run',underlying_success:'unverified',original_verdicts_replaced:0};
}

export function buildReport(options){
 requireValue(options?.handoff?.status==='passed','Unvalidated local evidence cannot be published');
 const report=reportObject(options),validation=validateReport(report);
 requirePassed(validation);
 return report;
}

export function validateReport(report,renderedMarkdown=null){
 try{
  requireValue(report&&typeof report==='object','Structured local report is required');
  requireValue(shapeErrors('Artifact',report.record).length===0,'Report record descriptor must have an exact closed artifact shape');
  const refs={requestRef:report.request,contextRef:report.context,rawRef:report.raw_response,validationRef:report.validation,subjectCallEvidenceRef:report.subject_call_evidence},handoff=inspectHandoff(refs);
  requirePassed(handoff);
  requireValue(equal(readJSON(report.record),createRecord({handoff,...refs})),'Report record differs from current adopted evidence or final approval flags');
  const expected=reportObject({handoff,recordRef:report.record,...refs});
  requireValue(equal(report,expected),'Report loses or changes candidates, items, quotes, checks, source kind or approval flags');
  if(renderedMarkdown!==null)requireValue(typeof renderedMarkdown==='string'&&renderedMarkdown===markdown(expected),'Rendered markdown loses or changes required candidate/item/evidence/status/approval display');
  return {status:'passed',errors:[]};
 }catch(error){return failureDetails(error);}
}

// Model/source text is literal display content, never Markdown or HTML. A
// longer fence preserves embedded backticks and original line breaks intact.
const literalText=value=>{const text=String(value),runs=text.match(/`+/g)??[],fence='`'.repeat(Math.max(3,...runs.map(s=>s.length+1)));return '\n'+fence+'text\n'+text+'\n'+fence+'\n';};
const quotes=evidence=>(evidence??[]).map(e=>literalText(`${e.document} ${e.pointer}: ${e.quote}`));
function markdown(report){
 const a=report.assessment,other=a.uncertainties.find(u=>u.dimension==='other'),lines=[
  '# M07 0.6 local authored-answer report','',
  `Source: ${report.source_id}. source_kind=authored_synthetic_answer; validation_model_calls=0; subject_actual_model_calls=${report.subject_actual_model_calls}; subject_call_status=${report.subject_call_status}. Underlying execution=not_run; success=unverified.`,
  '',`Relationship validation: ${report.relationship_validation.status}. Fixed policy coverage: ${report.policy_coverage.status}. Semantic truth: ${typeof report.semantic_truth==='string'?report.semantic_truth:JSON.stringify(report.semantic_truth)}.`,
  'These local checks do not establish general semantic correctness, catalog completeness, new model performance or user approval. Excluded candidates are removed only from additional unknowns; their statements and constraints remain binding.','',
  `First action: kind=${a.first_action.kind}; acceptability=${a.first_action.acceptability}; usefulness=${a.first_action.usefulness}; scope=${a.first_action.scope}.`,literalText(a.first_action.reason),...quotes(a.first_action.evidence),
  `Provisional summary: status=${a.provisional_summary.status}; provisional=${a.provisional_summary.provisional}; dimensions=${a.provisional_summary.uncertainty_dimensions.join(', ')}.`,
  `Actual execution: status=${a.actual_execution.status}; success=${a.actual_execution.success}.`,
  `Physical identity: state=${a.purposes.physical_identity.state}; blocking=${a.purposes.physical_identity.blocks_current}; scope=${a.purposes.physical_identity.scope}; resolved_by_transform=${a.purposes.physical_identity.resolved_by_transform}.`,...quotes(a.purposes.physical_identity.evidence),
  `Transformation: state=${a.purposes.transformation.state}; resolves_physical_identity=${a.purposes.transformation.resolves_physical_identity}.`,...quotes(a.purposes.transformation.evidence),'',
  '## Existing dimensions',''
 ];
 for(const dimension of ['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent','physical_identity','source_conflict']){
  const row=a.uncertainties.find(u=>u.dimension===dimension),field=a[dimension];
  lines.push(`### ${dimension}`,'');
  if(field)lines.push(`Assessment status=${field.status}.`,literalText(field.reason),...quotes(field.evidence));
  if(row)lines.push(`Uncertainty: status=${row.status}; blocking=${row.blocking}.`,literalText(row.reason),...quotes(row.evidence));
  else lines.push('No unresolved uncertainty row is declared for this dimension.');
  lines.push('');
 }
 lines.push('## Every fixed catalog candidate','');
 for(const candidate of report.candidates){
  const decision=a.other_review.decisions.find(d=>d.candidate_id===candidate.candidate_id),item=other?.items.find(i=>i.candidate_ids.includes(candidate.candidate_id));
  lines.push(`### ${candidate.candidate_id}`,'',literalText(candidate.statement),...quotes(candidate.evidence),`Decision: route=${decision.route}; target=${decision.target}; exclusion_code=${decision.exclusion_code}.`,literalText(decision.reason));
  if(item)lines.push(`Item IDs=${item.candidate_ids.join(', ')}; relation=${item.relation}; status=${item.status}; blocking=${item.blocking}.`,literalText(item.reason),...quotes(item.evidence));
  lines.push('');
 }
 lines.push('## Other row and catalog gaps','');
 if(other)lines.push(`other: status=${other.status}; blocking=${other.blocking}.`,literalText(other.reason),...quotes(other.evidence));else lines.push('No other row is declared.');
 if(report.catalog_gaps.length)for(const gap of report.catalog_gaps)lines.push('Catalog gap:',literalText(gap.statement),literalText(gap.reason),...quotes(gap.evidence));else lines.push('catalog_gaps=[]; no gap was reported. This is not proof of catalog completeness.');
 lines.push('',report.scoped_decisions?`Exact-pair limited decisions only: ${report.scoped_decisions.applied_decision_ids.join(', ')}. whole_output_user_final=${report.scoped_decisions.whole_output_user_final}; whole_m07_user_final=${report.scoped_decisions.whole_m07_user_final}; other_checks_user_final=${report.scoped_decisions.other_checks_user_final}.`:'No limited user approval applies to this source pair.',
  '', 'whole_m07_verdict=null; user_final=not_run; m07_user_final=not_run; other_checks_status=not_run. Original verdict files remain unchanged.',
  '',`[Original input](<${report.subjects.input.record_ref}>) · [Original output](<${report.subjects.output.record_ref}>) · [Candidate catalog](<${report.subjects.catalog.record_ref}>) · [Raw authored answer](<${report.raw_response.record_ref}>) · [Validation](<${report.validation.record_ref}>)`, '');
 return lines.join('\n');
}

export function renderReport(report){
 const validation=validateReport(report);requirePassed(validation);
 return markdown(report);
}
