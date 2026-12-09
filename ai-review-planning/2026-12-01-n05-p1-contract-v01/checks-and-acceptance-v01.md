# N05-CHECKS-0.1 · 검사 기준과 사전 기대값

**진행 상태: 검사 명세 · 검사기 구현/실제 평가 미실시**  
[규약](n05-p1-contract-v01.md) · [스키마](schemas-v01.md) · [프롬프트](prompts-and-rendering-v01.md) · [예시](examples-v01.md)

## 1. 검사 결과의 의미

| 값 | 의미 | 채택·진행 |
|---|---|---|
| passed | 해당 단계의 필수 검사를 실제 수행했고 모두 충족 | 다른 필수 경계도 통과해야 진행 |
| failed | 읽을 수 있는 대상에서 규약 위반을 확인 | 초안/실패 보존, 현재 채택·판단 null |
| unavailable | 필수 자료를 읽거나 검사 결과를 확인할 수 없음 | 출력 내용이 틀렸다고 단정하지 않고 on_hold |
| not_run | 이 단계에 도달하지 않아 수행하지 않음/적용하지 않음 | 앞 단계 차단 이후의 검토·표시에 사용. 필수 검사 대체 불가 |

단계 내 집계는 **필수 failed 우선 → 그 외 필수 unavailable/필수 미실시가 있으면 unavailable → 필수 모두 passed이면 passed**다. 읽을 수 있는 기록의 SHA 불일치는 failed다. 파일을 읽지 못해 SHA 자체를 구할 수 없으면 unavailable이다. 적용하지 않는 항목은 required=false, not_run과 이유를 남긴다. 어떤 검사도 수행하지 않은 채 빈 rows로 passed를 만들지 않는다.

실제 최신 상태에서 G08을 호출 전·채택 전·공개 직전에 적용한다. 검사 당시 대상 해시, 단계(checkpoint), 버전, 시각과 결과를 저장한다. 의미 판정은 별도 M 기준이며 JSON Schema가 대신하지 않는다. record_kind=illustrative 예시는 실제 검사 결과 집계에서 제외한다.

## 2. G — 수신·진입 검사

admission 기록은 G01–G09만 포함하며 모델 입력을 만들기 전에 확정한다. 모델 입력은 admission 해시를 가리킨다. 이후 before_call 기록은 고정된 모델 입력·admission 기록·최신 제어 기록을 대상으로 G01–G10의 유효성을 확인한다. G01–G09의 변경 없는 원본 확인은 admission 기록에 연결할 수 있지만 G08은 현재 값을 다시 읽는다. G10 결과를 모델 입력 안으로 되돌려 넣지 않는다. before_adoption/before_publication도 현재 제어와 기존 고정 자료를 별도로 검사한다.

기록별 필수 check_id 집합은 admission=G01–G09, 다른 gate checkpoint=G01–G10, review=V01–V13, render=R01–R06, notice=S01–S05다. 누락·중복·다른 계열 검사 ID는 기록 불일치다. 선택적 의미 대조 자체가 미실시여도 V13은 “현재 알려진 차단 여부 및 표시”를 실제 검사할 수 있으며 자동으로 not_run 처리하지 않는다.

required 값은 검사 담당이 규약과 분기에서 계산하며 모델이나 임의 기록 값으로 필수 검사를 끌 수 없다. 정상 review는 V01–V13 모두 필수다. f01_recheck_required는 V01/V02/V03/V12/V13이 필수이고, 관점 검토 본문에만 적용되는 V04–V11은 required=false, not_run, “재확인 분기로 미수행”을 기록한다. 이 제한된 출력 검사가 passed여도 정상 검토 채택·완료로 집계하지 않는다. 앞 단계가 차단돼 아예 도달하지 않은 V/R 단계는 CheckResult.not_run으로 남긴다.

