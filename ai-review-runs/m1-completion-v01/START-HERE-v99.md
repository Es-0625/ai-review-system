# M1 재개 안내 9.9 — 공통 지침 명세 보완 중

**M1 미완료. 이번 A안 적용 6단계 중 3단계 완료. 4단계의 검사 기대 보완은 검토까지 마쳤고, 공통 지침은 명세 보완 1건을 새 버전에서 수정 중이다. 새 실제 모델 평가는 아직 시작하지 않았다.** 이 단계 수는 M1 전체 완료율이 아니다.

[공통 지침 보완 기록](m1-completion-continuation-v10/prompt-overlay-review-checkpoint-v01.md)을 먼저 읽는다. [이전 9.8](START-HERE-v98.md)은 검사 기대 보완 시점으로 보존한다.

- 관측 경로 `wholeflow-observation-quality-v04`: 로컬 135/135, 명세 PASS, 품질 APPROVED.
- 검사 기대 `wholeflow-scope-expectation-alignment-v01` 및 `wholeflow-input-contract-v05`: 로컬 36/36, 명세 PASS, 품질 APPROVED. [공개 확인](m1-completion-continuation-v10/scope-expectation-publication-v01.md), GitHub 기준 커밋 `001348d`.
- 공통 지침 `wholeflow-prompt-overlay-v01`: 로컬 69/69, **명세 FAIL PO-SPEC-001(P2)**. 혼합 factory 실패·unavailable trace의 종료 요약 우선순위가 작성기와 읽기 검사에서 다름. 원본·실패 유지.
- `wholeflow-prompt-overlay-v02`: 위 한 건 수정 작업을 시작함. 재개 시 실제 result·고정 증거·명세 재검토·품질 검토를 확인하고 작성 중인 파일을 완료 근거로 쓰지 않음.

v02 검토를 마치면 [통합 범위](m1-completion-continuation-v10/observation-integration-boundaries-v01.md)에 따라 새 실행 중 경계와 준비·실행 진입점·소스·로컬 증거를 연결한다. [재개 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)이 갖춰진 새 고정 26종×3회×2비교군의 156개 시험을 환경·전송 사전검사 후 실행한다. 과거 성공 결과를 합치거나 CLOSED 시험의 중간부터 재개하지 않는다.

확인된 사용자 답변을 다시 묻지 않는다. D10은 지정 원출력의 scope 한 필드, D11은 지정 근거 연결과 위반 해석, A안은 온전한 최종 품질 실패의 관측·진행 경계만 확인됐다. 다른 출력이나 M1 전체 의미 승인으로 확대하지 않는다. 새로 필요한 의미 확인은 실제 원문·출력·이유와 함께 구체적인 항목으로 제시한다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성→정확성→비용관리, 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 제한 없음은 유지한다.
