**Observation runtime wiring — 독립 명세 검토 v01**

**FAIL.** 고정된 로컬 51/51 증거는 유효하지만, 환경 래퍼가 원본의 `simulationEvidenceRef` 거절 조건을 보존하지 않은 필수 수정 1건이 있다. 동기 재검사 범위를 과장한 명세 문장도 정정해야 한다. 이 판정은 아래 고정 runtime 연결본에 한정되며, 실제 권한 우회가 입증되었다는 뜻은 아니다. 현재 본을 진입점 연결 준비 완료로 승인하지 않는다.

`W = <WORKSPACE>`, `R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`, `C10 = W/ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. `OW = R/wholeflow-observation-wiring-v01`, `I = R/wholeflow-observation-integration-v01`, `O4 = R/wholeflow-observation-quality-v04`, `P3 = R/wholeflow-prompt-overlay-v03`. 아래 행 번호는 고정본 기준이며 전체 경로·해시는 [동반 JSON](observation-wiring-spec-review-v01.json)에 연결했다.

**OW-SPEC-001 — Medium / 필수 런타임 수정: 환경 인자의 명시적 거절 누락**

- 요구: `OW/SPEC.md:3`과 `C10/observation-integration-boundaries-v01.md`의 원 환경·권한 gate 보존. 원 [environment-v12:15](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-environment-proposal-v12/environment.mjs#L15)의 일반 options 복사는 명시적으로 전달된 `simulationEvidenceRef`를 원 [Worker inspector:11](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-controller-proposal-v14/inspection-worker.mjs#L11)에 전달한다. 이 inspector는 live에서 해당 값이 `undefined`인지 먼저 검사한다.
- 관찰: 새 environment.mjs:17 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v01/environment.mjs:17`)의 명시적 복사 목록에 그 인자가 없다. 따라서 새 `inspection-worker.mjs:11–12` 및 `runner.mjs:44`에 남아 있는 거절 검사는 환경 래퍼를 통해 전달된 해당 인자를 볼 수 없다. 이는 단순한 문서 추정이 아니라 두 실제 호출 경로의 소스 차이다.
- 영향과 한계: live 환경 API의 금지 인자 거절 계약이 약화되고 직접 inspector와 래퍼의 동작이 달라진다. `probeRunner`·`localRunnerFactory` 금지, fixed_live156 정합성, 원 formal/source/local-proof/permission gate는 그대로다. 가상 증거가 실제 권한으로 사용되는 경로나 실제 auth/probe 통과를 입증하지 않았다.
- 증거 범위: `I/boundaries.test.mjs:53–58`의 환경 시험은 `simulationEvidenceRef:undefined`를 명시하고, 다음 시험은 직접 inspector에 가상 계획을 넣는다. 이 둘은 환경 래퍼의 별도 금지 인자 누락을 검사하지 않는다. `I/REVIEW-NOTE.md:5–7`의 질문을 원 계약과 독립적으로 대조했으며 51개 통과로 해소된 것으로 보지 않는다.
- 최소 권고: auth를 건드리지 않는 기존 명시적 복사를 유지하면서, 첫 await 이전에 해당 인자를 직접 거절하거나 inspector 전용 목록에 전달한다. 인자가 있는 live 환경 요청이 원 거절 조건에서 멈추며 auth 접근·Worker 생성·디렉터리 생성이 없음을 확인하는 좁은 회귀를 새 증거로 남긴다. 이 검토에서 구현이나 고정 proof는 수정하지 않았다.

**OW-SPEC-002 — Low / 문서 정정: 동기 재검사의 범위 과장**

`OW/SPEC.md:4`의 “exact full inspection read set”은 실제 동기 callback보다 넓다. `runner.mjs:93`은 현재 제어·취소, source manifest, plan, `initial.wiring.consumed_refs`, A policy를 재검사한다. formal core·8-role local proof·environment의 원 검사는 `runner.mjs:45–57`에서 실행되며, `checked():74` 및 `readCurrent:95`의 비동기 Worker 검사 경로에 있다. `bindings.mjs:40,54–57`의 read set도 wiring이 소비한 참조 집합이지 formal proof reader 전체의 동적 읽기 목록이 아니다.

O4의 원 `runner.mjs:89–92`와 대조하면 원 비동기 gate는 유지되고, 기존 제어 중심 동기 callback에 source/plan/wiring/policy 검사가 보강되었다. 따라서 새로운 실행 결함이나 중간 호출 시점의 추가 formal-proof 재검사 의무를 만들어 판정하지 않는다. 명세 문장을 실제 동기 범위와 원 비동기 gate 보존으로 좁히면 된다. 이 항목은 문서 정확성 문제이며 별도 권한 우회 주장이 아니다.

**나머지 한정된 계약 대조**

