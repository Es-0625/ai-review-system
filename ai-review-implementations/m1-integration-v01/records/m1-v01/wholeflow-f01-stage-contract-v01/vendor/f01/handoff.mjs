import {STAGE_POLICY,stageLabel} from '../../stage-policy.mjs';
import {reviewBlocks,unreviewedStatus} from './review-status.mjs';
import {displayText as line} from './display-text.mjs';
const clone=v=>structuredClone(v);
export const currentVerificationTasks=output=>(output?.unknowns??[]).filter(u=>u.status==='open'&&u.blocking===false);
export function taskDisplayLines(output) {
  const tasks=currentVerificationTasks(output);
  if(!tasks.length)return ['현재 등록된 비차단 확인 과제: 없음'];
  return ['현재 등록된 비차단 확인 과제:',...tasks.flatMap(u=>[
    `확인 과제 ${line(u.id)} (비차단·미확인·${stageLabel(u.requirement_stage)}): ${line(u.description)}`,
    `영향·비차단 이유: ${line(u.impact)}`,
    `처리 방법 (${line(u.resolution.method)}): ${line(u.resolution.detail)}`,
    `종류: ${line(u.kind)}; 영향 필드: ${u.affects.map(line).join(', ')}; 연결 요약: ${u.summary_ids.map(line).join(', ')||'없음'}; 선행 과제: ${u.depends_on.map(line).join(', ')||'없음'}`,
    `과제 근거(맥락): ${u.refs.map(r=>`${line(r.source_id)}:${r.line_start}-${r.line_end}`).join(', ')||'제공된 근거 없음'}`
  ])];
}
/** Preparation only. Nothing in this function sends a message or executes downstream work. */
export function buildHandoffPacket({state,report,notice,executionFailure}) {
  const output=state?.accepted_output;
  const eligible=!!(output&&!notice&&!executionFailure&&!state.pending_block&&!state.pending_change&&state.control==='none'&&state.effective_status==='ready_for_review'&&output.decision.status==='ready_for_review'
    &&report?.profile==='model_output'&&report.automatic?.status==='passed'&&report.semantic?.status!=='failed'&&!reviewBlocks(report.review_status)
    &&report.handoff?.eligible===true&&report.adoption?.accepted===true&&report.adoption.accepted_revision===state.revision
    &&report.request_id===output.request_id&&report.turn_id===output.turn_id&&!output.unknowns.some(u=>u.status==='open'&&u.blocking));
  return {schema_version:'F01-HANDOFF-0.2',contract_version:STAGE_POLICY.contract_version,requirement_stage_policy:STAGE_POLICY.policy_id,eligible,status:eligible?'prepared':'blocked',
    source:eligible?{request_id:output.request_id,turn_id:output.turn_id,revision:state.revision,input_sha256:report.input_sha256,output_sha256:report.output_sha256,acceptance_record_ref:state.accepted_record_ref}:null,
    summary:eligible?clone(output.summary):null,verification_tasks:eligible?clone(currentVerificationTasks(output)):[],
    review_status:eligible?clone(report.review_status??unreviewedStatus(report)):null,
    reasons:eligible?[]:clone(report?.handoff?.reasons?.length?report.handoff.reasons:['Current state/report does not permit a review handoff.']),
    actual_downstream_execution:false};
}
