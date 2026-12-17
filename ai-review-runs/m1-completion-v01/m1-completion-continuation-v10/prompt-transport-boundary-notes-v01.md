# 공통 근거 지침의 전송 연결 경계 보충0.1

**원 코드를 읽어 확인한 후속 구현 문맥이다. 지침 보강이나 실제 전송 연결을 완료한 기록이 아니다.** [기존 연결 감사](wiring-context-audit-v02.md)와 [공통 근거 지침](evidence-direction-plan-v01.md)을 보충한다. 현재 진행 중인 scope 기대 적용본과 고정 관측 경로 v04는 이 문서 작성 중 수정하지 않았다.

경로 약어 `R = ai-review-implementations/m1-integration-v01/records/m1-v01`.

## 원 지침과 실제 전송 전문

후보 생성은 `wholeflow-conversation-proposal-v08/conversations.mjs`의 `connectedReview()`가 현재 plan/prompts의 `shared-mandatory-rules.txt`, `shared-output-checks.txt`, `candidate-review.txt`를 그 순서로 줄바꿈 결합한다. 실제 호출 파일은 `wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs`다. 이 파일이 저장하는 `prompt-package`는 호출자가 공급한 원 system과 ModelOutput 스키마다.

후보 의미 대조는 `wholeflow-n05-meaning-proposal-v04/provider.mjs`의 `commonInstructions`와 policySchema를 사용한다. 기준선 생성은 `baseline-contract-alignment-v01/instructions.mjs`의 원 prompt와 contract 결합, 기준선 의미 대조는 `wholeflow-baseline-meaning-proposal-v07/provider.mjs`가 가져오는 정책0.5의 instructions/schema다. 네 역할의 원 지침은 서로 같다고 가정하지 않는다. 추가할 공통 근거 정의만 같은 문구로 한 번 적용한다. F01 생성·의미와 답변 연결 역할은 변경 대상이 아니다.

원 `wholeflow-dispatch-proposal-v01/n05.mjs`는 전달된 system에 `OUTPUT_SCHEMA`, 들여쓴 스키마 JSON, 고정 반환 안내를 붙여 최종 instructions를 만든다. 이를 `instructions.txt`와 원 transport의 instructions_sha256에 기록한다. 실제 app-server의 `invocation.json`에도 같은 전문의 해시가 있고, `makeThreadParams()`의 baseInstructions로 그 전문을 공급한다. 호출자의 원 system, 보강 후 system, 최종 전송 전문은 구분해 검사해야 한다. 이 기록은 전달 경로에 대한 근거이며 모델이 지침을 정확히 따랐다는 증명은 아니다.

## 최소 wrapper가 지켜야 할 원 계약

원 `wholeflow-dispatch-connection-proposal-v01/factory.mjs`는 역할·비교군·호출 순번을 묶고 현재 제어를 다시 읽는다. live runner 주입 금지, 단일 역할 전송1회, 원시 영수증·사건·호출 수 기록을 유지한다. 새 보강기는 이 원 계약을 교체하지 않고 그 위에 정확한 지침 연결을 검사해야 한다.

`invoke`의 inputBytes와 스키마는 첫 비동기 대기 전에 검사한 사본을 고정하고, 실제 전달값이 그 검사값과 같도록 해야 한다. signal·onEvent·현재 제어의 작동과 원문·답변·사건·스키마 의미는 그대로 유지한다. 역할별 원 system/schema와 보강 후 지침은 고정된 자료로 확인하며, 알려지지 않은 역할이나 이미 다른 지침이 전달된 상태를 조용히 보정하지 않는다.

wrapper가 원 전송 완료 뒤 지침 불일치 또는 추가 검사 기록의 저장 실패를 발견해도 원 receipt를 성공 또는 실패로 다시 쓰지 않는다. 직접 전송 호출의 오류는 원 response를 보존해야 한다. `wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs` 계열은 오류의 response에서 원출력·원 receipt·계수를 읽은 뒤 호출자용 outputBytes/transport/usage로 연결한다. N05 workflow와 직접 의미 provider도 원 response를 보존한다. 추가 검사 오류를 전달하면서 이미 관측한 호출을0으로 만들거나 실제 원응답을 버리지 않는 회귀가 필요하다. 실제 사용되는 baseline 후속 adapter 버전도 함께 대조한다.

원 factory의 `finish()`는 원 `transport-factory-result` 참조를 반환한다. 새 지침 검사의 참조를 연결하려고 이 원 결과나 개별 receipt의 내용을 사후 변경하지 않는다. 새 불변 참조를 명시적으로 별도 연결하는 방안을 검토하고, 최종 controller의 슬롯 기록·reporter가 그 내용을 실제로 읽어 재검사하도록 한다. 성공 라벨만 둔 부가 파일은 완료 근거가 아니다. 역할·비교군·순번·원 입력·원 receipt의 연결은 비동기 반환 순서를 추측해 정하지 않는다.

## 후속 통합에서 따로 확인할 것

원 관측 runner는 각 슬롯 실행 전후 `inspectExecutionAsync()`를 거쳐 원 `inspectPlan`·소스·권한·현재 제어를 다시 확인한다. 이 구조를 유지하면서 새 지침 정책과 실제 trace의 검증을 연결해야 한다. 관측 경로 v04의 동기 마지막 보고서 검사는 기존 읽은 근거를 보호하므로, 새 trace를 추가할 때 그 참조와 실제로 읽는 내부 근거도 빠뜨리지 않아야 한다.

새 지침의 전달 일치·누락·변조·저장 실패·원 호출 계수 보존은 로컬 연결 검사 대상이다. 지지/반박의 자연어 타당성과 오류 감소 효과는 실제 모델 평가 대상이다. 기존 D11 판정·원출력·실패는 그대로 보존하며 사례 ID·정답·기대표를 생성 지침에 넣지 않는다.

새 구현과 검토 전에 위 문서를 실행 권한이나 통합 완료로 사용하지 않는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
