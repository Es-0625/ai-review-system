# C40 복원 대상 결합·준비 CLI 출력 보호 결과

상태: **DONE — 품질 재검토 대기**. 복원 전에 대상을 검증된 준비 좌표에 결합하고, 준비 CLI의 최종 출력까지 복원 보호 안에 포함했다. 실제 C39 실행에는 적용하지 않았다.

이 결과는 RESULT-v02의 후속 정정이다. 이전 구현은 restoration target 메타데이터만 확인해 무관한 경로를 덮어쓸 수 있었고, 준비 CLI 출력 오류는 보호 밖에 있었다. 기존 RESULT.md·RESULT-v02.md와 모든 이전 검사 원로그·결과·소스 사본은 변경하지 않았다.

## 변경

`evaluation-records.mjs`와 Python `capture_control`은 원 snapshot 안에 이미 있는 `preparation` descriptor를 사용한다. C39 원 control snapshot의 해당 descriptor는 evaluation-options의 preparationRef와 동일한 기존 계약임을 읽기 확인했다. 새 승인이나 결합 파일 계약을 추가하지 않았다.

복원 보호를 시작하기 전에 다음을 확인한다.

1. 원 snapshot 핀·바이트·비활성 상태를 검증한다.
2. snapshot의 preparation descriptor로 준비 좌표를 읽고 그 바이트의 핀을 검증한다.
3. 기존 control/preparation schema와 run_id가 일치하는지 확인한다.
4. 준비 좌표의 evaluation_control이 기존 Nv03 계약대로 준비 좌표 파일과 같은 디렉터리의 evaluation-control.json인지 확인한다.
5. restoration target이 그 검증된 평가 제어 위치와 같은지 확인한다.

결합이 없거나 틀리면 모든 레코드/제어 쓰기와 자식/실제 평가 호출 전에 실패한다. 무관한 대상과 의도된 활성 제어는 그대로 둔다. 이 최소 확인에는 readiness나 evaluation-options를 읽지 않으므로, 이들 파일의 이후 읽기·검사 실패는 기존 복원 보호 안에 남는다. 실행 전 현재 활성 제어를 예전 pause 해시와 비교하는 잘못된 조건은 추가하지 않았다. 기존 준비 과정의 활성화 전 원문 대조는 유지했다.

`prepare-evaluation.mjs`는 전체 준비 저장 성공 뒤 `publishResult`를 보호된 completion에서 기다린다. CLI는 그 콜백으로 `writeResult`를 제공하고 보호 밖의 console.log를 제거했다. 라이브러리 호출은 콜백을 제공하지 않으면 기존처럼 출력 없이 준비 결과를 반환하고 활성 상태를 유지한다.

`writeResult`는 Node stream의 write callback과 error 이벤트를 사용한다. 동기 write 예외, 비동기 callback 오류, 해당 쓰기가 끝나기 전 error 이벤트를 준비 실패로 전달한다. failed write callback에 뒤따르는 Node error 이벤트도 받아 처리하므로 오류가 보호 밖으로 빠져나가지 않는다. 출력 오류와 복원 오류가 겹치면 최초 출력 오류와 후속 복원 오류를 함께 보존한다.

## 검사

작업 위치는 `<WORKSPACE>`이다. 아래 명령은 실제 수행한 로컬 검사다. 기존 label을 덮어쓰지 않으므로 재검사할 때 새 label을 지정한다.

```powershell
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' binding-output-red-v01 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once-v02.test.py' executor-binding-red-v01 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/run-local-checks.py' binding-output-green-v02 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once-v02.test.py' executor-binding-green-v01 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/tests/execute-once.test.py' executor-green-v03 fixed
python 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/check-stdout-pipe.py' stdout-closed-pipe-v01
```

RED 명령의 `fixed`는 legacy 어댑터 대신 당시의 실제 C40 모듈을 선택하는 인자다. 이 RED는 이번 구현 변경 전에 실행했으며 검사 폴더에 당시 소스를 함께 보존했다.

| 기록 | 결과 |
| --- | --- |
| binding-output-red-v01 | 43개 중 기존 23개 통과, 추가 20개 실패, 제외·취소 0. 실제 run 본문이 무관한 대상에 쓰는 경로와 실제 prepare CLI 본문의 EPIPE 뒤 활성 제어 잔존을 재현했다. 추가 실패에는 새 최소 결합·정확한 오류 계약도 포함된다. |
| executor-binding-red-v01 | 26개 중 기존 19개 통과, 결합 7개 실패, 오류·제외 0. Python 상위 실행기가 결합 없이 자식을 호출하고 대상을 복원 대상으로 받아들이는 것을 확인했다. |
| binding-output-green-v02 | **44/44 통과**, 실패·제외·취소·todo 0, exit 0, stderr 0바이트. RED의 43개와 CLI 정상 출력 회귀 검사 1개 포함. |
| executor-binding-green-v01 | **26/26 통과**, 실패·오류·제외 0. 기존 시작 오류·복합 오류 보존 19개와 새 결합 7개 포함. |
| executor-green-v03 | 기존 로그 계약 **4/4 통과**, 실패·오류·제외 0. |
| stdout-closed-pipe-v01 | 실제 OS 파이프의 reader를 닫은 Node stdout 쓰기에서 **EPIPE를 포착**, exit 0, 잔존 오류 리스너 0. 정상적인 테스트 결과 JSON이 stderr에 170바이트 남았다. |