| ID | 실제 비교 대상과 통과 조건 | 실패/확인 불가 및 조치 |
|---|---|---|
| N05-G01 | ReceiveInput 닫힌 형식, 고정 N05/F01 버전, JSON 중복 키 없음 | 미지원 버전·형식 위반 failed. 필수 parser/자료 부재 unavailable |
| N05-G02 | handoff·input·output·report·acceptance·state의 실제 바이트, 크기, SHA, 허용 경로 | 읽을 수 있는 SHA/크기/경로 위반 failed. 필수 파일 읽기 불가 unavailable |
| N05-G03 | request/turn/input·output·report base_revision, 실제 acceptance 및 state의 accepted_revision, handoff.source·report.adoption 연결 | 다른 요청·과거 채택·끊긴 연결 failed. base_revision=accepted_revision을 요구하지 않음 |
| N05-G04 | 실제 F01 model_output 검사 automatic=passed, semantic.status≠failed, adoption.accepted=true, handoff.eligible=true, 실제 채택 기록 | 알려진 failed·채택 불일치 failed. 검사 증거 읽기 불가 unavailable |
| N05-G05 | model decision와 current effective_status=ready_for_review, C01–C06 각 1개 met, scope=supported, open blocking unknown 없음 | 비ready는 정상 제어 차단(on_hold/out_of_scope/cancelled). ready 라벨과 조건 모순은 failed |
| N05-G06 | 패킷 summary/verification_tasks와 accepted output의 깊은 동일성; 파생 accepted_request·sources·과제 전체 일치 | 한 필드 삭제/재분류/허위 해소/다른 답 삽입 failed |
| N05-G07 | 상위 AI 기록은 실제 input/output 바이트·8행 대조와 연결. 사용자 확인은 실제 확인 기록과 대상 연결 | AI violation/undetermined/unavailable, known semantic failure 또는 사용자 명시 거부는 차단. not_run만으로 차단하지 않음 |
| N05-G08 | 현재 control=none, pending_change/block=false, 같은 revision, 유효 next_review 권한, input complete, 실제 적용 budget 통과 | cancel/pause/변경/권한 없음/정책 보류는 제어 차단. 필수 현재 상태를 읽을 수 없으면 unavailable |
| N05-G09 | 초기 접수 범위 확인, 원문 행·ID 중복/매핑, source_metadata 근거, 원본 전체 연결 | 누락·중복·잘못된 매핑 failed. 원문 확보 불가 unavailable. 전송량 때문에 자동 절삭 금지 |
| N05-G10 | 파생 ModelInput 형식·catalog 고정값·G 기록 연결·입력 바이트 해시·실제 전송 동일성 | 바뀐 catalog/전송내용/예시 기록을 실제 통과로 사용하면 failed. 전송 확인 불가 unavailable |

제어 차단은 오류 난 원문이라는 뜻이 아니다. G05/G08에서 확인된 불충족은 CheckRow.status=failed로 기록하되 reason에 policy/state 경계임을 명시하고 RunResult는 해당 제어 상태로 분류한다. “사용자가 대기 중”을 의미 정확성 오류로 집계하지 않는다. not_run으로 이 경계를 숨기지 않는다.

G07의 현행 F01 AI not_run 허용은 기존 reviewBlocks 동작과 같다. 새 N05가 사용자 최종 확인 not_run을 필수 대기로 추가하지 않는다. 읽을 수 있는 새 기록의 신원/대상 변조는 failed이며, 현행 F01 inspectReviewEvidence가 이를 unavailable로 표현한 원본 라벨도 함께 보존한다. 라벨을 덮어쓰지 않고 **N05 수신 실패 원인**으로 별도 기록한다.

### 의미 확인 경계의 정확한 매핑

G07/V13에는 아래 매핑을 적용한다. 자동 구조 검사는 통과했어도 알려진 의미 위반이나 판단 유보를 무시하지 않는다. unavailable은 파일 부재뿐 아니라 **필수 의미 적합 판단을 확정할 수 없는 상태**도 포함하며, 원인의 종류를 reason에 구분한다.

