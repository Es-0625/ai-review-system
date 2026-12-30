# C40 Python 상위 실행기 복원 보완 결과

상태: **DONE — spec 재검토 대기**. 검증한 원 snapshot과 제어 위치를 확보한 뒤 발생하는 Python 시작·기록 오류의 복원 공백을 보완했다. 실제 C39 실행에는 적용하지 않았다.

이 문서는 RESULT.md의 후속 정정이다. 이전 문서에서 외부 프로세스 생성 실패까지 복원 보장 밖으로 분류한 부분은 이번 보완으로 대체한다. 기존 RESULT.md·PLAN.md·self-review-v01.json, 첫 RED/GREEN 원로그·결과·소스 사본은 변경하지 않았다.

## 변경 범위

- `execute-once.py`: 기존 preservation-before/control_snapshot 계약에서 핀·원문 바이트·절대 제어 위치·원래 비활성 상태를 먼저 검증한다. 메모리에 확보한 원바이트를 명령 기록, stdout/stderr 열기, 단일 subprocess 호출, 로그 닫기, process-result 저장 전체의 복원 근거로 사용한다.
- 복원은 자식 종료와 부모 오류 유무에 관계없이 확인한다. 자식이 이미 원바이트를 복원했으면 추가 쓰기를 하지 않는다. 그렇지 않으면 한 번 쓰고 다시 바이트를 대조한다. Node 생성·명령 기록·로그 열기 실패가 자식 0회 상태의 활성 제어를 남기는 경로를 제거했다.
- 최초 예외는 `ExecutionFailure.__cause__`로, 모든 예외는 발생 순서의 `errors`/`failures`로 보존한다. 로그 닫기도 각각 처리해 Node 생성 오류를 덮어쓰지 않는다. 복원 실패는 명시적 실패이며 성공 상태로 바꾸지 않는다.
- 부모 실패는 새 `process-wrapper-failure-v01.json`에 기록하고 CLI stderr에도 출력한다. 해당 실패 기록 자체도 저장할 수 없으면 그 예외를 추가 보존한다. 기록이나 실행을 자동 재시도하지 않는다.
- 기존 process-command/result 키와 원시 stdout/stderr 바이트 계약은 그대로다. process-result의 exit_code는 실제 자식 반환 코드다. 부모 복원 실패를 자식 성공이나 모델 실패로 바꾸어 쓰지 않으며, 기존 execution-result와 완료 제어 스냅샷을 수정하지 않는다. 부모 실패의 CLI 종료 코드는 1이고, 부모 오류가 없으면 자식의 원 종료 코드를 유지한다.
- `tests/execute-once-v02.test.py`: 새 시작 오류·복합 오류·자식 기록 보존 검사 19개와 기계 판독 가능한 시작 오류 증거를 추가했다. `tests/execute-once.test.py`의 기존 4개 계약 검사는 필요한 원 snapshot fixture와 래핑된 최초 예외 확인만 갱신했다. 이전 테스트 소스는 첫 GREEN 사본에 남아 있다.
- JavaScript prepare/run/보호 모듈, Nv03, C39, 실제 제어파일, 평가 일정·기대표·의미 기준은 이번 수정에서 변경하지 않았다.

## RED/GREEN과 실행 명령

작업 위치: `<WORKSPACE>`. 아래 명령은 실제 수행한 로컬 검사다. 같은 label은 덮어쓰지 않으므로 재검사 시 새 label을 지정한다.

```powershell
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once-v02.test.py' executor-startup-red-v02 prior
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once-v02.test.py' executor-startup-red-v03 prior
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once-v02.test.py' executor-startup-green-v02 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once.test.py' executor-green-v02 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' green-v04 fixed
```

