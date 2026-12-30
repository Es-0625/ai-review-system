Task 3의 로컬 구현과 자체 검사를 완료했다. 최종 전체 검사는 **59/59 통과, 종료 0, stderr 0바이트**다. 이는 기존 42개와 새 17개를 한 번씩 계산한 결과이며, 여러 실행의 중복 검사를 합산하지 않는다. 독립 명세·품질 검토는 아직 부모 작업자의 다음 단계다. 실제 모델 실행, 자연어 정확성, 전체 156개 준비 완료를 뜻하지 않는다.

적용 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/`이다. 기존 Task 2 최종 상태를 보존한 뒤 확장했다. 현재 인벤토리는 manifest 자체를 포함한 34개 파일이며, `source-files.json`은 나머지 33개를 정확한 경로 집합과 지문으로 고정한다. `dependency-files.json`의 62개 항목은 이전에 보존한 의존성, 현재 직접 외부 import, 파생 원본·원 overlay 자료를 포함한다. **최종 전이 의존성 또는 156개 전체 source closure로 부르지 않는다.**

| 경로 | 최종 변경 |
| --- | --- |
| `prompt-overlay/materials.mjs` | S의 실제 N05 system/schema, 원 baseline 생성 지침 및 P의 전체 baseline 의미 지침/schema를 읽는다. 원 evidence-direction과 공통 `renderRolePolicy(role)`로 역할 본문을 만든다. |
| `prompt-overlay/contract.mjs` | `inspection.blocks[role]`로 네 역할을 구분한다. 요청과 저장 후 재관측이 같은 `snapshotRequest` 계산을 사용한다. 원 system/schema, 역할 text/overlay, effective/full 지문을 대조한다. |
| `prompt-overlay/factory.mjs` | 기존 live-capable `wholeflow-dispatch-connection-proposal-v01/factory.mjs`를 그대로 재사용한다. 새 contract/trace만 연결한다. |
| `prompt-overlay/trace.mjs` | 정확한 저장 경로·descriptor로 input, original/effective/full, schema, raw wire/response를 읽는다. 같은 요청 계산으로 재검증하며 trace 자료가 다른 trace 디렉터리에 속하면 거부한다. 재귀 검색은 추가하지 않았다. |
| `prompt-overlay/index.mjs`, `pins.mjs`, `bindings.json`, `source-lock.json`, 네 역할 `.txt` | 새 API, 원본/역할 본문/정책/코드 지문을 명시적으로 고정한다. |
| `wiring/base-slot-binding.mjs` | 새 trace summary reader를 사용하고 slot 소유 경로, role wire 디렉터리, turn·arm·index·요청 ID를 대조한다. 새 prompt binding/source-lock refs를 반환한다. |
| `wiring/slot-binding.mjs` | 위 base reader와 Task 2 `policy/f01-prompt.mjs`로 원 F01 preparation을 다시 계산한다. |
| `attribution-factory.mjs` | 두 import만 새 overlay의 materials/index로 바꿨다. `prompt.mjs → attribution-factory → 새 inner overlay`로 이어지며 Task 2 outer F01 정책은 유지한다. `prompt.mjs` 바이트 자체는 바꾸지 않았다. |
| `tests/prompt-wire.test.mjs` | 새 17개 검사. 네 역할 wire/replay, baseline 전체 계약, F01 통합, 변경·누락·중복·slot 교체·현재 제어·실패 원응답을 검사한다. |
| 두 기존 test, profile/dependency/provenance/source manifest | 단계에 종속된 인벤토리·부재·profile assertions만 현재 Task 3으로 갱신했다. 기존 정책/원 schema/세션 동작 assertions는 완화하지 않았다. |

네 target role은 `n05_generation`, `n05_meaning`, `baseline_generation`, `baseline_meaning`으로 유지한다. F01 생성/의미와 `answer_routing`은 이 overlay의 unchanged role이다. F01은 Task 2 wrapper가 추가한 정책만 받고 evidence-direction은 받지 않는다. 정상 F01의 공통 정책이 두 번 붙지 않으며, F01·routing에 네 역할 overlay를 잘못 붙이면 거부한다. routing에 공통 경계 블록만 따로 잘못 붙이는 경우도 거부한다.

SB/J 원본과 공통 renderer는 변경하지 않았다. F01 의미는 J01–J09 원문, N05·baseline 의미는 J01–J05/J08/J09 원문을 사용한다. 생성에는 J가 없고 SB06은 의미 역할에만 있다. baseline 의미의 역할 본문에만 짧은 적용 범위 문구를 고정했다. J08의 8개 기준 및 M07은 실제 `review` 내부에 적용하고, 전체 반환은 기존 `M1-BASELINE-MEANING-0.1`의 `understanding`과 `review`를 모두 유지한다. 없는 F01 자체를 위반으로 만들지 않는다. 원 `baselineInstructions`의 전체 스키마·review 구분 지침은 바이트 그대로 포함된다. `review=null`인 이해 대조와 실제 review가 있는 전체 응답 모두 원 validator를 통과한 합성 fixture를 새 wire로 보냈다. N05/baseline 모델 입력에 F01 전용 envelope나 새 기대값을 추가하지 않았다.

shared renderer는 manifest를 import 때 고정한다. 이를 우회하지 않고 다음 생성 순서를 사용했다. 코드·test를 작성한 뒤 `TASK03-REFRESH-v01.py 001`로 현 인벤토리를 고정했다. `TASK03-BOOTSTRAP-v01.mjs`는 **모든 네 역할 본문과 JSON을 메모리에서 계산한 뒤에만** 일곱 파일을 exclusive 생성하고 종료했다. 같은 프로세스에서 저장 후 inspector를 호출하지 않았다. 이어 `TASK03-REFRESH-v01.py 002`로 새 파일까지 포함했고, 새 프로세스에서 실제 검사를 실행했다. 생성 기록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-BOOTSTRAP-v01.json`)에 생성 전 manifest와 생성 파일 지문이 있다. 이후 코드 보강은 `TASK03-REFRESH-v02.py 003`으로 보존·고정했으며, 외부 pin은 확인만 하고 자동으로 바꿔 맞추지 않았다.

