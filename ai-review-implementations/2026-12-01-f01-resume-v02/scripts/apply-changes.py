"""Apply the approved local-only patch to the isolated copied baseline once."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]
def edit(name,old,new,count=1):
    p=ROOT/name; text=p.read_text(encoding='utf-8')
    assert text.count(old)==count,(name,old[:70],text.count(old))
    p.write_text(text.replace(old,new),encoding='utf-8',newline='\n')

edit('candidate/src/workflow.mjs',"import { renderDisplay } from './display.mjs';","import { renderDisplay } from './display.mjs';\nimport { inspectReviewEvidence, reviewBlocks } from './review-status.mjs';\nimport { buildHandoffPacket, validatePresentation } from './presentation.mjs';")
edit('candidate/src/workflow.mjs','accepted_output: null, effective_status: null','accepted_output: null, accepted_review_status: null, effective_status: null')
edit('candidate/src/workflow.mjs','  const saveState = state => store.append(\'state\', state);', '''  const saveState = state => store.append('state', state);
  function recordPresentation(context, artifacts) {
    const display = renderDisplay(context), handoffPacket = buildHandoffPacket(context);
    const checked = validatePresentation({ ...context, display, handoffPacket });
    if (checked.status !== 'passed') throw new Error('Deterministic presentation projection mismatch');
    artifacts.handoffPacket = store.append('handoff-packet', handoffPacket);
    artifacts.presentationCheck = store.append('presentation-check', checked);
    artifacts.display = store.writeBytes('display', display, 'txt');
    return { display, handoff_packet: handoffPacket, presentation_check: checked };
  }''')
edit('candidate/src/workflow.mjs',"    artifacts.noticeReport = store.append('control-report', report);", "    report.last_model_review_status = clone(modelReport?.review_status ?? state.pending_block?.review_status ?? null);\n    artifacts.noticeReport = store.append('control-report', report);")
edit('candidate/src/workflow.mjs','semantic: clone(report.semantic), model_automatic_status: modelAutomaticStatus','semantic: clone(report.semantic), review_status: clone(report.last_model_review_status), model_automatic_status: modelAutomaticStatus')
edit('candidate/src/workflow.mjs',"        const report = clone(latestReports.get(input.request_id) ?? null);", """        const report = clone(latestReports.get(input.request_id) ?? null);
        if (report) {
          report.review_status = await inspectReviewEvidence({ report });
          if (reviewBlocks(report.review_status)) return recordNotice({ input, state, eventId: id, reason: report.review_status.ai.status === 'violation' ? 'validation_failed' : 'validation_unavailable', artifacts, inputReport, modelReport: report });
        }""")
edit('candidate/src/workflow.mjs',"      const suppliedSemantic = semantic ?? report.semantic;", "      report.review_status = await inspectReviewEvidence({ report, inputBytes, outputBytes });\n      const suppliedSemantic = semantic ?? report.semantic;")
edit('candidate/src/workflow.mjs',"      if (report.automatic.status !== 'passed' || report.semantic.status === 'failed') {", "      if (report.automatic.status !== 'passed' || report.semantic.status === 'failed' || reviewBlocks(report.review_status)) {")
edit('candidate/src/workflow.mjs',"report.automatic.status === 'unavailable' ? 'validation_unavailable' : 'validation_failed'", "report.automatic.status === 'unavailable' || ['unavailable', 'undetermined'].includes(report.review_status.ai.status) ? 'validation_unavailable' : 'validation_failed'")
edit('candidate/src/workflow.mjs',"state.revision++; state.accepted_output = clone(output);", "state.revision++; state.accepted_output = clone(output); state.accepted_review_status = clone(report.review_status);")
p=ROOT/'candidate/src/workflow.mjs'; text=p.read_text(encoding='utf-8')
pattern=r"const display = renderDisplay\((\{[^\n]+?\})\); artifacts\.display = store\.writeBytes\('display', display, 'txt'\);"
text,n=re.subn(pattern,r'const view = recordPresentation(\1, artifacts); const { display } = view;',text)
assert n==6,n
text=text.replace('display, artifacts','display, artifacts, ...view')
p.write_text(text,encoding='utf-8',newline='\n')

edit('candidate/src/display.mjs','const STATUS_TEXT = {',"import { reviewDisplayLines } from './review-status.mjs';\nimport { taskDisplayLines } from './handoff.mjs';\n\nconst STATUS_TEXT = {")
p=ROOT/'candidate/src/display.mjs'; text=p.read_text(encoding='utf-8')
text=re.sub(r'const SEMANTIC_TEXT = \{[\s\S]+?\n\};\n','',text)
text=text.replace("accepted.unknowns.filter(u => u.status === 'open')", "accepted.unknowns.filter(u => u.status === 'open' && u.blocking)")
needle="    if (!notice && !executionFailure && ['clarifying', 'waiting_user'].includes(state.effective_status)) {"
assert needle in text
text=text.replace(needle,"    lines.push(...taskDisplayLines(accepted));\n"+needle)
start=text.index("    lines.push(report.profile === 'control_notice' && report.semantic.status === 'not_run'")
end=text.index('    if (report.delivery?.length)',start)
text=text[:start]+'''    if (report.profile === 'model_output') {
      lines.push(`F01 출력 검토 대상: ${report.turn_id}`, ...reviewDisplayLines(report.review_status));
    } else if (report.last_model_review_status) {
      lines.push(`최근 검사한 모델 출력의 검토 상태: ${report.last_model_review_status.subject?.turn_id ?? '확인 불가'} (상태 안내 및 이전 요약과 별도)`, ...reviewDisplayLines(report.last_model_review_status));
    } else if (state?.accepted_review_status) {
      lines.push(`이전 유효 요약의 검토 상태: ${state.accepted_review_status.subject?.turn_id ?? '확인 불가'} (기록 당시)`, ...reviewDisplayLines(state.accepted_review_status));
    } else lines.push(...reviewDisplayLines());
    if (report.semantic?.status === 'failed') lines.push('기존 의미 검사 차단 신호: 실패');
''' +text[end:]
text=text.replace("'다음 아이디어 검토로 전달할 수 있습니다.'", "'다음 아이디어 검토용 인계 자료를 준비했습니다. 실제 전달·후속 실행은 아직 하지 않았습니다.'")
text=text.replace("  return lines.join('\\n');", "  if (!report) lines.push('현재 입력에 대한 검토 상태:', ...reviewDisplayLines());\n  return lines.join('\\n');")
p.write_text(text,encoding='utf-8',newline='\n')

# Keep model wire fields and C01-C04/C06 logic unchanged. New C05 structural policy is shared.
rules=json.loads((ROOT/'candidate/basis/f01-rules-v06.json').read_text(encoding='utf-8'))
rules.update(candidate_id='N02-F01-0.6',rules_version='F01-RULES-0.7',prompt_version='F01-PROMPT-0.7')
rules['nonblocking_task_policy']={'allowed_resolution_methods':['use_provided','research_later','user_decision_later'],'require_c05_coverage':True}
rules['presentation_handoff_rules']=[
'P01-R01: 자동 검사, AI 잠정 대조, 사용자 최종 확인은 서로 다른 상태다. 모델 출력에 검토 완료나 실제 전달을 자체 선언하지 않는다. 실제 요청·응답 파일과 원출력의 결합을 실행 계층이 확인하고 표시한다. AI 잠정 일치는 사용자 확인이 아니다.',
'P02-R01: 현재 검토에서 실제로 남겨 다음 단계에 넘길 비차단 미확인·가정·확인 과제는 unknowns에 status=open, blocking=false로 등록한다. 단순 예시나 일반적인 가능성만으로 현재 과제를 만들지 않는다. 실제 과제를 C05.reason에만 숨기지 않는다.',
'P02-R02: 현재 open 비차단 항목의 ID를 C05.unknown_ids에 모두 포함한다. description은 확인할 내용, impact는 현재 방향을 막지 않는 이유와 후속 영향, resolution.detail은 다음 확인 방법을 적는다. method는 use_provided/research_later/user_decision_later 중 실제 방법을 고른다. none이나 ask_user로 비차단 과제를 표시하지 않는다.',
'P02-R03: refs는 과제를 만든 제공 자료의 맥락을 가리키며 미확인 사실이 참임을 뜻하지 않는다. 정보 부재이면 refs=[]를 허용하며 존재하지 않는 Ref를 만들지 않는다. summary_ids·affects·depends_on의 실제 연결을 보존하고 resolved 항목을 새 확인 과제로 다시 넘기지 않는다.',
'P02-R04: 설명을 돕는 선택적 예시는 C05.reason에서 “선택적 예시(인계 과제 아님):”으로 구분할 수 있다. 예시는 현재 확인 과제의 수나 완료 조건에 자동으로 포함하지 않는다. 실제로 확인하기로 한 항목을 예시라고 표시해 누락하지 않는다. 현재 과제와 단순 예시의 의미 구분 및 누락 여부는 별도 의미 대조 범위다.',
'P02-R05: 비차단 항목이 있더라도 C01–C06과 기존 준비 조건을 충족하면 ready_for_review가 가능하다. 해결되지 않은 필수 선택을 비차단으로 바꾸어 우회하지 않는다. 화면과 인계 자료는 동일한 unknowns에서 생성하며, 인계 자료 준비는 실제 전달이나 실행을 의미하지 않는다.'
]
(ROOT/'candidate/basis/f01-rules-v07.json').write_text(json.dumps(rules,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
edit('candidate/src/rules.mjs',"'f01-rules-v06.json'","'f01-rules-v07.json'")
edit('candidate/src/rules.mjs','    `[공통 행동 규칙 끝 — ${RULES.rules_version}]`',"    '[검토 상태 표시와 비차단 과제 인계]', ...RULES.presentation_handoff_rules,\n    `[공통 행동 규칙 끝 — ${RULES.rules_version}]`")
edit('candidate/src/contract.mjs',"    checks.push(checkResult('V06', v06));", """    const currentTasks = output.unknowns.filter(u => u.status === 'open' && !u.blocking);
    const c05 = output.completion.find(c => c.id === 'F01-C05');
    for (const task of currentTasks) {
      if (RULES.nonblocking_task_policy.require_c05_coverage && !c05?.unknown_ids.includes(task.id)) v06.push(`C05 must reference current nonblocking task ${task.id}`);
      if (!RULES.nonblocking_task_policy.allowed_resolution_methods.includes(task.resolution.method)) v06.push(`${task.id}: nonblocking task requires a later verification/resolution method`);
    }
    checks.push(checkResult('V06', v06));""")

# Controller and workflow use one validation implementation and the actual persisted review records.
(ROOT/'controller/review.mjs').write_text("export { validateReview, expectedOutput } from '../candidate/src/review-record.mjs';\n",encoding='utf-8')
edit('controller/session.mjs',"    await writeDecisionResponse(requestPath,{...request,response_path:responsePath});", "    await writeDecisionResponse(requestPath,{...request,response_path:responsePath});\n    gate.request_snapshot=store.writeBytes('review-request',await readFile(requestPath),'json');")
edit('controller/session.mjs',"            if(gate.known_violation)report.semantic=", "            report.review_evidence={request_record:gate.request_snapshot??null,response_record:gate.response_snapshot??null};\n            if(gate.known_violation)report.semantic=")
edit('controller/session.mjs',"...['workflow','contract','artifacts','display','rules']", "...['workflow','contract','artifacts','display','rules','review-record','review-status','handoff','presentation']")
edit('controller/session.mjs',"'candidate/basis/f01-rules-v06.json'", "'candidate/basis/f01-rules-v07.json'")
for name in ['controller/session.mjs','controller/plan.mjs']:
    edit(name,'semantic-review-rules-v04.raw.txt','semantic-review-rules-v05.raw.txt')

# The source prompt/reviewer blocks are rendered in a separate deterministic synchronization step.
print('Applied isolated core/controller policy changes; prompt synchronization pending.')
