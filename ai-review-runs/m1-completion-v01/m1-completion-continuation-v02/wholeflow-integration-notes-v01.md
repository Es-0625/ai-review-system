# 의미18 이후 전체156 연결 메모 0.1

**상태: 읽기 전용 연결 감사 결과이며 아직 전체 적용·실행하지 않았다. 고정 의미18의 조건 통과 후 적용한다.**

provider만 교체하면 저장 결과를 다시 읽는 reader와 reporter가 예전 요청을 재구성해 불일치로 차단할 수 있다. 새 전체 적용본에서는 다음 경로를 함께 맞춘다. 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01` 기준이다.

| 변경 경계 | 현재 연결 | 다음 적용의 핵심 |
|---|---|---|
| 후보 N05 판정 | general-m07-candidate-proposal-v02/candidate/evaluation/meaning.mjs | 새 provider에서 oracle 포함 payload를 정책 builder로 교체. 새 지침·주석 schema·validateM07Policy 연결 |
| 대화의 후보 호출 | wholeflow-conversation-proposal-v03/conversations.mjs의 connectedReview | 새 provider import, oracle 인자 제거. 보고서 생성 모델은 그대로 |
| 기준선 판정과 reader | wholeflow-baseline-meaning-proposal-v03/provider.mjs | 요청 생성과 저장 근거 재확인 양쪽에서 새 builder/validator 사용 |
| 기준선 턴·재개 | wholeflow-baseline-workflow-proposal-v06의 turn/monitored-turn/reply | turn의 정적 reader import와 호출 사슬을 새 버전으로 연결 |
| F01 판정·session | wholeflow-f01-meaning-proposal-v02/validator.mjs와 wholeflow-f01-session-proposal-v03/session.mjs | 아래 기대값 분리를 적용할 경우 생성 행동을 유지하면서 새 validator 연결 |
| 대화·controller·worker | conversation-v03와 controller-v09 | 실제 정적 import와 inspection-worker-entry의 runner 참조까지 연결 |
| 환경 | wholeflow-environment-proposal-v07/environment.mjs | 새 controller의 inspection/preflight 사용 |
| 최종 reporter | wholeflow-report-proposal-v03/report.mjs | 현재의 baseline-reader-v02/controller-v07 import를 새 적용본과 맞추고 후보 M07도 새 정책으로 재검사 |

원래 정식09의 `m1-integration-v01/candidate`는 변경하지 않는다. 실제 전체 대화는 위 개발 적용본들을 정적으로 import하므로 새 폴더나 plan 경로만 만드는 것으로 전환되지 않는다. 재사용 가능한 기존 control·receipt·사용량 기록을 보존하며 새 import 연결을 검증한다.

## 기대값 노출과 커버리지 이동

현재 F01 생성 모델에는 개발 정답이 들어가지 않지만, 별도 판정 모델의 `current_checkpoint.mandatory_semantics`에는 initial의 clarifying나 after-A01의 ready/no-new-question 같은 사례별 기대가 전달된다. 기준선 B 판정에서만 기대값을 제거하면 판정 모델 입력의 비대칭이 남는다. 어느 비교군에 유리한지는 측정 없이 단정하지 않는다.

양쪽 판정에서 기대값을 검사 측으로 분리한다면 다음을 함께 구현·검토해야 한다.

1. 원래 case·schedule·checkpoint_ids와 mandatory_semantics/baseline_expectations/n05_expectations는 해시로 연결된 검사 측 자료로 보존한다.
2. F01 판정 요청의 mandatory_semantics는 호환을 위해 빈 배열로 유지한다. 속성을 삭제하면 기존 review-record의 map 호출이 깨진다. 모델 응답의 expected_item_ids도 빈 배열이어야 한다. 원문·실제 출력·현재 상태·자동 검사·8개 공통 의미 기준은 유지한다.
3. 전송한 요청 그대로 기록한다. 전송 후 원래 기대표를 요청에 붙여 저장하거나 receipt 지문을 바꾸지 않는다.
4. 빈 배열에 대한 구조 검사는 실제 사례 기대 커버리지의 통과가 아니다. **커버리지 미확인을 별도 표시**하고, 원래 기대→실제 원출력→AI 근거→검사 측 대조 상태를 reporter 또는 별도 post-check에 연결한다.
5. vendor/f01/review-record.mjs의 expectedOutput은 일부 명시 필드를 결정적으로 비교할 수 있으나 현재 fullflow에서 자동 호출되지는 않는다. baseline에는 F01 전용 C값을 강제하지 않는다. 자연어 조건·R02/R03의 의미 대조는 완료될 때까지 미확인으로 남긴다.

이는 선택한 비교 방식의 입력·검사 연결 작업이다. 제품 생성 기능이나 완료 기준을 새로 추가하는 것은 아니다. 실제 연결 전에는 기존 계약의 필드·메타데이터·reader 요구를 다시 읽어 호환성을 확인하고, 기대를 보지 않은 새 판정을 이전 판정과 같은 증명으로 오인하지 않는다.

## 필요한 새 증명 범위

conversation은 기대 비노출·원문 보존·정상/비검토/실패·F01 빈 ID 처리·저장 reader 재검사·새 인용 차단을 검사한다. controller/inspection/environment는 새 import와 동결 연결을 검사한다. reporter는 새 reader·정책 검증·기대 대조의 미확인 표시와 분모 보존을 검사한다. 변경되지 않은 accounting/dispatch/factory/coupling은 같은 파일·형식의 기존 증명을 재결합하되 통합 receipt 집계를 확인한다.

기존 source-manifest-v10 생성기는 가져온 폴더의 mjs/json/txt를 폭넓게 수집한다. 정책 폴더 전체를 넣으면 focused 승인 checker와 기록까지 따라갈 수 있으므로, 실제 runtime 모듈·프롬프트·스키마 의존성을 명시적으로 고정한다. checker·로컬 증명은 별도 근거로 연결한다. 실제 사용하는 의존성의 지문을 생략해서 경계 문제를 피하지 않는다.

개발26종×3회×2군의 자료·순서·기대 자체는 유지한다. 새 실행 폴더·계획·권한·현재 제어·환경 증명을 발급하고, 원래 전체 실행03과 D07 실행을 덮어쓰지 않는다. D11 R3-B 미확정과 모든 사용자 승인 범위를 보존한다.