| 기록 | 결과 |
| --- | --- |
| executor-startup-red-v01 | 최초 16개 검사 중 실패 11·오류 1. 새 details가 없다는 검사를 명시적 assertion으로 다듬기 전 로그이며 보존했다. |
| executor-startup-red-v02 | 구현 변경 전 기존 C40 GREEN 소스 사본에 16개 검사: 통과 4·실패 12·오류/제외 0. 원바이트 미복원과 오류 보존 공백을 확인했다. |
| executor-startup-red-v03 | 최종 19개 검사를 같은 기존 사본에 적용: 통과 4·실패 15·오류/제외 0. |
| executor-startup-green-v02 | **19/19 통과**, 실패·오류·제외 0. 테스트·실행기 소스 사본과 원문 unittest 로그, evidence.json 보존. |
| executor-green-v02 | 기존 로그 계약 **4/4 통과**, 실패·오류·제외 0. |
| green-v04 | 기존 JavaScript 본문 **23/23 통과**, 실패·제외·취소·todo 0, exit 0, stderr 0바이트. 지정된 no-model preload 사용. |

최종 세 명령에서 19+4+23=46개 검사가 통과했다. 기존 계약 4개는 새 Python 검사 일부와 목적이 겹치므로 독립 시나리오 46개라는 뜻은 아니다. Python의 subprocess.run은 모두 모의 함수로 대체해 실제 평가 자식·모델 호출 0회다. Node 검사는 지정된 no-model preload 아래에서 실행했으며 금지 접근 목록이 비어 있다. 시간 제한·모델/프로브 재시도는 추가하지 않았다.

## 확인된 오류 보존

`checks/executor-startup-green-v02/evidence.json`의 8개 증거는 다음을 실제 임시 파일로 확인한다.

- process-command 저장, stdout 열기, stderr 열기, Node 생성의 각 오류에서 최초 예외 객체 동일성을 유지하고 원 제어 바이트를 복원했다. 모의 자식 호출도 0회다. Node 생성 오류는 생성 시도 1회·생성된 자식 0회이며, 나머지 시작 오류는 생성 시도도 0회다.
- 각 시작 오류에 복원 오류를 함께 주입한 경우 두 오류를 순서대로 보존했다. 복원 쓰기 시도 1회, 자식 호출 0회, 복원 상태 false로 남는다. 복원 실패를 복원 성공으로 기록하지 않았다.
- 별도 검사에서 자식 모델 실패의 원 종료 코드 7과 제어 취소의 원 종료 코드 9를 보존했다. 자식의 execution-result·완료 스냅샷 바이트가 부모 처리 후에도 동일하다.
- process-result 저장 실패, stdout 닫기 실패, 부모 복원 실패, 부모 실패기록 저장 실패가 겹쳐도 기존 실패를 덮어쓰지 않는다. 실행 중 원 snapshot 파일이 사라져도 확보한 메모리 바이트로 복원한다.
- 첫 GREEN 소스 사본을 RED의 입력으로 사용했다. 이번 코드와 검사 사본은 새 검사 폴더에 보존했으며, 첫 증거를 사후 수정하지 않았다.

## 자체 검토와 남은 범위

검증 가능한 최소 복원 정보를 확보한 이후의 명령·로그·생성·종료 후 기록 오류에는 부모 복원 경로가 있다. 복원 자체가 불가능한 경우에는 최초 오류와 복원 오류를 모두 유지하고 실패로 반환한다. 부모가 이미 완료된 자식의 모델 실패나 취소 기록을 성공으로 승격하는 경로는 없다. 이미 복원된 제어에 대한 불필요한 재쓰기와 실제 호출 재시도도 없다.

최소 snapshot/위치가 없거나 핀이 손상되어 검증할 수 없는 경우에는 임의 복원 대신 자식 호출 전에 거부한다. 강제 프로세스 종료·운영체제 종료·전원 상실처럼 코드가 더 실행될 수 없는 상황은 여전히 별도 한계다. 모든 스토리지와 stderr 출력이 함께 실패하면 영구 오류 기록을 보장할 수 없지만, 복원 시도와 원 예외 보존을 생략하는 근거로 삼지 않는다.

남은 연결점은 spec 재검토 후 별도로 준비한 새 레코드 디렉터리에서 사용하는 것이다. 현재 C39에는 적용하지 않았으며 실제 평가·프로브·인증 읽기·Git 조작·게시·설치를 하지 않았다. 기존 한정 의미 확인 5건과 향후 일반 기준 1건의 승인 범위를 바꾸지 않았다.

**R3_B=undetermined / user_final=not_run / approval_expanded=false / M1_complete=false / closed_trial_resume=false**