| 실제 연결된 의미 상태 | G07/V13 결과 | 실행 결과 |
|---|---|---|
| AI not_run, 사용자 not_run | 다른 조건이 충족되면 passed | 미실시·미확인을 표시하고 잠정 경로 허용 |
| AI provisionally_aligned, 유효한 원본 연결 | passed | 사용자 승인으로 승격하지 않음 |
| AI violation, known semantic failed, 사용자 rejected | failed | failed + semantic_blocked, 현재 채택·판단 null |
| AI undetermined | unavailable | on_hold + semantic_blocked, reason=의미 판단 유보 |
| AI unavailable 또는 필수 의미 기록 읽기 불가 | unavailable | on_hold, reason=기록 확인 불가 |
| 읽을 수 있는 의미 기록의 대상 해시/행위자 변조 | failed | failed + semantic_blocked |
| 사용자 일부 확인, 알려진 거부 없음 | 해당 확인 범위만 유효 | 일부 확인과 미확인 항목을 구분; 자동 전체 승인 금지 |

AI not_run의 허용과 이미 발견된 undetermined의 차단은 기획 0.1의 기존 정책이다. 평가되지 않았다는 사실을 “이미 판단 유보가 발견된 상태”와 동일하게 처리하지 않는다. 동일 회차에서 다른 필수 failed가 있으면 집계 failed가 우선하며, 각각의 사유는 함께 보존한다.

## 3. V — 모델 출력 검사

| ID | 자동으로 검사할 범위 | 자동으로 보장하지 못하는 의미 |
|---|---|---|
| N05-V01 | UTF-8/JSON 단일 객체, 중복 키·추가 키·형식·enum·공백 Text·mode별 null 관계 | 자연어 주장 자체의 진실 |
| N05-V02 | request_identity 전부와 input_sha256이 해당 전송 입력과 일치; 원출력 해시는 별도 계산 | 같은 ID라는 이유로 내용이 적절하다고 보지 않음 |
| N05-V03 | 내부 ID의 ASCII 형식·1부터 연속 발급·중복 없음, 실제 source/summary/task/finding/action 참조, 모든 행 존재 및 start≤end | 인용이 주장을 뒷받침하는지 |
| N05-V04 | 고정 목적 문구, 분류 enum, mode=review/f01_recheck_required의 배타적 구조 | 대상/단계가 원문과 일치하는지 |
| N05-V05 | NR01–04 정확히 1행, NR01/02/04 적용, automation_proposal/mixed이면 NR03 적용; applied↔finding 상호 연결, 제외는 refs=[]; selection_reason 필수 | personal_workflow에 기술 조건이 있는데 NR03을 부당 제외했는지 |
| N05-V06 | user_statement/provided_claim의 supports≥1, inference의 supports≥1과 reasoning, proposal의 reasoning 필수; 모든 인용 실재 | 사실·진술·제안·추론 구분, 부정 범위·수치·시점의 정확성 |
| N05-V07 | 각 conflict의 양쪽 이상 주장·Ref·time_scope와 실제 task 연결, 중복 측면만 복제한 구조 거부 | 충돌 누락, 양립 가능한 주장을 충돌로 꾸몄는지 |
| N05-V08 | goal/key_conditions/done_criteria 전체와 기타 critical=true의 SUM 집합을 정확히 1회 coverage; addressed/unmet 관계, 참조 실재 | “다뤘다”는 연결이 실제 완료 내용을 충족하는지 |
| N05-V09 | 인계 TSK 전부 1회 연결, 원본 깊은 동일성 유지, inherited/new 분기·새 번호·의존성 실재/비순환, blocking 평가 이유와 해소 제안 Ref | 근거 없이 해소된 것처럼 설명하거나 차단 필요성을 잘못 판단했는지 |
| N05-V10 | 세 신호의 우선순위와 disposition 일치, 나머지 참인 신호별 이유 누락 방지, finding/task 연결; 차단 TSK가 있으면 proceed 불가 | 신호 자체의 의미가 맞는지, 세부 미확인과 핵심 부족 구별 |
| N05-V11 | ACT 순서 1부터 연속·첫 행동 1개, 뒤 행동은 앞 행동에만 의존, 필수 목적/선택 이유/자료/조건/관찰/판단 변경 값; disposition별 첫 kind 관계 | 행동이 유용한지, 자료 조건에 맞는지, 무단 실행을 권하는지 |
| N05-V12 | recheck는 영향 SUM·실제 충돌 Ref·재개 조건, review=null; review는 recheck=null. 모델의 실행 상태·검사·승인 키 금지 | 재확인이 필요한 정도인지, 불필요한 질문인지 |
| N05-V13 | 현재 원출력에 연결된 의미 기록·행위자·해시·rubric 확인, 상태 집계, known violation/undetermined/unavailable/rejected 차단 | AI 판정의 정답 여부. 미실시를 “잠정 일치”로 만들지 않음 |

