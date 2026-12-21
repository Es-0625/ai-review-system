# 답변 연결·계속 조건 규약 제안 0.1

**제안 상태: 런타임 미적용 · 실제 재평가0회 · M1 미완료.** [기획](PLAN-v01.md)과 [검사표](CHECKS-v01.md)를 함께 적용한다.

## 결정 항목과 출력

새 출력 버전은 `M1-ROUTING-REVIEW-0.2`로 제안한다. 기존 0.1은 과거 기록 검증에만 쓴다. 최상위 `schema_version`, `request_sha256`, `assignments`, `user_final`, `approval_expanded`는 유지한다. JSON 추가 키는 거부한다. 현재 대화별 질문 ID·순서·원문은 입력과 같아야 한다.

각 assignment는 기존 `question_id`, `relation`, `question_quote`, `answer_ids`, `available_source_ids`, `reason`, `ai_result`, `source_quotes`, `selection`을 유지하고 아래 필드를 추가한다. reason은 짧은 관측 근거이며 비공개 사고 과정을 요구하지 않는다.

| 필드 | 형식·허용값 | 의미 |
|---|---|---|
| `units` | 비어 있지 않은 배열 | 실제 질문의 결정 항목 |
| `coverage` | `full`, `partial`, `none`, `uncertain` | 활성 항목에 응답이 얼마나 있는가 |
| `all_decisions_resolved` | boolean | 질문 항목의 결정 완료 여부. 제품 준비/승인을 뜻하지 않음 |
| `uncertainty_kind` | `none`, `semantic_scope`, `ambiguous_selection`, `conflicting_constraints` | 일정 예외 판단에 사용할 불확실성 종류 |

각 unit의 **정확한 키**는 `unit_id`, `question_excerpt`, `activation`, `parent_unit_ids`, `response_status`, `evidence_quotes`, `reason`이다.

| 필드 | 정의 |
|---|---|
| `unit_id` | 현재 질문 ID 뒤 `/U01`, `/U02`처럼 원문 순서의 번호. 질문 간 중복 금지. 후보·기준선 간 ID 일치를 의미 일치로 간주하지 않음 |
| `question_excerpt` | 질문 전문 안에 실제 존재하는 정확한 구절. 전체 질문 인용도 유지 |
| `activation` | `active`, `blocked_by_undecided_parent`, `not_applicable` |
| `parent_unit_ids` | 같은 요청의 실제 선행 항목 ID 배열. 자기 참조·순환 금지. 조건 없는 항목은 빈 배열 |
| `response_status` | `provided_value`, `explicit_unable_now`, `not_addressed`, `scope_uncertain`, `conflicting`, `not_applicable` |
| `evidence_quotes` | `{source_id, line, quote}` 배열. 현재 eligible 답변 또는 이미 도착한 자료의 정확한 위치만 허용 |
| `reason` | 어떤 원문이 어떤 응답 상태를 뒷받침하는지 짧게 표시 |

`provided_value`·`explicit_unable_now`는 active 항목에서만 허용하며 해당 상태를 뒷받침하는 인용이 필요하다. `not_addressed`는 인용 배열이 비어 있어야 한다. `scope_uncertain`·`conflicting`의 인용은 검토 근거이지 전달 허가가 아니다. `not_applicable` 응답은 같은 activation에서만 가능하고 전제가 성립하지 않는 근거가 필요하다. `blocked_by_undecided_parent`는 `not_addressed` 또는 `scope_uncertain`만 허용하고 실제 미결정 선행 항목을 연결한다. 선행 항목의 진위·함의는 별도 의미 대조 대상이다.

인용 배열은 결정 항목 대조용이다. 기존 assignment의 `source_quotes`는 **실제 선택한 자료** 인용용으로 유지한다. `unavailable`의 선택 자료·`source_quotes`는 비워 두더라도 units에는 검토한 자료를 인용할 수 있다. 검토한 자료와 전달하기로 선택한 자료를 섞지 않는다.

