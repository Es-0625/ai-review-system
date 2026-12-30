Task6의 보호된 wholeflow 실행 어댑터를 구현하고 로컬 검증을 마쳤다. 소스는 독립 SPEC → QUALITY 및 루트의 새 저장 검증을 위해 고정했다. **Task6 종료, Task7 완료, 실제 실행 준비 완료 또는 M1 완료는 선언하지 않는다.**

새 구현은 다음 16개 소스다.

- `runtime/`: `paths.mjs`, `control-records.mjs`, `prepare-safe-evaluation.mjs`, `run-safe-evaluation.mjs`, `execute-once.py`, `preparation-inputs.json`.
- 원래 attribution preflight를 명시적 새 `runDirectory`와 핀된 준비 좌표로 연결한 `preparation.mjs`, `evaluation-binding.mjs`, `probe.mjs`.
- import 시 실행하지 않고 인수 수를 검사하는 `entrypoint/probe.mjs`, `prepare-evaluation.mjs`, `evaluate.mjs`.
- `tests/control-restoration.test.mjs`, `execute-once.test.py`, `runtime-fixtures.mjs`, `runtime-inventory.test.mjs`.

Task5의 기존 64개 소스 중 57개는 바뀌지 않았다. 나머지 7개는 source/profile/dependency/plan/provenance 메타데이터다. `policy/boundaries.json`, `policy/meaning-judgment-policy.json`, `policy/materials.mjs`, `base-pins.json`은 그대로다. 기존 controller·sidecar·정책 코드를 수정하지 않았다.

복원은 C40의 변경 없는 `protectControl/failureError/failureRecords`를 사용한다. C40의 grant/run_id 또는 57/84 실행 경로는 사용하지 않는다. 원래 wholeflow 비활성 제어의 `permission:null`과 활성 제어의 `action:'none'`을 유지한다. 별도로 핀된 준비 좌표와 최초 제어 기록, 원본 스냅샷, 절대 소유 경로로 복원 대상을 먼저 결합한다. 현재 활성 바이트가 과거 비활성 바이트와 같아야 한다고 요구하지 않는다.

준비 활성화 시도 자체와 부분 쓰기, 이후 inspect/options/readiness/출력을 보호 경계 안에 넣었다. 출력 성공까지 완료된 준비만 활성화를 유지한다. 실행은 bound evaluator를 한 번만 호출하며, 완료 기록·복원·결과 검사·결과 저장·출력 실패를 기록한다. 복원이 확인된 경우에만 `evaluation_authorized=false`이고 복원 실패 시에는 `null`이다. 최초 원인과 후속 오류를 단계 순서대로 보존한다. 이미 원래 바이트로 복원되었으면 다시 쓰지 않는다.

예정 수는 bound plan의 `schedule.length`를 읽어 156임을 확인한다. 기존 26개 사례와 그 안의 answer ledger, 156개 일정, 반복·관찰·독립 실패·routing 정책을 유지한다. 실제 수는 저장된 평가 영수증을 검사한 값이며, 불완전한 수는 `null`로 남는다. 테스트의 숫자 영수증은 합성 fixture이며 실제 모델 호출이 아니다.

Python 부모는 C40 최종 `execute-once.py`에서 파생했다. 새 `entrypoint/evaluate.mjs`, 작업 폴더 W, wholeflow 좌표·permission 결합으로 연결했다. 명령 저장, stdout/stderr 독점 생성, 자식 시작, 각 로그 닫기, 결과·실패 기록 저장의 오류 경계를 유지한다. raw bytes와 최초·복합 예외, 자식 비정상 종료, 최대 한 번의 자식 호출, 자동 재시도 0을 유지한다. 테스트는 모두 `subprocess.run`을 대체하며 실제 자식을 실행하지 않는다.

최종 저장 검증은 다음과 같다. 과거·중간 실행이나 C40의 과거 테스트 수와 합산하지 않는다.

