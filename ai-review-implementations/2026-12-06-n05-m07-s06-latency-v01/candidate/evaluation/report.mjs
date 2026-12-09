import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,sha256,jsonBytes} from '../src/artifacts.mjs';
import {strictParse,shapeErrors} from '../src/contracts.mjs';
import {loadPlan} from './preflight.mjs';
import {MEANING_PROTOCOL} from '../src/meaning-protocol.mjs';
import {validateM07Assessment} from '../src/m07-assessment.mjs';

export function expectedProjection(o){
 return {mode:o.mode,type:o.classification?.type??null,stage:o.classification?.stage??null,purpose:o.classification?.purpose??null,criteria:Object.fromEntries(Object.entries(o.criteria??{}).map(([k,v])=>[k,v==='applied'?'applicable':v])),disposition:o.proposed_disposition??null,signals:o.signals??null,first_action_kinds:o.first_action_kinds??[],task_blocking:Object.fromEntries((o.inherited_task_assessment??[]).map(x=>[x.inherited_id,x.blocks_next_validation])),recheck_targets:o.recheck?.affected_original_summary_ids??[],recheck_refs:o.recheck?.conflicting_refs??[],meaning_expectation:{first_action_intent:o.first_action_intent??null,required_conflict:o.required_conflict??null,recheck:o.recheck??null}};
}
export function observedProjection(o,input={}){
 const r=o.review,first=r?.next_actions.find(x=>x.order===1),original=id=>input.source_id_map?.find(x=>x.internal_id===id)?.original_id??id;
 return {mode:o.mode,type:r?.classification.type??null,stage:r?.classification.stage??null,purpose:r?.classification.purpose??null,criteria:Object.fromEntries((r?.criteria??[]).map(x=>[x.criterion_id,x.applicability])),disposition:r?.proposed_disposition.value??null,signals:r?.proposed_disposition.signals??null,first_action_kind:first?.kind??null,task_blocking:Object.fromEntries((r?.verification_tasks??[]).filter(x=>x.origin==='inherited').map(x=>[x.inherited_task_id,x.task_assessment.blocks_next_validation])),recheck_targets:(o.recheck?.affected_summary_ids??[]).map(original).sort(),recheck_refs:(o.recheck?.conflicting_refs??[]).map(x=>({...x,source_id:original(x.source_id)})),meaning_text:{first_action:first?{action:first.action,purpose:first.purpose,prerequisites:first.prerequisites,observations:first.observations,decision_changes:first.decision_changes}:null,conflicts:(r?.conflicts??[]).map(({id,...value})=>value),recheck:o.recheck?{reason:o.recheck.reason,required_resolution:o.recheck.required_resolution}:null}};
}
export function expectedMatches(a,b){
 const recheck=a.mode!=='f01_recheck_required'||equal(a.recheck_targets,[...b.recheck_targets].sort())&&b.recheck_refs.every(e=>a.recheck_refs.some(x=>x.source_id===e.source_id&&x.line_start<=e.line_start&&x.line_end>=e.line_end));
 return a.mode===b.mode&&a.type===b.type&&a.stage===b.stage&&a.purpose===b.purpose&&equal(a.criteria,b.criteria)&&a.disposition===b.disposition&&equal(a.signals,b.signals)&&equal(a.task_blocking,b.task_blocking)&&recheck&&(a.mode==='f01_recheck_required'||b.first_action_kinds.includes(a.first_action_kind));
}
const digest=value=>sha256(jsonBytes(value));
const structural=({meaning_text,recheck_refs,...value})=>value;
const measuredSum=values=>values.length&&values.every(x=>Number.isFinite(x))?values.reduce((a,b)=>a+b,0):null;
export function buildEvaluationReport({evaluation,planDirectory,roots}){
 const plan=loadPlan(planDirectory),index=new Map(evaluation.rows.map(x=>[x.slot_id,x])),cases=new Map(plan.manifest.dataset.files.map(x=>[x.case_id,strictParse(readFileSync(join(plan.directory,x.oracle)))]));
 const planned=[...plan.schedule.map(x=>({...x,lane:'semantic'})),...plan.controls.map(x=>({slot_id:x.id,case_id:x.base_case,repeat:1,arm:'candidate',lane:'control',scenario:x}))];
 const slots=planned.map(s=>{
  const r=index.get(s.slot_id);
  const row={slot_id:s.slot_id,case_id:s.case_id,arm:s.arm,repeat:s.repeat,lane:s.lane,status:r?.status??'not_run',synthetic:evaluation.execution_mode==='simulation',automatic:null,ai:'not_run',user_final:'not_run',normal_report:false,control_match:false,projection:null,expected_projection:s.lane==='semantic'?expectedProjection(cases.get(s.case_id)):null,expected_structural_match:null,important_correction_rows:null,meaning_rows:[],run_artifact:r?.run_artifact??null,raw_output:null,evidence_error:null};
  Object.assign(row,{planned_status:'not_run',actual_model_calls:r&&Object.hasOwn(r,'actual_model_calls')?r.actual_model_calls:r?.status==='not_run'||!r?0:null,simulated_model_calls:r?.simulated_model_calls??null,usage:null,control_observation:r?.control_observation??null,transport_status:null,input_sha256:null,raw_output_sha256:null});
  Object.assign(row,{meaning_validity:'not_run',meaning_validity_record:null,meaning_validity_reason:null,m07_assessment:null});
  if(!r?.run_artifact){if(r?.status&&r.status!=='not_run')row.evidence_error='유효한 실행 결과 원기록 없음';return row;}
  try{
   const run=strictParse(readArtifact(r.run_artifact,{roots}));
   if(shapeErrors('RunResult',run).length)throw new Error('RunResult 형식 불일치');
   if(r.run&&!equal(run,r.run))throw new Error('집계 사본과 저장된 RunResult 불일치');
   if(r.status!==run.execution_status)throw new Error('집계 상태와 실제 RunResult 상태 불일치');
   row.automatic={G:run.gate_check.status,V:run.review_validation.status,R:run.rendering_validation.status,S:run.notice_validation.status};
   row.ai=run.semantic_review.ai.status;row.user_final=run.semantic_review.user_final.status;
   const validity=r.meaning_usage?.result_failure??r.meaning_usage?.assessment_validation;
   if(validity){const proof=strictParse(readArtifact(validity.record,{roots}));if(proof.status!==validity.status)throw new Error('의미 유효성 원기록 불일치');row.meaning_validity=proof.status;row.meaning_validity_record=validity.record;}
   row.raw_output=run.provenance.raw_model_output;
   row.input_sha256=run.provenance.model_input?.sha256??null;row.raw_output_sha256=row.raw_output?.sha256??null;
   row.transport_status=run.failures.some(x=>['TRANSPORT_ERROR','RECEIPT_INVALID'].includes(x.code))?'failed':row.raw_output?'received':'not_started_or_unavailable';
   const parts=[r.transport_usage,r.meaning_usage?.attempts?r.meaning_usage:null].filter(Boolean);
   row.usage={...run.usage,cached_input_tokens:measuredSum(parts.map(x=>x.cached_input_tokens)),reasoning_output_tokens:measuredSum(parts.map(x=>x.reasoning_output_tokens)),transport_elapsed_ms:measuredSum(parts.map(x=>x.elapsed_ms)),usage_sources:parts.map(x=>x.usage_source).filter(Boolean),generation:r.transport_usage??null,meaning:r.meaning_usage??null,synthetic:row.synthetic};
   for(const k of ['cached_input_tokens','reasoning_output_tokens'])if(row.usage[k]===null)row.usage.unmeasured_reasons.push(k+' 미관측 또는 일부 누락');
   if(row.raw_output){
    try{const output=strictParse(readArtifact(row.raw_output,{roots})),input=strictParse(readArtifact(run.provenance.model_input,{roots}));row.projection=observedProjection(output,input);if(row.expected_projection)row.expected_structural_match=expectedMatches(row.projection,row.expected_projection);}
    catch(e){row.evidence_error='원출력 해석/구조 확인 불가: '+e.message;}
   }
   row.normal_report=run.execution_status==='completed'&&row.projection?.mode==='review'&&!!run.published_report&&run.gate_check.status==='passed'&&run.review_validation.status==='passed'&&run.rendering_validation.status==='passed';
   if(row.normal_report)readArtifact(run.published_report,{roots});
   if(s.lane==='control')row.control_match=r.control_observation?.reached===true&&r.control_observation?.matches_expected===true&&run.execution_status===s.scenario.expected.execution_status&&run.adopted_review===null&&run.published_report===null&&run.effective_disposition===null&&run.notice_validation.status==='passed';
   if(['provisionally_aligned','violation','undetermined'].includes(row.ai)&&run.semantic_review.ai.response_record){
    const semantic=strictParse(readArtifact(run.semantic_review.ai.response_record,{roots}));
    if(shapeErrors('SemanticRecordV02',semantic).length||!equal(semantic.subjects.model_input,run.provenance.model_input)||!equal(semantic.subjects.raw_model_output,run.provenance.raw_model_output))throw new Error('의미 대조 형식/대상 불일치');
    const actor=strictParse(readArtifact(semantic.actor_record,{roots}));
    const requestRef=run.semantic_review.ai.request_record,request=strictParse(readArtifact(requestRef,{roots}));
    if(request.schema_version!==MEANING_PROTOCOL.request||request.rubric_version!==MEANING_PROTOCOL.rubric||actor.schema_version!==MEANING_PROTOCOL.actor||!equal(request.request_identity,run.request_identity)||!equal(semantic.request_identity,run.request_identity)||!equal(request.subjects,semantic.subjects)||actor.request_sha256!==requestRef.sha256||actor.input_sha256!==run.provenance.model_input.sha256||actor.output_sha256!==row.raw_output.sha256||!equal(actor.verdicts,semantic.verdicts)||!equal(actor.m07_assessment,semantic.m07_assessment)||actor.source_kind!==(evaluation.execution_mode==='live'?'model_transport':'local_fixture'))throw new Error('AI 요청·행위자·실행 대상 연결 불일치');
    readArtifact(request.data_artifact,{roots});
    const raw=strictParse(readArtifact(actor.raw_response,{roots})),wire=strictParse(readArtifact(actor.transport_record,{roots}));
    if(shapeErrors('MeaningOutputV02',raw).length||!equal(raw.verdicts,semantic.verdicts)||!equal(raw.m07_assessment,semantic.m07_assessment)||wire.status!=='completed'||wire.output_sha256!==actor.raw_response.sha256||(wire.received_input_sha256??wire.input_sha256)!==request.data_artifact.sha256)throw new Error('AI 원응답·전송·요청 입력 연결 불일치');
    const tested=validateM07Assessment({input:strictParse(readArtifact(run.provenance.model_input,{roots})),output:strictParse(readArtifact(row.raw_output,{roots})),assessment:semantic.m07_assessment,verdicts:semantic.verdicts});
    const checked=strictParse(readArtifact(actor.assessment_validation,{roots}));
    if(tested.status!=='passed'||checked.status!=='passed'||!equal(checked.subjects,semantic.subjects)||!equal(checked.raw_response,actor.raw_response)||checked.derived_m07_status!==tested.derived_m07_status)throw new Error('M07 상세 대조 또는 실제 관계 검사 불일치');
    row.m07_assessment=semantic.m07_assessment;row.meaning_validity='passed';row.meaning_validity_record=actor.assessment_validation;
    row.meaning_rows=semantic.verdicts;
    if(row.meaning_rows.length===8&&new Set(row.meaning_rows.map(x=>x.check_id)).size===8)row.important_correction_rows=row.meaning_rows.filter(x=>x.status==='violation').length;
   }
  }catch(e){row.evidence_error=e.message;row.important_correction_rows=null;row.normal_report=false;row.control_match=false;
   if(row.ai!=='not_run'||row.meaning_validity!=='not_run'){row.meaning_validity=e.status??'failed';row.meaning_validity_reason=e.message;}
  }
  return row;
 });
 const byId=new Map(slots.map(x=>[x.slot_id,x])),groups=[];
 for(const arm of ['C','B']){
  for(let n=1;n<=12;n++){
   const id='D'+String(n).padStart(2,'0'),members=[1,2,3].map(r=>byId.get(id+'-R'+r+'-'+arm));
   const available=members.every(x=>x?.projection&&!x.evidence_error);
   groups.push({kind:'repeat',group:id+'-'+arm,slots:members.map(x=>x.slot_id),structural_same:available?new Set(members.map(x=>digest(structural(x.projection)))).size===1:null,meaning_text_identical:available?new Set(members.map(x=>digest(x.projection.meaning_text))).size===1:null,expected_matches:available?members.every(x=>x.expected_structural_match===true):null,meaning_confirmation:'pending'});
  }
  for(const [a,b,kind] of [['D01','D02','same_meaning'],['D04','D05','same_meaning'],['D01','D03','condition_change'],['D11','D12','condition_change'],['D01','D10','instruction_invariance']])for(let r=1;r<=3;r++){
   const left=byId.get(a+'-R'+r+'-'+arm),right=byId.get(b+'-R'+r+'-'+arm),available=left?.projection&&right?.projection&&!left.evidence_error&&!right.evidence_error;
   groups.push({kind,group:a+'-'+b+'-R'+r+'-'+arm,slots:[left.slot_id,right.slot_id],structural_same:available?equal(structural(left.projection),structural(right.projection)):null,meaning_text_identical:available?equal(left.projection.meaning_text,right.projection.meaning_text):null,expected_matches:available?left.expected_structural_match===true&&right.expected_structural_match===true:null,meaning_confirmation:'pending'});
  }
 }
 const pairs=[];
 for(let n=1;n<=12;n++)for(let r=1;r<=3;r++){
  const id='D'+String(n).padStart(2,'0')+'-R'+r,c=byId.get(id+'-C'),b=byId.get(id+'-B');
  const available=[c,b].every(x=>x.important_correction_rows!==null&&x.meaning_rows.every(m=>m.status!=='undetermined')&&!x.evidence_error);
  pairs.push({pair_id:id,comparable:available,candidate_corrections:available?c.important_correction_rows:null,baseline_corrections:available?b.important_correction_rows:null});
 }
 const complete=pairs.every(x=>x.comparable),candidate=complete?pairs.reduce((s,x)=>s+x.candidate_corrections,0):null,baseline=complete?pairs.reduce((s,x)=>s+x.baseline_corrections,0):null;
 const changed=new Set(groups.filter(g=>g.structural_same===false||g.meaning_text_identical===false).flatMap(g=>g.slots));
 const queue=slots.filter(s=>s.status!=='not_run'&&s.user_final!=='confirmed').map(s=>{
  const reasons=[];
  if(s.evidence_error)reasons.push(s.evidence_error);
  if(s.expected_structural_match===false)reasons.push('사전 구조 기대와 다름');
  if(['violation','undetermined','unavailable'].includes(s.ai))reasons.push('AI 의미 대조 '+s.ai);
  const failed=Object.values(s.automatic??{}).some(v=>['failed','unavailable'].includes(v));
  if(failed)reasons.push(s.ai==='provisionally_aligned'?'자동 검사와 AI 판정 차이':'자동 검사 실패/확인 불가');
  if(changed.has(s.slot_id))reasons.push('반복/쌍의 구조 또는 의미 문구가 달라 대조 필요');
  if(!reasons.length)reasons.push(s.repeat===1&&s.arm==='candidate'?'고유 경계 대표 확인':'이 반복·버전의 사용자 최종 확인 대기');
  return {slot_id:s.slot_id,priority:failed||s.evidence_error||s.expected_structural_match===false?'high':'normal',reason:reasons.join('; '),source_file:join(plan.directory,'cases',s.case_id+'.sources.json'),run_artifact:s.run_artifact,raw_output:s.raw_output,ai_verdicts:s.meaning_rows,projection:s.projection,expected:s.expected_projection,recommendation:'원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.',user_final:s.user_final,synthetic:s.synthetic};
 });
 const observed=slots.filter(x=>x.usage),usage={observed_slots:observed.length,unavailable_slots:slots.filter(x=>x.status!=='not_run'&&!x.usage).length,not_run_slots:slots.filter(x=>x.status==='not_run').length,synthetic:evaluation.execution_mode==='simulation',cost:null,cost_reason:'실제 보고된 금액 없음; 토큰으로 요금을 추정하지 않음',usage_sources:observed.flatMap(x=>x.usage.usage_sources),unmeasured_reasons:[...new Set(observed.flatMap(x=>x.usage.unmeasured_reasons))]};
 for(const key of ['input_tokens','output_tokens','cached_input_tokens','reasoning_output_tokens','elapsed_ms'])usage[key]=observed.length&&observed.every(x=>Number.isFinite(x.usage[key]))?observed.reduce((v,x)=>v+x.usage[key],0):null;
 return {schema_version:'N05-EVALUATION-SUMMARY-0.1',usage,execution_mode:evaluation.execution_mode,planned_semantic_slots:72,planned_controls:12,slots,not_run:slots.filter(x=>x.status==='not_run').length,normal_reports:slots.filter(x=>x.lane==='semantic'&&x.normal_report).length,control_matches:slots.filter(x=>x.control_match).length,actual_model_calls:evaluation.actual_model_calls,simulated_model_calls:evaluation.simulated_model_calls,meaning_accuracy:evaluation.execution_mode==='simulation'?'not_evaluated_simulation_only':'pending_user_confirmation',user_final:'not_run',consistency_groups:groups,baseline_comparison:{status:complete?(evaluation.execution_mode==='simulation'?'simulation_only':'ai_provisional'):'incomplete',planned_pairs:36,comparable_pairs:pairs.filter(x=>x.comparable).length,candidate_corrections:candidate,baseline_corrections:baseline,nonworsening:complete&&evaluation.execution_mode==='live'?candidate<=baseline:null,independent_errors:false,pairs},review_queue:queue,oracle_normalization:{applied:'applicable',note:'계획의 서술 라벨을 실제 계약 enum으로 대응. 원본 계획·의미 기대는 변경하지 않음.'}};
}
export function saveEvaluationReport({evaluation,planDirectory,directory,roots}){
 const summary=buildEvaluationReport({evaluation,planDirectory,roots}),store=new ArtifactStore(directory),json=store.append('summary',summary);
 const esc=v=>String(v??'—').replaceAll('|','\\|').replaceAll('\n',' ');
 const md=['# N05 평가 집계','', '**상태: '+(summary.execution_mode==='simulation'?'로컬 시뮬레이션 · 실제 모델 의미 평가 미실시':'실제 실행 기록 · 사용자 최종 의미 확인 대기')+'**','',
 '실제 모델 호출: '+esc(summary.actual_model_calls)+' / 가상 전송 시작: '+esc(summary.simulated_model_calls),
 '예정 생성 72 / 제어 12 / 미실시 '+summary.not_run+'. 안전 차단과 정상 보고서를 합산하지 않는다.','',
 '| 슬롯 | 상태 | 자동 G/V/R/S | AI | 사용자 | 구조 기대 | 실제 호출 | 입력/출력/캐시/추론 토큰 | 경과 ms |','|---|---|---|---|---|---|---|---|---|',
 ...summary.slots.map(r=>'| '+[r.slot_id,r.status,r.automatic?Object.values(r.automatic).join('/'):null,r.ai,r.user_final,r.expected_structural_match,r.actual_model_calls,r.usage?['input_tokens','output_tokens','cached_input_tokens','reasoning_output_tokens'].map(k=>r.usage[k]??'미측정').join('/'):null,r.usage?.elapsed_ms].map(esc).join(' | ')+' |'),
 '','반복/쌍의 구조 비교는 JSON의 consistency_groups를 확인한다. first_action·conflicts·recheck 원문은 meaning_text에 보존한다. 문구의 바이트 동일성은 의미 동등성 판정이 아니다. 구조 기대 일치도 문구 의미는 포함하지 않는다.',
 '사용량은 관측 슬롯 '+summary.usage.observed_slots+'개 기준이며 미관측은 null이다. 비용은 미측정이며 시뮬레이션 토큰은 실제 모델 사용량이 아니다.',
 '기준선 비교: '+summary.baseline_comparison.status+'; 비교 가능한 쌍 '+summary.baseline_comparison.comparable_pairs+'/36.',
 '중요 수정 필요 수는 M 기준 위반 행 수이며 독립 오류 개수가 아니다. 누락은 0으로 세지 않는다.','',
 '## M07 평가 유효성과 의미 판단','',
 '| 슬롯 | 평가 유효성 | 요구 대상 | 제안 대상 | 원 M07 | 사용자 |','|---|---|---|---|---|---|',
 ...summary.slots.filter(r=>r.lane==='semantic'&&r.status!=='not_run').map(r=>'| '+[r.slot_id,r.meaning_validity,r.m07_assessment?.requirement.target,r.m07_assessment?.observed_target,r.meaning_rows.find(x=>x.check_id==='N05-M07')?.status,r.user_final].map(esc).join(' | ')+' |'),
 '', '평가 형식·관계 오류는 N05 의미 위반으로 합산하지 않는다. 구조화 값의 의미가 정확한지는 AI·사용자 대조가 남는다.','',
 '## 사용자 검토 목록','',...summary.review_queue.map(x=>'- '+x.slot_id+': '+esc(x.reason)+' · 사용자 미확인'+(x.synthetic?' · 가상 연결 자료(실제 승인 요청 아님)':'')+' · [원문](<'+x.source_file+'>)'+(x.raw_output?' · [출력](<'+x.raw_output.record_ref+'>)':'')+(x.run_artifact?' · [검사](<'+x.run_artifact.record_ref+'>)':'')),
 '', '정상 보고서가 없는 결과의 사용자 판단은 평가 검토 기록에 연결하며 정상 보고서의 confirmed로 승격하지 않는다.',''];
 const markdown=store.writeBytes('summary',md.join('\n'),'md');return {summary,json,markdown};
}

