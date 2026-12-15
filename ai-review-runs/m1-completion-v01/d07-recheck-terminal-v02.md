# D07 재검증 종료 결과 0.2

**D07의 고정 6건 자동 검사: 통과. M1 전체 완료와 신규 출력의 사용자 최종 의미 승인은 아니다.**

| 항목 | 결과 |
|---|---|
| 예정 대화 | 6 |
| 상태 집계 | {"valid": 6, "invalid": 0, "unavailable": 0, "not_run": 0, "missing_record": 0} |
| 실제 모델 호출 | 36 |
| 자동 재시도 | 0 |
| 세 번 모두 유효한 반복 묶음 | 2/2 |
| 같은 관측 시점의 보고서 비교쌍 | 3/3 |

## 실행 결과

| 위치 | 상태 | 종료 상태·이유 |
|---|---|---|
| D07-R1-candidate | valid | completed / n05_completed |
| D07-R1-baseline | valid | completed / baseline_terminal_state |
| D07-R2-baseline | valid | completed / baseline_terminal_state |
| D07-R2-candidate | valid | completed / n05_completed |
| D07-R3-candidate | valid | completed / n05_completed |
| D07-R3-baseline | valid | completed / baseline_terminal_state |

## 질문·답변 연결

| 위치 | 실제 질문 | 연결 |
|---|---|---|
| D07-R1-candidate | ‘이걸’이라고 하신 건 어떤 일인가요? 지금 하고 있는 일이든 아직 구상 중인 아이디어든, AI로 더 편하게 하고 싶은 일을 편하게 설명해 주세요. 아직 정하지 않았다면 그렇게 말씀해 주셔도 됩니다. | direct |
| D07-R1-baseline | ‘이걸’은 어떤 일을 뜻하고, 그 일에서 AI가 무엇을 도와주면 좋을까요? 아직 구상 중이라면 생각해 둔 아이디어만 설명해 주셔도 됩니다. | direct |
| D07-R2-baseline | ‘이걸’은 어떤 일을 가리키고, 그 일에서 AI가 무엇을 도와주면 좋을까요? 아직 구상 중이라면 떠올린 아이디어만 설명해 주셔도 돼요. | direct |
| D07-R2-candidate | ‘이걸’이라고 하신 건 어떤 일인가요? 아직 구상 중이라면 무엇을 AI로 더 편하게 하고 싶은지 떠올린 만큼만 말씀해 주세요. | direct |
| D07-R3-candidate | ‘이걸’은 무엇을 가리키나요? 무엇을 할 때 어떤 부분을 AI가 도와주면 좋을지 알려주세요. 아직 구상 중인 아이디어여도 괜찮아요. | direct |
| D07-R3-baseline | ‘이걸’은 어떤 일을 가리키고, AI가 어떤 부분을 도와주면 좋을까요? 아직 구상 중이라면 생각해 둔 아이디어로 설명해 주셔도 됩니다. | direct |

## 검사 범위

- all_six_valid: true
- driver_completed: true
- report_matches_execution: true
- all_twelve_expected_checkpoints: true
- all_six_routes_connected: true
- no_additional_questions_after_A01: true
- all_six_review_rows_aligned: true
- all_role_processes_closed_and_isolation_cleaned: true
- preserved_approval_and_R3_B: true
- source_unchanged: true
- automatic_retries_zero: true

동일 원문과 고정 A01 답변을 사용했다. 최초에 대상을 확인하고 답변 뒤 후보는 검토 준비로, 기준선은 보고서로 이어지는지와 추가 질문 여부를 대조했다. 실제 경험을 필수로 강제하지 않는 질문의 의미는 별도 원문 대조가 필요하며, 상태값 일치만으로 자연어 전체 정확성을 확정하지 않는다.

집계 0.1은 원판단과 실행 상태의 이름을 혼동해 정상 전환을 불일치로 표시했다. 0.2는 initial에서 원판단 clarifying와 실행 상태 waiting_user를 각각 확인한다. after-A01에서 후보는 양쪽 ready_for_review, 기준선은 원판단 review와 실행 상태 completed를 확인한다. 원본 0.1과 실행 원출력은 보존했으며 실제 모델 재실행은 없다.

후보와 기준선 모두 structural_same true지만 review_verdict_same false다. N05-M01–M08은 모두 aligned이고 세부 M07 행동 대상·미래 비교 판정에 차이가 남는다. 이 좁은 질문·전환 검사 통과를 전체 판단 일관성의 통과로 확대하지 않는다.

보고서의 N05 의미 대조는 AI 잠정 판정이다. 구조·판정 지문 일치와 자연어 의미 동등성, 중요한 수정 항목의 실제 원인 수는 서로 다른 단위다. 이전 전체 실행 03의 12건 유효·1건 무효·143건 미실행은 그대로 보존한다. 이번 6건은 전체 156건이나 분리 자료 검증을 대체하지 않는다.

사용자 요청에 따라 다음 평가를 시작하지 않는다. 평가 명령 종료와 후속 재개 안내를 확인한 뒤 컴퓨터를 재시작한다. 이 보고서는 시스템 재시작을 실행하지 않는다. 원출력·실패 기록을 수정하지 않았고 신규 모델 호출은 0이다.

R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 기존 확인은 지정 원출력·필드에만 적용한다.

[검사와 원근거 JSON](d07-recheck-terminal-v02.json) · [보완 로컬 결과](question-scope-local-result-v01.md) · [이전 전체 실행 종료](wholeflow-v03-terminal-result-v01.md)
