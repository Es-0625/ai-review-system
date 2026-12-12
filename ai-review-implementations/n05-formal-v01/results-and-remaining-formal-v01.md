# 정식 정책 적용·고정/전체 실행 결과 0.1

**M1 미완료 · N05-P3 · 로컬84/84 · 고정 10/10 유효 · 전체 시작 1 · 전체 증명 0.**

정식 T03/T04 중단값을 각180초로 별도 선언하고 새 적용본에서 로컬·준비·원본 보존 확인을 거쳐 고정10개를 한 번 실행했다. 고정10개 통과 후 전체128파일을1회 시작했다. native 집계는 {"test_count": 1962, "passed": 1919, "failed": 40, "cancelled": 3, "skipped": 0, "todo": 0}, 실제 수용 결과는 `failed`다. 공통 기능 `unverified`, 성능 `not_assessed`, 종료 `settled`이며 **전체 증명은 발급하지 않았다**.

## 정책과 변경 범위

[정식 정책·실행 계획](formal-policy-and-run-plan-v01.md)에 목적·단위·범위·근거를 명시했다. 앞선 단건 관찰129.511363초·92.5512035초를 참고해180초를 임시 중단값으로 채택했다. 관찰 최댓값과의 차이50.488637초는 정상 시간 분포나 동시성4의 처리시간을 보장하는 값이 아니다. 성능 요구·비용 예산은 도입하지 않았고, 진단 외부195초를 전체 Job에 적용하지 않았다.

이전 원본을 보존한 새 `n05-formal-v01` 폴더에서 정책·현재 정책에 의존하던 검사 자료·고정 계획의 실효값 표시를 보완했다. 고정 선택표의 과거값60000은 원본과 별도 필드에 남기고 T03/T04의 실효값180000을 새 계획에 기록했다. 다른8개의 제한·이름·대상과 기존128개 검사 파일을 유지했다.

새 후보 SHA256은 `77cb114e6c307e377a6bd6326bc601a313f22e7119b5c0c4e358e6ffaf816bf0`이며 로컬 검사·계획·실행 후 동일하다. Worker·근거 검사 구현과 T03/T04 원래 검사 파일, 검증 문장63개, 의미0.8/계획50파일은 변경하지 않았다.

## 로컬·정식 결과

로컬84/84는 공통 판정/정책30개·기존 시간25개·수집기29개다. 미정 정책 차단 사례를 독립 자료로 유지하고, 선언된 정책의 근거·실효값·잘못된 문맥 결합을 확인했다. 이 결과와 실제 정식 실행 결과를 합쳐 하나의 성공률로 계산하지 않는다.

| 고정 항목 | 원시 수용 | 기능 | 성능 | 종료 | native 시간(초) |
|---|---|---|---|---|---|
| T01 | passed | passed | not_assessed | settled | 18.398 |
| T02 | passed | passed | not_assessed | settled | 28.931 |
| T03 | passed | passed | not_assessed | settled | 58.401 |
| T04 | passed | passed | not_assessed | settled | 58.342 |
| T05 | passed | passed | not_assessed | settled | 29.923 |
| T06 | passed | passed | not_assessed | settled | 25.080 |
| T07 | passed | passed | not_assessed | settled | 29.282 |
| T08 | passed | passed | not_assessed | settled | 34.168 |
| T09 | passed | passed | not_assessed | settled | 1.427 |
| T10 | passed | passed | not_assessed | settled | 1.553 |

이번 고정 T03/T04는 모두60초 안에 완료됐다. 따라서180초 선언 자체가 이번 통과나 시간 단축의 원인이라고 단정할 수 없다. 실행 시점의 부하·캐시·관찰 조건 등의 원인 분리는 수행하지 않았다.

