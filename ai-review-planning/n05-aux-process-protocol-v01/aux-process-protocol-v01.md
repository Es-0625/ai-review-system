# 보조 프로세스 호출·종료 기록 규약 0.1

**M1 미완료 · N05-P3 · 계획 문서 · 제품 적용·제품 검사·모델 실행0회.**

이 규약은 부모 검사 프로세스가 시작한 **로컬 가상 서버**의 호출, PID(운영체제가 부여한 프로세스 번호), 종료 요청과 실제 종료를 연결한다. [직전 분석](../../ai-review-implementations/n05-observation-audit-v01/results-and-remaining-observation-audit-v01.md)의 중첩 CLI1건·전송 종료4건·호출 연결 미확인45건은 그대로 유지한다. 계획을 작성했다고 기존 오류를 해결 처리하지 않는다.

## 1. 선택한 방식과 적용 경계

자식에게 관찰용 환경 변수를 넣는 대신 **소유 부모가 호출 전후 기록을 남기고, 수집기가 별도 Job 기록과 대조**한다. Windows Job은 이번 실행에 속한 프로세스의 생성·종료를 관리하는 기존 장치다. 부모의 기록만으로 종료나 소유를 확정하지 않는다.

```mermaid
flowchart LR
    P[고정 실행 계획·소스 지문] --> H[관찰된 검사 호스트]
    H --> J[호출 전 intent·순차 이벤트]
    H --> C[격리 환경의 로컬 가상 서버]
    C --> H
    C --> O[기존 Job 생성·종료 기록]
    J --> V[수집기의 소유·종료 대조]
    O --> V
    V --> R[관찰 충분성·기능·종료 판정 분리]
```

| 대상 | 이번 규약의 처리 |
|---|---|
| 허용 목록에 고정된 로컬 가상 서버 | 부모 호출 기록과 Job을 이용한 보조 증거 경로의 후보 |
| 일반 Node, 검사 호스트, 중첩 테스트 부모, Worker | 기존 문맥·종료·Worker 규칙 유지. 보조 역할로 바꾸지 않음 |
| 실제 모델·외부 App Server·인증 검사 | 이번 보조 예외의 대상 아님. 기존 실행 권한·전송 제어 유지 |
| 사본 ready의 중첩 부모1건 | 기존 중첩 관찰 규약으로 확인. 새 가상 서버 역할을 붙이지 않음 |

이 계획의 재현 범위는 `local_check`와 명시된 `diagnostic`뿐이다. `formal_acceptance`와 실제 모델 실행을 활성화하지 않는다. 향후 전체 로컬 실행에 연결할 때도 별도 고정 계획과 역할 명세가 필요하다.

처음 허용할 기존 서버는 `fake-appserver.mjs`, `p3c-fake-server.mjs`, `latency-appserver.mjs`다. 최소 재현용 새 서버도 적용본에서 소스·실행 파일·호출 위치·시나리오·기대 자식 수를 고정해야 한다. 파일명이나 `role` 문자열만 같아서는 허용하지 않는다. [소스 지문](source-snapshot-v01.json)은 현재 참고본23파일을 고정한 자료이며 아직 만들지 않은 적용본의 지문은 아니다.

부모 관찰 방식은 격리를 유지하고 현재 누락 경로를 설명할 수 있다. 대신 부모가 비정상 종료하면 기록이 잘릴 수 있고, 호스트와 수집기가 같은 잘못된 선언을 믿을 위험이 있다. 그래서 외부 Job 대조·고정 소스·검사 호스트의 기존 문맥 검증을 요구한다. 해시는 바이트 동일성 검사용이며 악의적인 호스트가 모든 자료를 다시 만드는 상황까지 방어하는 서명 체계는 아니다.

## 2. 권한과 호출 등록

등록은 고정된 검사 자료의 부모 코드에서 수행한다. 외부 입력·자식 출력·전송 응답이 스스로 역할이나 기대값을 정할 수 없다.

1. 부모는 기존 관찰 입력과 실행 ID·shard·bindings 해시를 검증한다. 실행 계획의 `case_id`, 허용 호스트 파일 지문, 가상 서버 지문, 실행 파일 지문, 인자 구조, 환경 프로필이 맞아야 한다.
2. 검사 전용 등록기가 검증한 관찰 핸들을 전송 호출에 전달한다. 구현 시 두 `appserver.mjs`의 선택적 부모 관찰 인자로 연결하고, 기존 `scope`·`beforeDispatch`·`finalCheck`를 대체하지 않는다. 실제 모델 실행에서는 이 핸들을 허용하지 않는다.
3. `intent.json`을 새 파일로 기록한 뒤 실제 spawn을 시도한다. 기록 실패나 계획 불일치는 **spawn 이전 차단**이다. 기존 `spawn_count`는 의미를 바꾸지 않고, 새 `spawn_attempts`·`spawn_successes`와 구분한다.
4. 자식 생성 후 기록 실패가 발생해도 소유한 자식 정리를 계속한다. 정리 성공을 기록 성공으로 바꾸지 않으며 증거는 unavailable 또는 명시적 불일치가 있으면 failed다. 외부 PID를 검색해 임의로 종료하지 않는다.

