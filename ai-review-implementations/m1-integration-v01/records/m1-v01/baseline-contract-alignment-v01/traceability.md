# Baseline 계약과 생성 지시문 연결

판정 기준은 변경하지 않았다. 실제 이전 지시문은 `wholeflow-baseline-proposal-v02/baseline-prompt.txt`, `OUTPUT_SCHEMA`의 전체 `BaselineTurn` 스키마, 마지막의 `Return one JSON object matching OUTPUT_SCHEMA. Tools are disabled.` 문장으로 구성된다. 원본 지시문과 스키마의 동등성은 최종 로컬 시험에서 확인했다. 스키마는 필드 모양·열거값·최소 길이를 표현하지만 아래의 입력 의존 관계와 여러 필드 사이의 관계를 모두 표현하지 않는다. 아래 표의 “명시 부족”은 해당 관계에 관한 설명의 부족이며 의미 오류의 유일 원인이라는 주장은 아니다.

| 검사 / 실제 코드 | 기존에 모델이 볼 수 있던 조건 | 스키마만으로 표현되지 않는 관계 또는 경계 | 새 일반 계약 |
|---|---|---|---|
| M1-B01 — `baseline-validator.mjs` 17–19, `contracts.mjs` strictParse/shapeErrors | 객체 하나, OUTPUT_SCHEMA, 필드 모양·열거값·닫힌 속성 | 중복 JSON 키, 유효한 UTF-8, 유한 수·정수 정밀도 경계는 파서에서 검사한다. 추가 상태·승인 필드는 금지한다. | BC01 |
| M1-B02 — validator 21–32 | INPUT_SHA256 사용, source_id_map 사용, prior_turns는 사용자 근거가 아님 | 현재 request_id/turn_id/정확한 입력 바이트 해시 일치. 입력의 출처 순서별 SRC 매핑, 원본 출처·행·이전 턴·전달 질문 ID의 중복 금지, 이전 raw 해시 일치는 입력 제공자 책임이며 모델이 고칠 대상이 아니다. | BC01–BC02; 제공자는 기존 검사 유지 |
| M1-B03 — validator 33–34, common `checkRefs` | 출처 ID와 행 연결 | 참조하는 SRC와 범위 내 모든 실제 행의 존재, 올바른 시작·끝 관계. 스키마의 정수·최소값은 현재 입력의 실제 행 집합을 알지 못한다. | BC02 |
| M1-B04 — validator 35–42 | SUM 연속 ID, 종류 구별, 미해결 핵심 해석 보존 | 질문 ID 중복 금지. summary의 user_statement/provided_claim/inference는 source_refs 필수, inference/proposal은 reasoning 필수. 비핵심 proposal도 설명이 필요하다. | BC02–BC03 |
| M1-B04 — validator 42–51 | review/null 및 분기 필드는 일부 명시됨 | review에 goal·done_criteria 존재, critical inference/proposal/unknown 금지. 각 상태별 질문·차단·재개 필드의 정확한 비움/채움 관계. out_of_scope의 blockers는 필수도 금지도 아니다. | BC04 |
| M1-B05 — common `coverage` | 요청 항목 다룸 여부와 unmet 이유만 일반적으로 안내 | field ∈ {goal,key_conditions,done_criteria} **또는** critical=true인 SUM 집합을 정확히 한 번씩만 포함. 선택 항목의 추가도 실패. addressed는 실제 finding/action와 null 이유, unmet은 비어 있지 않은 이유가 필요하다. | BC06 |
| M1-B05 — validator 59–67, common `sequence`/`referenceList`/`checkAcyclic` | baseline은 필요한 new 과제만 작성 | FND/CFL/TSK/ACT 배열별 연속 ID, 기존 ID 참조와 중복 금지, 모든 task의 new/null/object 관계, 순환 없는 의존, 차단 여부와 nonblocking_reason의 대응. | BC02, BC07 |
| M1-B06 — common `classification`/`criteria` | 고정 목적 문구와 NR01–04 스키마 | NR01–04 각각 정확히 한 번, NR01/02/04 필수 적용. automation_proposal/mixed에서 NR03 필수 적용. 적용 여부와 finding 유무, 동일 criterion_id와 역참조의 양방향 일치. | BC05 |
| M1-B06 — common `findings` | 주장 종류·참조를 스키마에 따름 | user_statement/provided_claim/inference의 supports 및 inference/proposal의 reasoning 요구. 스키마는 빈 supports와 nullable reasoning을 각각 허용하므로 종류와의 조건 관계는 별도 검사다. | BC03 |
| M1-B06 — common `conflicts`/`citedLineSignature` | 상충 근거 보존, 2개 이상의 sides 모양 | 공백 제거한 주장·시간 범위와 실제 인용 행 집합이 모두 같으면 중복 쪽이다. 참조를 나누거나 겹쳐도 같은 행 집합이면 동일하다. task_refs는 실제 과제를 가리킨다. | BC02, BC07 |
| M1-B06 — common `disposition` | 네 판정값·세 신호·이유 필드 스키마 | no_permitted_next_validation → hold > known_constraint_mismatch → revise > decision_changing_evidence_gap → needs_evidence; 모두 false → proceed_to_validation. 더 낮은 활성 신호마다 `신호명: 이유`, 실제 참조, 차단 과제의 진행 금지. | BC08 |
| M1-B06 — common `actions` | 첫 행동·이유 및 action 스키마, 준비·자료 확보 허용 | 첫 kind: hold={clarify_condition,obtain_evidence}, revise={revise_proposal}, needs_evidence={obtain_evidence,clarify_condition}, proceed={bounded_validation}. order와 배열 순서 일치, 의존은 앞선 실제 행동만. | BC09 |

`common-review-checks.mjs`의 후보 전용 `context`, `mappingsAndReferences`, `tasks`, `branch`, `semanticRow`, `validateReview` 전체를 baseline에 요구하지 않는다. baseline은 독립된 B01–B06 경로에서 필요한 공통 함수만 호출한다. 따라서 F01 accepted_request, inherited 과제, N05 recheck 또는 F01 내부 인계 형태를 새 baseline 출력에 추가하지 않았다. 의미 검사는 기존 v07 provider와 policy0.5 경로가 그대로 담당한다.

원본 실패의 세 항목은 각각 위 표의 B04 summary 설명, B05 정확한 coverage 집합, B06 첫 행동 관계에 대응한다. 원본은 수정하지 않았으며 `original-reproduction.json`의 한 번의 로컬 호출은 원본 검사 JSON과 깊은 동등성을 확인했다. 58/72가 보존된 원응답의 해시도 같다. 이 문제를 숫자 훼손으로 분류하지 않는다.

검증기 통과는 의미의 적합성·모델의 실제 준수율·사용자 승인을 보장하지 않는다. 새 자료는 설명을 공개 근거 수준으로 한정하고 비공개 사고 과정을 요구하지 않는다. 특정 사례·슬롯·기대 답·승인 결과·가상 시험 답은 생성용 계약에 넣지 않았다.