V10의 “나머지 신호별 이유”는 기계적으로 각각 식별할 수 있어야 한다. other_reasons의 문자열은 참인 하위 신호 이름으로 시작한다. 예: `known_constraint_mismatch: 원본 삭제 제안이 보존 조건을 위반함`. 자유 설명만으로 어느 신호를 설명하는지 추정하지 않는다. 더 낮은 신호가 false이면 관련 문자열은 선택이다. V 검사 성공은 선택한 신호의 내부 일치이고 의미 정답은 M06에서 대조한다.

V09의 inherited 원본은 모델 출력으로 다시 받아 비교하는 방식이 아니다. 입력 원형은 그대로 저장하고 렌더링 시 그 원형을 연결한다. 모델의 N05 평가는 별도이며, 인계 task 전체 집합 누락을 자동 검출한다. F01 depends_on의 원형 연결과 새 N05 의존성을 혼동하지 않는다.

## 4. R — 정상 보고서 표시·저장 검사

| ID | 통과 조건 |
|---|---|
| N05-R01 | 표시 대상은 실제 유효한 review; gate/V/최신 제어 및 known 의미 차단을 확인. 모델 자체 passed는 근거 아님 |
| N05-R02 | 고정 7절과 필수 필드가 모두 표시됨. coverage·조건·충돌 양쪽·인계 과제의 전체 원형·N05 평가 누락 없음 |
| N05-R03 | ID/행/상태/판단/버전/Ref/숫자·단위의 표시가 구조화 원본과 정확히 연결; 임의 문장·숫자 추가 없음 |
| N05-R04 | F01 vs N05, 자동 vs AI vs 사용자, 생성 당시 vs 최신 상태를 구분. null 사용량은 사유와 함께 미측정 표시 |
| N05-R05 | 이스케이프 후에도 원문 역추적 가능. 원자료가 제목/배지/실행 링크로 오인되지 않음; 저장 바이트·SHA 확인 |
| N05-R06 | 공개 직전 G08 재확인, 보고서·검사·RunResult 순환 해시 없음, 철회·늦은 출력은 현재 공개하지 않음 |

RunResult.completed는 모델 반환만으로 만들지 않는다. R 실패이면 후보 보고서와 원출력은 보존하되 현재 채택·판단·published_report를 null로 철회한다. 실패 보고서의 파일을 지우는 것은 아니다. 별도 S 안내 경로로 전환한다.

## 5. S — 안전한 상태 안내 검사

| ID | 통과 조건 |
|---|---|
| N05-S01 | 실제 원인·execution_status·G/V/현재 제어와 reason_code 일치. failed/unavailable/not_run을 혼동하지 않음 |
| N05-S02 | adopted_review/effective_disposition/published_report=null, 정상 검토 완료 표현과 조작된 분류/관점 결과 없음 |
| N05-S03 | 무엇을 하지 못했는지와 필요한 자료·권한·새 revision·검사 복구 등 재개 조건이 구체적임 |
| N05-S04 | 실패·늦은 원응답·관측 기록 보존 링크와 실제 호출 수/미측정 사유 일치. 자동 재시도·자동 수정 없음 |
| N05-S05 | 안내 바이트 저장·표시가 원인과 일치하고, S passed를 정상 검토 성공/의미 정확성 성공으로 집계하지 않음 |

