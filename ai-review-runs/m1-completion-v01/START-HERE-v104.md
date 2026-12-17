# M1 재개 안내 10.4 — 부분 보고서 검증 보완

**M1 미완료. A안 적용 6단계 중 4단계 완료, 5단계의 진입점 v01이 로컬 53/53·8개 역할 증거 연결을 통과했다. 독립 명세는 Important 1건으로 FAIL이며, 원본을 보존하고 v02에서 보완 중이다. 실제 모델 평가는 미착수다.** 이 단계 수는 M1 전체 완료율이 아니다.

[진입점 결과와 보완 범위](m1-completion-continuation-v10/observation-entrypoint-checkpoint-v01.md)를 먼저 읽는다. [이전 안내 10.3](START-HERE-v103.md), [AC01–AC08 상태표 2.2](m1-remaining-acceptance-v22.md)와 기존 원본·실패·원판정은 보존한다.

| 대상 | 현재 상태 |
|---|---|
| 관측 v04 / scope 정합성 v01 / 공통 지침 v03 | 각각 로컬 검사·명세·품질 검토 통과 |
| 실행 연결 v02 | 고정 로컬 53/53, 명세 PASS, 품질 APPROVED |
| 준비·실행 진입점 v01 / source·proof v01 | 별도 새 로컬 53/53, source 249개·8개 역할 조립 통과. 독립 명세 OE-SPEC-001 FAIL |
| 준비·실행 진입점 v02 / source·proof v02 | 새 버전에서 부분 진단행의 과거 상태 검사 보완 중. 로컬 검사·독립 검토 미완료 |
| 실제 환경·전송 사전검사 / 새 156개 비교 | 미착수. 실제 폴더 미생성 |

OE-SPEC-001은 실패용 observation에 없는 두 과거 상태 필드를 요구해, 확인 가능한 품질·호출 이력을 가진 부분 보고서까지 거절하는 문제다. v02는 현재 valid 행의 기존 보호를 유지하면서 unavailable 진단행의 필드 부재를 보존해야 한다. 부분 보고서 검증이 통과하더라도 현재 진행 차단과 관측 미완료는 유지한다. 원 기록에 false를 채워 해결하지 않는다.

새 작업 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01`의 `prepare-observation-wholeflow-v02.mjs`, `execute-observation-wholeflow-v02.mjs`, `wholeflow-observation-entrypoint-v02`, `wholeflow-observation-source-v02`, `wholeflow-observation-proof-v02`다. 기존 v01과 검토·고정 증거는 수정하지 않는다. 향후 첫 실제 대상 `wholeflow-observation-actual-v01`은 아직 사용하지 않았다.

다음 순서는 좁은 실패 재현·수정 → 새 고정 로컬 검사와 원본 보존 → 명세 재검토 → 독립 품질 검토 → 새 실제 계획 고정·환경/전송 사전검사 → 26종·각 3회·양 비교군 156개 평가 → 남은 의미·일관성·독립 자료·AC01–AC08 판단이다. 기존 통과 결과를 새 시험과 합치거나 실패한 실제 시험을 중간부터 재개하지 않는다.

현재 사용자 확인은 추가로 요청하지 않는다. D10·D11의 한정 확인과 A안 선택을 다른 결과나 M1 전체 승인으로 확대하지 않는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리, 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 제한 없음.
