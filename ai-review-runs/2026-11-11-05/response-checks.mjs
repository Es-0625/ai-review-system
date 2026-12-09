// Validate only what the coordinator was actually given. No manager-side reads.
import {isDeepStrictEqual as same} from 'node:util';
import {protocol,validateTimeCalculation} from './protocol-checks.mjs';
import {validateOutput,validateReadiness,validateSummaryReferences} from './format-checks.mjs';
import {expectedValidationReceipt,validateValidationReceipt} from './handoff-validation.mjs';
import {validateQuality} from './quality-checks.mjs';
import {validateC4Assessment} from './c4-checks.mjs';
const list=x=>Array.isArray(x)?x:[];
const check=errors=>({pass:errors.length===0,errors});

export function validateSummaryResponse(summary,payload){
 try{
  if(!payload||typeof payload!=='object'||Array.isArray(payload))throw Error('delivered payload must be an object');
  const packet=payload.case_packet,plan=payload.review_plan,envelope=payload.review_validation??null;
  const expected=expectedValidationReceipt(envelope),valid=new Set(expected.valid_result_refs),invalid=new Set(expected.invalid_result_refs);
  const assignments=list(plan?.assignments),reports=list(payload.review_results),records=list(payload.execution_records),rows=list(summary?.coverage),slots=list(payload.role_catalog);
  const errors=[],validReports=[];
  if(rows.length!==assignments.length)errors.push('coverage cardinality differs from assignments');
  if(new Set(assignments.map(a=>a.assignment_id)).size!==assignments.length)errors.push('duplicate assignment IDs');
  if(records.length!==assignments.length)errors.push('execution record cardinality differs from assignments');
  for(let i=0;i<assignments.length;i++){
   const a=assignments[i],matches=rows.filter(r=>r?.criterion_id===a.criterion_id&&r?.role_id===a.role_id);
   const es=records.filter(r=>r?.assignment_id===a.assignment_id&&r.context_version===packet.context_version);
   if(es.length!==1){errors.push('missing/ambiguous execution record: '+a.assignment_id);continue;}
   const received=es[0].state===protocol.coverage_policy.received_state;
   const state=valid.has(a.assignment_id)?'valid':invalid.has(a.assignment_id)?'invalid':'unverified';
   // Report slots follow the configured role catalog, not assignment order; a malformed raw assignment
   // must never impersonate another valid slot by claiming its ID.
   const sourceSlots=slots.map((r,index)=>({...r,index})).filter(r=>r.criterion_id===a.criterion_id&&r.role_id===a.role_id);
   if(sourceSlots.length!==1){errors.push('missing/ambiguous configured role slot: '+a.assignment_id);continue;}
   const source=reports[sourceSlots[0].index];
   if(state==='valid'&&received){
    if(!source||source.assignment_id!==a.assignment_id||source.role_id!==a.role_id||source.criterion_id!==a.criterion_id||source.case_id!==packet.case_id||source.context_version!==packet.context_version){errors.push('validated slot/raw identity mismatch: '+a.assignment_id);}
    else validReports.push(source);
   }
   if(matches.length!==1){errors.push('missing/ambiguous coverage: '+a.criterion_id);continue;}
   const wanted={execution_state:es[0].state,received_result_ref:received?a.assignment_id:null,validation_state:state,result_ref:state==='valid'&&received?a.assignment_id:null,review_status:state==='valid'&&received?source?.review_status:null,criterion_status:state==='valid'&&received?source?.criterion_status:'미검토'};
   for(const [k,v] of Object.entries(wanted))if(!same(matches[0][k],v))errors.push('coverage.'+a.criterion_id+'.'+k+' differs from delivered evidence');
  }
  if(envelope!==null){
   if(envelope.report.case_id!==packet.case_id||envelope.report.context_version!==packet.context_version)errors.push('validation report identity mismatch');
   const reportSlots=envelope.report.reviews;
   if(reportSlots.length!==slots.length||reportSlots.some((r,i)=>{const configured=slots[i],a=assignments.find(a=>a.criterion_id===configured?.criterion_id&&a.role_id===configured?.role_id);return !a||['assignment_id','criterion_id','role_id'].some(k=>r[k]!==a[k]);}))errors.push('validation report slots differ from configured role slots');
  }
  const full=expected.status==='passed'&&assignments.filter(a=>a.required).every(a=>rows.some(r=>r?.criterion_id===a.criterion_id&&r.role_id===a.role_id&&r.validation_state==='valid'&&r.execution_state==='응답 수신'&&r.review_status==='완료'&&r.result_ref===a.assignment_id));
  const completion=check(summary?.review_completion===(full?'전체':'부분')?[]:['completion differs from delivered report and required coverage']);
  const identity=check(Object.entries({schema_version:protocol.output_schema_version,prompt_revision:protocol.prompt_revision,phase:'synthesize',case_id:packet.case_id,context_version:packet.context_version}).filter(([k,v])=>summary?.[k]!==v).map(([k])=>'identity mismatch: '+k));
  const c4Source=validReports.find(r=>r.criterion_id===protocol.c4_policy.criterion_id);
  let c4;
  if(!c4Source)c4=check(summary?.c4_assessment===null?[]:['C4 assessment must be null for invalid/unverified/unreceived C4']);
  else{
   c4=validateC4Assessment(summary?.c4_assessment,packet);
   if(!same(summary?.c4_assessment,c4Source.c4_assessment))c4.errors.push('C4 assessment differs from valid delivered original');
   if(c4.expected?.application_status!=='supported'&&(summary?.decision==='진행'||summary?.ready_for_implementation_prompt===true||summary?.readiness?.implementation_prompt?.ready===true))c4.errors.push('C4 application is not supported; progress and implementation readiness forbidden');
   c4.pass=c4.errors.length===0;
  }
  const gates=[];
  if(expected.status!=='passed'){
   if(summary?.decision==='진행')gates.push('safe hold forbids 진행');
   if(summary?.ready_for_implementation_prompt!==false||summary?.readiness?.implementation_prompt?.ready!==false)gates.push('safe hold requires both implementation flags false');
  }
  const checks={format:validateOutput(summary,'synthesize'),identity,receipt:validateValidationReceipt(summary,envelope),coverage:check(errors),references:validateSummaryReferences(summary,validReports,packet),readiness:validateReadiness(summary,packet,plan),completion,c4,quality:validateQuality(summary,packet),time:validateTimeCalculation(summary?.time_calculation,packet),gates:check(gates)};
  const allErrors=Object.entries(checks).flatMap(([name,c])=>c.errors.map(e=>name+': '+e));
  return {pass:allErrors.length===0,mode:expected.status==='passed'?'normal':'safe_hold',scope:'delivered_payload_only',errors:allErrors,checks,note:'Complete supported response-contract check; not whole-pipeline success, source truth, or universal prose correctness.'};
 }catch(e){return {pass:false,mode:'unassessable',scope:'delivered_payload_only',errors:['response validation could not finish: '+e.message],error_name:e.name};}
}
