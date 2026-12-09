const STATUS_TEXT = {
  clarifying: '검토 방향에 필요한 선택을 확인합니다.',
  waiting_user: '필수 답변을 기다리는 중입니다.',
  ready_for_review: '다음 검토를 시작할 만큼 목표와 핵심 조건을 정리했습니다.',
  on_hold: '현재 단계는 보류입니다.',
  out_of_scope: '현재 요청은 지원 범위와 맞지 않습니다.',
  cancelled: '현재 요청을 취소하고 후속 작업을 중지했습니다.'
};
const SEMANTIC_TEXT = {
  not_run: '자동 검사 범위만 확인했고 의미 정확성은 별도 검토하지 않았습니다.',
  unavailable: '의미 검토를 완료하지 못했으며 의미 정확성은 미검증입니다.',
  failed: '확인된 의미 검토 실패가 있어 새 결과를 채택하지 않았습니다.',
  passed: '기록된 의미 대조 항목을 확인했습니다. 아이디어의 실제 성능 검증은 아닙니다.'
};

/** Pure deterministic rendering from accepted data and recorded validation/control state. */
export function renderDisplay({ state, report, notice, modelReport, executionFailure }) {
  const accepted = state?.accepted_output; const lines = [];
  if (notice) {
    lines.push(notice.message);
    if (notice.resume_condition) lines.push(`재개 조건: ${notice.resume_condition}`);
    if (accepted) lines.push('이전 유효 요약:');
  } else if (executionFailure) {
    lines.push('모델 실행이 완료되지 않아 새 결과를 채택하지 않았습니다.');
    if (accepted) lines.push('이전 유효 요약:');
  } else if (accepted && (state.pending_block || state.pending_change)) lines.push('현재 단계는 보류입니다.', '새 입력에 대한 유효한 판단이 완료되지 않았습니다.', '이전 유효 요약:');
  else if (accepted) lines.push(STATUS_TEXT[state.effective_status] ?? STATUS_TEXT[accepted.decision.status]);
  else lines.push('채택된 F01 요약이 없습니다.');
  if (accepted) {
    for (const [label, field] of [['목표', 'goal'], ['기대 결과', 'expected_result'], ['검토 범위', 'scope_in'], ['제외 범위', 'scope_out'], ['핵심 조건', 'key_conditions'], ['완료 기준', 'done_criteria']]) {
      for (const item of accepted.summary[field]) lines.push(`${label}: ${item.text}`);
    }
    for (const unknown of accepted.unknowns.filter(u => u.status === 'open')) lines.push(`미확인${unknown.blocking ? '(필수)' : '(비차단)'}: ${unknown.description}\n영향: ${unknown.impact}\n처리 방법: ${unknown.resolution.detail}`);
    if (!notice && !executionFailure && ['clarifying', 'waiting_user'].includes(state.effective_status)) {
      for (const q of accepted.questions) {
        lines.push(`질문 ${q.id}: ${q.text}`, `이유: ${q.purpose}`);
        for (const option of q.options) lines.push(`선택지: ${option}`);
        if (q.recommendation !== null) lines.push(`권고: ${q.recommendation}`);
        lines.push('직접 설명하거나 모르겠다고 답할 수 있으며, 중단할 수 있습니다.');
      }
    }
    if (!notice && accepted.next_action.resume_condition) lines.push(`재개 조건: ${accepted.next_action.resume_condition}`);
  }
  if (report) {
    if (report.profile === 'control_notice') {
      lines.push(`상태 안내 형식 검사: ${report.automatic.status}`);
      const modelStatus = modelReport?.automatic?.status ?? state?.pending_block?.model_automatic_status;
      if (['passed', 'failed', 'unavailable'].includes(modelStatus)) lines.push(`F01 출력 자동 검사: ${modelStatus}`);
    } else lines.push(`F01 출력 자동 검사: ${report.automatic.status}`);
    lines.push(report.profile === 'control_notice' && report.semantic.status === 'not_run' ? 'F01 의미 정확성은 별도 검토하지 않았습니다.' : SEMANTIC_TEXT[report.semantic.status] ?? SEMANTIC_TEXT.unavailable);
    if (report.delivery?.length) lines.push('질문 전달 기록은 실제 사용자 전달과 합성 시험 전달을 별도 원장으로 구분합니다.');
    if (accepted?.decision.status === 'ready_for_review') lines.push(report.handoff.eligible ? '다음 아이디어 검토로 전달할 수 있습니다.' : '후속 검토 전달은 현재 허용되지 않습니다.');
  }
  return lines.join('\n');
}