첫 binding-output-green-v01도 삭제하지 않았다. 위 검사 집합은 일부 목적이 겹치므로 합계를 독립 시나리오 수로 해석하지 않는다.

JavaScript 전체 검사와 실제 stdout 파이프 검사는 지정된 `wholeflow-attribution-preflight-v01/tests/no-model.mjs`를 선로딩했다. Python 실행기 검사에서는 subprocess.run을 모의 함수로 대체했다. 실제 모델·평가·프로브 호출은 0이며, stdout 검사 자식 Node는 출력 헬퍼만 호출한다. 시간 제한·실제 호출 재시도는 추가하지 않았다.

## 보존 증거

- `binding-output-green-v02/stdout.tap`의 `restoration_binding_refused` 진단 14개: 준비/실행 각각에서 무관한 target, preparation 누락, 핀 변경, 준비 좌표 파일 누락, run_id 불일치, schema 불일치, 좌표의 잘못된 제어 위치를 거부한다. 모든 경우 모의 run 0회·쓰기 0회이며 무관한 파일과 기존 제어 바이트가 보존된다.
- `executor-binding-green-v01/evidence.json`의 새 결합 7개: 같은 Python 경계에서 생성 시도·자식 호출·쓰기 0회와 두 파일의 원바이트 보존을 확인한다. 기존 시작 오류 8개 증거도 함께 남아 있다.
- 실제 prepare CLI 소스를 가져와 import/호스트 경계만 임시 fixture로 제공한 검사는 정상 출력 때만 활성 상태를 유지하고, 동기 EPIPE 때 원바이트를 복원하며, EPIPE+복원 오류를 함께 보존함을 확인한다. 실제 authority나 모델을 실행한 검사는 아니다.
- 실제 Node Writable의 비동기 callback/error 동작 검사와 별도 실제 폐쇄 stdout 파이프 검사를 모두 통과했다. 후자의 stderr에는 `passed_local_closed_stdout_test`, `error_code=EPIPE`, `retained_error_listener_count=0`, `forbidden_attempts=[]`가 기록돼 있다.
- 기존 readiness/옵션 읽기 실패, 실행 시작 기록 실패, 실행 자체 예외, 완료/결과 기록 실패, 원·복합 오류 보존, 정상 준비·실행 및 import 무동작 검사는 계속 통과한다.

## 자체 검토와 범위

복원 대상을 확립하는 최소 준비 좌표 검증만 보호 앞에 있다. 이 검증을 통과한 뒤의 기존 시작 검사와 모든 관련 기록은 보호 안에 유지된다. 대상 신뢰를 확립할 수 없으면 잘못된 파일을 수정하거나 복원 성공이라고 기록하지 않는다. 실행 중 활성 상태는 허용되며, 원 snapshot이 pause 상태라는 사실과 현재 제어 바이트를 혼동하지 않는다.

준비 completion은 readiness 저장까지 성공했을 때만 출력 콜백을 한 번 호출한다. 출력 성공 callback이 도착하기 전의 쓰기 오류를 처리하며, callback 성공 이후의 별개 미래 쓰기나 수신자가 내용을 실제로 읽었는지까지 보장하지는 않는다. 강제 종료·전원 상실, 최소 결합 근거를 검증할 수 없는 경우의 임의 복원 금지, 모든 저장/오류 출력 수단이 동시에 실패하는 한계는 유지한다.

변경된 운영 소스는 `evaluation-records.mjs`, `prepare-evaluation.mjs`, `execute-once.py`다. `run-evaluation.mjs`, 순수 `control-restoration.mjs`, Nv03와 C39 원본·실제 제어파일·평가 일정·기대표·의미 기준은 변경하지 않았다. 기존 확인 5건과 일반 기준 1건의 승인 범위도 변경하지 않았다.

다음 연결점은 품질 재검토 후 별도로 준비한 새 레코드 디렉터리에서 사용하는 것이다. 현재 C39에는 미적용이며 Git·게시·설치·인증 읽기를 하지 않았다.

**R3_B=undetermined / user_final=not_run / approval_expanded=false / M1_complete=false / closed_trial_resume=false**