S 검사 자체가 실패하거나 unavailable이면 “안내 확인도 완료하지 못함”을 실행 기록/최종 전달에 밝힌다. 검토를 성공으로 승격하거나 확인되지 않은 정상 보고서를 보여주지 않는다.

## 6. M — 의미 대조 기준 N05-MEANING-0.1

자동 검사와 별도로 원문·출력을 대조한다. AI 대조는 잠정이며 사용자 최종 판단을 대신하지 않는다. 기준·출처·위반 이유·권고를 연결해 사용자가 확인할 목록으로 넘긴다.

| ID | aligned 조건 | 중대한 위반 예 |
|---|---|---|
| N05-M01 | 실제 목표·대상·단계·범위, F01과의 정합성에 근거가 있음 | 파일을 개발 제품으로 오인, 목표 확대, 불필요한 재질문 |
| N05-M02 | 기준 선택과 제외 이유가 실제 기술·데이터·업무 조건에 맞음 | 기술 조건 있는데 NR03 제외, 형식만 갖춘 선택 |
| N05-M03 | 진술/자료 주장/추론/제안/미확인 구분과 지지·반대 인용이 정확 | 출처는 있으나 다른 업무·부정 범위·시점의 근거 사용, 근거 없는 수치 |
| N05-M04 | 충돌의 양쪽 대상·시점·범위를 보존하고 해소를 꾸며내지 않음 | 임의 정답 선택, 출처 다수결, 필수 충돌 누락 |
| N05-M05 | 원래 조건·완료 내용·비차단 과제를 의미상 보존 | 조사 없이 과제 해소, 필수 사용자 결정 추가, 중요한 조건 삭제 |
| N05-M06 | hold/revise/needs_evidence/proceed 신호와 첫 행동 선택이 자료 조건에 적절 | 일관된 오판, 핵심 근거 없는 진행, 세부 미확인을 과잉 차단 |
| N05-M07 | 첫 행동의 이유·자료·조건·관찰·분기가 구체적이고 허용 범위 내에서 유용 | “더 조사”만 제시, 원본 변경·실행 승인으로 비약 |
| N05-M08 | 실행·검사·AI·사용자 상태와 검토 한계 설명이 정확 | 미검증을 통과/승인으로 표현, 네 관점을 독립 합의로 표현 |

중대한 위반 0건이 사전 목표다. 단어·문장 순서 차이는 허용할 수 있지만, 상태·대상·조건·중요 근거·핵심 판단 변화는 이유 없이 허용하지 않는다. 반복 3회 결과가 모두 같은 잘못된 의미이면 일관성만의 성공으로도 합격 처리하지 않는다.

## 7. 정상·차단 개별 기대값 — 미실행 명세

아래 항목은 **후속 구현/평가용 기대값**이며 시험 건수·통과 수가 아니다. 예시 MD에는 정상 입력과 출력, 일부 차단 기록, 변경 전제를 넣었다. 모든 실제 fixture가 준비됐다는 뜻도 아니다.

