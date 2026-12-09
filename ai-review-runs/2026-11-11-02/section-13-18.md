### 13.18. 개정 0.9: 고정 목적·미검증 상태·응답/전체 검사 분리

프롬프트 0.9, 출력 스키마 0.6이다. 13.17절의 0.8 정의와 23절의 실패 원본은 보존한다. [0.9 공통 계약](../../PUBLICATION.md#omitted-evidence)과 [프롬프트 지침](../../PUBLICATION.md#omitted-evidence)을 같은 입력 작성기·검증기가 사용한다. 분류·선택 이유·시간·검색·표시·C4 직접 조건/의존성 및 준비 단계별 요구 자료는 유지한다.

**목적 문구를 고정한다.** `readiness.validation_plan.purpose`는 `검증 계획 작성`, `readiness.implementation_prompt.purpose`는 `서비스 구현 프롬프트 작성`이다. 공통 stages 값을 지침에 직접 표시하고 각각의 출력 스키마 const와 준비 검사에서 대조한다. 단어·띄어쓰기를 바꾸지 않으며 이유 설명은 reason에 쓴다.

**수신·검증·채택을 분리한다.** execution_state는 실행 기록의 실제 상태이고 형식 오류를 표현하는 필드가 아니다. 수신 슬롯의 received_result_ref는 배정 ID이며 채택 증거가 아닌 수신 추적이다. 추가된 validation_state는 valid/invalid/unverified다. result_ref는 검증상 valid이며 수신된 결과만 가리킨다.

| 수신된 결과 | execution_state | validation_state | received_result_ref | result_ref / review_status / criterion_status |
|---|---|---|---|---|
| 유효 | 응답 수신 | valid | 배정 ID | 배정 ID / 원본 값 / 원본 값 |
| 무효 | 응답 수신 | invalid | 배정 ID | null / null / 미검토 |
| 미검증 | 응답 수신 | unverified | 배정 ID | null / null / 미검토 |

미수신의 received_result_ref는 null이다. validation_state는 실제 receipt의 유효·무효 목록에서 정하고 어느 쪽에도 없으면 unverified다. review_validation=null이면 두 목록은 빈 배열, 모든 필수 결과는 unverified다. 보고서 부재를 원본 결함의 확인으로 치환하지 않는다. result_refs·finding_refs·source_check_refs는 확장 객체 안에서도 채택 가능한 결과만 참조한다. 그 밖의 확장 메타데이터 전체 의미 검증으로 확대하지 않는다.

C4도 같은 구분을 따른다. valid이며 수신된 C4 assessment만 원문 그대로 전달하고 invalid/unverified이면 null이다. 원문 재계산이나 다른 역할의 긍정 판단으로 해당 검토를 복원하지 않는다. review_completion은 전달 보고서 passed와 모든 필수 슬롯의 유효·수신·검토 완료를 만족할 때만 전체다. 그 외는 부분이고 failed/unavailable은 진행·구현 준비 true를 허용하지 않는다. unavailable의 구현 차단 기준은 모든 필수 기준이며, 검증 계획 준비는 기존 자료 조건대로 별도 판단한다.

**검사를 두 범위로 나눈다.** response_validation은 실제 전달된 payload만 사용해 형식·고정값·상태·참조·준비·완료·C4·검색·시간을 모두 검사한다. normal/safe_hold 모드를 구분하고 unavailable에서도 참조 검사를 생략하지 않는다. pipeline_validation은 관리자 측 실제 원본 검토의 유효성, 보고서 전달·재검사·해시, 입력 연결과 응답 검사까지 요구한다. 안전한 보류 응답이 통과해도 실패·미제공 보고서를 포함한 전체 실행은 실패다. 미전달 관리자 검사로 응답에 전체 완료나 유효 C4 복사를 요구하지 않는다.

검사 명령의 response 모드는 관리자 보고서·원본 파일을 읽지 않고 전달 payload와 새 응답만 검사한다. all의 최상위 pass는 전체 실행 판정이며 응답 판정도 별도 객체로 기록한다. 모델이 응답을 작성할 때는 여전히 `validation_receipt.summary_status=not_yet_validated`이고 사후 검사 결과를 미리 선언할 수 없다. 검증 보고서의 파싱·원본 파일 누락/파손 경계와 자연어 전체·원천 근거 진실성의 한계는 유지한다.

