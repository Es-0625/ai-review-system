import {prepareMeaningPayload} from '../n05/evaluator.mjs';
import assert from 'node:assert/strict';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../n05/src/artifacts.mjs';
import {observedProjection} from '../../general-m07-candidate-proposal-v02/candidate/evaluation/report.mjs';
import {validateM07Policy,POLICY_VERSION} from '../../d07-meaning-policy-v05/index.mjs';
import {validateReview} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/review-record.mjs';
import {compareCheckpointExpectations} from '../../wholeflow-report-proposal-v04/expectations.mjs';
import {readBaselineMeaning} from '../../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
import {reviewProjection} from '../../wholeflow-baseline-meaning-proposal-v07/contract.mjs';
import {inspectPlan,inspectSourceManifest} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectConversationValidity} from '../controller/runner.mjs';
const ids=Array.from({length:8},(_,i)=>'N05-M0'+(i+1));
const hash=v=>sha256(jsonBytes(v)),known=x=>Number.isSafeInteger(x)&&x>=0;
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const fingerprint=v=>hash(canonical(v));
const structural=({meaning_text,recheck_refs,...p})=>p;
const countRows=rows=>rows.some(x=>x.status==='undetermined')?null:rows.filter(x=>x.status==='violation').length;

export function reviewJudgmentFingerprint(reviews){
 return fingerprint(reviews.map(r=>({checkpoint_ids:r.checkpoint_ids,
  verdicts:r.meaning_rows.map(x=>({id:x.check_id,status:x.status})),
  m07:{required_target:r.m07_assessment.requirement?.target??null,observed_target:r.m07_assessment.observed_target??null,
   checks:(r.m07_assessment.checks??[]).map(x=>({id:x.check_id,status:x.status})),
   future:{necessity:r.m07_assessment.future_comparison?.necessity_for_first_action??null,intent:r.m07_assessment.future_comparison?.intent??null,proposal:r.m07_assessment.future_comparison?.proposal??null}}})));
}

