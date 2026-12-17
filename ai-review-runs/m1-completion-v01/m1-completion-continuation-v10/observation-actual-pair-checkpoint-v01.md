# 새 실제 비교 — D01 첫 쌍의 중간 기록

**고정156개 중 첫 D01 후보·기준선2개 대화는 모두 관측 valid, AI 품질 provisionally_aligned다. 전체 실행과 M1은 미완료다.** [원 기록 연결](observation-actual-pair-checkpoint-v01.json)은 해당 두 완료 행만 동결한 중간 스냅샷이다. 이후 호출 수·진행 상태를 이 파일의 값으로 추정하지 않는다.

후보는 요청 이해부터 검토까지4호출, 기준선은2호출로 이 두 대화의 관측 완료분은6호출이다. 현재 진행 중인 다른 사례를 포함한 전체 사용량으로 표시하지 않는다. R01 3회 일관성·R02/R03·전체 비교·정확성·고유 문제 수·후보 우월성은 아직 판단하지 않았다. provisionally_aligned는 AI 대조이며 사용자 최종 의미 확인이 아니다.

[검토된 실행 경로](observation-entrypoint-local-result-v01.md)와 [고정 계획](observation-fixed156-plan-v01.md)으로 verify·prepare·실제 환경/전송 검사를 통과한 뒤 진행했다. [시작 기록](observation-actual-start-checkpoint-v01.md) 및 원 stdout/stderr/exit·실패는 보존한다. 같은 stage 재시도나 과거 CLOSED 시험의 성공 결합은 없다.

실행 중에는 [재개 안내10.6](../START-HERE-v106.md)의 확인 순서를 따른다. 최종 driver-summary와 실제 프로세스 종료 기록이 나오기 전에는 전체 완료를 발급하지 않는다. 비용 record_only·자동 재시도0·전체 임의 시간 제한 없음. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