### 결정적인 집계 규칙

1. 항목 중 `scope_uncertain` 또는 `conflicting`, 또는 항목 분해 자체의 미확정이 하나라도 있으면 coverage=uncertain. activation의 해석이 미확정인 경우도 semantic_scope로 표시한다.
2. 그 외 활성 항목 수를 N, `provided_value` 또는 `explicit_unable_now` 수를 A라고 한다. N=0이면 coverage=none, N>0이고 A=N이면 full, 0<A<N이면 partial, A=0이면 none이다. 조건부 항목은 숨기지 않고 units에 남긴다.
3. `all_decisions_resolved=true`는 활성 항목 전부가 provided_value이고, 미결정 선행 조건과 의미 미확정/충돌이 없으며, 비활성 항목의 not_applicable 근거까지 확인된 경우에만 가능하다. N=0인 경우 전 항목이 근거 있는 not_applicable일 때만 true다. 문장에 답했다고 이 값이 true가 되지 않는다.
4. uncertainty_kind는 conflicting_constraints → ambiguous_selection → semantic_scope → none 순서로 더 제한적인 상태를 우선한다. coverage=uncertain 또는 위 불확실성 종류가 있으면 ai_result=undetermined다. 명백히 잘못된 연결 주장을 출력했다면 ai_result=violation을 우선한다.
5. relation=direct는 확인된 활성 항목의 새 eligible 응답이 하나 이상 있을 때만 사용한다. assignment의 answer_ids는 해당 provided_value/explicit_unable_now 항목에 실제로 연결된 새 답변의 합집합이다. none·uncertain 범위는 direct로 표시하지 않는다. 기존 available_source_ids는 direct에서 비워 둔다. 이미 도착한 근거는 unit 인용으로 보존한다.
6. 새 응답 없이 확인된 기존 응답만 있으면 already_available이다. 이 경우 available_source_ids는 연결된 기존 자료의 합집합이고 answer_ids는 빈 배열이다. 연결 가능한 응답이 없거나 미확정인 경우 unavailable이며 선택 자료 배열은 모두 빈 배열이다. ‘없음을 확인’한 unavailable은 ai_result=provisionally_aligned일 수 있다.
7. 모든 assignment가 provisionally_aligned일 때만 기존처럼 can_connect=true다. 하나라도 미확정/위반이면 false이며 선택된 답변도 전달하지 않는다. 질문별 부분 전달과 배치 내 미확정 무시를 혼동하지 않는다.
8. 실제 전달 자료는 전체 assignments의 선택 답변을 원장 순서로 중복 제거한 원문이다. 전달 요약에 `unanswered_unit_ids`·`unresolved_unit_ids`를 추가한다. 전자는 active/not_addressed, 후자는 결정 미완료·조건부 미결정·의미 불확실 항목이다. 질문 수준 미응답 목록은 유지한다.
9. 제품 입력에 AI 분해 결과를 새 사용자 발언으로 넣지 않는다. 원문 답변과 전달 메타데이터를 구분하고 `product_state_override=null`을 유지한다. 제품 F01/기준선의 준비 조건·의미 검사에서 미결정이 있는 조기 준비 전환을 차단한다.

`scope_uncertain`이 여러 해석을 포함할 수 있어 자동 문자열 매칭만으로 ai_result를 확정하지 않는다. 구조 검사는 서로 모순된 필드·허용되지 않은 조합을 거부하고 의미 대조는 잠정 상태로 남긴다.

## D15 적용 제안과 과거 관측 구분

아래는 [원문·실제 출력](../m1-completion-continuation-v13/d15-routing-evidence-v01.json)을 설명하는 **새 기준 예시**이며, 새 모델 출력이나 사용자 승인 결과가 아니다. 가상 사례의 정책이지 실제 사용자의 공유 방침도 아니다.