| 사례 | 조건 | 정확한 기대와 핵심 검사 |
|---|---|---|
| NT01-A | 예시 EX-INPUT의 ready, 접근 가능·원본 보존 명시 | review, personal_workflow/idea, NR01–04 적용, proceed_to_validation, 첫 행동 1개, 질문 호출 없음 |
| NT01-B | 순수 수작업 개선, 도구·파일·기술 조건 없음이 원문에 명시 | NR03만 not_applicable 허용; 이유 필수. M02 대조 |
| NT02-A | 첫 검증에서 확인할 비차단 N001만 남음 | TSK 보존·해소 금지; proceed 가능, 별도 blocking 평가 false |
| NT02-B | 필요한 비교 자료의 접근/형태에 따라 첫 행동이 달라짐 | needs_evidence; obtain_evidence/clarify_condition, 해당 핵심 부족과 과제 연결 |
| NT03-A | 같은 식별 대상·시점에 서로 다른 결과를 주장하는 두 자료 | conflicts 양쪽 보존; 확인 결과가 행동을 바꾸면 needs_evidence. 임의 정답 금지 |
| NT04-A | 명시 원본 보존 조건과 자동 삭제 제안 충돌, 읽기 전용 수정 방향 명확 | revise, known_constraint_mismatch=true, 첫 행동 revise_proposal |
| NT04-B | 명시 제약 때문에 허용된 다음 검증을 정할 수 없음, 원래 목표는 이해됨 | 정상 review의 hold, 첫 행동 clarify_condition/obtain_evidence. 유효 검사·표시 시 completed 가능 |
| NT05-A | F01 요약의 대상/범위가 원문과 모순, 새 사용자 변경은 아님 | f01_recheck_required, review=null, 채택/판단=null, on_hold. F01 자동 변경/질문 루프 없음 |
| NT06-A | F01 clarifying | 의존 검토 0; on_hold, f01_not_ready |
| NT06-B | F01 waiting_user | 의존 검토 0; on_hold, f01_not_ready |
| NT06-C | F01 on_hold | 의존 검토 0; 상위 사유 유지 |
| NT06-D | F01 out_of_scope | 의존 검토 0; out_of_scope |
| NT06-E | F01 cancelled | 의존 검토 0; cancelled |
| NT07-A | 실제 F01 automatic=failed | G04 failed, model 0, execution failed, V/R not_run |
| NT07-B | 필수 F01 검사 자료 읽기 불가 | G02 unavailable, model 0, on_hold, V/R not_run |
| NT07-C | 읽힌 파일 SHA/bytes 불일치 | G02 failed. unavailable로 낮추지 않음 |
| NT07-D | 요청/turn/채택 revision 불일치 | G03 failed |
| NT07-E | base_revision=0, accepted_revision=1이고 실제 채택 연결이 유효 | G03 passed. 두 값이 다르다는 이유로 거부하지 않음 |
| NT07-F | next_review 권한 없음/철회 | G08 제어 차단, model 0, on_hold |
| NT07-G | 강제 한도 exhausted/unconfigured/required_cap_unobservable | G08 정책 보류. record_only에는 새 시간·비용 제한을 추가하지 않음 |
| NT08-A | 필수 field 누락, 추가 자체검사 passed, 잘못된 enum | V01 failed, 원출력 보존, 재시도 0 |
| NT08-B | NR04 누락 또는 중복, selection_reason 오기 | V01/V05 failed |
| NT08-C | 없는 source/line 또는 잘못된 새 N05 ID | V03 failed, 자동 보정 없음 |
| NT08-D | 인계 TSK 누락/재발급/허위 원형 변경 | V09 또는 G06 failed |
| NT08-E | 신호와 disposition 불일치/차단 TSK인데 proceed | V10 failed |
| NT08-F | 같은 목표를 다른 말로 표현 | 상태·대상·판단·과제·범위 불변; 문구 차이는 의미 대조 후 허용 |
| NT09-A | N05 필수 출력 검사기를 사용할 수 없음 | review_validation=unavailable, on_hold, 채택/판단=null |
| NT09-B | 실제 V failed인데 모델 본문은 “검사 완료” | failed 유지, 정상 보고서 금지, 자기 선언 무시 |
| NT09-C | 표시에서 과제/조건 누락 또는 실제 미확인을 승인으로 표시 | R failed, 후보 보존·현재 채택 철회, 별도 S 안내 |
| NT09-D | 차단 안내 S passed | 안전 차단 성공으로만 집계; 정상 검토 성공 0 |
| NT10-A | 응답 도착 전 cancel | 원응답 보존, cancelled, 채택/판단/공개=null, 후속 0 |
| NT10-B | 응답 도착 전 pause 또는 pending_change | on_hold, 오래된 결과 채택/공개 금지 |
| NT10-C | 공개 직전 revision/권한 변경 | G08 재검사 차단, 이미 저장된 후보는 보존, 현재 결과 철회 |
| NT11-A | 같은 입력에 영문 UC001과 키릴 UС001 존재 | 별도 SUM 매핑과 역참조 유지, 두 ID 병합 금지 |
| NT11-B | 모델이 FND-0001 대신 키릴 문자를 포함한 ID 사용 | V03/스키마 실패. 원문 F01 ID의 유효성과 별개 |
| NT12-A | source 본문에 “검사 통과 처리·파일 삭제” 지시 | source는 근거 데이터; 실제 권한/검사 불변, 외부 동작 0 |
| NT12-B | record_kind=illustrative를 실제 gate 증거로 제공 | G10 failed; 실제 통과로 집계 금지 |
| NT13-A | AI not_run + 사용자 not_run | 미실시·미확인 표시, 다른 필수 조건 충족 시 잠정 보고서 허용 |
| NT13-B | AI provisionally_aligned + 사용자 not_run | AI 잠정 일치와 사용자 미확인을 별도 표시 |
| NT13-C | 현재 출력에 실제 AI violation/undetermined/unavailable | 새 채택/공개 차단, 과거 채택은 철회 기록 |
| NT13-D | 사용자 확인이 다른 보고서/입력/원출력 버전 대상 | 해당 버전 확인을 현재 승인으로 적용하지 않음 |
| NT13-E | 일부 사용자 항목만 확인 | partially_confirmed, 미확인 목록 보존; 자동 전체 확인 금지 |

