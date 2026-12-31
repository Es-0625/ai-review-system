# Task 7 SPEC 검토 — FREEZE-v01 보완 필요

판정은 **CHANGES REQUIRED**다. 전체 정적 소스 연결에서 Important 1건을 확인했다. Critical 0건이며, 최종 Node·Python·cold CLI 결과와 실제 비활성 준비는 아직 완료 전이므로 통과로 집계하지 않았다.

검토 대상은 `TASK07-FREEZE-v01.json`(SHA-256 `9d5536c9b00de2c4bf7771852786cd10761920fd6f75c92968b96331642d15d3`, 253746바이트), 그 안의 `source-manifest.json`(SHA-256 `c54075e043efc3ad7bf6c5a8fe416ff932707a0c326a00a1cc556eddfc9f196b`, 191455바이트)이다. 아래 `B`는 `<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01`을 가리킨다.

| 구분 | 발견 내용과 근거 |
| --- | --- |
| Important S7-SPEC-001 | manifest 619개에 포함된 모듈 두 개가 불러오는 Worker 진입점이 같은 manifest에서 빠져 있다. 전체 정적 코드 연결 요구를 충족하지 못한다. |
| 위치 1 | `B/wholeflow-stage-execution-binding-v02/controller/inspection-worker.mjs:43`의 `new Worker(new URL('./inspection-worker-entry.mjs',import.meta.url), …)` |
| 누락 1 | `B/wholeflow-stage-execution-binding-v02/controller/inspection-worker-entry.mjs` |
| 위치 2 | `B/wholeflow-controller-proposal-v10/inspection-worker.mjs:39`의 같은 상대 경로 Worker 선택 |
| 누락 2 | `B/wholeflow-controller-proposal-v10/inspection-worker-entry.mjs` |
| 누락 파일 지문 | 두 파일 모두 SHA-256 `d32adc865654d5d7bcc9af24d828a3bd7f3e80ef5faa061cf6392a4994d76efd`, 947바이트다. 각 파일은 자신의 `./runner.mjs`를 import한다. 경로별 소스 식별이 필요하므로 내용 지문이 같다는 이유로 한 경로를 생략할 수 없다. |
| 검출 | `TASK07-SPEC-static-check-v01.py`가 첫 누락 대상에서 AssertionError로 종료했다. 이후 읽기 전용 확인에서 literal Worker 10개 중 누락 2개를 확인했다. 이 검사는 제품·모델·probe·인증·긴 테스트 묶음을 실행하지 않았다. |
| 원인 범위 | 현재 `tests/source-closure.test.mjs:20`의 import/export 정규식과 `runtime/source-edges.mjs:10`의 computed import 검사는 `new Worker(new URL(...))` 경로를 검사하지 않는다. 상대 import 1486개가 모두 존재한다는 결과만으로 Worker 대상까지 닫혔다고 볼 수 없다. |
| 필요한 수정 | 두 Worker 진입점과 그 후속 import를 정확한 정적 목록에 포함하고, Worker/URL 소스 선택 경로를 검사하는 누락 차단 검사를 추가한다. 수정된 목록·계획·inventory·소스와 실행 근거를 새 버전으로 고정하여 재검토한다. 기존 원시 결과와 실패 기록은 보존한다. |

이미 대조한 범위에서는 기존 소스 80개 중 변경 14개·유지 66개, 추가 8개, 삭제 0개였다. 원 계획의 사례·순서·반복·예산·정책 조건 변경은 없고 새 checker 연결만 추가되었다. 보호된 policy/materials 및 C40 복원 helper를 변경하라는 요구는 없다.

소스 읽기 lease는 S7-SPEC-001을 구현 담당자와 부모에게 전달한 즉시 **해제**했다. 이 문서는 최종 검토나 전체 보존 검사 완료를 뜻하지 않는다. 실제 모델 정확성, 실제 환경 준비, M1 완료는 확인하지 않았다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0을 유지한다.