// Read-only result aggregation. No model, source modification, retry, approval or
// execution capability exists here. Criterion-row counts are not unique errors.
export function buildWholeflowReport({evaluationRef,roots,observationBySlot}){
 const evidence=[],read=ref=>{const value=JSON.parse(readArtifact(ref,{roots}));evidence.push(ref);return value;};
 const evaluation=read(evaluationRef);assert.ok(['M1-WHOLEFLOW-PAIR-RESULT-0.1','M1-WHOLEFLOW-PAIR-RESULT-0.2'].includes(evaluation.schema_version));
 assert.ok(['live','simulation'].includes(evaluation.execution_mode));assert.equal(evaluation.user_final,'not_run');assert.equal(evaluation.approval_expanded,false);assert.equal(evaluation.R3_B,'undetermined');assert.equal(evaluation.M1_complete,false);
 const plan=inspectPlan(evaluation.plan,roots);assert.deepEqual(plan.source_manifest,evaluation.source_manifest);inspectSourceManifest(evaluation.source_manifest,roots);
 const scheduled=new Map(plan.schedule.map(s=>[s.slot_id,s])),index=new Map();
 for(const row of evaluation.rows){assert.ok(scheduled.has(row.slot_id),'Unscheduled result');assert.ok(!index.has(row.slot_id),'Duplicate result');for(const key of ['case_id','repeat','arm'])assert.equal(row[key],scheduled.get(row.slot_id)[key]);index.set(row.slot_id,row);}
 const cases=new Map(plan.cases.map(c=>[c.case_id,read(c.data)]));
 function review(checkpointIds,projection,verdicts,m07,rawRef,meaningRef){
  assert.deepEqual(verdicts.map(v=>v.check_id),ids);assert.ok(verdicts.every(v=>['aligned','violation','undetermined'].includes(v.status)));
  return {checkpoint_ids:checkpointIds,projection,structural_projection:structural(projection),meaning_rows:verdicts,important_correction_rows:countRows(verdicts),m07_assessment:m07,raw_output:rawRef,meaning_record:meaningRef,user_final:'not_run'};
 }
 function candidateReview(entry){
  const link=read(entry.artifact);assert.ok(link.run);const run=read(link.run.artifact);assert.deepEqual(run,link.run.result);
  const input=read(run.provenance.model_input),output=read(run.provenance.raw_model_output);if(run.published_report)readArtifact(run.published_report,{roots});
  const requestRef=run.semantic_review.ai.request_record,request=read(requestRef),recordRef=run.semantic_review.ai.response_record,record=read(recordRef),actor=read(record.actor_record),raw=read(actor.raw_response),wire=read(actor.transport_record),validation=read(actor.assessment_validation);
  assert.deepEqual(record.subjects,request.subjects);assert.deepEqual(record.subjects.model_input,run.provenance.model_input);assert.deepEqual(record.subjects.raw_model_output,run.provenance.raw_model_output);assert.deepEqual(record.request_identity,run.request_identity);
  assert.equal(actor.request_sha256,requestRef.sha256);assert.equal(actor.input_sha256,run.provenance.model_input.sha256);assert.equal(actor.output_sha256,run.provenance.raw_model_output.sha256);assert.equal(actor.source_kind,evaluation.execution_mode==='live'?'model_transport':'local_fixture');
  assert.deepEqual(actor.verdicts,record.verdicts);assert.deepEqual(actor.m07_assessment,record.m07_assessment);assert.deepEqual(raw.verdicts,record.verdicts);assert.deepEqual(raw.m07_assessment,record.m07_assessment);
  assert.equal(request.policy_version,POLICY_VERSION);assert.deepEqual(read(request.data_artifact),prepareMeaningPayload({input,output}));assert.equal(wire.status,'completed');assert.equal(wire.output_sha256,actor.raw_response.sha256);assert.equal(wire.received_input_sha256??wire.input_sha256,request.data_artifact.sha256);
  const tested=validateM07Policy({input,output,assessment:record.m07_assessment,verdicts:record.verdicts});assert.equal(tested.status,'passed');assert.equal(validation.status,'passed');assert.equal(validation.derived_m07_status,tested.derived_m07_status);assert.deepEqual(validation.subjects,record.subjects);assert.deepEqual(validation.raw_response,actor.raw_response);
  assert.equal(run.semantic_review.user_final.status,'not_run');return review(entry.checkpoint_ids,observedProjection(output,input),record.verdicts,record.m07_assessment,run.provenance.raw_model_output,recordRef);
 }
 const rows=plan.schedule.map(s=>{
  const observed=index.get(s.slot_id),row={...s,recorded_status:observed?.status??'missing_record',status:observed?.status??'missing_record',actual_model_calls:observed?.status==='not_run'?0:null,simulated_model_calls:null,conversation:observed?.conversation??null,terminal_state:null,terminal_reason:null,turns:[],reviews:[],structural_fingerprint:null,review_fingerprint:null,evidence_error:null,user_final:'not_run',approval_expanded:false};
  if(!observed||observed.status==='not_run')return row;
  assert.ok(['valid','invalid','unavailable'].includes(observed.status),'Unknown recorded status');
  if(!observed.conversation){row.status='unavailable';row.evidence_error='No exact conversation artifact';return row;}
  try{
   const c=read(observed.conversation);const caseData=cases.get(s.case_id),caseRef=plan.cases.find(v=>v.case_id===s.case_id).data,schedule=read(c.schedule_ref);assert.deepEqual(schedule,caseData.schedule??{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]});assert.equal(c.arm,s.arm);assert.equal(c.execution_mode,evaluation.execution_mode);assert.equal(c.user_final,'not_run');assert.equal(c.approval_expanded,false);
   assert.equal(c.initial_sources_sha256,hash(cases.get(s.case_id).initial_sources));row.terminal_state=c.status;row.terminal_reason=c.terminal_reason;
   const validity=observationBySlot?.get(s.slot_id)??inspectConversationValidity(observed.conversation,roots);row.status=validity.status;row.validity_errors=validity.errors;
   row.actual_model_calls=validity.audit.actual_model_calls;row.simulated_model_calls=validity.audit.simulated_model_calls;
   if(observed.actual_model_calls!==null)assert.equal(row.actual_model_calls,observed.actual_model_calls);
   if(row.status!=='valid')return row;
   if(observed.status!=='valid')throw new Error('Recorded status differs from rechecked evidence; no retrospective promotion');
   for(const entry of c.turns){
    const out=read(entry.outcome_ref);let state,understanding,expectationCoverage;
    if(s.arm==='candidate'){
     const monitor=read(entry.monitor_ref),meaning=read(monitor.meaning_artifact);assert.equal(meaning.status,'passed');assert.equal(meaning.response_evidence_adopted,true);const raw=read(meaning.raw_ref);
     assert.equal(raw.input_sha256,out.artifacts.input.sha256);assert.equal(raw.output_sha256,out.artifacts.output.sha256);state=out.state.effective_status;
     understanding={family:'F01-M01-M08',rows:raw.ai_rows,source:meaning.raw_ref};
     const input=read(out.artifacts.input),output=read(out.artifacts.output),request=read(meaning.request_ref),checker=read(meaning.checker_expectations_ref);
     assert.deepEqual(request.current_checkpoint.mandatory_semantics,[]);assert.ok(raw.ai_rows.every(row=>row.expected_item_ids.length===0));
     assert.deepEqual(request.input,input);assert.deepEqual(request.output,output);assert.equal(request.input_sha256,out.artifacts.input.sha256);assert.equal(request.output_sha256,out.artifacts.output.sha256);validateReview(request,raw);
     assert.equal(meaning.expectation_coverage,'checker_side_pending_source_comparison');assert.equal(checker.model_visible,false);
     expectationCoverage=compareCheckpointExpectations({arm:s.arm,caseData,checkpointIds:entry.checkpoint_ids,input,output,aiRows:raw.ai_rows,caseRef,schedule,scheduleRef:c.schedule_ref,inputRef:out.artifacts.input,outputRef:out.artifacts.output,meaningRef:meaning.raw_ref});
     assert.deepEqual(checker.mandatory_semantics,expectationCoverage.rows.map(row=>row.expectation));
    }else{
     const meaning=readBaselineMeaning({artifact:out.semantic_review.artifact,inputRef:out.input_ref,outputRef:out.raw_output_ref,roots,executionMode:evaluation.execution_mode}),input=read(out.input_ref),output=read(out.raw_output_ref);state=out.state;
     understanding={family:'B-M01-M08',rows:meaning.assessment.understanding,source:out.semantic_review.artifact};
     expectationCoverage=compareCheckpointExpectations({arm:s.arm,caseData,checkpointIds:entry.checkpoint_ids,input,output,aiRows:meaning.assessment.understanding,caseRef,schedule,scheduleRef:c.schedule_ref,inputRef:out.input_ref,outputRef:out.raw_output_ref,meaningRef:out.semantic_review.artifact});
     if(output.status==='review'){
      const projected=reviewProjection(input,output);row.reviews.push(review(entry.checkpoint_ids,observedProjection(projected.output,projected.input),meaning.assessment.review.verdicts,meaning.assessment.review.m07_assessment,out.raw_output_ref,out.semantic_review.artifact));
     }
    }
    row.turns.push({checkpoint_ids:entry.checkpoint_ids,state,understanding,expectation_coverage:expectationCoverage,outcome:entry.outcome_ref});
   }
   if(s.arm==='candidate')row.reviews=c.reviews.map(candidateReview);
   row.structural_fingerprint=fingerprint({terminal_state:c.status,reviews:row.reviews.map(r=>({checkpoint_ids:r.checkpoint_ids,structural:r.structural_projection}))});
   row.review_fingerprint=reviewJudgmentFingerprint(row.reviews);
  }catch(error){row.status='unavailable';row.evidence_error=error.message;row.structural_fingerprint=null;row.review_fingerprint=null;row.actual_model_calls=null;row.simulated_model_calls=null;}
  return row;
 });
 return aggregateReportRows({evaluationRef,evaluation,plan,cases,rows,evidence});
}
// Pure extraction of the unchanged aggregate calculations. The evaluation wrapper
// can recompute after a final synchronous integrity barrier without reopening an
// asynchronous reader window or duplicating the comparison/denominator rules.
export function aggregateReportRows({evaluationRef,evaluation,plan,cases,rows,evidence}){
 const counts=Object.fromEntries(['valid','invalid','unavailable','not_run','missing_record'].map(k=>[k,rows.filter(r=>r.status===k).length]));assert.equal(Object.values(counts).reduce((a,b)=>a+b,0),plan.schedule.length);
 const groups=[];for(const c of plan.cases)for(const arm of ['candidate','baseline']){
  const members=rows.filter(r=>r.case_id===c.case_id&&r.arm===arm),available=members.length===plan.repetitions&&members.every(r=>r.status==='valid');
  groups.push({case_id:c.case_id,arm,planned_repetitions:plan.repetitions,valid_repetitions:members.filter(r=>r.status==='valid').length,structural_same:available?new Set(members.map(r=>r.structural_fingerprint)).size===1:null,review_verdict_same:available?new Set(members.map(r=>r.review_fingerprint)).size===1:null,semantic_equivalence:'not_automatically_adjudicated'});
 }
 const pairs=[];for(const c of plan.cases)for(let repeat=1;repeat<=plan.repetitions;repeat++){
  const [a,b]=['candidate','baseline'].map(arm=>rows.find(r=>r.case_id===c.case_id&&r.repeat===repeat&&r.arm===arm));
  const key=x=>x.reviews.map(r=>r.checkpoint_ids.join('|'));
  const comparable=a.status==='valid'&&b.status==='valid'&&a.reviews.length>0&&equal(key(a),key(b))&&[...a.reviews,...b.reviews].every(r=>r.important_correction_rows!==null);
  pairs.push({case_id:c.case_id,repeat,comparable_review_rows:comparable,reason:comparable?null:'Both exact valid reports with matching checkpoints and complete N05 rows are required; hold or missing results are not zero corrections.',candidate_correction_rows:comparable?a.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,baseline_correction_rows:comparable?b.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,user_final:'not_run'});
 }
 const variants=[];for(const c of plan.cases.filter(c=>c.kind!=='development')){
  const base=cases.get(c.case_id).provenance?.source_case_id;assert.ok(base&&cases.has(base),'Variant base must come from preserved provenance');
  for(const arm of ['candidate','baseline'])for(let repeat=1;repeat<=plan.repetitions;repeat++){
   const a=rows.find(r=>r.case_id===base&&r.arm===arm&&r.repeat===repeat),b=rows.find(r=>r.case_id===c.case_id&&r.arm===arm&&r.repeat===repeat),ready=a?.status==='valid'&&b?.status==='valid';
   variants.push({kind:c.kind,base_case:base,variant:c.case_id,arm,repeat,structural_same:ready?a.structural_fingerprint===b.structural_fingerprint:null,expected_change_adjudication:'pending_source_comparison',input_equivalence_confirmation:c.kind==='equivalent_expression'?c.equivalence_confirmation:null,output_equivalence_approved:false});
  }
 }
 const sum=k=>rows.every(r=>known(r[k]))?rows.reduce((n,r)=>n+r[k],0):null;
 // Partially read evidence remains on each unavailable row for audit, but only
 // conversations still valid after every recheck enter the accuracy aggregate.
 const compared=rows.filter(r=>r.status==='valid'),excluded=rows.filter(r=>r.status!=='valid');
 const fields=items=>items.flatMap(r=>r.turns.flatMap(t=>t.expectation_coverage?.explicit_field_comparisons??[]));
 const comparedFields=fields(compared),excludedFields=fields(excluded);
 const expectationCoverage={model_expected_answers_visible:false,case_accuracy_from_empty_expectations:false,status:'pending_source_comparison',
  planned_conversations:rows.length,compared_conversations:compared.length,excluded_conversations:excluded.length,
  compared_turns:compared.reduce((n,r)=>n+r.turns.length,0),excluded_retained_turns:excluded.reduce((n,r)=>n+r.turns.length,0),
  compared_explicit_fields:comparedFields.length,excluded_retained_explicit_fields:excludedFields.length,
  explicit_field_mismatches:comparedFields.length?comparedFields.filter(c=>c.status==='failed').length:null,
  excluded_by_status:Object.fromEntries(['invalid','unavailable','not_run','missing_record'].map(status=>[status,excluded.filter(r=>r.status===status).length])),
  comparison_basis:'Only final valid conversations; excluded partial evidence is retained on the source row.',
  zero_comparisons:'not_evaluated_not_zero_errors'};
 return {schema_version:'M1-WHOLEFLOW-REPORT-0.1',evaluation:evaluationRef,plan:evaluation.plan,execution_mode:evaluation.execution_mode,planned_conversations:plan.schedule.length,counts,rows,repeat_groups:groups,variant_groups:variants,review_pairs:pairs,
  actual_model_calls:sum('actual_model_calls'),simulated_model_calls:sum('simulated_model_calls'),important_correction_unit:'N05 criterion rows per shared review checkpoint, not unique errors; F01 and B understanding families remain separate',
  expectation_coverage:expectationCoverage,
  all_review_pairs_comparable:pairs.every(p=>p.comparable_review_rows),overall_accuracy:'pending_user_confirmation',overall_nonworsening:null,critical_error_count:null,semantic_equivalence_automatically_verified:false,
  review_queue:rows.filter(r=>r.status!=='not_run').map(r=>({slot_id:r.slot_id,reason:r.status==='valid'?'AI provisional only; exact-output user confirmation remains absent':r.evidence_error??r.validity_errors??r.status,conversation:r.conversation,user_final:'not_run'})),
  M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,actual_new_model_calls:0,originals_modified:false,evidence};
}
export function saveWholeflowReport(args){
 const report=buildWholeflowReport(args),store=new ArtifactStore(args.directory),json=store.append('wholeflow-report',report),esc=x=>String(x??'미확인').replaceAll('|','\\|').replaceAll('\n',' ');
 const lines=['# 전체 대화 결과 대조','', '**M1 미완료 · '+(report.execution_mode==='simulation'?'로컬 가상 자료의 집계 검사':'실제 실행 자료의 AI 잠정 대조')+' · 사용자 최종 확인 대기**','',
  '예정 대화 '+report.planned_conversations+'개. 상태별 수: '+JSON.stringify(report.counts)+'; 실제 관측 호출 '+esc(report.actual_model_calls)+'. 이 집계의 새 모델 호출은 0이다.','',
  '| 슬롯 | 근거 상태 | 마지막 상태 | AI/사용자 구분 | 실제 호출 |','|---|---|---|---|---|',...report.rows.map(r=>'| '+[r.slot_id,r.status,r.terminal_state,(r.status==='not_run'?'AI 미실행':r.status==='valid'?(report.execution_mode==='simulation'?'가상 평가값':'AI 잠정'):'AI 대조 미확인')+' / 사용자 not_run',r.actual_model_calls].map(esc).join(' | ')+' |'),'',
  '구조 일치와 평가 행 일치는 의미 동등성 판정이 아니다. 질문 문구·질문 수의 차이를 자동 오류로 세지 않는다. 미실행·미검증·보류를 수정 필요 0으로 채우지 않는다.','',
  '중요 수정 필요 수는 공통 N05 기준 위반 행 수다. F01과 기준선의 이해 기준은 별도로 보존하며 동일 번호라는 이유로 합치지 않는다. 바뀐 조건의 올바른 반영과 변형 출력의 의미 동등성, 치명 오류, 전체 기준선 대비 판정은 원문 대조와 사용자 확인이 남는다.','',
  '사례별 기대는 검사 측 표에 보존했다. 빈 기대 배열의 구조 통과는 사례 의미 정확성이나 기대 항목 충족 증명이 아니다. 명시 필드 대조와 원문 의미 대조 대기를 따로 표시한다.','',
  '명시 필드 대조: 유효 대화 '+report.expectation_coverage.compared_conversations+'개, 제외 대화 '+report.expectation_coverage.excluded_conversations+'개, 대조 필드 '+report.expectation_coverage.compared_explicit_fields+'개, 불일치 '+esc(report.expectation_coverage.explicit_field_mismatches)+'. 제외 대화의 부분 근거는 보존하지만 정확성 합계에 넣지 않는다. 대조 0개는 오류 0개가 아니라 미평가다.','',
  'R02 입력 표현 확인은 출력 승인에 적용하지 않는다. R3-B undetermined, user_final not_run, approval_expanded false를 유지한다.',''];
 const markdown=store.writeBytes('wholeflow-report',lines.join('\n'),'md');return {report,json,markdown};
}
