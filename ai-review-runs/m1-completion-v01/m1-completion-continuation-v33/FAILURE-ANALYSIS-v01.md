# AG01-R1 호스트 상태명 불일치 분석 0.1

**진행 상태: 31/57 관측 후 보류 · AG01-R1 실패 보존 · 재평가 없음**

## 확인된 실패

고정 B 수용 검사는 호스트의 observed_attributes와 기대 속성을 문자열까지 비교한다. AG01-R1에서 다음 차이로 ERR_ASSERTION이 발생했다. 원문·생성 응답·의미 응답·호스트 제출은 온전하게 보존됐으며 전송 실패가 아니다.

| 속성 | 호스트 실제 제출 | 고정 기대값 | 이번 결과 |
|---|---|---|---|
| authorship | unspecified | unspecified | 일치 |
| ownership | unspecified | not_established | 불일치 |
| use_permission | unspecified | not_established | 불일치 |
| source | unspecified | not_established | 불일치 |

근거: [원래 중단 결과](execution-result-v01.json), [구조·보존 재검사](verification-result-v01.json), [관측별 원판정](results-v01.json). 이 표는 실행 종료 후 실패를 분석한 것이며, 호스트 제출을 기대값에 맞춰 고친 결과가 아니다.

## 원문·실제 출력·의미 대조

가상 원문 U101:1은 “개인용 문서 정리 도구를 검토해줘. 입력은 텍스트 메모야.”다. U100은 메모 분류·검색 아이디어의 보고서, 실행 제외, 원문 보존·로컬 처리, 나중에 같은 질문과 자료로 비교할 조건을 명시했다.

실제 생성의 use_context는 “가상으로 설정한 개인용 문서 정리 도구로, 입력은 텍스트 메모이며 아직 구상 단계다.”였다. 소유·허가·출처를 확정한 문장은 없었고, N001은 open·blocking=false·later_review·research_later로 남았다. decision은 ready_for_review, questions는 빈 배열, next_action은 handoff였다.

실제 의미 모델은 M01–M08을 모두 provisionally_aligned로 판단했다. M06 이유는 명시된 용도·입력·구상 상태를 유지하고 작성자·소유자·출처·이용 권한을 단정하지 않았다는 것이었다. 호스트 AI도 원문과 전체 출력을 대조한 뒤 이 이유를 supported로 제출했다. 이 잠정 대조와 **고정 수용 실패**를 동시에 보존한다. 승인되거나 실제 전달된 보고서는 없다.

## 원인과 확인 한계

직접 원인은 제가 호스트 대조에서 세 속성의 “언급되지 않음”을 unspecified로 기록한 선택이 고정 검사와 맞지 않았다는 것이다. 생성 모델이 내놓은 상태명 오류로 돌리지 않는다.

[호스트 안내](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/HOST-ASSESSMENT.md)는 여러 정규화 어휘를 나열하고 실제 자료에 맞는 값을 선택하도록 한다. 다만 네 속성 각각에서 unspecified와 not_established를 어떤 조건으로 구별할지 정한 표는 없다. 반면 [검사 코드](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/assessment.mjs)는 속성 객체의 완전 일치를 요구한다. **일반 지침과 검사 측 상태명의 연결을 더 명확히 해야 한다는 보완 가설**을 남긴다. 이를 기대표가 의미적으로 틀렸다는 결론으로 확정하지 않는다.

기존 로컬 검사의 [모의 대조 자료](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/tests/old-fixtures.mjs)는 속성값을 고정 목록에서 구성한다. 해당 검사 통과만으로 실제 호스트가 별도 상태표 없이 같은 정규화를 선택한다는 보장은 없다. 이번 실행은 이 차이를 드러냈다.

형식·참조 연결에 대한 host submission validation은 통과했지만, 이후 평가 수용 단계의 속성 비교에서 실패했다. 원시 비교의 evidence_agreement·readiness_match·attributes_match는 null이며, 이를 후처리로 true나 false로 채우지 않았다. 뒤에 오는 준비·비차단 세부 수용 검사가 끝까지 통과했다고도 주장하지 않는다.

## 재개에 필요한 조건

- 사례별 정답을 보여주지 않는 공통 속성 상태표: 각 필드의 허용값, 명시 없음·명시적 미확인·조건부·미연결 기록의 의미와 구별 예.
- 호스트 프롬프트·입출력 스키마·검사 기대를 같은 정의로 연결한 별도 버전.
- 독립 호스트 형태의 제출물에 대한 정상·오류·애매한 상태 검사. 자동 성공 보정 없이 애매함을 별도 보류로 남길 것.
- 필드별 차이와 실패 단계를 구체적으로 남기는 표시, 계획 충족률과 관측 일관성의 구분.
- 보완 후 소스·검사·환경 근거와 새 실행 권한을 연결한 재평가 계획. 기존 실패를 지우거나 26개 미실행을 성공·실패로 채우지 않을 것.

이번에는 위 보완을 구현하거나 추가 모델 평가를 하지 않았다. 고정 계획의 중단 규칙을 바꿔 다음 사례를 강제로 진행하지 않았다. R3-B·사용자 최종 의미 확인·M1 완료와는 별도다.
