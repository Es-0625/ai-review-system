# M1 재개 안내8.2 — 기준선 계약 보완 검토 완료

**M1 미완료. 기준선의 일반 계약 보완은 로컬26개 검사와 별도 명세·품질 검토를 통과했다. 새 전체 실행 연결을 로컬에서 보강 중이며 실제 모델 재호출은 하지 않았다.**

[이전8.1](START-HERE-v81.md), [실제 시험 종료 결과](m1-completion-continuation-v06/wholeflow-terminal-summary-v01.md), [AC01–AC08](m1-remaining-acceptance-v15.md)을 보존한다. 원실험은 valid17/invalid1/not_run138, 호출85·자동 재시도0·실제 native exit1로 종료됐다. 예전 실행 명령을 다시 호출하거나 원실험 폴더를 이어 쓰지 않는다.

현재 읽을 문서는 [로컬 보완 결과](m1-completion-continuation-v07/baseline-contract-local-result-v01.md), [명세 검토](m1-completion-continuation-v07/baseline-contract-spec-review-v01.md), [품질 검토](m1-completion-continuation-v07/baseline-contract-quality-review-v01.md), [새 전체 연결 계획](m1-completion-continuation-v07/wholeflow-connection-plan-v01.md)이다. 구현 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/baseline-contract-alignment-v01`과 `wholeflow-baseline-workflow-proposal-v11`이다.

새 작업은 검토된 baseline v11을 별도 conversation/controller/environment/report/entrypoint로 연결한다. 기존 규칙·제어·호출 집계·실패 차단·의미 정책0.5는 유지한다. 새 계약과 기존 prompt를 소스 의존 목록에 묶고 실제 adapter 경로와 누락·변경 차단을 검사한다. 이 작업의 실행자는 실제 환경/인증/probe/모델 호출이나 원래 실행 폴더의 변경을 하지 않는다. 아직 만들어지지 않은 전체 연결 증명을 통과로 표시하지 않는다.

사용자에게 보낸 [WHOLE05-D02-U01](m1-completion-continuation-v07/d02-scope-user-review-v01.md)은 새 D02 최초 원출력의 scope 한 필드에 한정하며 아직 응답 전이다. 기대표를 바꾸거나 새 출력으로 승인을 복사하지 않는다. 기존 한정 확인을 다시 묻지 않는다.

검증된 공개 기록 [57b86bdc](https://github.com/Es-0625/ai-review-system/commit/57b86bdc5e98b9b48716aeb9917fb61520cb0f04)는 종료 결과까지 반영했다. [그 공개 확인서](m1-completion-continuation-v06/terminal-publication-v01.md)를 보존하며 이 새 로컬 보완 묶음은 따로 공개·검증한다. 원시 전송·인증 로그·중복 실행 사본·개인 경로는 공개하지 않는다.

D04 관련성 대조, 새 D03 기준선·D07 후보의 선택적 미확정, U03·과거24/27/불일치3·POL05-R1-U01의 과거 한 필드 확인·D11 R3-B undetermined·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다.
