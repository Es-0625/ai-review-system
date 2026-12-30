# C40 제어 복원 보완 결과

상태: **DONE_WITH_CONCERNS**. 요청한 준비·실행 래퍼 예외 범위와 로컬 검사는 완료했다. 실제 평가 연결·실행은 하지 않았고, 현재 C39 실행에는 적용하지 않았다.

## 변경

| 파일 | 역할 |
| --- | --- |
| `control-restoration.mjs` | 입출력 없는 보호 함수. operation·completion·restoration을 각각 최대 한 번 호출하고, 오류를 발생 순서대로 보존한다. 준비 전체 성공 때만 복원을 생략한다. |
| `evaluation-records.mjs` | 기존 preservation-before/control_snapshot 계약에서 원본 핀·바이트·제어 위치를 검증해 확보한다. 복원은 확보한 메모리 바이트를 사용하며 쓰기 뒤 원문 일치까지 검사한다. |
| `prepare-evaluation.mjs` | C39 파생 본문. 명시한 새 레코드·preflight 디렉터리와 정확한 승인 인용문을 받는다. 활성화 시도 자체부터 권한 검사·옵션·호스트 세션·readiness 저장까지 보호 함수 안에서 처리한다. |
| `run-evaluation.mjs` | 최소 복원 정보 확보 후 readiness·옵션·권한 검사·시작 기록·단일 runLive·완료 스냅샷을 보호한다. 완료 기록 오류와 무관하게 복원한다. 실행 실패·기록 실패·복원 실패를 함께 남긴다. |
| `execute-once.py` | 명시 레코드 디렉터리를 새 run 진입점에 전달한다. 기존 process-command/stdout/stderr/result 이름·키·원시 로그 바이트 보존 형식과 자동 재시도 0을 유지한다. import 시 실행하지 않는다. |
| `tests/control-restoration.test.mjs` | 실제 임시 파일과 모의 authority/runLive 경계를 이용한 본문 검사 23개. |
| `tests/legacy-entrypoints.mjs` | C39의 결함이 있는 예외 경계를 재현한 테스트 전용 어댑터. 실제 C39 진입점을 실행한 것이 아니다. |
| `tests/execute-once.test.py` | subprocess.run을 대체하여 import, 원시 로그, 비정상 종료, 기존 명령 기록 보존을 검사하는 4개 검사. 실제 자식 프로세스 0회. |
| `run-local-checks.py` | Node no-model 검사 명령, 원시 stdout/stderr, 종료 코드, 소스 핀과 최종 소스 사본을 별도 checks 디렉터리에 보존한다. |

Nv03 authority와 runLive 원본·인터페이스는 변경하지 않았다. 실제 기본 실행 경로는 `runEvaluation → protectControl.operation → runLive({...options, signal})`이다. 테스트에서는 그 마지막 권한/실행 경계를 모의했다. 57개 관찰·최대 84개 dispatch 일정과 기대표, 의미 기준을 변경하지 않았다.

## 검사 결과

작업 위치는 `<WORKSPACE>`이다. 아래 명령은 실제 수행한 로컬 검사이며 모델·프로브 호출이 없다. 각 label 디렉터리는 배타적으로 생성하므로 재검사 시 새로운 label을 사용한다.

```powershell
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' red-v02 legacy
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' red-v03 legacy
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' green-v03 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once.test.py' executor-red-v01 legacy
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once.test.py' executor-green-v01 fixed
```

Node 검사는 지정된 `wholeflow-attribution-preflight-v01/tests/no-model.mjs`를 `--import`로 선로딩하고 `--test-isolation=none --test-reporter=tap --test`로 전체 파일을 실행했다. 명령 전체는 각 `checks/*/command.json`에 있다. 임의 타임아웃·실제 호출 재시도를 넣지 않았다. Python 보조 검사는 Node 실행 대신 subprocess.run 대체 함수만 호출했다.

| 로그 | 결과 | 의미 |
| --- | --- | --- |
| `checks/red-v01/` | 검사 시작 전 Windows ESM import 경로 오류 | 유효 RED로 세지 않는다. 삭제하지 않고 보존했다. 이후 preload를 file URL로 전달했다. |
| `checks/red-v02/` | 22개 중 통과 5, 실패 16, 제외 1, exit 1 | 새 구현 작성 전에 준비 저장·실행 시작/완료 기록 오류의 기존 복원 공백을 확인했다. |
| `checks/red-v03/` | 23개 중 통과 5, 실패 17, 제외 1, exit 1 | 최종 동일 검사에 legacy 어댑터를 적용한 재확인. 제외 1은 legacy에 없는 새 import 진입점 검사다. 소스 사본도 보존했다. |
| `checks/green-v03/` | **23/23 통과**, 실패·제외·취소·todo 0, exit 0, stderr 0바이트 | 새 실제 prepare/run 본문 전체 검사. import 부작용 검사 포함. |
| `checks/executor-red-v01/` | import 검사 실패 1, 새 API 검사 제외 3 | 기존 Python 본문이 import만으로 실행하는 동작을 임시 경로와 모의 subprocess에서 재현했다. |
| `checks/executor-green-v01/` | **4/4 통과**, 오류·실패·제외 0 | 파생 Python 실행기의 기존 로그 형식·실패 종료·단일 호출·import 무동작 확인. |