초기 inspector는 같은 동기적 경계에서 동일 policy 검사와 네 renderer의 검사를 반복했다. 첫 실행을 그대로 보존한 후, 새 contract가 모듈 로드 때 shared renderer로 계산한 네 expected block을 freeze하도록 바꿨다. **매 `inspectPromptBindings` 호출의 `inspectPolicy`, 모든 source-lock/material/role-text refs, 원 system/schema/effective/full 지문 검사는 유지**한다. 동적 정책 refresh, 자동 정규화, stale pin 허용은 없다. 실제 새 inspector로 정책 원문·공통 renderer 코드·새 material 코드·manifest·저장 role text의 import 후 변조가 계속 거부됨을 확인했다. 이 설계는 독립 검토 대상이다.

| 보존된 실행 | 실제 결과와 해석 |
| --- | --- |
| `local-checks/task03-red-001/result.json` | 새 17개, 0 pass / 17 fail, 종료 1. 구현 전 필요한 Task 3 파일·동작 부재를 확인했다. |
| `local-checks/task03-green-001/result.json` | 전체 59개, 55 pass / 4 fail, 종료 1. 이름의 green은 성공 판정이 아니다. 실패 원로그를 보존했다. |
| `local-checks/task03-green-002/result.json` | 집중 17/17, 종료 0. 수정한 후보 fixture, 표준 경로 및 새 inspector/slot reader 검사 통과. |
| `local-checks/task03-green-003/result.json` | **동일 최종 소스의 전체 59/59, 종료 0**, fail/cancelled/skipped/todo 0, stderr 0바이트. |

