Task 3 독립 명세 검토에서 발견한 상태명 모호성을 수정했다. 최종 현재 소스의 로컬 검사는 **64/64 통과, 종료 0, stderr 0바이트, 금지 작업 시도 0건**이다. 독립 명세 재검토와 품질 검토는 부모 작업자의 다음 단계로 남아 있다. 이 문서는 [이전 결과](TASK03-RESULT-v01.md)의 현재 완료 평가를 갱신하며, 이전 59/59·실패·snapshot·검토 문서는 덮어쓰지 않았다.

[독립 명세 검토 0.1](TASK03-SPEC-REVIEW-v01.md)은 baseline J02의 `provisionally_aligned`가 실제 행 상태명과 충돌할 수 있는 지침 모호성(P2)을 발견했다. 실제 모델에서 잘못된 enum이 나온 것을 관측한 결과는 아니다. 이전 합성 검사는 작성자가 올바른 `aligned`를 넣었으므로 이 안내 누락을 검출하지 못했다. 원 스키마를 추가 대조하면서 N05 및 baseline review 행도 `aligned`라는 사실을 확인했고, 부모의 최초 review 매핑 전제는 [상태명 정정 기록](TASK03-STATUS-MAPPING-CORRECTION-v01.md)으로 보존·정정했다.

| 실제 필드 | 유지한 원 enum |
| --- | --- |
| F01 `ai_rows[].ai_result` | `provisionally_aligned / violation / undetermined` |
| N05 `verdicts[].status` | `aligned / violation / undetermined` |
| baseline `understanding[].status` | `aligned / violation / undetermined` |
| baseline `review.verdicts[].status` | `aligned / violation / undetermined` |

`prompt-overlay/materials.mjs`의 **두 의미 역할 안내만** 보완했다. 공통 J02가 뜻하는 잠정 부합의 개념은 위 N05·baseline 개별 모델 행에서 `aligned`로 표현한다고 명시한다. F01의 원 상태값은 그대로다. 원 호스트 집계·다른 원 계약 필드에서 허용되는 `provisionally_aligned`를 일괄 치환하지 않는다. 출력이나 원시 응답을 자동으로 고치는 코드도 추가하지 않았다.

N05 안내는 `N05-MEANING-POLICY-SCOPE-0.1`, baseline 안내는 `BASELINE-MEANING-POLICY-SCOPE-0.2`다. baseline의 기존 J08/M07 review 한정 범위, 전체 `M1-BASELINE-MEANING-0.1` 반환, `understanding`/`review` 구분, `review=null`, 없는 F01 자체를 위반으로 만들지 않는 조건을 유지한다. 보호된 SB/J/공통 renderer, 원 system·schema·validator, F01 policy/session/factory 및 두 생성 역할 본문은 변경하지 않았다.

네 역할 text의 실제 위치는 `prompt-overlay/` 바로 아래다. 원 PLAN/SOURCE-MAP은 보존하며, [배치 보완 기록](TASK03-LAYOUT-ADDENDUM-v01.md)에 따라 현재 배치를 유지했다. 파일 이동이나 중복 경로를 만들지 않았다.

| 변경 경로 — 이전 GREEN003 이후 정확히 10개 | 내용 |
| --- | --- |
| `prompt-overlay/materials.mjs` | N05/baseline 의미 역할의 개별 행 상태명 안내 |
| `prompt-overlay/n05_meaning.txt`, `baseline_meaning.txt` | 같은 공통 renderer로 다시 생성한 역할 본문 |
| `prompt-overlay/bindings.json`, `pins.mjs`, `source-lock.json` | 새 역할 본문·코드·effective/full 지문 고정. 원 system/schema 지문은 동일 |
| `tests/prompt-wire.test.mjs` | 역할별 안내 2개와 원 validator의 잘못된 enum 거부 3개, 총 5개 회귀 추가 |
| `dependency-files.json` | 새 검사에서 직접 쓰는 P index와 명시적 P1 fixture 자료를 고정 |
| `source-provenance.json` | 기존 baseline만 기술하던 설명에 N05 역할 상태명 안내도 명시 |
| `source-files.json` | 현재 34개 중 manifest 자체를 제외한 정확한 33개 목록·지문 |