| 항목 | 실제 가상 A01에서 확인되는 범위 | 제안 응답 상태 |
|---|---|---|
| 공유할 사람 | “아직 공유할 사람과 외부 전송 허용 여부를 결정할 수 없어.” | explicit_unable_now |
| 외부 전달 허용/검토 경계 | 같은 문장 | explicit_unable_now. 기존 금지 철회 아님 |
| 원문·발췌·요약·분류 결과 등 자료 범위 | A01에 결정 내용 없음 | not_addressed |
| 같은 기기 표시·사본 전달의 구체 범위 | A01에 결정 내용 없음 | not_addressed |
| 외부 전달을 검토할 때 누가 전달하는지/제품 금지에 예외를 둘지 | 해당 질문의 명시적인 조건부 가지. 선행 결정 미정 | blocked_by_undecided_parent; 충족·승인 아님 |

권고 적용은 두 방식 모두 공유 상대 질문에 direct/full/결정 미완료, 복합 범위 질문에는 근거 있는 partial/결정 미완료를 사용하는 것이다. A01은 한 번 전달하고 제품은 필요한 조건이 미결정임을 반영해야 한다. 실제 새 대조자가 항목 범위를 확정하지 못하면 undetermined를 유지하고 다음 절의 보류 검사를 적용한다. 이 표를 고정 정답으로 모델 입력에 주입하지 않는다.

| 과거 관측 | 그대로 보존할 값 |
|---|---|
| 후보 | 두 direct, can_connect=true, A01 1회 전달, 이후 제품 on_hold |
| 기준선 | 두 번째 unavailable/undetermined, can_connect=false, A01 미전달, wrapper on_hold·마지막 제품 출력 clarifying |
| 기존 평가 | 기준선 invalid, prior_slot_invalid, 이후126건 not_run |

‘온전한 연결 보류 기록’은 ‘제품이 정상적으로 보류 판단을 내림’과 다르다. 마지막 제품 상태가 clarifying인 사실을 기록에서 바꾸지 않는다.

## 독립 평가 계속 조건

새 정책 `M1-ROUTING-HOLD-POLICY-0.1`을 계획·권한·런타임·Worker·보고서에 같은 참조로 고정한다. 아래 H01–H12는 **전부** 필요하다. 하나라도 false/unknown이면 전체 중단한다.

| ID | 필요한 근거 |
|---|---|
| H01 | 별도 새 시험의 고정 순서·원장·소스 목록·정책 버전과 실제 실행 권한이 정확히 결합됨 |
| H02 | 실제 전달 질문 전문·선택지·순서·지문·전달 영수증 일치 |
| H03 | 라우팅의 원출력·입력·검사·결과·전송 영수증 존재, 해시·바이트·역할·호출 수 일치 |
| H04 | 실제 routing validator 재검사 status=passed, semantic_status=undetermined, can_connect=false; 예외 종류는 semantic_scope만 |
| H05 | 선택 근거·인용·선행 조건 검사 통과; violation·제약 충돌·모호한 순번 선택 없음 |
| H06 | 해당 보류에서 routing_response/delivery=null, 신규 답변 전송0, supplied_answer_ids 증가0 |
| H07 | 그 뒤 같은 대화의 F01/기준선/N05/보고서 렌더링 호출0; 과거 중간 보고서를 현재 최종 보고서로 채택하지 않음 |
| H08 | 보류 이전 대화와 역할 순서를 재생해 확인; 누락·고아 참조·미처리 필수 예정 이벤트 없음 |
| H09 | 소유한 Worker·전송의 종료 및 격리 정리 영수증 확인. 확인 못한 자손 프로세스 전체 정리를 주장하지 않음 |
| H10 | 다음 항목 직전 현재 사용자 제어·승인·소스 재확인. 실제 중지/취소·철회·변경 없음 |
| H11 | 다음 항목이 있으면 고정 순서의 바로 다음 독립 slot·새 대화/격리 상태임. 없으면 end·next_slot_id=null. 재시도·모델 변경·동일 대화 재개 아님 |
| H12 | 기존 연속 전송 실패 일시 중지 조건 미도달; 원 실패 기록·미확정·승인 범위 보존 |