Windows 환경 키는 비교 시 대소문자를 정규화한다. 환경 값·인증 자료·입력 본문·명령행 전체를 새 기록에 복제하지 않는다. 기록할 환경 정보는 `profile`, `has_node_options`, `has_n05_observer_keys`, 공개된 허용 키 목록의 해시뿐이다. `{}` 또는 SystemRoot만 전달하는 기존 격리 프로필을 그대로 비교한다. 실제 키 존재 여부는 부모가 spawn에 넘긴 객체에서 읽으며 기대표로 채우지 않는다.

기존 부모 환경을 그대로 받던 전송4상황은 `inherited_original` 프로필로 별도 고정한다. 이미 있던 관찰 설정을 이번 작업에서 제거하거나 추가하지 않는다. `empty`, `systemroot_only`, `inherited_original`을 같은 환경으로 표시하지 않는다.

## 3. 기록 형식

새 기록은 수집용 실행 폴더 아래 `aux/<invocation_id>/`에 둔다. 전송 산출물 폴더와 분리해 `transport.json` 저장 실패 시험에서도 수명 기록이 함께 사라지지 않게 한다. `invocation_id`는 생성 전에 한 번 정하고, 이름 충돌 시 새 자료로 덮어쓰지 않는다. 경로는 선언된 루트 안의 일반 파일이어야 하며 탈출·symlink·Windows reparse 경로는 거부한다.

| 파일 | 작성 주체·시점 | 필수 내용 |
|---|---|---|
| `intent.json` | 부모, spawn 전 | 아래 식별·계획·역할·소스·환경 필드, 기대표 해시 참조 |
| `events.jsonl` | 부모, 발생 순서대로 추가 | 공통 식별자, seq, 부모 시계, event, 실제 관찰 payload |
| `journal-complete.json` | 부모, 정리·기록 종료 후 1회 | intent/event 해시·바이트·마지막 seq, 저장 오류 코드, 정리 관찰 상태 |
| `assessment.json` | 수집기, Job 종료 후 | 기록 충분성, Job 대조, 기대 일치, 기능·종료·성능의 분리 판정 |

`intent` 스키마 이름은 `N05-AUX-PROCESS-INTENT-0.1`, 이벤트는 `N05-AUX-PROCESS-EVENT-0.1`, 부모 마감은 `N05-AUX-PROCESS-JOURNAL-0.1`, 수집 판정은 `N05-AUX-PROCESS-ASSESSMENT-0.1`로 정한다. 필수 키 누락과 알 수 없는 판정 enum을 허용하지 않는다.

| 필드 | 타입·규칙 |
|---|---|
| `run_id`, `shard_id`, `bindings_sha256`, `input_sha256`, `plan_sha256` | 비어 있지 않은 문자열. 해시는 SHA-256 64자리. 기존 실행 입력·새 고정 계획과 일치 |
| `invocation_id`, `case_id`, `owner_pid` | 호출 고유 ID·고정 사례 ID·양의 정수 PID. owner는 검증된 검사 호스트 |
| `scope`, `role` | 허용 scope와 `local_fixture_auxiliary` 상수. 선언만으로 자격을 얻지 못함 |
| `owner_source`, `executable`, `fixture`, `argv_shape` | 각각 경로/지문 또는 공개된 구조 지문. 실제 실행과 전후 대조. 가상 서버는 손자 프로세스·Worker를 만들지 않는 고정 소스 |
| `artifact_rel`, `environment_profile`, `expectation_ref` | 루트 내 상대 자료 경로·고정 환경 프로필·검사 측 기대표 경로/해시 |
| 이벤트 공통 | `intent_sha256`, `seq`(1부터 연속), `owner_clock_id`, `owner_monotonic_ms`, `event`. UTC는 표시용 선택 필드 |
| 생성 뒤 이벤트 | `child_pid`를 실제 ChildProcess에서 읽음. 생성 실패는 null과 실패 단계를 명시하며 0이나 추측값으로 채우지 않음 |
| 수집기의 Job 연결 | `run_id + shard_id + child_pid + process_created 이벤트 seq`와 Job 파일 해시. 생성·종료 시점은 원래 출처와 정밀도를 보존 |