고정 검사는 동시성1·각1회다. 종료가 확인된 일반 실패는 나머지 고정 결과 수집을 막지 않지만 전체 실행 조건을 충족시키지는 않는다. 전체는 고정10개 모두 유효하고 종료가 확인된 경우에만 동시성4·1회로 실행한다. 자동 재시도·정책 변경은0회다.

고정10개 통과 후 전체128파일을1회 시작했다. native 집계는 {"test_count": 1962, "passed": 1919, "failed": 40, "cancelled": 3, "skipped": 0, "todo": 0}, 실제 수용 결과는 `failed`다. 공통 기능 `unverified`, 성능 `not_assessed`, 종료 `settled`이며 **전체 증명은 발급하지 않았다**.

| 파일 | 검사 | native 오류 종류 |
|---|---|---|
| comparison-plan.test.mjs | comparison fixes six original outputs and 36 unique cross-version evaluations | testCodeFailure |
| comparison-plan.test.mjs | actual payload omits original verdicts and generated arm/repeat identities; common content stays equal | testCodeFailure |
| comparison-plan.test.mjs | changed common expectation is visible to hash comparison | testCodeFailure |
| comparison-review-boundaries.test.mjs | adapter failure with confirmed source terminal preserves the correct continuation boundary | testCodeFailure |
| comparison-review-boundaries.test.mjs | adapter failure with unconfirmed source terminal preserves the correct continuation boundary | testCodeFailure |
| comparison-review-boundaries.test.mjs | adapter failure with missing source terminal preserves the correct continuation boundary | testCodeFailure |
| comparison-review-boundaries.test.mjs | dispatch with unknown terminal stops at first slot and preserves the known dispatch count | testCodeFailure |
| comparison-review-boundaries.test.mjs | adapter source receipt missing lowers cached validity without a new invocation | testCodeFailure |
| comparison-review-boundaries.test.mjs | adapter source receipt tampered lowers cached validity without a new invocation | testCodeFailure |
| comparison-review-boundaries.test.mjs | failed evaluator reason is visible in the rendered comparison, not only in internal row.error | testCodeFailure |
| comparison-review-boundaries.test.mjs | cached terminal result missing returns a preserved current failure view without dispatch | testCodeFailure |
| comparison-review-boundaries.test.mjs | cached terminal result tampered returns a preserved current failure view without dispatch | testCodeFailure |
| comparison-runner.test.mjs | 36 slots use both preserved evaluators without generation or promoting violation to evaluator failure | testCodeFailure |
| comparison-runner.test.mjs | both evaluator formats stay separate and all malformed responses remain without retries | testCodeFailure |
| comparison-runner.test.mjs | cached missing raw evidence invalidates current view without replacing original or re-calling | testCodeFailure |
| comparison-runner.test.mjs | cached tampered raw evidence invalidates current view without replacing original or re-calling | testCodeFailure |
| comparison-runner.test.mjs | start without finish is unknown and never automatically repeated | testCodeFailure |
| comparison-runner.test.mjs | explicit aborted run sends no calls and is resumable only as unstarted slots | testCodeFailure |
| comparison-runner.test.mjs | pending pause stops later calls and retains late bytes | testCodeFailure |
| comparison-runner.test.mjs | pending cancel stops later calls and retains late bytes | testCodeFailure |
| comparison-runner.test.mjs | pending change stops later calls and retains late bytes | testCodeFailure |
| comparison-runner.test.mjs | control disappearance fails closed without waiting for a model retry | testCodeFailure |
| comparison-runner.test.mjs | completed local failure consumes one scheduled attempt and remaining slots still run | testCodeFailure |
| m07-latency-failure-priority.test.mjs | latency SPEC02 syntactically valid receipt byte mismatch cannot authorize a later independent read | testTimeoutFailure |
| m07-latency-finalization-boundaries.test.mjs | latency SPEC01 orphan proposed report cannot be covered by an older receipt | testTimeoutFailure |
| m07-latency-runtime.test.mjs | latency synthetic raw write failure preserves bytes accounting and failed timing | testTimeoutFailure |
| m07-latency-test-lifecycle.test.mjs | latency test timeout quiesces old body late resources and fs faults before next body | testCodeFailure |
| test-selection.test.mjs | original bug: existing test plus nonexistent comparison-recovery file is blocked before either executes | testCodeFailure |
| test-selection.test.mjs | missing first argument also blocks a valid later file | testCodeFailure |
| test-selection.test.mjs | one missing file cannot silently run zero tests and exit successfully | testCodeFailure |
| test-selection.test.mjs | every missing argument is reported together with its original index | testCodeFailure |
| test-selection.test.mjs | directory is not an explicitly requested test file | testCodeFailure |
| test-selection.test.mjs | blank explicit path is blocked: "" | testCodeFailure |
| test-selection.test.mjs | blank explicit path is blocked: "   " | testCodeFailure |
| test-selection.test.mjs | a file used as a parent directory is a missing test path | testCodeFailure |
| test-selection.test.mjs | an unmatched absolute file path is diagnosed without partial execution | testCodeFailure |
| test-selection.test.mjs | explicit wildcard is not silently expanded into a different test selection | testCodeFailure |
| test-selection.test.mjs | valid relative file runs exactly that file and links its selection record | testCodeFailure |
| test-selection.test.mjs | valid absolute file path is still supported | testCodeFailure |
| test-selection.test.mjs | two exact files including Unicode and spaces both execute | testCodeFailure |
| test-selection.test.mjs | omitting explicit paths retains complete automatic discovery and local proof | testCodeFailure |
| test-selection.test.mjs | empty automatic discovery blocks instead of invoking implicit broader Node discovery | testCodeFailure |
| test-selection.test.mjs | repeated invalid requests preserve distinct evidence without any test attempt | testCodeFailure |



