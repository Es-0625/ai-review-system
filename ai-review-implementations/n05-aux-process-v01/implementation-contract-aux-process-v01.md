# 보조 프로세스 적용 규약 0.1

**M1 미완료 · N05-P3 · P1 적용 규약. P2 실행 준비를 대신하지 않는다.**

[기획 규약 0.1](../../ai-review-planning/n05-aux-process-protocol-v01/aux-process-protocol-v01.md)을 다음 코드에 연결했다. 원래 이벤트·판정 enum은 유지하고, 종료 요청 재사용 여부를 확인할 보강 필드만 추가했다. 검사 범위·실패·남은 단계는 [결과 문서](results-and-remaining-aux-process-v01.md)를 따른다.

| 위치 | 책임 | 잘못되거나 부족할 때 |
|---|---|---|
| [common.mjs](candidate/auxiliary-v01/common.mjs) | 버전·사건 종류·계획·경로·환경 형태·지문 | 선언 모순·경로 이탈 거부 |
| [journal.mjs](candidate/auxiliary-v01/journal.mjs) | 호스트 등록·한 번만 사용하는 핸들·실제 사건 기록·소유 객체 정리 | 생성 전 저장 실패 차단, 생성 뒤 저장 실패는 정리 유지·기록 unavailable |
| [contract.mjs](candidate/auxiliary-v01/contract.mjs) | 계획·intent·사건·마감·Job·문맥·기대표 대조 | 누락 unavailable, 모순 failed, 일반 Node 면제 금지 |
| [readiness.mjs](candidate/auxiliary-v01/readiness.mjs) | 명시 파일·지문·단계·승인 경계 확인 | 파일 탐색 대체 없이 시작 전 차단 |
| [기본 전송](candidate/transport/appserver.mjs) · [지연 전송](candidate/transport-latency-v01/appserver.mjs) | 선택적 관찰 핸들을 기존 spawn·취소·정리·결과 저장에 연결 | 기존 scope·dispatch 직전 제어 유지 |
| [수집기](candidate/acceptance-v02/collect.mjs) | 완전한 보조 근거만 기존 문맥 누락 판단에 반영 | 다른 문맥·Job·Worker 오류는 계속 차단 |
| [자료 생성기](candidate/test/aux-static-fixtures.mjs) · [검사 실행기](candidate/test/aux-static-check.mjs) | 고정 기대표와 독립된 가상 자료 생성·36변형·보강 검사 | 원본 결과와 매 실행 소스 사본 보존 |

## 연결과 경계

`input.aux_plan`의 지문으로 고정 계획을 찾는다. 계획은 관찰된 검사 호스트, 가상 코드, 실행 파일, 인자 형태, 환경 프로필, 결과 경로와 기대표를 고정한다. 실제 호스트에서 `registerAuxiliary`를 호출하고 `bindAuxiliary`가 실제 인자를 대조한 후에만 자식을 생성할 수 있다. 다른 소유자의 객체를 정리하거나 같은 핸들로 다시 결합할 수 없다.

수집 시에는 같은 run·shard·계획·입력·owner·Job의 자료인지 확인한다. PID는 생성 근거와 일대일로 연결한다. 중복·다른 Job·자체 문맥과 모순·Worker 흔적은 선언으로 덮지 않는다. 정밀 종료 관찰과 운영체제가 나중에 확인한 종료 상한을 구분하며 서로 다른 시계를 빼서 지연 시간을 계산하지 않는다.

부모의 한 줄 선언이나 kill 반환만으로 관찰을 통과시킬 수 없다. 실제 생성·exit·close·완전한 Job 회계와 필요한 문맥이 함께 있어야 한다. 의도된 생성 실패는 S04/R05로 고정한 없는 실행 대상에 한정하고, 실행기나 검사 파일 자체가 없는 상태와 구분한다.

## 종료 요청의 보강 필드

| 상황 | result | api_invoked | api_return | 연결 |
|---|---|---:|---|---|
| 실제 kill 호출이 true 반환 | sent | true | true | 고유 control_id |
| 실제 kill 호출이 false 반환 | not_sent | true | false | 고유 control_id |
| 실제 kill 호출이 예외 | threw | true | null | 오류 코드 별도 보존 |
| close가 이미 관찰됨 | skipped_already_closed | false | null | 추가 kill 없음 |
| 앞선 sent가 진행 중이라 정리 요청이 재사용 | not_sent | false | null | 새 control_id + 앞선 sent의 reused_control_id |

마지막 행의 `not_sent`는 새 OS 호출을 보내지 않았다는 뜻이다. 실제 false 반환과 혼동하지 않도록 `api_invoked`·`api_return`·`reused_control_id`를 함께 검증한다. 요청 자체를 생략하거나 서로 다른 요청 ID를 합치지 않는다. 같은 요청의 결과가 중복되거나, 재사용 참조가 앞선 sent를 가리키지 않으면 모순으로 처리한다. 선택 필드가 없는 기획의 원래 sent/not_sent 자료는 실제 반환 true/false로 계속 검사한다.

비동기 `process_error`는 kill의 동기 반환·예외와 별도 사건이다. 오류 메시지 원문·환경값은 기록하지 않고 허용된 오류 코드와 환경 키 형태만 남긴다. `sent`가 실제 종료나 그 원인을 증명하지는 않으며, 원인 attribution은 근거가 부족하면 undetermined다.

## 출력의 해석

- `evidence_status`: 보조 관찰 근거가 충분하고 모순 없는지. 기대 일치나 기능 성공을 뜻하지 않는다.
- `fixture_expectation`: 검사 측 기대표와 실제 관찰의 matched / mismatched / unverified.
- `functional`, `safety`, `performance`: 각각 별도 판정. 충분한 관찰과 기대 불일치가 함께 있으면 기능은 failed다.
- `transport_status`, `native_status`, `exit_precision`, `control_outcome`, `error_events`: 원래 전송·검사·운영체제·제어 사건을 따로 보존한다.
- 수집기의 최종 `status`: 보조 근거뿐 아니라 원래 입력·호스트·Job·Worker 규칙을 모두 적용한다. S15처럼 보조 한 건이 passed여도 다른 일반 Node가 미관찰이면 최종 unavailable다.

## 실행 준비

P1 진입점은 명시한 요청 파일을 읽고 정확한 파일·지문 목록을 먼저 확인한다. 목록 없음·파일 없음·지문 변경을 전체 탐색으로 대체하지 않는다. P1 실행기는 P1만 받아들이며, P2의 준비 필드가 채워졌다는 이유로 실제 자식을 실행하지 않는다.

현재 `readiness.mjs`의 P2 판정은 준비 상태를 확인하는 공통 함수다. **그 함수가 true를 반환할 수 있다는 사실은 P2 실행기·정책·소유 Job 연결의 완성을 뜻하지 않는다.** 실제 P2 실행 경로와 8종 고정 자료는 다음 단계에서 연결해야 한다. 자동 재시도·실제 모델·정식 전체 실행은 이 적용본의 범위에 없다.

현재 부모·검사 소스와 로컬 파일 시스템을 신뢰하는 검증이다. 지문 대조와 역할 제한은 잘못된 연결을 검출하지만 동일 호스트의 악의적인 기록 위조나 파일 대체 경쟁까지 입증하지 않는다. 디렉터리 junction 외의 링크 종류와 실제 프로세스의 경계 동작은 남은 검증으로 표시한다.
