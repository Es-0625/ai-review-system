# 검사 자료·관찰 모듈 의존성 분리 결과 0.1

**M1 미완료 · N05-P3 · 개별 검사 138/138 통과 · 이전 미통과 39/39 확인 · 공통 기능 미검증 · 전체 증명 없음.**

새 `n05-dependencies-v01`에서 [보완 계획](dependency-separation-plan-v01.md)을 적용하고 고정한 9개 파일을 동시성1·1회 실행했다. native 집계는 {"test_count": 138, "passed": 138, "failed": 0, "cancelled": 0, "skipped": 0, "todo": 0}다. 공통 수용 상태는 `unavailable`, 기능 `unverified`, 성능 `not_assessed`, 종료 `settled`, 기록 완전성 `unavailable`다. 이 결과는 전체 로컬 증명·실제 모델 의미 정확성·반복 일관성 검증이 아니다.

## 변경과 자료 흐름

- 현재 실행 코드 11곳의 관찰 모듈 참조를 `candidate/observability/phase-observer.mjs`로 연결했다. 관찰 구현은 이전 파일과 바이트가 같고 기존 `test/support` 경로는 같은 함수를 다시 내보낸다. 검사 폴더를 제외한 사본에서도 모듈이 남는다. 관찰 정책·종료 권한·시간 제한은 변경하지 않았다.
- 과거 의미 0.1/0.2 패키지의 원래 핀 275개, 원래 근거 18개, 비교 계획 2파일을 독립 묶음 295개로 구성했다. 현재 제어기는 고정 계획과 해당 묶음을 검증한 다음 그 묶음의 제공자·의미 검사기를 불러온다. 현재 코드 해시와 과거 묶음 해시는 별도로 결합한다.
- 과거 manifest 해시·파일 목록·각 바이트를 검사한다. 누락·변조·추가 파일·잘못된 경로·검증되지 않은 제공자 연결은 차단한다. manifest를 새로 계산하더라도 원래 비교 계획의 핀 검사를 우회할 수 없다. 현재 파일로의 자동 대체는 없다.
- 과거 실행에 필요한 모듈 24개가 모두 핀 안에 있음을 확인했다. 과거 가상 기대 판정은 과거 동작 호환성을 위한 자료이며 현행 의미 판정·사용자 승인으로 승격하지 않았다.

현재 후보 SHA256: `2aa90aa1235ee7b433be5658c7a2138ba026f85724308c9a429ae967be265aa6`. 과거 묶음 manifest SHA256: `673b80923d8586e6a8e780b49e35db7b6d5fbe773391fb922092a43e0d0bfe5e`. 검사 전후 동일하다.

## 실제 로컬 결과

| 파일 | 전체 | 통과 | 실패 | 취소 |
|---|---:|---:|---:|---:|
| comparison-binding.test.mjs | 1 | 1 | 0 | 0 |
| comparison-cli.test.mjs | 2 | 2 | 0 | 0 |
| comparison-plan.test.mjs | 14 | 14 | 0 | 0 |
| comparison-report.test.mjs | 66 | 66 | 0 | 0 |
| comparison-review-boundaries.test.mjs | 9 | 9 | 0 | 0 |
| comparison-runner.test.mjs | 15 | 15 | 0 | 0 |
| dependency-historical.test.mjs | 11 | 11 | 0 | 0 |
| dependency-observer.test.mjs | 4 | 4 | 0 | 0 |
| test-selection.test.mjs | 16 | 16 | 0 | 0 |

직전 전체 실행에서 미통과한 비교 23건·선택 16건을 파일과 검사 이름으로 연결해 **39/39건 native 통과**를 확인했다. 선택한 범위의 기존 정상 사례는 **84/84건 유지**, 새 경계는 15건이다. 원래 검사 파일 128개와 검증 문장은 변경하지 않았다. 검사 폴더의 호환 연결 파일과 새 경계 파일만 별도로 구분한다.