최종 합계는 **27/27 로컬 검사 통과**다. `green-v01`, `green-v02`도 삭제하지 않고 보존했다. RED에는 기존 동작 재현 외에 새 오류 반환/기록 계약에 대한 회귀 요구도 포함되어 있으므로, 모든 실패를 별개의 운영 장애로 해석하지 않는다.

## 오류 보존 증거와 자체 검토

- 준비 옵션·세션·readiness 저장 실패 각각에서 CRLF와 한글이 포함된 원본 제어 바이트를 실제 임시 파일로 대조했다. 부분 활성화 쓰기 예외도 원 바이트를 복원한다. 정상 준비만 활성 상태를 유지한다.
- 시작 readiness·옵션·권한·시작 기록 오류에서 모의 run 호출은 0회였다. 실행에 도달한 경우 성공·실패·복합 실패 모두 호출은 1회였고 자동 재시도는 0이었다.
- `green-v03/stdout.tap`의 `run_and_completion_save_failure` 진단에 최초 오류 객체 동일성, `RUN_FAILURE → EEXIST`, `failed_execution_wrapper`, 원본 바이트 복원, 모의 호출 1회가 함께 기록돼 있다.
- 같은 로그의 `restoration_only_failure`는 `RESTORE_FAILURE`, 복원 시도 1회, `evaluation_control_restored=false`, 실행 보고서가 성공이어도 최종 래퍼 실패임을 확인한다. 완료 읽기·복원 오류 조합과 실행·완료·복원 3중 오류도 보존한다.
- 최종 execution-result 저장도 실패하면 디스크 기록을 재시도하지 않는다. 최초 오류와 저장 오류를 `AggregateError.cause/errors` 및 `executionResult`에 보존하고 CLI stderr에 출력한다. execute-once는 이 stderr를 원시 바이트로 보존한다.
- 복원이 완료된 뒤에만 `evaluation_authorized=false`를 기록한다. 복원 실패 때는 `null`로 두어 비활성 상태를 확인했다고 주장하지 않는다. 기존 보류 보고서를 성공으로 올리지 않는다.
- 검사 후 신호 리스너를 제거한다. 스냅샷이 실행 도중 삭제돼도 이미 검증해 확보한 바이트로 복원한다. 기본 모듈 import는 파일 쓰기·활성화·모델/프로브/네트워크/인증 접근을 하지 않았다.
- C39 세 진입점의 원본 핀은 각 command.json에 보존했다. 변경한 소스와 문서는 C40 안에만 있다. Git 조작·설치·게시를 하지 않았다.

## 남은 연결점과 한계

다음에 별도로 준비한 새 레코드 디렉터리에서만 호출한다. 이 문서 작성 중 아래 실제 준비/실행 명령을 실행하지 않았다. 새 레코드의 `preservation-before.json`, 별도 원 제어 스냅샷, `captured-user-message.txt`와 명시 preflight 디렉터리의 기존 readiness/preflight 결과가 필요하다. 보존 대상·새 권한·환경 증거의 적합성은 기존 Nv03 authority가 검사한다. 기존 C39나 현재 실행의 레코드를 재사용하면 안 된다.

```powershell
# 미래의 별도 작업용 형식. 대괄호 값은 실제 승인·레코드 검토 후 지정한다.
node --import './ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs' './ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/prepare-evaluation.mjs' '[새 레코드 디렉터리]' '[해당 preflight 레코드 디렉터리]' '[캡처 원문에 있는 정확한 승인 인용문]'
python './ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/execute-once.py' '[같은 새 레코드 디렉터리]'
```

보호는 검증된 원 스냅샷·위치를 확보한 뒤 JavaScript 실행이 진행되는 동안의 예외를 다룬다. 해당 최소 정보가 손상됐으면 신뢰할 복원 근거가 없어 호출 전에 실패한다. 외부 Python 프로세스 생성 자체 실패, 강제 종료, 운영체제 종료·전원 상실은 이 예외 범위만으로 복원을 보장하지 않는다. 원 스냅샷과 제어 위치가 확인되기 전의 실패, 스토리지 전체 장애로 모든 출력 기록이 불가능한 상황까지 성공으로 주장하지 않는다. 이러한 한계와 아직 연결하지 않은 실제 실행 때문에 DONE_WITH_CONCERNS로 보고한다.

로컬 합성 검사는 실제 모델 결과·의미 정확성·반복 일관성을 검증하지 않는다. 기존 사용자 한정 의미 확인 5건과 향후 일반 기준 1건은 `../m1-completion-continuation-v39/user-confirmations-v01.json`에 이미 기록되어 있고, 이번 작업은 추가 의미 승인이나 현재 평가 기준 변경이 아니다.

**R3_B=undetermined / user_final=not_run / approval_expanded=false / M1_complete=false / closed_trial_resume=false**