| 항목 | 판정과 직접 근거 |
|---|---|
| 필수 A·wiring 및 원 admission | PASS, 환경 인자 예외는 위 finding. `runner:35–64`, `bindings:30–52`가 원 inspectPlan/source/currentControl과 원 live formal/8-role proof/environment/permission 검사를 호출한다. O4 `policy:9–26`은 정확한 사용자 선택·plan/source/permission 결합을 유지한다. 새 policy/wiring의 단순 필드 존재로 대체하지 않는다. |
| 고정 scope와 v05 | PASS. `bindings:36–45`가 원 scope inspector의 실제 출력과 계약을 대조하고 live에서는 고정 v05의 모든 필드를 세 실행 전용 예외 외에 일치시킨다. 원 child `alignment-boundary:78–109`는 D02/P02 parent를 먼저 실행하고, 정확한 세 case·P03 연속성·26종/156순서를 확인한다. 로컬 가상 계획은 별도 mode와 권한 false이며 live 입증 자료가 아니다. |
| Worker 소유·종료 및 새 환경 경로 | PASS, OW-SPEC-001 제외. whitelist에 wiringRef가 추가되고 새 entry가 실제 새 inspector를 부른다. `inspection-worker:21–63`의 취소·현재 제어·소유 Worker 종료 관찰·불완전 종료 거절은 유지된다. 전체 deadline과 재시도는 추가되지 않았다. |
| 원 대화/provider/factory와 지침 | PASS. `runner:6–7,94–108`은 원 대화를 P3로 연결한다. P3 `factory:24–27,46–76`은 원 factory와 원응답을 유지한다. 네 고정 role의 block·system/schema/input을 검사하고 F01 생성·의미·answer_routing은 보강하지 않는다. `I/wiring.test:11–17`의 원 경로 실행과 고정 TAP가 이를 뒷받침한다. 모델의 의미 준수 효과는 입증하지 않는다. |
| receipt와 정확한 슬롯/최종 trace 결합 | PASS. `slot-binding:11–39`, P3 `trace:105–125`가 원 factory summary와 별도 final P3 summary, canonical role/arm, planned slot/case/repeat/conversation 소유 경로, 지원되는 request/turn metadata 및 원 wire를 결합한다. audit는 role별 그룹 순서이므로 반환 순서로 zip하지 않는다. 각 invoked wire의 일대일 대응·중복/누락·extra 호출을 검사한다. not_invoked audit는 wire=null/count=0이며 정상 보류의 미호출 role을 호출한 것으로 만들지 않는다. |
| 완료 뒤 실패와 계수 | PASS. `runner:118–127`은 실패를 successful validation으로 바꾸지 않고 원 factory rows·selected traces·가능한 summary와 완료 raw/receipt 참조를 별도 진단에 남긴다. P3 `factory:54–76`이 원 response를 보존한다. `I/failures.test:17–33`, `quality.test:23–24`는 완료 계수와 미확인 null, 최종 trace 저장 실패, 이전 passed 단계와 최종 failed 선택을 구분한다. |
| A안의 단계·품질 경계 | PASS. O4 `observer:58–90,103–156`의 원 구조·F01·인계·routing·현재 제어·필수 의미 응답 검사를 유지한다. 온전한 FINAL violation/undetermined만 다음 독립 사례에 연결하며 채택·전달·같은 대화 후속 사용은 차단한다. `quality.test:8–21`과 `report:13–19,74–97`은 B와 N05 행, undetermined, 정상 보류의 무보고서를 분리한다. 보류·미확인을 오류0으로 집계하지 않는다. |
| 비동기 보고·최종 동기 보존 | PASS, 새 read set의 한정 범위. `report:21–43`은 wiring marker를 요구해 trace 없는 구 결과를 거절하고, O4 evidence와 고정 prerequisite 및 슬롯·summary·trace·audit·receipt/material의 실제 소비 참조를 등록한다. `report:62–102,104–120`은 모든 row await 후와 save await 뒤를 동기로 재검사한다. `boundaries.test:30–43,61–65`의 새 참조 늦은 변경은 current unavailable/next=false/null 비교, recorded 결정·실제 호출 이력·이미 읽은 품질 사실, not_run 보존을 확인한다. 이후 driver가 await 및 반환/저장 JSON·Markdown의 정확한 일치를 확인할 의무는 남는다. |

**고정 증거 인증과 보존**

이번 검토에서 저장된 plan/result/TAP/journal을 직접 읽고 해시 및 구조를 대조했다. 실제 TAP는 **51 tests / 51 pass**, fail/cancelled/skipped/todo=0, exit=0, signal/error=null, stderr=0 bytes다. 실제 subtest 이름의 중복 포함 집합은 고정 scenario 51개와 정확히 같다. journal 243행은 모두 명시적 authored simulation이며 실제 모델 호출은 0이다. 이번 검토에서 suite를 재실행하지 않았고 개발 실행 및 원 구성요소의 135/36/76을 합산하지 않았다.

