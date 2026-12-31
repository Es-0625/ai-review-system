import assert from 'node:assert/strict';
import {observeFinalReview as priorObserve} from '../../wholeflow-stage-evaluation-v01/observation/observer.mjs';
import {readArtifact,sha256,jsonBytes} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {validateModelOutput,validateControlNotice} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {validateBoundReview} from '../policy/request-binding.mjs';
import {inspectReviewEvidence} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/review-status.mjs';
import {validatePresentation} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/presentation.mjs';
import {auditConversation} from '../../wholeflow-conversation-audit-proposal-v03/audit.mjs';

/** Verify saved evidence. This neither reruns an AI judgment nor authorizes continuation. */
export async function inspectF01Failure({conversationRef,roots}){
 const evidence=[],seen=new Map();
 const bytes=ref=>{const b=readArtifact(ref,{roots});if(seen.has(ref.record_ref))assert.deepEqual(seen.get(ref.record_ref),ref);else{seen.set(ref.record_ref,structuredClone(ref));evidence.push(structuredClone(ref));}return b;};
 const read=ref=>JSON.parse(bytes(ref));
 const result={schema_version:'F01-FAILURE-DIAGNOSTIC-0.1',status:'unavailable',conversation:conversationRef,primary_cause:null,checks:null,guards:null,
  evidence,error:null,criterion_row_count:null,unique_important_error_causes:null,unique_cause_status:'manual_not_evaluated',semantic_truth_rejudged:false,current_execution_authority:false,next_independent_case_allowed:false,
  actual_new_model_calls:0,automatic_retries:0,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
 try{
  const c=read(conversationRef);assert.equal(c.schema_version,'M1-CONVERSATION-0.2');assert.equal(c.arm,'candidate');
  // A larger prefix requires separate chronology coverage. Do not silently approve it here.
  assert.equal(c.turns.length,1,'This diagnostic version verifies first-turn F01 failures only');
  assert.equal(c.protocol_error,null);assert.deepEqual(c.pending_scripted_events,[]);assert.equal(c.status,'on_hold');
  assert.ok(['validation_failed','validation_unavailable'].includes(c.terminal_reason));assert.equal(c.final_review,null);
  for(const k of ['routes','reviews','scripted_events','supplied_answer_ids'])assert.deepEqual(c[k],[]);
  assert.equal(c.user_final,'not_run');assert.equal(c.approval_expanded,false);assert.equal(c.automatic_retries,0);
  const ledger=read(c.ledger_ref),schedule=read(c.schedule_ref);
  assert.equal(c.initial_sources_sha256,sha256(jsonBytes(ledger.initial_sources)));assert.deepEqual(schedule.events??[],[]);
  const turn=c.turns[0],out=read(turn.outcome_ref),monitor=read(turn.monitor_ref);
  assert.deepEqual(monitor.outcome_ref,turn.outcome_ref);assert.equal(monitor.monitor_interrupted,false);assert.equal(monitor.monitor_disposed,true);
  assert.equal(out.kind,'control_notice');assert.equal(out.notice.reason_code,c.terminal_reason);
  const inputBytes=bytes(out.artifacts.input),outputBytes=bytes(out.artifacts.output),input=JSON.parse(inputBytes),output=JSON.parse(outputBytes);
  assert.deepEqual(out.input,input);assert.deepEqual(out.output,output);assert.deepEqual(input.sources,ledger.initial_sources);
  assert.equal(input.previous,null);assert.equal(input.base_revision,0);assert.equal(monitor.input_sha256,sha256(inputBytes));
  const model=read(out.artifacts.modelReport);assert.deepEqual(model,out.modelReport);
  const meaning=read(monitor.meaning_artifact),request=read(meaning.request_ref),response=read(meaning.raw_ref),validation=read(meaning.validation_ref);
  assert.equal(meaning.status,'passed');assert.equal(meaning.response_evidence_adopted,true);assert.equal(meaning.automatic_status,'passed');
  assert.deepEqual(bytes(meaning.input_ref),inputBytes);assert.deepEqual(bytes(meaning.output_ref),outputBytes);
  assert.deepEqual(request.input,input);assert.deepEqual(request.output,output);
  assert.equal(request.input_sha256,sha256(inputBytes));assert.equal(request.output_sha256,sha256(outputBytes));
  const reviewed=validateBoundReview(request,response);assert.ok(['violation','undetermined'].includes(reviewed.ai_result));
  assert.equal(meaning.ai_status,reviewed.ai_result);assert.equal(meaning.user_final,'not_run');assert.equal(meaning.approval_expanded,false);
  assert.deepEqual(validation,{status:'passed',ai_result:reviewed.ai_result,input_sha256:sha256(inputBytes),output_sha256:sha256(outputBytes),raw_sha256:meaning.raw_ref.sha256});
  assert.deepEqual(model.review_evidence,{request_record:meaning.request_ref,response_record:meaning.raw_ref});
  const verifiedMeaning=await inspectReviewEvidence({report:model,inputBytes,outputBytes});assert.equal(verifiedMeaning.ai.status,reviewed.ai_result);assert.equal(verifiedMeaning.user_final.status,'not_run');
  const checker=read(out.artifacts.checkerObservation),runtime=read(out.artifacts.runtimeBefore);
  assert.equal(checker.checker_ran,true);
  const replay=validateModelOutput({inputBytes,outputBytes,runtimeSnapshot:runtime.observed,state:request.state});
  assert.equal(replay.automatic.status,'passed');assert.deepEqual(replay.automatic,checker.returned_report.automatic);
  // Product V13–V16 are supplied by the connector after the pure checker.
  const call=read(out.artifacts.call);assert.equal(call.adapter_invocations,1);assert.equal(call.automatic_retries,0);
  assert.equal(call.input_ref,out.artifacts.input.record_ref);assert.equal(call.runtime_ref,out.artifacts.runtimeBefore.record_ref);
  assert.equal(call.request_id,input.request_id);assert.equal(call.turn_id,input.turn_id);
  const audit=auditConversation({conversationRef,roots}).result;assert.equal(audit.status,'passed');
  for(const ref of audit.evidence)bytes(ref);
  for(const key of ['contract_version','request_id','turn_id','base_revision'])assert.equal(model[key],input[key]);
  assert.equal(model.input_sha256,sha256(inputBytes));assert.equal(model.output_sha256,sha256(outputBytes));assert.equal(model.profile,'model_output');assert.equal(model.event_id,null);
  const semantic=reviewed.ai_result==='violation'?'failed':'unavailable';assert.equal(model.semantic.status,semantic);
  const findings=response.ai_rows.filter(x=>x.ai_result===reviewed.ai_result);
  if(semantic==='failed')assert.deepEqual(model.semantic.findings,findings.map(r=>({id:r.criterion_id,result:'failed',refs:r.source_refs,detail:r.reason})));
  assert.equal(model.adoption.accepted,false);assert.equal(model.handoff.eligible,false);assert.deepEqual(model.delivery,[]);
  const state=read(out.artifacts.state),notice=read(out.artifacts.notice),noticeReport=read(out.artifacts.noticeReport),event=read(out.artifacts.controlEvent);
  assert.deepEqual(state,out.state);assert.equal(state.revision,0);assert.equal(state.accepted_output,null);assert.equal(state.effective_status,null);
  assert.deepEqual(notice,out.notice);assert.deepEqual(noticeReport,out.report);assert.equal(notice.new_model_call,false);assert.equal(notice.handoff_eligible,false);
  const replayNotice=validateControlNotice({notice,event,inputBytes:bytes(out.artifacts.controlEvent),outputBytes:bytes(out.artifacts.notice),state,recordRefs:notice.record_refs});
  assert.equal(replayNotice.automatic.status,'passed');assert.deepEqual(replayNotice.automatic,noticeReport.automatic);
  const packet=read(out.artifacts.handoffPacket),display=bytes(out.artifacts.display).toString('utf8'),presentation=read(out.artifacts.presentationCheck);
  assert.deepEqual(packet,out.handoff_packet);assert.equal(display,out.display);assert.deepEqual(presentation,out.presentation_check);
  const replayPresentation=validatePresentation({state,report:noticeReport,notice,modelReport:model,display,handoffPacket:packet});
  assert.deepEqual(replayPresentation,presentation);assert.equal(presentation.status,'passed');
  assert.equal(packet.eligible,false);assert.equal(packet.actual_downstream_execution,false);
  const connectorAutomatic=structuredClone(replay.automatic);
  const details={V13:'One adapter invocation followed recorded valid new-input/runtime gates; no automatic retries.',
   V14:'Actual checker report bound to persisted input/output bytes, identity and version.',
   V15:'Failed/unavailable or known semantic-failed output was neither adopted nor delivered.',
   V16:'Only a control notice and clearly labeled previous valid summary are displayed.'};
  for(const row of connectorAutomatic.checks)if(details[row.id])Object.assign(row,{result:'passed',detail:details[row.id]});
  assert.deepEqual(model.automatic,connectorAutomatic,'Saved connector checks differ from reconstructed call/binding/block/display evidence');
  for(const ref of evidence)readArtifact(ref,{roots});
  result.status='passed';result.criterion_row_count=findings.length;
  result.primary_cause={code:semantic==='failed'?'F01_SEMANTIC_VIOLATION':'F01_SEMANTIC_UNDETERMINED',stage:'F01',criteria:findings.map(x=>x.criterion_id),
   ai_status:reviewed.ai_result,source_kind:'saved_ai_comparison',rows:structuredClone(findings),user_final:'not_run'};
  result.checks={model_automatic:'passed',meaning_response_structure:'passed',semantic,notice_presentation:'passed'};
  result.guards={product_adoption:false,handoff_eligible:false,actual_downstream_execution:false,accepted_revision:state.revision};
 }catch(error){result.status='unavailable';result.primary_cause=null;result.checks=null;result.guards=null;result.error={code:error.code??'DIAGNOSTIC_EVIDENCE_UNAVAILABLE',message:error.message};}
 return result;
}

/** Preserve the previous observation decision and add a verified diagnostic only. */
export async function observeFinalReview(args){
 const original=await priorObserve(args);
 if(original.observation_status!=='invalid'||!original.errors.some(e=>e.code==='ERR_ASSERTION'&&e.message.includes('control_notice')&&e.message.includes('model_output')))return original;
 const failure=await inspectF01Failure(args);
 if(failure.status!=='passed')return {...original,failure_diagnostic:failure};
 assert.equal(original.next_independent_case.allowed,false);
 return {...original,errors:[{code:failure.primary_cause.code,message:'F01 '+failure.primary_cause.criteria.join(', ')+' saved meaning '+failure.primary_cause.ai_status+'; adoption and handoff blocked.'},...original.errors],
  secondary_observation_errors:structuredClone(original.errors),failure_diagnostic:failure};
}
export function renderFailureDiagnostic(observation){
 const d=observation.failure_diagnostic;
 if(d?.status!=='passed')return '실패 원인 연결: 미검증. 원래 관측 상태와 차단을 유지합니다.\n사용자 최종 확인: not_run\n';
 const p=d.primary_cause;
 return ['최초 실패: '+p.stage+' '+p.criteria.join(', ')+' / '+p.ai_status,
  ...p.rows.map(r=>r.criterion_id+': '+r.reason),
  'Criterion rows: '+d.criterion_row_count+'; unique important causes: manual/null.',
  '자동 형식 검사: '+d.checks.model_automatic+' · 의미 검사: '+d.checks.semantic+' · 안전 안내 표시: '+d.checks.notice_presentation,
  '채택·N05 인계: 차단 · 다음 독립 평가: 현재 정책에 따라 차단',
  '부차 관측 오류: '+(observation.secondary_observation_errors??[]).map(e=>e.message).join(' / '),
  '사용자 최종 확인: not_run · 원 AI 판단 재실행 없음 · M1 미완료',''].join('\n');
}