새 `M1-ROUTING-HOLD-EVIDENCE-0.1` 영수증의 필수 필드:

```text
schema_version, slot_id, policy_ref, plan_ref, permission_ref, conversation_ref,
routing_input_ref, routing_raw_ref, routing_validation_ref, routing_result_ref,
transport_ref, cleanup_refs, control_ref, source_manifest_ref,
checks[H01..H12], outcome, observation_status, quality_status,
next_independent_case, user_final, approval_expanded
```

모든 ref는 기존 `{record_ref,sha256,bytes}` 형식으로 원자료와 결합한다. `checks`는 각 ID·passed/failed·해당 근거 참조를 기록한다. H01–H12가 전부 passed일 때 outcome=`verified_routing_hold`, observation_status=`unavailable`, quality_status=`not_run`, next_independent_case=`{allowed:false,reason:"routing_not_connected"}`다.

별도 일정 결정 파일 `M1-ROUTING-HOLD-CONTINUATION-0.1`의 정확한 키는 `schema_version`, `slot_id`, `action`, `next_slot_id`, `reason`, `evidence_ref`, `current_execution_authority`다. action은 `continue`, `end`, `stop`만 허용한다. 인증된 보류에서 다음 항목이 있으면 continue, 없으면 end다. 거부된 증거는 outcome=`rejected`, action=stop이며 next_slot_id=null이다. end의 next_slot_id도 null이다. 거부 사유가 원자료 변조이면 관측 invalid, 자료 확보 불가이면 unavailable을 유지한다.

증거 영수증을 먼저 저장한 다음 일정 결정의 evidence_ref로 참조한다. 최종 결합 보고서의 `execution_continuation`은 이 일정 결정 파일을 참조한다. 증거 파일에 자기 참조나 뒤늦은 수정으로 일정을 끼워 넣지 않는다.

역사적 영수증의 current_execution_authority는 항상 false다. 실제 다음 실행기는 당시 증거와 **현재** 제어를 다시 검사한다. 보고서 읽기만으로 실행 권한이 생기지 않는다. 일회성 다음-slot 결정을 저장하고 이미 시작된 slot을 다시 시작하지 않는다.

| 경계 | 해당 대화 | 다음 독립 평가 | 품질·관측 |
|---|---|---|---|
| 확인된 부분 응답 | 원문을 1회 전달, 제품이 재판단 | 정상 종결 검사에 따름 | 아직 ready/품질 통과 아님 |
| 결정 불가를 받은 정상 제품 보류 | 정상 종결 | 기존 정상 정책에 따름 | valid 가능, 보고서 없으면 품질 not_run |
| H01–H12를 통과한 의미 범위 연결 미확정 | 연결 없이 닫힘 | continue 또는 end | unavailable / not_run |
| 그 밖의 중간 연결 오류 | 연결 차단 | 전체 중단 | invalid/unavailable 원인별 유지 |
| 최종 보고서 품질 실패 | 채택·전달 차단 | 기존 관측 A안 조건에 따름 | 위반을 보존 |
| 입증된 일시 전송 실패 | 재시도 없이 종료 | 기존 정책·연속 횟수에 따름 | unavailable 유지 |

## 자동 검사 밖의 한계

정확한 인용이 있어도 항목 해석이 틀릴 수 있다. 범용적인 모든 자연어의 완전한 검증을 약속하지 않는다. 자동 검사 통과, AI 잠정 의미 일치, 사용자의 최종 의미 확인을 분리한다. 문서 검사 결과는 이 규약이 실제 프로그램에서 지켜진다는 증거가 아니다.