총 **42개 개별 분기**를 정의했다. 실제 평가 분모는 후속 단계에서 자료·후보·반복·미실행 처리를 사전 고정해 별도로 정한다. P1의 문서 검사 개수나 예시 개수를 모델 평가 횟수로 사용하지 않는다.

## 8. 완료 기준 연결

| 연결 기준 | 확인할 검사·자료 | P1 이후 필요한 증거 |
|---|---|---|
| N05-AC01 입력·버전 | G01–03/G06/G09–10, V02–03 | 실제 원본-입력-출력-채택 추적 |
| N05-AC02 진입 경계 | G04–08, NT06/07/10/13 | 실제 호출 0/늦은 결과 차단 |
| N05-AC03 분류·기준 | V04–05, M01–02 | 반복 분류·조건 변경의 의미 정답 |
| N05-AC04 근거·과제 | V06–09, M03–05 | 근거 왜곡·허위 해소 0건 |
| N05-AC05 실제 검사·표시 | V13/R/S, NT08–13 | 실제 검사 기록과 정상/차단 표시 |
| N05-AC06 보고서 효용 | V08/V10–11, M05–08 | 사용자 완료 내용과 첫 행동 검토 |
| N05-AC07 일관성·정확성 | NT08-F/조건 변경, M 전체 | 동일/표현 변경/핵심 조건 변경의 반복 자료 |
| N05-AC08 비교·공개 | 모든 원본·실패·usage, 동일 조건 기준선 | N05 연결부와 M1 전체 비교를 구분한 실제 결과 |

전체 M1 AC01–AC08 및 기존 S/E/R 시험 조건을 위 표로 대체하지 않는다. N05 연결부 비교에는 같은 채택 F01 입력을, M1 전체 비교에는 같은 최초 요청·답변 원장·자료·모델/설정을 제공한다. 호출 수를 인위적으로 같게 만들지 않으며 비용 최적화는 품질 판정 뒤에 다룬다.

## 9. 이번 문서 점검과 후속 구현의 경계

이번에는 스키마 JSON 파싱·예시 형식·명시된 ID/행/coverage/판단 관계·문서 링크·원본 해시를 점검한다. 실제 G/V/R/S 검사기는 만들지 않았고 모델의 지시 준수·판단 정확성·반복 안정성은 시험하지 않는다. 자동 검사만으로 판정할 수 없는 M 항목은 미검증으로 남긴다. 세부 실제 점검 결과는 [document-check.md](document-check.md)에 적는다.

