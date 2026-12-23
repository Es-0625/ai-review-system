import assert from 'node:assert/strict';
import {readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {validateReview} from '../general-m07-candidate-proposal-v02/candidate/vendor/f01/review-record.mjs';

const clone=structuredClone;
// A diagnostic is a new view of existing evidence. It never changes an observation
// or returns permission to resume a closed trial or consume a blocked output.
export function explainRecordedFailure({validationRef,roots}) {
 const evidence=[];
 const result={schema_version:'M1-INTERMEDIATE-FAILURE-EXPLANATION-0.1',source:clone(validationRef),
  original_observation:null,diagnostic:{status:'unavailable',primary_code:null,findings:[],failed_structural_checks:[],user_adjudication_performed:false},
  evidence_refs:evidence,current_execution_authority:false,same_conversation_continuation:false,
  failed_slot_retry:false,blocked_output_downstream_use:false,original_trial_regraded:false,
  actual_new_model_calls:0,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 function bytes(ref){const raw=readArtifact(ref,{roots});if(!evidence.some(r=>JSON.stringify(r)===JSON.stringify(ref)))evidence.push(clone(ref));return raw;}
 const read=ref=>JSON.parse(bytes(ref));
 const barrier=()=>{for(const ref of evidence)readArtifact(ref,{roots});};
 const sameContent=(a,b)=>{assert.equal(a.sha256,b.sha256);assert.equal(a.bytes,b.bytes);};
 try {
  const saved=read(validationRef),observation=saved.validity.observation;
  assert.equal(saved.validity.status,observation.observation_status);
  result.original_observation=clone(observation);
  assert.equal(observation.user_final,'not_run');assert.equal(observation.approval_expanded,false);
  if(saved.slot.arm!=='candidate'||observation.observation_status!=='invalid'){
   result.diagnostic.status='not_applicable';result.diagnostic.reason='Only recorded invalid candidate intermediate F01 failures are explained';barrier();return result;
  }
  const conversation=read(saved.conversation);
  assert.equal(conversation.arm,'candidate');assert.equal(conversation.user_final,'not_run');assert.equal(conversation.approval_expanded,false);
  const entry=conversation.turns.at(-1);assert.ok(entry,'A recorded turn is required');
  const outcome=read(entry.outcome_ref),monitor=read(entry.monitor_ref);
  assert.deepEqual(monitor.outcome_ref,entry.outcome_ref);
  assert.equal(monitor.monitor_disposed,true);assert.equal(monitor.monitor_interrupted,false);
  if(outcome.kind!=='control_notice'||outcome.notice?.reason_code!=='validation_failed'){
   result.diagnostic.status='not_applicable';result.diagnostic.reason='Recorded control is not a validation-failed F01 notice';barrier();return result;
  }
  const notice=read(outcome.artifacts.notice);
  assert.deepEqual(notice,outcome.notice);assert.equal(notice.handoff_eligible,false);assert.equal(notice.new_model_call,false);
  const input=read(outcome.artifacts.input),outputBytes=bytes(outcome.artifacts.output);
  const checker=read(outcome.artifacts.checkerObservation),modelReport=read(outcome.artifacts.modelReport);
  assert.equal(checker.checker_ran,true);assert.equal(checker.error,null);
  const report=checker.returned_report;
  assert.equal(report.profile,'model_output');assert.equal(report.input_sha256,outcome.artifacts.input.sha256);assert.equal(report.output_sha256,outcome.artifacts.output.sha256);
  assert.deepEqual(modelReport,outcome.modelReport);assert.deepEqual(modelReport.semantic,report.semantic);
  assert.equal(modelReport.automatic.status,report.automatic.status);
  const expectedIds=Array.from({length:16},(_,i)=>'V'+String(i+1).padStart(2,'0'));
  assert.deepEqual(report.automatic.checks.map(c=>c.id),expectedIds);
  assert.deepEqual(modelReport.automatic.checks.map(c=>c.id),expectedIds);
  assert.deepEqual(modelReport.automatic.checks.slice(0,12),report.automatic.checks.slice(0,12));
  // workflow.mjs enriches V13-V16 after the pure checker. These recorded
  // execution checks are not a second semantic judgment or new authority.
  const enriched=[];
  for(let i=12;i<16;i++){
   const before=report.automatic.checks[i],after=modelReport.automatic.checks[i];
   if(JSON.stringify(before)!==JSON.stringify(after)){assert.equal(after.result,'passed');enriched.push(after.id);}
  }
  for(const key of ['profile','input_sha256','output_sha256'])assert.equal(modelReport[key],report[key]);
  result.diagnostic.automatic_record_relationship={core_checks_unchanged:true,execution_checks_enriched:enriched,execution_evidence_independently_revalidated:false};
  assert.equal(modelReport.adoption.accepted,false);
  result.diagnostic.protection={reason_code:notice.reason_code,handoff_eligible:false,adoption_accepted:false};
  if(report.automatic.status==='failed'){
   const failed=report.automatic.checks.filter(c=>c.result==='failed').map(c=>c.id);assert.ok(failed.length);
   result.diagnostic.primary_code='F01_INTERMEDIATE_STRUCTURE_FAILED';result.diagnostic.failed_structural_checks=failed;
  }else{
   assert.equal(report.automatic.status,'passed');assert.equal(report.semantic.status,'failed');
   const meaning=read(monitor.meaning_artifact);
   assert.equal(meaning.status,'passed');assert.equal(meaning.response_evidence_adopted,true);
   assert.equal(meaning.user_final,'not_run');assert.equal(meaning.approval_expanded,false);
   sameContent(meaning.input_ref,outcome.artifacts.input);sameContent(meaning.output_ref,outcome.artifacts.output);
   assert.deepEqual(read(meaning.input_ref),input);assert.deepEqual(bytes(meaning.output_ref),outputBytes);
   const request=read(meaning.request_ref),response=read(meaning.raw_ref);
   assert.equal(request.slot_id,saved.slot.slot_id);assert.equal(request.input_sha256,outcome.artifacts.input.sha256);assert.equal(request.output_sha256,outcome.artifacts.output.sha256);
   assert.deepEqual(request.input,input);assert.deepEqual(request.output,JSON.parse(outputBytes));
   const checked=validateReview(request,response);assert.equal(checked.ai_result,'violation');assert.equal(meaning.ai_status,checked.ai_result);
   const rows=response.ai_rows.filter(r=>r.ai_result==='violation');assert.ok(rows.length);
   assert.deepEqual(report.semantic.findings,rows.map(r=>({id:r.criterion_id,result:'failed',refs:r.source_refs,detail:r.reason})));
   result.diagnostic.primary_code='F01_INTERMEDIATE_MEANING_VIOLATION';
   result.diagnostic.findings=rows.map(r=>({id:r.criterion_id,result:r.ai_result,reason:r.reason,source_refs:clone(r.source_refs),output_refs:clone(r.output_refs),user_final_status:r.user_final_status}));
  }
  barrier();result.diagnostic.status='verified_recorded_cause';
  result.diagnostic.meaning_accuracy_reassessed=false;
 }catch(error){
  result.diagnostic={status:'unavailable',primary_code:null,findings:[],failed_structural_checks:[],
   user_adjudication_performed:false,error:{code:error.code??'DIAGNOSTIC_EVIDENCE_INVALID',message:error.message}};
 }
 return result;
}

export function renderExplanation(result){
 const d=result.diagnostic,o=result.original_observation;
 const lines=['# 저장된 중간 실패의 보충 설명','',
  `진단 근거 상태: ${d.status}`,`기록된 1차 사유: ${d.primary_code??'확정할 수 없음'}`,''];
 for(const row of d.findings)lines.push(`- ${row.id}: ${row.reason}`);
 if(d.failed_structural_checks.length)lines.push('실패한 구조 검사: '+d.failed_structural_checks.join(', '));
 if(d.protection)lines.push('',`보호 동작: ${d.protection.reason_code}; 출력 채택·인계 차단`);
 lines.push('',`원 관측 상태: ${o?.observation_status??'미확인'}`,`원 품질 상태: ${o?.quality_status??'미확인'}`,'원 관측 오류:');
 if(o)for(const error of o.errors??[])lines.push(`- ${error.code}: ${error.message}`);
 if(d.error)lines.push('',`진단을 확정하지 못한 이유: ${d.error.code}: ${d.error.message}`);
 lines.push('','새 실행 권한: 없음','사용자 최종 확인: 미실행(이 도구는 의미 확인을 수행하지 않음)',
  '원출력·원판정·중단 상태 유지. 같은 대화 재개·실패 재시도·차단 출력 사용 권한 없음.',
  'R3-B 미확정. M1 미완료. 새 모델 호출 0회.','');
 return lines.join('\n');
}
