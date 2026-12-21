# 복합 답변 연결·독립 평가 계속 조건 적용 0.1

**M1 미완료. 이번 범위는 별도 사본의 구현과 로컬 검사다. 실제 모델 재평가·환경의 실제 연결 확인(probe)·닫힌 시험 재개는 포함하지 않는다.**

[기획 원본](../m1-completion-continuation-v14/PLAN-v01.md), [규약 원본](../m1-completion-continuation-v14/CONTRACT-v01.md), [검사 명세 원본](../m1-completion-continuation-v14/CHECKS-v01.md)은 변경하지 않았다. 구현 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01`이다. 최종 검사 수와 미완료 범위는 별도 RESULT.md에 기록한다.

## 실제 변경 범위

| 위치 | 적용 내용 |
|---|---|
| routing/prompt.txt·contract.mjs·reply-ledger.mjs | M1-ROUTING-REVIEW-0.2. 질문의 결정 항목, 응답 범위, 결정 완료, 불확실성 종류를 함께 검증한다. |
| routing/provider.mjs·f01-reply.mjs·baseline-reply.mjs | 후보·기준선이 같은 새 검증기를 거친다. 새 답은 원장 순서로 한 번 전달하며 미확정 배치의 부분 전달은 금지한다. |
| conversation/conversations.mjs | can_connect=false이면 해당 대화의 후속 제품·검토 호출을 중지한다. |
| observation/conversation-integrity.mjs·observer.mjs | 실제 질문·답변·역할 순서를 재생한다. 마지막 제품 상태와 평가 wrapper 보류를 구분한다. |
| observation/routing-hold-evidence.mjs·cleanup-evidence.mjs | H01–H12의 원자료를 대조하고 별도 인증 또는 거절 기록을 만든다. |
| controller/runner.mjs·routing-hold-policy.* | 인증된 semantic_scope 보류만 다음 고정 독립 항목으로 이동한다. 기존 전송 실패 횟수를 증가·초기화하지 않는다. |
| controller/inspection-worker.* | 소유한 검사 Worker의 계획·권한·소스·검사 대상과 생성→결과→종료 기록을 결합한다. |
| controller/report.mjs·entrypoint/final-report.mjs | 보류는 unavailable/not_run으로 남기며 검증 근거와 과거 일정 결정을 구분한다. 보고서 저장 경계에서도 원자료를 재확인한다. |
| entrypoint/* | 향후 실행 준비·환경 검사·제어기·최종 보고 검사가 새 적용본을 참조하도록 분리했다. 실제 활성화 권한은 새로 만들지 않았다. |

기획의 기존 실행 스크립트 위치 설명과 달리 실제 준비·실행 파일은 `records/m1-v01/prepare-independent-wholeflow-v01.mjs`, `execute-independent-wholeflow-v01.mjs`에 있었다. 해당 파일을 읽고 별도 entrypoint 사본에 연결했으며 기존 스크립트는 수정하지 않았다.

## 응답과 결정, 의미와 구조

`explicit_unable_now`는 질문에 대한 응답이다. 결정 완료를 뜻하지 않는다. 복합 질문 중 일부만 답했다면 `partial`, 나머지는 `not_addressed`로 남긴다. 조건부 가지는 실제 선행 항목에 연결한다. 항목 자체의 응답 상태와 질문을 어떻게 나눌지에 대한 `semantic_scope` 불확실성은 별도다. 확정된 선행 응답을 지우지는 않지만, 배치의 불확실성이 해소되기 전에는 답변을 전달하지 않는다.

이미 도착한 자료를 선택한 `already_available`도 해당 자료의 정확한 인용을 유지한다. 미래 답변, 없는 출처·행, 잘못된 순번, 순환 선행 조건, 집계 모순을 거부한다. 출력에 근거 인용이 있다고 자연어 의미까지 정확하다고 판단하지 않는다. AI의 잠정 대조와 사용자 최종 의미 확인을 유지한다.

## 보류 인증과 거절 기록

인증된 보류는 `M1-ROUTING-HOLD-EVIDENCE-0.1`에 H01–H12를 모두 passed로 기록한다. 원본 의존 파일의 지문 목록 `verified_dependencies`를 포함하며, 별도 `M1-ROUTING-HOLD-CONTINUATION-0.1` 파일이 evidence_ref로 참조한다. 다음 항목이 있으면 continue, 마지막이면 end다. 두 기록의 과거 일정 확인은 현재 실행 권한이 아니다.

인증 실패는 outcome=rejected, action=stop, next_slot_id=null이다. 확인하지 못한 H 조건을 passed로 만들지 않고 failed/not_certified로 남긴다. 원자료의 모순·변조는 invalid, 자료 확보 불가·현재 제어 중단은 unavailable로 기록한다. 거절 기록은 진단 자료이며 실패한 원자료를 성공으로 재해석하지 않는다.

전체 고정 원장·일정, 실제 역할 호출 순서, 남은 일정 이벤트, 보류 후 추가 호출 여부를 대조한다. Worker와 전송 원본의 종료·격리 정리 기록도 확인한다. 소유한 프로세스와 격리 폴더의 관측 범위만 주장하며 관측하지 않은 자손 프로세스 전체 종료는 주장하지 않는다. 실패 횟수는 앞선 정상 관측 또는 보류·전송 실패 기록으로 재계산한다.

마지막 제품 출력이 clarifying인 경우 제품 상태 waiting_user와 wrapper의 on_hold를 별도로 기록한다. 이를 정상 제품 보류로 바꾸거나 품질 성공으로 세지 않는다. 정상 제품 보류, 최종 보고서 품질 실패 뒤 독립 평가 계속, 일시 전송 실패 뒤 계속이라는 기존 경계는 유지한다.

## 로컬 검사와 실제 실행의 경계

`run-checks.py`는 지정한 검사 파일만 실행하고, 파일 누락·빈 결과·중간 종료·TAP 완료 집계 누락·검사 중 소스 변경을 실패로 처리한다. 각 실행은 새 proof 폴더에 계획·출력·요약을 남기며 실패 기록을 덮어쓰지 않는다. 테스트의 모의 모델과 실제 검사 Worker는 구분한다. 검사 Worker 실행을 모델 평가 횟수로 세지 않는다.

새 source-manifest는 기존에 고정한 261개 의존 파일과 새 적용본의 런타임 파일을 함께 확인한다. 이 파일 목록은 테스트 실행 때의 원본 보존·소스 일치를 위한 것이며, 새 실제 평가 권한이 아니다. 미래 entrypoint는 새 계획·권한·로컬 증명·환경 검사와 결합해야 한다. 이번에는 실제 실행 계획/권한, live probe, 모델 평가를 생성하거나 실행하지 않는다.

기존 실제 평가 30/156건(유효29·무효1·관측 불가0·미실행126)은 닫힌 원기록이다. 이번 로컬 모의 결과를 해당 분모에 더하거나 D15 실패를 사후 수정하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