생성 실패 전용 S04/R05에서는 `executable.target_kind=authored_missing_target`, `sha256=null`, `expected_absent=true`를 고정 계획에 명시한다. 이 제한된 부정 사례에서만 존재하지 않는 자식 실행 대상을 허용한다. 부모 실행기·검사 파일·기록기·기대표는 모두 실제 존재하고 지문이 맞아야 한다. 일반 실행 대상의 해시 누락은 계속 차단한다.

Job의 현재 `created_ms`는 생성 알림을 읽은 시각이며 운영체제의 정밀한 생성 시각으로 이름을 바꾸지 않는다. 같은 실행에서 PID 생성이 중복되거나 재사용 가능성을 구분할 수 없으면 연결을 거부한다. PID 숫자·벽시계 시각만으로 다른 기록을 이어 붙이지 않는다. 부모·Job의 서로 다른 단조 시계를 직접 빼거나 정렬하지 않는다. 부모 안에서는 seq와 같은 clock의 시간으로 순서를 검사하고, 두 기록 간에는 고유 식별·소유·Job 사건을 대조한다.

## 4. 사건과 상태 전이

| event | 발생 조건·payload |
|---|---|
| `spawn_attempt` | 호출 직전. 같은 intent에서 1회. 시도 사실이며 성공 선언 아님 |
| `spawn_observed` | 실제 spawn 성공 사건. child_pid·실행 대상 지문 |
| `spawn_error` | 생성 실패. 허용된 오류 code·phase만 기록. 기존 child가 있다면 생성 실패로 재분류하지 않음 |
| `process_error` | 생성 이후의 비동기 오류. 허용 오류 code·phase·알려진 control_id를 기록. 원인을 특정할 수 없으면 control_id=null이며 임의 연결하지 않음 |
| `control_requested` | 종료를 요청한 이유와 `control_id`, 대상 child_pid, 요청 방식·signal. 실제 호출 전에 기록 |
| `control_result` | 같은 control_id에 `sent`, `not_sent`, `threw`, `skipped_already_closed` 중1개. boolean 반환은 sent/not_sent로 보존하며 종료 성공으로 해석하지 않음 |
| `exit_observed` | 실제 Node exit의 `code`, `signal`, 둘의 관찰 시각. 값의 null을 임의 보정하지 않음 |
| `close_observed` | 실제 Node close의 `code`, `signal`. exit와 별개 사건 |
| `artifact_persistence_failed` | 별도 전송 산출물 저장 실패. 자료 참조·허용 오류 code만 기록 |
| `journal_failed` | 관찰 기록 자체의 저장 실패. 가능한 상위 기록에 남기고 재구성해 통과시키지 않음 |

자연 종료는 `intent → spawn_attempt → spawn_observed → exit_observed → close_observed → journal-complete`다. 종료 요청은 생성 이후부터 사이에 들어갈 수 있다. `spawn_error` 분기에는 성공 PID를 요구하지 않지만 오류·close·전체 Job 대조와 고정된 실패 기대를 요구한다. `intent` 작성 전 차단은 별도의 준비 결과에 `spawn_attempts=0`으로 남기며 가짜 이벤트를 만들지 않는다.

중복 취소는 요청 사실을 보존하되 같은 종료 동작을 반복하지 않는다. 이미 close를 확인했다면 `skipped_already_closed`로 남기고 PID로 다시 kill하지 않는다. `not_sent`·`threw` 뒤에도 자연 종료가 실제 확인될 수 있다. 이때 종료 관찰과 제어 동작 실패를 각각 보고한다. 서로 다른 control_id를 하나로 합치지 않는다.

반환 이후 비동기 error가 와도 앞서 기록한 sent를 지우거나 동기 예외 threw로 바꾸지 않는다. `error_events` 배열에 별도 보존하고 고정 기대와 대조한다. 오류와 exit/close가 겹쳐도 부모 마감은 한 번만 한다. 생성 직후 핸들러를 연결하기 전에 await를 끼워 빠른 사건을 놓치지 않도록 구현해야 한다.

