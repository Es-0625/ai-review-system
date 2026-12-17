# M1 재개 안내 10.1 — 공통 지침 검토 완료와 실행 경로 연결

**M1 미완료. 이번 A안 적용 6단계 중 4단계를 완료했다. 실행 제어기·보고서 연결을 시작했으며 새 실제 모델 평가는 아직 시작하지 않았다.** 이 단계 수는 M1 전체 완료율이 아니다.

[공통 지침의 최종 검증·독립 검토 결과](m1-completion-continuation-v10/prompt-overlay-local-result-v01.md)와 [남은 AC01–AC08](m1-remaining-acceptance-v21.md)을 기준으로 이어간다. [이전 안내 10.0](START-HERE-v100.md), 원 출력·원판정·실패 기록은 보존한다.

| 이번 적용 단계 | 상태와 근거 |
|---|---|
| 1. 사용자 확인 범위 기록 | 완료. D10 한 필드, D11 한 연결, 관측 규약 A안만 확인 |
| 2. 최종 관측·품질 분리 구현과 로컬 검사 | 완료. 관측 v04 고정 135/135 |
| 3. 관측 경로 독립 검토 | 완료. 명세 PASS, 품질 APPROVED |
| 4. 검사 기대 정합성과 공통 근거 지침 | 완료. scope 36/36·명세 PASS·품질 APPROVED, 공통 지침 v03 76/76·명세 PASS·품질 APPROVED |
| 5. 통합·사전검사·새 고정 실제 평가 | 진행 중. 제어기·Worker·환경·보고서 연결부터 작성. 진입점·소스·검사 증거·실제 평가 미완료 |
| 6. 실제 의미·일관성 결과와 남은 완료 조건 | 미완료. 새 결과 및 이후 독립 자료 검증·필요한 한정 사용자 확인을 반영해야 함 |

공통 지침 v01의 혼합 상태 불일치와 v02의 마지막 취소 경계 실패를 보존했다. v03은 두 문제를 수정했고 일반 지침·스키마·M07 정책·원 전송 계수는 유지했다. 로컬 검사 통과는 실제 모델의 의미 정확성 또는 M1 승인으로 간주하지 않는다.

현재 연결 대상은 `wholeflow-observation-quality-v04`, `wholeflow-scope-expectation-alignment-v01` 및 `wholeflow-input-contract-v05`, `wholeflow-prompt-overlay-v03`이다. 새 `wholeflow-observation-wiring-v01`과 `wholeflow-observation-integration-v01`에서 실행 경계와 가상 통합 검사를 진행한다. 명세와 품질 검토를 모두 통과한 뒤 [통합 명세](m1-completion-continuation-v10/observation-integration-boundaries-v01.md)의 준비·실행 진입점 및 고정 증거 작업으로 이어간다.

[실제 재개 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)이 충족되면 새 폴더에서 26종×3회×2비교군의 156개 실제 평가를 실행한다. 온전한 최종 품질 실패는 실패 관측으로 비교에 남기되 제품 채택·전달은 차단한다. 중간 질문·형식·검사 누락·전송·제어·무결성 실패는 계속 전체 중단한다. 과거 CLOSED 시험의 중간부터 재개하거나 과거 성공 결과와 합치지 않는다.

현재 D10·D11 확인과 관측 A안의 답변을 다시 요청하지 않는다. 새로운 최종 의미 판단이 필요하면 원문·실제 출력·권고·정확한 확인 범위를 별도로 제시한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 제한 없음은 유지한다.