전체 source/test/material 267개와 현재 해시, source plan 결합 및 실행 후 before/after를 대조했다. byte snapshot 250개는 원 현재 바이트와 일치하고 reference-only 17개는 현재 해시로 확인했다. runtime 167개·명시적 scope closure 74개 및 named originals 51개를 확인했다. named/inventory 중복은 41개, 합집합은 277개다. 이는 명시된 목록의 한정 보존이며 전체 workspace나 과거 64,336개 참조의 재검증이 아니다. 목록에 들어 있다는 사실은 모든 분기 실행을 뜻하지 않는다.

개발 `green-boundaries-001`의 원 결과는 26/30, 실패4로 보존된다. 인증한 TAP의 실패 위치는 `bindings.mjs:33:52`의 runtime inventory 읽기이며, 실제 예정된 late-mutation 검사를 시작하기 전 hash 불일치다. 실행 도중 inventory를 확정했다는 작성자 설명과 이 호출 위치는 일치한다. 당시 결과의 `source_unchanged:true`는 그 작은 개발 계획에 기록된 test 파일만 가리키므로 runtime 전체 불변 증거로 확대하지 않는다. 해당 4건을 성공·경계 결함으로 추정하지 않는다. 별도 `green-shared-002` 7/7과 최종 고정 51/51은 독립된 성공 증거로 확인했다. 원 실패와 proof를 고치지 않았다.

| 주요 고정 근거 | SHA-256 |
|---|---|
| I/handoff.json | `93b03e8eafbc23e2cb9b42f365c88f174c56ae857ee99b3f23b2cba8e2ee13cb` |
| I/result.json | `08a2922c8f6f05455684c6e74e2c6cda78a3f708ea0b9d5545869b5521b1b080` |
| I/proof/final-fixed-001/plan.json | `9c7aa8b74df3984d62ab700857c9843e6f25cd62d79a506bf2094efffb539b94` |
| I/proof/final-fixed-001/result.json | `d0c8aab60b02670c793247213b023659927e5f6e46f3501e4fa5645118ebb29c` |
| I/proof/final-fixed-001/stdout.tap | `37f200298a62f8fc590ee7508578ee948540f50bf5694cc56353f15f0d1a510e` |
| I/proof/final-fixed-001/local-call-journal.jsonl | `d70097db20f1d4f433628ea6d0823e08efa35d33056d2ab228b60387b80806d5` |
| OW/environment.mjs | `d47c3096ec3d7b0a20ee15bf3bb64f10750e029f299e0a5f66a1b42e625c539a` |
| 원 environment-v12/environment.mjs | `cbad049094e8b89b1c5b655211d6e417dd067eefbf3fb5303ff9a1bc9c36b993` |
| 원 controller-v14/inspection-worker.mjs | `a6de40ca7a23ba3091f168df56d1f6ce754355df26227a6e3a5d2c0ae3c46a22` |

선행 구성요소는 O4 명세 v04 PASS·품질 v02 APPROVED, scope 명세 v02 PASS·품질 v01 APPROVED, P3 명세 v03 PASS·품질 v02 APPROVED를 고정 계약의 해시와 대조해 사용했다. 초기 문서의 당시 미완성 상태나 구 v01/v02를 현재 권위로 대체하지 않았다. 그 원 validator·정책·과거 proof를 수정하거나 재발급하지 않았다.

**완료 범위와 미검증 범위**

이 검토는 소스 대조·고정 로컬 증거 인증과 새 MD/JSON 작성만 완료했다. 모델 호출·인증 접근·probe·실제 prepare/execute·게시·하위 에이전트·production 파일 hook·광범위 기록 탐색은 수행하지 않았다. 새 실험이나 테스트를 실행하지 않았으므로 권한 있는 live 진입 성공·실제156 실행·의미 정확성·지침 효과를 주장하지 않는다.

두 finding의 한정 수정과 독립 재검토 이후에도 새 prepare/execute, 의미 채택·formal-core09 연결, 전체 실행 source 및 8개 논리 역할의 실제 실행 proof 결합, 고정156 live 사전검사, 독립 품질 검토가 남는다. 현재 검토나 로컬 inventory는 그 의무의 대체물이 아니다. 기존 실제 시험은 CLOSED, 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries이며 재개·합치기·재판정하지 않았다. D10의 과거 한 scope 필드와 D11의 과거 한 근거 연결 위반에 관한 확인, A안의 단계별 정책 확인을 새 출력 의미 승인으로 확대하지 않는다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`. 비용은 `record_only`, 임의 전체 실행 deadline 없음, 자동 재시도0을 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