Node 문서상 spawn 성공·생성 오류, exit·close, signal 전송 성공과 프로세스 종료는 서로 다르다. 그래서 code·signal·반환·실제 종료를 별도 필드로 유지한다. 해당 실행 버전의 [Node v24.18.0 공식 문서](https://nodejs.org/download/release/v24.18.0/docs/api/child_process.html#event-close), [spawn 설명](https://nodejs.org/download/release/v24.18.0/docs/api/child_process.html#event-spawn), [killed 설명](https://nodejs.org/download/release/v24.18.0/docs/api/child_process.html#subprocesskilled)을 참고했다. 문서 확인은 이 환경에서 새 동작을 실행 검증한 것이 아니다.

## 5. 수집 순서와 차단 기준

1. 기존 입력·native 출력·Job 완전성·검사 호스트 문맥·Worker·중첩 관찰을 먼저 검사한다. 여기서 생긴 오류를 보조 기록으로 지우지 않는다.
2. 고정 계획에 선언된 모든 보조 호출을 검사한다. 없어진 자료는 unavailable, 읽을 수 있으나 식별·해시·역할·내용이 모순이면 failed로 판정한다. 잘린 미완료 journal은 unavailable, 마감됐다고 선언한 불완전·잘못된 JSON은 failed다.
3. owner가 해당 검사의 호스트인지, child가 같은 완전한 Job에 속하는지, PID 사건이 유일한지, 소스·실행 구조·프로필·경로가 일치하는지 확인한다. 그 결과로만 `eligible_auxiliary_pids`를 만든다. 부모 선언의 PID 목록을 그대로 허용 목록으로 쓰지 않는다.
4. 완전히 검증된 **그 자식 하나**만 두 누락 오류의 대체 증거로 사용할 수 있다. 손자·같은 파일명·같은 이미지의 다른 PID로 확장하지 않는다. 자체 문맥이 있으면 식별·순서·Worker 기록을 계속 검사하며 모순을 부모 기록으로 덮지 않는다.
5. 종료가 확인된 격리 보조 서버는 JS 문맥 부재가 가능하다. `context_start`만 있는 경우에는 해당 자식의 실제 control 요청·sent 반환, close 및 Job 종료를 함께 요구한다. 자연 종료를 주장하거나 not_sent/threw뿐인데 존재하던 JS 종료만 빠졌다면 unavailable로 유지한다. 일반 Node는 기존 필수 문맥 규칙을 그대로 따른다.
6. Job의 활성0은 전체 종료 확인에 사용하되 정확한 개별 exit 시점·코드로 바꾸지 않는다. 새 보조 경로는 실제 Node close와 유일한 Job 소유·종료 확인을 함께 요구한다. 개별 Job 알림이 없고 활성0의 상한만 있으면 `exit_precision=upper_bound`로 보존한다. 소유 또는 Job 완전성이 불명확하면 차단한다.

`kill()`이 true였다는 기록만 있거나 `exit_code=null`만 있다는 이유로 통과시키지 않는다. Node의 `(code, signal)`과 운영체제 종료 코드를 각 출처 그대로 기록한다. 자연 종료 코드가 양쪽에 존재하면 의미가 같은 값을 대조하고, signal 종료는 운영체제 코드와 숫자 동등성을 강제하지 않는다. 실제 중단 원인의 인과관계가 확정되지 않으면 `termination_attribution=undetermined`로 둔다.

## 6. 출력 판정과 완료의 의미

| 출력 필드 | 의미 |
|---|---|
| `evidence_status` | passed / failed / unavailable. 규약에 맞는 근거의 충분성과 모순 |
| `process_observation` | not_started / spawn_failed / exited / unresolved. 실제 생성·종료 관찰 |
| `control_outcome` | not_requested / sent / not_sent / threw / skipped_already_closed / multiple. 개별 요청 배열을 같이 보존 |
| `error_events` | 생성 이후 비동기 오류의 원문을 허용 필드로 보존한 배열. 빈 배열도 명시하며 control 반환값으로 대체하지 않음 |
| `fixture_expectation` | matched / mismatched / unverified. 고정된 검사 측 기대와 비교 |
| `transport_status`, `native_status` | 원래 전송·native 판정을 그대로 별도 보존 |
| `functional`, `safety`, `performance` | 기존 공통 판정. 성능 기준이 없으면 not_assessed |
| `context_evidence_source` | js_context / verified_parent_and_job / unavailable. 대체 근거 사용을 숨기지 않음 |

의도된 취소·생성 실패는 실제 상태를 failed/cancelled/spawn_failed로 남긴 상태에서 기대 일치를 확인할 수 있다. 이때 native 검사는 통과할 수 있지만 실제 전송 성공으로 표기하지 않는다. 기록 불충분이면 기능 통과를 승격하지 않으며 Job 종료가 관찰됐다는 별도 안전 사실만 유지할 수 있다.

이번 문서 작성의 완료 조건은 식별·순서·격리·출력·차단 기준과 최소 사례·진행 조건의 일치다. 실제 규약 구현과 통과는 [재현 계획](minimal-reproduction-plan-v01.md)의 후속 작업이다. 원래 전체failed, R3-B `undetermined`, DEC01–DEC03 제한 승인, 사용자 최종 의미 확인 `not_run`, M1 미완료를 유지한다.
