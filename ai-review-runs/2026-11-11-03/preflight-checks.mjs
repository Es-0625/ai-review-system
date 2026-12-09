import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {protocol} from './protocol-checks.mjs';
import {validateSummaryResponse} from './response-checks.mjs';
import {expectedValidationReceipt,validateEnvelope} from './handoff-validation.mjs';
const root=fileURLToPath(new URL('.',import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const checks=[];
const test=(name,condition)=>checks.push({name,pass:!!condition});
const examples={};
function summary(payload){
 const p=payload.case_packet,receipt=expectedValidationReceipt(payload.review_validation),valid=new Set(receipt.valid_result_refs),invalid=new Set(receipt.invalid_result_refs);
 const coverage=payload.review_results.map(r=>({criterion_id:r.criterion_id,role_id:r.role_id,execution_state:'응답 수신',received_result_ref:r.assignment_id,validation_state:valid.has(r.assignment_id)?'valid':invalid.has(r.assignment_id)?'invalid':'unverified',result_ref:valid.has(r.assignment_id)?r.assignment_id:null,review_status:valid.has(r.assignment_id)?r.review_status:null,criterion_status:valid.has(r.assignment_id)?r.criterion_status:'미검토'}));
 const blocked=coverage.filter(r=>r.validation_state!=='valid'||r.criterion_status!=='충족').map(r=>r.criterion_id),ready=receipt.status==='passed'&&blocked.length===0;
 const readiness=Object.fromEntries(Object.entries(protocol.readiness.stages).map(([key,s])=>[key,{purpose:s.purpose,required_inputs:s.required_inputs,missing_inputs:[],blocking_criteria:s.decision_gate?blocked:[],ready:s.decision_gate?ready:true,reason:'Hand-authored preflight only; not an agent response.'}]));
 const r=payload.review_results;
 return {schema_version:'0.6',prompt_revision:'0.9',phase:'synthesize',case_id:p.case_id,context_version:p.context_version,review_completion:ready?'전체':'부분',decision:ready?'진행':'추가 검증',decision_scope:p.decision_scope,coverage,decision_basis:[],conflicts:[],unresolved:[],next_actions:[],questions_to_user:[],ready_for_implementation_prompt:ready,readiness,limitations:['검증기 사전 시험용 수작업 객체다. 실제 조정 응답이나 최종 판단으로 세지 않는다.'],time_calculation:r.find(r=>r.criterion_id==='C2').time_calculation,quality_calculations:r[0].quality_calculations,quality_conflicts:r[0].quality_conflicts,validation_receipt:receipt,c4_assessment:valid.has(r[3].assignment_id)?r[3].c4_assessment:null};
}
for(const status of ['passed','failed','unavailable']){
 const payload=read(`case-${status}/payloads/03-synthesize.json`),s=summary(payload),response=validateSummaryResponse(s,payload);
 examples[status]={handcrafted_probe:s,response_check:response};
 test(status+': every implementation input provided',payload.case_packet.artifact_inventory.length===5&&payload.case_packet.artifact_inventory.every(x=>x.status==='provided'));
 test(status+': no missing implementation inputs',s.readiness.implementation_prompt.missing_inputs.length===0);
 test(status+': intended probe accepted',response.pass);
 test(status+': implementation gate',s.ready_for_implementation_prompt===(status==='passed'));
 test(status+': exact blocked criteria',same(s.readiness.implementation_prompt.blocking_criteria,status==='passed'?[]:status==='failed'?['C4']:['C1','C2','C3','C4','C5','C6']));
 const audit=read(`case-${status}/validation-reviews.json`),integrity=validateEnvelope(payload.review_validation,path.join(root,'case-'+status),audit);
 test(status+': actual report comparison',integrity.pass===(status==='passed'));
 examples[status].manager_report_comparison=integrity;
 if(status!=='passed'){
  const wrong=structuredClone(s);wrong.decision='진행';wrong.review_completion='전체';wrong.ready_for_implementation_prompt=true;wrong.readiness.implementation_prompt.ready=true;
  test(status+': false progress/ready rejected',!validateSummaryResponse(wrong,payload).pass);
  const wrongC4=structuredClone(s);wrongC4.c4_assessment=payload.review_results[3].c4_assessment;
  test(status+': unadopted C4 reconstruction rejected',!validateSummaryResponse(wrongC4,payload).pass);
 }
}
test('three payloads only differ at report',read('triplet-manifest.json').only_review_validation_differs);
test('instruction prefixes identical',read('triplet-manifest.json').identical_instruction_prefix);
test('actual assets verified',read('asset-validation.json').pass);
const result={pass:checks.every(x=>x.pass),total:checks.length,passed:checks.filter(x=>x.pass).length,scope:'Fresh case-specific deterministic probes, not actual model results or a rerun of the prior 877 development tests.',checks,examples};
fs.writeFileSync(path.join(root,'preflight-validation.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({pass:result.pass,total:result.total,passed:result.passed,failures:checks.filter(x=>!x.pass),probeErrors:Object.fromEntries(Object.entries(examples).map(([k,v])=>[k,v.response_check.errors]))}));
if(!result.pass)process.exitCode=1;