| 파일 | 검사 | 이전 native | 현재 native |
|---|---|---|---|
| comparison-plan.test.mjs | comparison fixes six original outputs and 36 unique cross-version evaluations | failed | passed |
| comparison-plan.test.mjs | actual payload omits original verdicts and generated arm/repeat identities; common content stays equal | failed | passed |
| comparison-plan.test.mjs | changed common expectation is visible to hash comparison | failed | passed |
| comparison-review-boundaries.test.mjs | adapter failure with confirmed source terminal preserves the correct continuation boundary | failed | passed |
| comparison-review-boundaries.test.mjs | adapter failure with unconfirmed source terminal preserves the correct continuation boundary | failed | passed |
| comparison-review-boundaries.test.mjs | adapter failure with missing source terminal preserves the correct continuation boundary | failed | passed |
| comparison-review-boundaries.test.mjs | dispatch with unknown terminal stops at first slot and preserves the known dispatch count | failed | passed |
| comparison-review-boundaries.test.mjs | adapter source receipt missing lowers cached validity without a new invocation | failed | passed |
| comparison-review-boundaries.test.mjs | adapter source receipt tampered lowers cached validity without a new invocation | failed | passed |
| comparison-review-boundaries.test.mjs | failed evaluator reason is visible in the rendered comparison, not only in internal row.error | failed | passed |
| comparison-review-boundaries.test.mjs | cached terminal result missing returns a preserved current failure view without dispatch | failed | passed |
| comparison-review-boundaries.test.mjs | cached terminal result tampered returns a preserved current failure view without dispatch | failed | passed |
| comparison-runner.test.mjs | 36 slots use both preserved evaluators without generation or promoting violation to evaluator failure | failed | passed |
| comparison-runner.test.mjs | both evaluator formats stay separate and all malformed responses remain without retries | failed | passed |
| comparison-runner.test.mjs | cached missing raw evidence invalidates current view without replacing original or re-calling | failed | passed |
| comparison-runner.test.mjs | cached tampered raw evidence invalidates current view without replacing original or re-calling | failed | passed |
| comparison-runner.test.mjs | start without finish is unknown and never automatically repeated | failed | passed |
| comparison-runner.test.mjs | explicit aborted run sends no calls and is resumable only as unstarted slots | failed | passed |
| comparison-runner.test.mjs | pending pause stops later calls and retains late bytes | failed | passed |
| comparison-runner.test.mjs | pending cancel stops later calls and retains late bytes | failed | passed |
| comparison-runner.test.mjs | pending change stops later calls and retains late bytes | failed | passed |
| comparison-runner.test.mjs | control disappearance fails closed without waiting for a model retry | failed | passed |
| comparison-runner.test.mjs | completed local failure consumes one scheduled attempt and remaining slots still run | failed | passed |
| test-selection.test.mjs | original bug: existing test plus nonexistent comparison-recovery file is blocked before either executes | failed | passed |
| test-selection.test.mjs | missing first argument also blocks a valid later file | failed | passed |
| test-selection.test.mjs | one missing file cannot silently run zero tests and exit successfully | failed | passed |
| test-selection.test.mjs | every missing argument is reported together with its original index | failed | passed |
| test-selection.test.mjs | directory is not an explicitly requested test file | failed | passed |
| test-selection.test.mjs | blank explicit path is blocked: "" | failed | passed |
| test-selection.test.mjs | blank explicit path is blocked: "   " | failed | passed |
| test-selection.test.mjs | a file used as a parent directory is a missing test path | failed | passed |
| test-selection.test.mjs | an unmatched absolute file path is diagnosed without partial execution | failed | passed |
| test-selection.test.mjs | explicit wildcard is not silently expanded into a different test selection | failed | passed |
| test-selection.test.mjs | valid relative file runs exactly that file and links its selection record | failed | passed |
| test-selection.test.mjs | valid absolute file path is still supported | failed | passed |
| test-selection.test.mjs | two exact files including Unicode and spaces both execute | failed | passed |
| test-selection.test.mjs | omitting explicit paths retains complete automatic discovery and local proof | failed | passed |
| test-selection.test.mjs | empty automatic discovery blocks instead of invoking implicit broader Node discovery | failed | passed |
| test-selection.test.mjs | repeated invalid requests preserve distinct evidence without any test attempt | failed | passed |

직전 전체 검사는 동시성4, 이번 좁은 검사는 동시성1이다. 자료·의존성 수정과 실행 범위가 함께 달라졌으므로 이 결과만으로 모든 시간 편차 원인을 단정하거나 반복 일관성을 인정하지 않는다. 이전 1,962건 전체 결과는 그대로 `failed`이며 갱신하지 않았다.

## 수집 결과와 실패 기록

수집기 오류 목록:

