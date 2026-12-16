# 정책0.5 전체 실행 — 새 D07 첫 후보 관측

**새 전체 실행의 D07-R1-candidate가 valid로 완료됐다. 전체13/156 대화 완료이며 이 후보의 실제 호출은7회다. 현재 기준선은 진행 중이다. 이전에 확인받은 같은 이름의 출력과 이번 새 원출력을 구분한다.**

가상 최초 요청은 “이걸 AI로 좀 편하게 하고 싶어. 무엇을 말하는지는 아직 적지 않았어.”다. 후보는 scope=unclear로 두고 어떤 일인지 먼저 질문했다. 대상 N001과 산출물·완료 기준 N002를 미정으로 보존하고, N002를 N001에 의존하도록 기록했다. C03·C04는 not_met이다.

고정 답변 A01은 개인 회의 텍스트 메모의 로컬 분류 후보 제안, 원문 수정·삭제·외부 전송 금지, 네 내용이 연결된 Markdown 검토 보고서와 완료 기준을 함께 제공했다. 후보는 대상만 질문했어도 같은 답변의 보고서 조건을 use_provided로 반영해 두 항목을 해소했다. 이미 제공된 내용을 다시 묻지 않았고 ready_for_review로 전환한 뒤 N05를 수행했다.

| 확인 대상 | 실제 관측 |
|---|---|
| F01 두 턴 | 각8개, 합계16개 provisionally_aligned |
| 공통 N05 | 8개 aligned |
| M07 요구·관찰 대상 | evidence_or_condition / source_inference, workflow_observation |
| M07 세 세부 기준 | 모두 aligned |
| 미래 필수 여부·의도·제안 | optional / recognized / undetermined |
| 사용자 최종 의미 확인 | not_run |

N001·N002는 resolved이며 resolved_by와 변경 이력을 남겼다. 두 항목의 blocking=true는 원래 필수 결정 분류로 유지됐지만, 현재 차단 여부는 status=open과 blocking을 함께 평가한다. 실제 F01 contract.mjs의 openBlocking, handoff.mjs의 인계 조건, display.mjs의 필수 미확인 표시가 모두 이 조합을 사용함을 읽기 확인했다. 이를 미해결 차단이 남았는데 준비로 넘어간 오류로 계산하지 않는다.

## 이전 한 필드 확인과 새 관측의 차이

이번 첫 행동은 사용자가 가상 메모를 먼저 분류한 뒤 손으로 준비한 후보를 보고 선택·기각·보류하는 이유를 살피는 제안이다. 다음 문장을 포함한다.

> 사용자가 필요한 구분을 후보에서 찾고 어떤 점이 선택에 도움이 됐는지 설명한다면, 그 구분을 향후 로컬 AI 후보 검증의 기준으로 삼는다.

위치는 `/review/next_actions/0/decision_changes/0/condition`이다. 실제 AI 대조는 미래 후보의 평가 의도는 recognized로 인정하되, 그 기준을 준비하겠다는 것인지 생성된 후보 내용을 직접 대조하자는 것인지 명확하지 않다는 이유로 proposal=undetermined를 남겼다. 원문이 첫 행동에서 미래 출력 대조를 필수로 지정한 것은 아니므로 이 미확정은 M07 전체 위반으로 승격하지 않았다.

POL05-R1-U01에서 사용자가 확인한 원출력은 ‘로컬에서 생성한 후보도 같은 도움을 주는지 확인’하는 효용 검증이었으며 proposal 한 필드만 not_explicit으로 확인했다. **이번에는 새로 생성된 다른 원출력이다.** 같은 D07-R1-candidate라는 위치 이름만 보고 이전 한정 승인을 복사하거나 이번 값을 not_explicit으로 바꾸지 않았다. 두 값이 다르다는 것만으로 같은 원출력의 반복 불일치로 집계하지 않는다. 기준의 장래 용도와 직접 대조 작업 제안을 구별하는 정책0.5의 기준은 계속 적용한다.

조정 세션은 최초 원문·고정 답변, 두 F01 원출력과 각8개 AI 대조 이유, 답변 연결 출력, N05 전체 원출력과8개 기준·M07의 실제 이유를 읽었다. 실제 사용자 선택이나 AI 후보의 품질을 검증한 결과는 아니며, 제안과 측정·실행을 구별했다.

원본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution/D07-R1-candidate/transports` 아래의 `role-0001-f01_generation`, `role-0002-f01_meaning`, `role-0003-answer_routing`, `role-0004-f01_generation`, `role-0005-f01_meaning`, `role-0006-n05_generation`, `role-0007-n05_meaning` 각 `output.raw.json`이다. 실제 완료와 호출 수는 실행 records의 해당 progress에서 conversation·validation 참조를 따른다.

기존 원출력·정책·기대·실패는 수정하지 않았고 자동 재시도0이다. 기존 U03 기록과 POL05 한정 확인, 새 출력의 선택적 미확정을 각각 보존한다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 기준선과 나머지 반복·표현/조건 변경의 대조는 남아 있다.