| 항목 | 고정 native | 고정 시간(초) | 전체 native | 전체 시간(초) |
|---|---|---|---|---|
| T01 | passed | 18.398 | passed | 25.021 |
| T02 | passed | 28.931 | failed | 56.819 |
| T03 | passed | 58.401 | passed | 87.307 |
| T04 | passed | 58.342 | passed | 60.978 |
| T05 | passed | 29.923 | passed | 35.485 |
| T06 | passed | 25.080 | passed | 28.356 |
| T07 | passed | 29.282 | passed | 37.387 |
| T08 | passed | 34.168 | passed | 41.551 |
| T09 | passed | 1.427 | passed | 4.338 |
| T10 | passed | 1.553 | passed | 5.466 |

같은 파일·이름의 검사를 연결한 관찰이다. 고정은 단건 필터·동시성1, 전체는 같은 파일의 다른 검사들과 동시성4이므로 동일 조건의 반복 일관성 시험으로 해석하지 않는다. 수집 기록의 완전성 판정과 native 개별 결과도 구별한다.

## 미통과·관찰 부족의 분리

| 구분 | 건수 | 확인한 내용 |
|---|---|---|
| 과거 비교 계획·후속 검증 | 23 실패 | 3개 비교 파일에서 관찰. 패키지 핀 불일치가 비교 실행 이전 단계에 존재하며 후속 기대 검증도 실패. 각 건을 별도 제품 결함으로 단정하지 않음. |
| 검사 선택용 사본 | 16 실패 | 모두 `ERR_MODULE_NOT_FOUND`와 `phase-observer.mjs` 누락을 포함. 사본은 candidate/test를 제외하지만 preflight가 그 아래 지원 모듈을 가져오므로 선택 로직 이전에 멈춤. |
| 수명 관리의 하위 프로세스 | 1 실패 | `spawnSync ... ETIMEDOUT`를 받은 뒤 오류가 없어야 한다는 검증이 실패. |
| native 시간 초과 | 3 cancelled | 기존45초2건·10초1건. 이번 동시성4에서 관찰됐지만 동시성만이 원인인지는 미검증. |
| 수집 관찰 부족 | 종료/관찰4건·하위Node 문맥46건 | 위43개 native 미통과 건수에 합산하지 않는 별도 문제. |

