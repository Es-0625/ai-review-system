# M1 재개 안내 10.5 — 검토를 통과한 새 실제 평가 경로

**M1 미완료. A안 적용 6단계 중 4단계 완료, 5단계의 실행 연결·진입점·source/proof 검증과 독립 검토를 통과했다. 다음은 새 156개 실제 비교의 고정과 사전검사다.** 이 단계 수는 M1 전체 완료율이 아니다.

[진입점 결과](m1-completion-continuation-v10/observation-entrypoint-local-result-v01.md)와 [AC01–AC08 상태표 2.3](m1-remaining-acceptance-v23.md)을 먼저 읽는다. [이전 안내 10.4](START-HERE-v104.md) 및 원본·실패·원판정을 보존한다.

| 대상 | 확인 상태 |
|---|---|
| 관측 v04 / scope 정합성 v01 / 공통 지침 v03 | 로컬 검사·명세·품질 검토 통과 |
| 실행 연결 v02 | 고정 로컬 53/53, 명세 PASS, 품질 APPROVED |
| 진입점 v01 | 로컬53/53, 명세 FAIL Important1을 원본 그대로 보존 |
| 진입점 v02 / source·proof v02 | 고정58/58, source249·8역할 조립, 명세 PASS, 품질 APPROVED |
| 새 실제 비교 | 고정 준비 단계. 환경·전송·모델 실행 통과를 아직 주장하지 않음 |

다음 실제 대상은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01`이다. component v02는 실제 평가를 이미 한 번 했다는 뜻이 아니다. 새 고정 실행 기록은 `m1-completion-continuation-v10/observation-fixed156-v01`에 저장한다. 준비·실행 명령은 `prepare-observation-wholeflow-v02.mjs`, `execute-observation-wholeflow-v02.mjs`이며 실제 시작 전 고정 기록·원본·현재 조건을 확인한다.

26종·각3회·후보/기준선156개와 입력·순서·사용자 답변·R02 확인을 유지한다. 승인된 A안은 온전한 FINAL 품질 오류를 실패 관측으로 남기고 다음 독립 사례를 허용한다. 잘못된 보고서의 채택·전달은 차단하며 F01·중간 질문·전송·형식·검사 누락·현재 제어 오류는 중단한다. 관측 완료와 품질 통과를 구분한다.

남은 순서는 새 고정 계획 → verify/prepare/환경·전송 사전검사 → 실제156 비교·집계 → 필요한 한정 의미 확인과 분리된 새 자료 → AC01–AC08 최종 판단이다. 기존 CLOSED 시험을 재개·결합·재판정하지 않는다. 과거 한정 승인을 새 결과나 M1 전체로 확대하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리, 비용 record_only, 자동 재시도0, 전체 실행 임의 시간 제한 없음.
