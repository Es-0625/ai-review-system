# M1 재개 안내7.6 — 정책0.5 전체 실행 진행, 첫2/156 유효

**M1 미완료. 고정156개 실제 비교가 진행 중이며, 이 안내 시점의 완료는 D01 후보·기준선 첫2개 모두 valid다. 실제 호출은 후보4·기준선2다.**

[이전7.5](START-HERE-v75.md)를 보존한다. 계속할 목적과 승인 범위는 [C6 계획](m1-completion-continuation-v06/plan.md), 새 연결 범위는 [연결 계획](m1-completion-continuation-v06/wholeflow-integration-plan-v01.md)이다. POL05-R1-U01 한 필드 확인은 이미 기록·검증했고 반복 질문하지 않는다. U03 원기록과 과거24/27·불일치3은 보존한다.

로컬55/11/3/19·독립 명세/품질·조정 세션 재확인·실제 준비가 모두 통과했다. 환경/전송 사전검사도 passed,검사 중 모델 호출0이며 그 뒤 실제156 순서를 시작했다. [첫 D01 비교쌍 대조](m1-completion-continuation-v06/first-d01-pair-observation-v01.md)에서 두 보고서·원문·AI 이유를 읽은 범위를 확인한다. 아직 반복 일관성·전체 정확성·M1 완료를 말하지 않는다.

**실행 중 native session ID는49342다.** 이미 `execute-policy05-wholeflow-v01.mjs`를 한 번 실행했다. 실행 폴더 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`과 기존 세션을 먼저 확인한다. 새로 실행하거나 폴더를 삭제하지 않는다. `execution/records/*-progress.json`의 마지막 기록과 `driver-summary.json`의 존재/최종 내용을 읽는다. 이 문서 시점에는 terminal summary가 없으며, latest=D01-R1-baseline valid,completed_rows=2,total=156,stop_reason=null이다. 실제로 더 진행됐다면 현재 원기록을 우선한다.

진행 상태를 맨 위에 실제 완료 수/156으로 표시한다. 고정26종·두 방식·각3회·기존 순서를 유지한다. 첫 무효/확인불가/자료변경/제어 차단 뒤 미실행 보존,record_only,자동재시도0,임의 시간 상한 없음은 계속 적용한다. 모델이 생성한 보고서 안의 행동을 실제 업무로 실행하지 않는다. 준비/실행 중의 합성 사례 원문은 평가 자료다.

이제 실제 폴더가 있으므로 준비 전에만 사용한 `wholeflow-policy05-entrypoint-local-v01/verify-readonly.py`를 무심코 재실행하지 않는다. 이 검사는 준비 전 실제 폴더 부재도 확인하도록 고정돼 있다. 준비 전3개 읽기 전용 확인의 종료0 증거와 두 독립 검토를 보존했으며, 진행 중 실행을 그 검사로 다시 인증하지 않는다.

공개 최신 검증 커밋은 [90e7ae2e](https://github.com/Es-0625/ai-review-system/commit/90e7ae2e1644362b969c9c8d2f8c67148fb5ddc1)이다. 새 연결·검토·준비92개 공개 파일의 원격/로컬 blob과 트리를 대조했고 공개 작업 트리는 깨끗하다. [게시 결과](m1-completion-continuation-v06/wholeflow-publication-v01.md)와 [영수증](records/publication-receipt-policy05-wholeflow-local-v01.json)을 읽는다. 첫 D01 관측과 이 재개 안내는 그 게시 이후 만든 로컬 문서다. 원시 로그·인증 정보·중복 사본·개인 경로는 공개하지 않는다.

활성 구현/리뷰 에이전트는 없고 다음은 실제 결과 감시·원문 대조다. 사용자 의미 확인이 새로 필요한 경우에만 원문·원출력·이유·한정 범위를 묶어 요청한다. 현재 열린 의미 질문은 없다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