자체 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-SELF-REVIEW-v02.json`)은 이 10개 외의 파일이 바뀌지 않았음을 확인하고, 각 변경의 before/after/diff를 연결한다. 현재 소스 파일 수는 **34개**, 외부 pin은 **64개**, 실제 직접 외부 import 대조는 **48개**다. 외부 pin의 나머지는 보존한 파생 원본·검사 자료 등이다. 이 목록을 최종 전체 156개 전이 source closure라고 부르지 않는다.

수정 전 `TASK03-fix-before-v01/before.json`으로 이전 34개 전체를 짧은 번호 snapshot에 보존했고 GREEN003와 일치함을 확인했다. 원본 49개, Task 3 원본 68개, 보호 파일 4개, 추가로 직접 대조한 원 자료 3개가 현재 바이트와 일치한다. 그룹 간 중복이 있으므로 합산된 독립 파일 수로 표시하지 않는다. 이전 결과·도구·계획·source map의 지문도 대조했다. 보호 4개는 `policy/boundaries.json`, `policy/meaning-judgment-policy.json`, `policy/materials.mjs`, `base-pins.json`이다.

| 새 불변 실행 기록 | 실제 결과 |
| --- | --- |
| `local-checks/task03-fix-red-001/result.json` | 최초 결합 회귀 4개: 3 pass / 1 fail, 종료 1. 기록 보존 |
| `local-checks/task03-fix-red-002/result.json` | 역할 안내 검사를 독립 분리한 5개: 3 pass / 2 fail, 종료 1. N05·baseline 안내 누락이 각각 실패 |
| `local-checks/task03-fix-green-001/result.json` | 보완 후 집중 5/5, 종료 0 |
| `local-checks/task03-fix-green-002/result.json` | 보완 코드 전체 **64/64**, 종료 0 |
| `local-checks/task03-fix-green-004/result.json` | 최종 메타데이터·manifest까지 결합한 현재 소스 **64/64**, 종료 0 |

64개는 기존 59개와 새 5개를 한 번씩 계산한 값이다. 여러 실행의 겹치는 검사를 추가 통과 수로 합산하지 않는다. `fix-green-003`은 부모 작업자의 독립 실행용으로 비워 두었다. 이전 `task03-green-004`도 구현자가 실행하지 않았다.

새 validator 회귀는 원문·출력 바이트와 지문·실제 Source/출력 인용을 갖춘 **전체 유효 응답이 먼저 원 validator를 통과하는지 확인한 뒤**, 한 모델 행의 상태만 `provisionally_aligned`로 바꾸어 거부를 확인한다. N05 원 `validateMeaningResponse`, baseline 원 `validateBaselineMeaning` 경로를 호출했다. baseline의 review가 없는 전체 응답과 review가 있는 전체 응답 모두 검사하며, 기존 허용 상태명과 원 호스트 집계 `semantic_status=provisionally_aligned`도 구분해 확인했다. 이 거부 경계는 수정 전에도 올바르게 동작했다. 수정한 것은 모델에 제공하는 역할별 안내다.

최종 전체 실행에는 네 역할 실제 synthetic factory wire → snapshot → 저장 후 replay, F01 outer와 새 inner 통합, base/outer slot reader, 잘못된 역할·slot·turn·누락·중복·stale policy·저장 변조·현재 제어·실패 원응답 보존 검사가 모두 포함된다. 원 자동 재시도 0과 호출 수 계약을 유지한다. Node는 기존 no-model preload, `--test-isolation=none --test-reporter=tap`, 다음 세 파일의 명시 목록을 사용했다: `tests/policy.test.mjs`, `tests/f01-binding.test.mjs`, `tests/prompt-wire.test.mjs`.

본문 재생성은 모든 네 역할 텍스트를 먼저 계산한 뒤에만 수행했다. 생성 역할 두 개의 바이트가 이전과 같고 네 원 system/schema 지문이 같은지 검사했다. 두 의미 text와 binding/pins의 변경 전 자료는 `TASK03-fix-generated-v01/`에 별도 보존했다. 쓰기 후 같은 프로세스에서 inspector를 호출하지 않고 manifest를 갱신한 다음 새 프로세스에서 검사했다. 기존 cached expected block의 매 경계 source/policy/material/text 지문 재검증은 완화하지 않았다.

전체 코드 검사 002가 통과한 뒤 출처 설명에서 N05 역할 안내가 누락된 것을 발견했다. 실행 파일·모델 지침·binding·의존성을 그대로 두고 **`source-provenance.json`과 `source-files.json` 두 개만** 갱신한 후 최종 004를 실행했다. 따라서 002를 코드 실패로 표시하지 않는다. 이 두 파일만 달라졌다는 대조는 최종 handoff pins (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-PINS-v02.json`)에도 기록한다. 관측된 TAP 시간은 전체 002가 357585.2363ms, 전체 004가 593054.7455ms이며 성능 비교 실험이나 자연어 품질 수치가 아니다.

부모 작업자의 독립 검증은 아래 명령을 `<WORKSPACE>`에서 실행하면 된다. 새 helper의 guard descriptor 키는 `guard`이며 이전 helper의 `no_model_guard`와 다르다. 모든 기록은 새 label로 exclusive 생성한다.

```powershell
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-FIX-CHECK-v01.py' run task03-fix-green-003
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-FIX-CHECK-v01.py' preserved
```

검토 자료는 자체 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-SELF-REVIEW-v02.json`), [검토 메모](TASK03-SELF-REVIEW-v02.md), 최종 pins (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK03-PINS-v02.json`)이다. 실제 모델/probe/network/Git/publication/install/실제 제어 활성화는 수행하지 않았다. C39 진행 실행·gold·호스트 판정 자료는 읽거나 변경하지 않았다. Task 4 기대 분리, Task 5 새 전체 wiring/controller/report/final 연결, 이후 runtime/authority·전체 156개 closure·실제 평가와 독립 gold 대조는 이 수정 범위에서 진행하지 않았다. Task 5의 base reader import retarget과 새 reader 연결 필요점은 이전 결과에 그대로 남아 있다.

자연어 정확성·반복 일관성·사용자 승인은 이 합성 검사로 입증되지 않는다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
