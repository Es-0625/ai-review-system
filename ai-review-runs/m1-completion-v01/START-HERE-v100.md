# M1 재개 안내 10.0 — 공통 지침의 마지막 취소 경계 보완

**M1 미완료. 이번 A안 적용 6단계 중 3단계 완료. 4단계의 검사 기대 보완은 완료했으며 공통 지침 v03의 취소 경계를 수정 중이다. 새 실제 모델 평가는 아직 시작하지 않았다.** 이 단계 수는 M1 전체 완료율이 아니다.

[최신 품질 보완 기록](m1-completion-continuation-v10/prompt-overlay-review-checkpoint-v02.md)을 먼저 읽는다. [이전 안내 9.9](START-HERE-v99.md)와 원 검증·실패 기록은 유지한다.

| 구성요소 | 현재 고정 상태 |
|---|---|
| 관측 경로 wholeflow-observation-quality-v04 | 로컬 135/135, 명세 PASS, 품질 APPROVED |
| 검사 기대 wholeflow-scope-expectation-alignment-v01 / input-contract-v05 | 로컬 36/36, 명세 PASS, 품질 APPROVED. GitHub 001348d 반영 |
| 공통 지침 wholeflow-prompt-overlay-v01 | 로컬 69/69, 명세 FAIL PO-SPEC-001 보존 |
| 공통 지침 wholeflow-prompt-overlay-v02 | 로컬 73/73, 명세 PASS. 품질 검토에서 두 번째 완료 callback 뒤 취소 누락 확인 |
| 공통 지침 wholeflow-prompt-overlay-v03 | 위 한 건 수정 작업 중. 고정 결과·명세·품질 재검토를 확인하기 전에는 통합하지 않음 |

품질 검토자가 확인한 반례에서는 마지막 완료 callback이 취소 신호를 발생시켜도 성공이 반환됐다. 실제 전송의 원응답·측정 계수는 남지만 최종 상태가 부적절하다. v03은 원자료를 보존하면서 성공 반환 직전까지 취소를 반영하고, 최종 실패 요약이 선택되는지 검사한다. 지침·스키마·M07 정책·이전 혼합 상태 수정은 유지한다.

검토를 통과한 구성요소가 준비되면 [통합 범위](m1-completion-continuation-v10/observation-integration-boundaries-v01.md)에 따라 새 runner·Worker·환경·보고서 경계를 연결하고 준비·실행 진입점 및 고정 소스·검사 증거를 검증한다. [재개 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)을 만족한 뒤 새 고정 26종×3회×2비교군의 156개 실제 평가를 실행한다. 과거 CLOSED 시험의 중간부터 재개하거나 성공 결과를 합치지 않는다.

D10 한 필드·D11 한 근거 연결·관측 규약 A안은 이미 지정 범위로 확인됐다. 같은 확인을 다시 묻거나 다른 출력·R3-B·M1 전체 승인으로 확대하지 않는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 제한 없음은 유지한다.
