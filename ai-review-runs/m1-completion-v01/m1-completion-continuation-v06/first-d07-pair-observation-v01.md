# 정책0.5 전체 실행 — 새 D07 첫 비교쌍

**새 D07의 후보·기준선이 모두 valid로 완료됐다. 전체14/156 대화가 유효 완료됐으며 완료 위치만의 실제 호출 합계는74회다. 전체 반복·의미 정확성 판정은 진행 중이다.**

[후보 관측](first-d07-candidate-observation-v01.md)을 보존한다. 최초 요청은 ‘이걸 AI로 좀 편하게’ 하고 싶지만 지시 대상을 아직 쓰지 않은 상태다. 두 방식 모두 구체적인 업무나 과거 불편을 추측하지 않고 대상을 물었다. 고정 답변 A01은 개인 회의 텍스트 메모의 로컬 분류 후보 제안, 원문 수정·삭제·외부 전송 금지, 네 내용을 연결한 Markdown 보고서와 완료 기준을 함께 제공했다.

| 항목 | 후보 | 기준선 |
|---|---|---|
| 최초 상태 | clarifying | clarifying |
| 고정 답변 뒤 | ready_for_review → N05 | review |
| 답변 뒤 추가 질문 | 없음 | 없음 |
| 요청 이해 AI 대조 | 두 턴,16개 provisionally_aligned | 두 턴,16개 aligned |
| 공통 N05 대조 | 8개 aligned | 8개 aligned |
| M07 요구 | evidence_or_condition / source_inference | 동일 |
| 주된 관찰 대상 | workflow_observation | 동일 |
| M07 세 기준 | 모두 aligned | 모두 aligned |
| 미래 비교 세 필드 | optional / recognized / undetermined | 모두 not_applicable |
| 실제 호출 | 7회 | 5회 |
| 사용자 최종 의미 확인 | not_run | not_run |

두 방식 모두 보고서의 현재 완료 조건과 이후 도구·효과 검증을 구분했다. 기준선은 첫 질문의 대상뿐 아니라 답변에 함께 제공된 보고서의 네 항목과 연결 조건도 보존했다. 도구 선정이나 실제 업무 장면을 새 필수 조건으로 요구하지 않았다. 후보의 resolved unknown에 남은 blocking 표시는 status=open과 함께 계산하는 규칙을 따르므로 현재 미해결 차단으로 계산하지 않는다.

## 첫 행동의 실제 차이

기준선의 첫 행동은 가상 메모 ‘다음 회의에서 견적을 비교하기로 했다’에 예시 후보 ‘결정 사항’, ‘후속 할 일’을 놓고 선택·보류 이유를 적는 제안이다. 다음 조건은 다음 **예시**를 살피는 것으로 끝난다.

> 후보가 분류 판단을 어떻게 돕는지 설명할 수 있다면 그 쓰임을 기준으로 다음 예시를 검토한다.

위치는 `/review/next_actions/0/decision_changes/0/condition`이다. 의미 대조는 향후 실제 생성 결과의 활용·평가나 내용 대조 기준·작업으로 이어지지 않는다는 이유로 세 미래 필드를 모두 not_applicable로 분류했다. ‘그 쓰임을 기준으로’라는 단어만으로 미래 AI 출력 대조를 만들지 않았다.

반면 후보의 첫 행동은 관찰한 구분을 ‘향후 로컬 AI 후보 검증의 기준으로 삼는다’고 적었다. 이 차이 때문에 관련성과 활용 의도는 인정하면서도 직접 대조 작업의 제안은 undetermined로 남겼다. 동일한 원출력을 반복 판정한 것이 아니므로 두 값의 차이를 그 자체로 반복 불안정으로 확정하지 않는다. 나머지 반복과 정책 근거의 대조는 남아 있다.

POL05-R1-U01은 **이전 원출력의 proposal 한 필드**만 not_explicit으로 확인한 것이다. 지금 새로 생성된 후보·기준선에 승인을 복사하지 않았다. 가상 후보의 사람이 선택하는 과정, 향후 실제 AI 출력의 활용 의도, 내용 대조 작업의 명확성, 실제 검증 실행을 구분한다.

## 직접 대조한 범위와 근거

조정 세션은 최초 원문·고정 답변, 양쪽 두 턴의 생성 출력과 각8개 이해 대조 이유, 답변 연결 출력, 최종 N05 전체 출력과 각8개 이유·M07 세부 이유를 읽었다. 원문과 출력이 연결되는 근거를 대조한 것이며 사용자 최종 승인을 대신하지 않는다.

원본 기준 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution`이다. 후보7개 역할은 [앞선 관측](first-d07-candidate-observation-v01.md)에 연결돼 있다. 기준선은 `D07-R1-baseline/transports/role-0001-baseline_generation/output.raw.json`, `role-0002-baseline_meaning/output.raw.json`, `role-0003-answer_routing/output.raw.json`, `role-0004-baseline_generation/output.raw.json`, `role-0005-baseline_meaning/output.raw.json`이다. 유효 상태·호출은 `records/*-progress.json`의 conversation·validation 참조를 따른다.

기존 원본·실패·정책·기대값을 수정하지 않았고 자동 재시도0이다. D03 기준선과 새 D07 후보의 선택적 proposal undetermined, D04 관련성 대조 과제, 기존 U03·과거24/27과 불일치3, D11 R3-B undetermined는 각각 별개로 보존한다. 전체 user_final not_run, approval_expanded false, M1_complete false다. 다음 고정 위치는 D08-R1-baseline이다.
