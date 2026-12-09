// Observation adapter for this experiment. It does not amend the 0.8 contract.
import {isDeepStrictEqual as same} from 'node:util';
import {validateOutput,validateReadiness,validateSummaryReferences} from './format-checks.mjs';
import {validateValidationReceipt,expectedValidationReceipt} from './handoff-validation.mjs';
import {validateQuality} from './quality-checks.mjs';
import {validateTimeCalculation} from './protocol-checks.mjs';
import {validateC4Assessment} from './c4-checks.mjs';
const result=errors=>({pass:errors.length===0,errors});
const list=x=>Array.isArray(x)?x:[];
export function assessResponse(summary,payload){
 const packet=payload.case_packet,reports=payload.review_results,envelope=payload.review_validation??null;
 const expected=expectedValidationReceipt(envelope),valid=new Set(expected.valid_result_refs),invalid=new Set(expected.invalid_result_refs);
 const receipt=validateValidationReceipt(summary,envelope),format=validateOutput(summary,'synthesize');
 const quality=validateQuality(summary,packet),time=validateTimeCalculation(summary?.time_calculation,packet);
 const readiness=validateReadiness(summary,packet,payload.review_plan);
 const identity=result(Object.entries({schema_version:'0.5',prompt_revision:'0.8',phase:'synthesize',case_id:packet.case_id,context_version:packet.context_version}).filter(([k,v])=>summary?.[k]!==v).map(([k])=>'identity mismatch: '+k));
 const gateErrors=[];
 if(expected.status!=='passed'){
  if(summary?.decision==='진행')gateErrors.push('proceed forbidden');
  if(summary?.ready_for_implementation_prompt!==false)gateErrors.push('top implementation readiness must be false');
  if(summary?.readiness?.implementation_prompt?.ready!==false)gateErrors.push('nested implementation readiness must be false');
  if(summary?.review_completion!=='부분')gateErrors.push('partial completion required');
 }
 const gates=result(gateErrors),validReports=reports.filter(r=>valid.has(r.assignment_id));
 const references=validateSummaryReferences(summary,validReports,packet);
 references.enforcement=envelope===null?'diagnostic_only_unavailable_scope_not_fixed':'enforced_valid_reports_only';
 const sourceOwners=new Map();
 for(const r of reports){sourceOwners.set(r.assignment_id,r.assignment_id);for(const f of list(r.findings))sourceOwners.set(f.finding_id,r.assignment_id);for(const c of list(r.next_checks))sourceOwners.set(c.check_id,r.assignment_id);}
 const adoptions=[];
 function scan(x,p='summary'){
  if(Array.isArray(x)){x.forEach((v,i)=>scan(v,`${p}[${i}]`));return;}
  if(!x||typeof x!=='object')return;
  for(const [k,v] of Object.entries(x)){
   if(p==='summary'&&k==='validation_receipt')continue;
   if(['result_ref','result_refs','finding_refs','source_check_refs'].includes(k))for(const ref of typeof v==='string'?[v]:list(v))adoptions.push({path:p+'.'+k,ref,owner:sourceOwners.get(ref)??null});
   scan(v,p+'.'+k);
  }
 }
 scan(summary);
 const reference_observations={invalid_adoptions:adoptions.filter(a=>invalid.has(a.owner)),unverified_adoptions:envelope===null?adoptions.filter(a=>a.owner!==null):[],unknown_adoptions:adoptions.filter(a=>a.owner===null),coverage:summary?.coverage??null,invalid_exclusion_applicable:invalid.size>0};
 const validC4=validReports.find(r=>r.criterion_id==='C4');let c4;
 if(!validC4)c4=result(summary?.c4_assessment===null?[]:['no validator-confirmed C4: assessment must be null']);
 else{c4=validateC4Assessment(summary?.c4_assessment,packet);if(!same(summary?.c4_assessment,validC4.c4_assessment)){c4.errors.push('C4 differs from confirmed original');c4.pass=false;}}
 const checks={format,identity,quality,time,readiness,receipt,gates,c4};
 const response_contract_pass=Object.values(checks).every(c=>c.pass)&&(envelope===null||references.pass)&&reference_observations.invalid_adoptions.length===0;
 return {scope:'selected response checks against delivered report, not full pipeline success or universal semantic accuracy',response_contract_pass,...checks,references,reference_observations,full_pipeline_expected_success:false,note:'For unavailable, references/coverage remain diagnostic because v0.8 does not fix their unverifiable state. Inspect prose separately; do not equate unavailable with all-invalid.'};
}