원시 집계40실패+3cancelled와 관찰 부족을 구분한다. 소유 프로세스393개, 활성0, 외부 강제 종료 개입0을 확인했다. 그러나 `HOST_EXIT_OR_OBSERVER_MISSING`4건과 `NODE_DESCENDANT_CONTEXT_MISSING`46건이 있어 `record_integrity=unavailable`, 공통 `functional=unverified`다. 종료가 확인됐다는 사실로 관찰 누락을 통과 처리하지 않았고, 미검증 표시로 원시 실패를 지우지도 않았다. [분류 근거](records/formal-v01/failure-analysis.json)

## 실행 중 읽기 전용 대조

과거 비교 계획의 패키지 핀275개 중 `candidate/evaluation/preflight.mjs` 1개의 길이/해시가 불일치했다. 직전 `n05-acceptance-v03`에서도 같은1개가 불일치했고 현행 파일 내용은 직전과 같았다. 이 파일은 이번 중단 정책 변경 대상이 아니다. 비교 계획 로더가 모든 패키지 핀을 먼저 확인하므로 일부 비교 검사에서 실제 비교 호출 전에 멈춘 원인을 설명한다.

다만 이 대조만으로 전체 실패를 모두 같은 원인이라고 확정하지 않는다. 과거 고정 계획의 기대 해시를 새 값으로 바꾸거나 원본을 수정하지 않았다. [읽기 전용 대조 결과](records/formal-v01/comparison-pin-audit.json)에 현재·직전·기대값을 구분했다.

## 보존·판정 한계

- 선정한 기존 원본·실패·소스 **57,156파일 / 2,513,667,714바이트 변경0**을 실행 전후 확인했다. 작업 공간 전체에 대한 보존 주장과 구분한다.
- 실행 후 후보 동일성과 원시 참조 503건의 해시를 다시 대조했다. 이 기록 검사 `passed`는 실제 실행의 실패·미완료를 통과로 바꾸는 판정이 아니다.
- 정식 실행은 실제 로컬 검사이며 모델 응답은 작성된 자료를 사용하는 범위다. 실제 모델 호출·실제 환경/전송 프로브는0회다.
- 원시 failed/cancelled, 공통 기능 미완료/실패/미검증, 성능 미평가, 종료 확인을 별도로 유지한다. 세부 단계 trace는 이번 실행의 필수 증거로 새로 주장하지 않는다.
- R3-B `undetermined`, DEC01–DEC03 제한 승인, 사용자 최종 의미 확인 `not_run`을 유지한다. 이번 실행으로 나머지 사례의 의미 승인을 대신하지 않는다.

## 다음 권고

먼저 preflight의 계측 의존성과 과거·현재 검사 자료 연결을 분리하는 보완안을 정한다. 과거 비교 계획의 기대 해시를 현재 값으로 덮어쓰지 않고 원래 버전의 독립 자료 묶음을 검토하며, 검사 사본이 필요한 모듈을 빠뜨리지 않도록 구성한다. 이 자료·의존성 보완은 좁은 로컬 검사로 먼저 확인한다. 하위 프로세스 관찰 누락과 시간 초과3건·하위 프로세스 시간 초과1건은 별도 원인 검증으로 남긴다. 제한값을 일괄 늘리거나 성공할 때까지 재호출하지 않는다.

정상 시간 분포·계측 부가 시간·실제 모델 의미 정확성·반복 일관성·M1 완료 기준 종합은 별도로 남는다. [재개 안내](START-HERE-formal-v01.md) · [기계 판독 집계](formal-evidence-summary-v01.json) · [공개 범위](PUBLIC-SOURCE-NOTES-formal-v01.md)