| 검증 | 최종 증거 | 결과 |
| --- | --- | --- |
| Node 보호 경계 및 영향받은 source/inventory | `TASK06-green-004-node/result.json` | 44/44, exit 0, stderr 0바이트 |
| Python 부모 단위 검증 | `TASK06-green-003-python/result.json` | 31/31, exit 0, stderr는 unittest 진행·성공 출력 |
| 원본·스냅샷·최종 핀·diff 자체 검토 | `TASK06-self-review-execution-v01/result.json` | exit 0 |

Node guard 두 경로와 Python guard 한 경로를 모두 보존했다. Node guard는 금지된 프로세스·네트워크·인증 읽기 시도 목록이 비어 있는지 확인한다. Python guard의 단위는 mock된 부모 단위 테스트이며 실제 자식 실행 0이다. guard 수나 서로 다른 단위의 count를 모델 호출 합계로 해석하지 않는다.

RED는 없는 어댑터, 복원 이전에 downstream 계획·소스를 읽는 문제, 링크 우회, 미갱신 인벤토리 각각에 대해 보존했다. 수집기 구문 오류도 테스트 시작 전 실패로 `TASK06-collector-error-v01`에 따로 남겼으며, 최종 검증에는 `TASK06-CHECK-v02.py`를 사용했다. 최초 수집기 v01은 실패 기록으로 남긴 파일이다. 실패와 중간 기록을 덮어쓰거나 성공으로 바꾸지 않았다.

변경 전 스냅샷은 `TASK06-before-v01/before.json`으로, Task5 현재 소스 64개·외부 핀 213개와 최종 검증·문서·보호 파일을 포함한 355개 고유 파일을 보존했다. Task5의 이전 원본 그룹과 원시 실패·중단 기록도 점검했다. 현재 소스 인벤토리는 80개, 외부 핀은 226개, 유한 단계 manifest는 569개다. 이 수는 테스트 수나 최종 전체 전이 의존성 폐쇄 수가 아니다.

원본 복사본은 `TASK06-originals-v01/pins.json`, 변경 비교는 `TASK06-diffs-v01/index.json`, 자체 검토는 `TASK06-SELF-REVIEW-v01.json`과 `.md`, 전체 전달 핀은 `TASK06-PINS-v01.json`에 있다. writeResult는 C40 원본 파일과 추출 부분의 해시·diff를 별도로 보존했다. Node와 부모가 같은 저장 결합을 읽는 증거도 최종 Node/Python 기록에 있다.

검토 중인 두 경계 항목은 `TASK06-HANDOFF-CONCERNS-v01.md`에 분리했다. Python의 preservation-before 읽기 안전 검사 차이는 SPEC에서 재현 중이며, 직접 Node CLI의 cold import 소스 오류에 대한 복원은 현재 검증 범위의 한계다. 부모 시작 실패·자식 비정상 종료 복원과 import 후 downstream 오류 복원은 검증했다. 이 항목들의 최종 판단은 독립 검토에 맡긴다.

재검증 명령은 W에서 실행하며, 사용하지 않은 번호의 증거 디렉터리를 지정해야 한다. 이미 있는 실행 디렉터리를 덮어쓰지 않는다. 아래 번호는 이후 루트 검증용 예시이며 이 문서 작성 시 실행한 명령이 아니다.

```powershell
python -X utf8 '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-CHECK-v02.py' green-005 node
python -X utf8 '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK06-CHECK-v02.py' green-004 python TASK06-green-005-node
```

Task7의 전체 통합 suite, 최종 source/readiness 폐쇄, 새 비활성 실제 준비는 남아 있다. 이번에는 변경 없는 Task5의 긴 123개 wholeflow suite를 반복하지 않았다. 실제 환경 probe·인증·네트워크·모델 실행, 새 실제 실행 권한, 닫힌 실험의 재개는 수행하지 않았다. 강제 종료·전원 상실 복원은 보장하지 않는다. 비용이나 질문·호출·시간의 임의 상한을 추가하지 않았다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, `automatic_retries=0`, `final_wholeflow_closure=false`, `actual_execution_authority=false`를 유지한다.