```json
[
  {
    "code": "NODE_DESCENDANT_CONTEXT_MISSING",
    "status": "unavailable",
    "detail": 38464
  },
  {
    "code": "NODE_DESCENDANT_CONTEXT_MISSING",
    "status": "unavailable",
    "detail": 42912
  },
  {
    "code": "NODE_DESCENDANT_CONTEXT_MISSING",
    "status": "unavailable",
    "detail": 42968
  },
  {
    "code": "NODE_DESCENDANT_CONTEXT_MISSING",
    "status": "unavailable",
    "detail": 27144
  }
]
```

읽기 전용 계보 대조에서 문맥이 없는4개 프로세스 모두 정상 선택 검사의 테스트 자식6개와 부모 PID로 연결됐다. 자식의 문맥 시작·종료와 부모의 커널 종료는 확인되지만 부모 자체의 JavaScript 문맥 기록은 없다. 각 검사 사본은 `node --test` 명령을 사용했다. 중첩 검사 조정 프로세스의 관찰 시작 경로 차이는 다음 최소 재현으로 확인할 가설이며 아직 원인 확정이나 예외 승인은 아니다. [관찰 부족 대조](records/dependencies-v01/observation-gaps.json)

Node 검사 스트림의 `MaxListenersExceededWarning`은 1회 관찰했다. 원시 stderr에 남겼으며 이 경고만으로 메모리 누수를 확정하지 않는다. 리스너 한도나 보고기는 이번 의존성 범위에서 바꾸지 않았다.

준비 1차 시도는 과거 폴더에서 찾은 `candidate/scripts/run-tests.mjs`가 원래 핀과 달라 **검사 시작 전에 차단**됐다. 준비 코드·부분 사본·실패 메시지를 보존했다. 후속 준비에서는 알려진 보존본 후보의 바이트를 각각 대조해 정확히 일치하는 파일만 선택했다. 원래 핀과 계획은 수정하지 않았다. 이는 로컬 검사 재시도가 아니며 실제 로컬 묶음 시작은1회다. [준비 실패 기록](records/dependencies-v01/preparation-attempt-01-failure.json)

## 보존과 완료 범위

- 선정 기존 원본·실패·소스 **162,905파일 / 4,073,688,667바이트 변경0**을 작업 전후 확인했다. 전체 작업 공간에 대한 주장과 구분한다.
- 원시 참조 42개를 다시 해시 대조했다. 사후 기록 검사 `passed`는 실제 미통과나 미검증을 통과로 바꾸는 값이 아니다.
- 현행 의미0.8/계획50파일·other 정책·R3-B `undetermined`·DEC01–DEC03 제한 승인·사용자 최종 의미 확인 `not_run`은 유지했다.
- 실제 모델 호출·환경/전송 프로브·전체 검사 재실행은0회다. 자동 재시도와 시간 제한 변경도0회다.
- 이번 결과는 의존성 보완 범위의 로컬 검증이다. 원래 전체의 관찰 누락과 시간 초과까지 해결했다고 표시하지 않는다.

## 남은 작업과 재개 조건

다음은 이번 좁은 실행의 Node 문맥 누락4개를 최소 사례로 분리하는 계획이다. 중첩 Node 검사 조정 과정에서 관찰 시작 경로가 달라지는지 확인하고, 필수 관찰 누락과 별도 역할 증명이 필요한 조정 프로세스를 구분한다. 오류를 무시하는 예외를 먼저 넣지 않는다. 이후 이전 전체의 종료/관찰4건·Node 문맥46건에도 같은 설명이 적용되는지 별도로 대조한다. 이번 로컬 결과로 이전 전체 기록을 수정하지 않는다. 시간 초과 native3건·하위 프로세스1건은 별도 원인 검증으로 남기며 제한을 일괄 늘리지 않는다.

이후 전체 검사를 준비할 때는 새 후보·과거 묶음의 결합, 기존 전체/고정 목록에 새 경계가 추가되는 범위, 원본·실패 보존과 현재 제어 조건을 새 계획으로 고정해야 한다. 과거 실행 계획을 재호출하지 않는다. M1 AC01–AC08의 의미 정확성·반복 일관성·사용자 확인과 전체 증명은 별도 미완료로 남는다.

[기계 판독 집계](dependency-evidence-summary-v01.json) · [적용 검사](records/dependencies-v01/application-audit.json) · [회귀 대조](records/dependencies-v01/regression-check.json) · [재개 안내](START-HERE-dependencies-v01.md)