첫 전체 실행의 실패 3개는 Task 2 단계에 묶인 folder 부재·인벤토리·profile assertions였다. 나머지 1개는 새 후보 슬롯 fixture의 F01 request_id가 `LOCAL-STAGE-READY`였지만 독자가 슬롯의 `M1-WF-SYNTHETIC`을 요구해 올바르게 거부한 경우다. fixture의 입력·출력·state ID를 생성 시 함께 맞췄고, 검사 기준은 그대로 두었다. 기존 두 test의 변경 전후 원본과 diff는 자체 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-SELF-REVIEW-v01.json`)의 `changed_task2_files` 및 `TASK03-diffs-v01/006.diff`, `007.diff`에 있다. 첫 실행에서 기존 42개 중 39개, 새 17개 중 16개가 통과했고, 최종에는 전체 59개가 통과했다.

최종 검사는 실제 원 transport factory의 simulation 경로로 네 역할을 각각 전송하고, caller 원 system·effective/full·schema·input bytes·raw output·role/arm/index/turn context를 저장 자료와 비교했다. main outer F01 wrapper와 새 inner overlay를 함께 호출했으며, 후보·기준선의 실제 wire를 연결한 합성 conversation/audit 자료로 base와 outer slot reader를 실행했다. 다른 slot, arm, role, turn, 누락/중복 entry, 잘못된 원 system/schema/hash, stale policy, 저장 후 지침·input·raw output·receipt 변경을 거부했다. 원 API에서 N05/routing의 turn context가 실제로 optional인 점은 유지하며, 저장 trace의 고정 context 필드 누락은 거부한다.

원 current-control 관측, pause 차단, 전송 후 제어 취소, 늦은 transport 실패 및 raw output/receipt는 보존했다. synthetic runner의 호출 수와 원 factory/trace/summary의 call count를 대조했고 자동 재시도는 0이다. 각 실행은 기존 `wholeflow-attribution-preflight-v01/tests/no-model.mjs`를 preload하고, `--test-isolation=none --test-reporter=tap` 및 명시한 test 파일 목록을 사용했다. no-model guard의 금지 시도 배열은 모두 비어 있다. 모델/probe/network/Git/publication/install/실제 제어 활성화는 수행하지 않았다. C39 진행 중 실행이나 gold·호스트 판정은 읽거나 바꾸지 않았다.

첫 전체 실행 TAP의 관측 시간은 617195.1776ms, 집중 실행은 90981.9962ms, 최종 전체 실행은 172509.799ms다. 실행별 검사 구성과 환경이 같다고 보장하는 성능 실험이 아니며, 자연어 품질 수치로 해석하지 않는다.

Task 3 전 스냅샷 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-before-v01/before.json`)은 Task 2 root GREEN002와 일치한 현재 19개 파일, 원본 49개, 보호 파일 4개, 이번에 쓰는 원본 68개를 짧은 번호 이름으로 보존한다. 보존 그룹에는 겹치는 파일이 있어 합산된 독립 파일 수로 표시하지 않는다. 마지막 자체 검사에서 원본 49개·보호 4개·Task 3 원본 68개의 현재 바이트가 모두 일치했고, Task 2의 19개 snapshot 및 각 실행 snapshot도 남아 있다. 보호 파일은 `policy/boundaries.json`, `policy/meaning-judgment-policy.json`, `policy/materials.mjs`, `base-pins.json`이다. 현재 34개 파일은 최종 GREEN003 snapshot과 정확히 일치한다.

새 reader의 반환 계약은 base의 `{binding, audit, consumed_refs}`이며 binding에 원 `wiring_contract/wiring_ref`와 새 `prompt_bindings`, `prompt_source_lock`, `prompt_summary`, 정확한 slot·wire·trace links가 함께 있다. outer는 이를 유지하면서 `attribution_binding`을 더한다. **원 wholeflow wiring을 새 전체 통합 완료로 표시하지 않는다.** Task 5에서는 `wiring/base-slot-binding.mjs`의 원 S `wiring/bindings.mjs` import를 새 `./base-bindings.mjs`로 바꾸고, controller/report/final inspection에서 이번 새 reader를 사용하도록 연결해야 한다. 현재 main prompt 경로만 Task 2 outer와 Task 3 inner를 실제로 함께 사용한다.

부모 작업자의 독립 재검증은 아래 명령을 작업 폴더 `<WORKSPACE>`에서 실행하면 된다. 새 label은 exclusive 생성되므로 기존 기록을 덮어쓰지 않는다. `green-004`가 이미 있으면 사용하지 않은 다음 번호를 선택한다. 이 helper는 세 test 파일의 실제 명령·환경·원 stdout/stderr·exit/count·guard·전체 source snapshot을 저장한다.

```powershell
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-CHECK-v01.py' run task03-green-004
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-CHECK-v01.py' preserved
```

이 구현 범위의 자체 검토는 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-SELF-REVIEW-v01.json`)과 검토 메모 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-SELF-REVIEW-v01.md`)에 있다. Task 4 적용 기대 분리, Task 5 controller/report/final 연결, Task 6 제어 복원 결합, Task 7 최종 전체 closure 및 156개 실제 평가·독립 gold 대조는 완료하지 않았다. 실제 authority도 만들지 않았다. 합성 상태는 제어·연결 검증일 뿐 모델의 자연어 판정 정확성이나 사용자 승인 증거가 아니다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
