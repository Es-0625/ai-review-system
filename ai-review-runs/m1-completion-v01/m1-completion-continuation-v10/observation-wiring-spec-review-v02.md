**Observation runtime wiring — 독립 명세 재검토 v02**

**PASS.** 고정된 v02에서 OW-SPEC-001과 OW-SPEC-002의 수정을 확인하고 두 finding을 종료한다. 열린 필수 수정과 신규 finding은 0건이다. 이 판정은 runtime 연결본의 한정된 명세 재검토이며 독립 품질 검토·진입점 연결·실제 평가·의미 정확성·M1 완료를 대신하지 않는다. v01 FAIL과 당시 유효한 51개 proof는 그대로 보존한다.

`W = <WORKSPACE>`, `R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`, `C10 = W/ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. `W2 = R/wholeflow-observation-wiring-v02`, `I2 = R/wholeflow-observation-integration-v02`. 기존 v01 리뷰와 최종 v02 handoff의 20개 직접 참조를 인증하고 읽은 뒤 판정했다. 정확한 파일 참조·해시는 [동반 JSON](observation-wiring-spec-review-v02.json)에 기록했다.

**수정 확인**

| Finding | 판정 | 코드·문서와 실행 근거 |
|---|---|---|
| OW-SPEC-001 / Medium | CLOSED | [environment.mjs:17](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v02/environment.mjs#L17)이 `original.simulationEvidenceRef`를 첫 await 전에 직접 거절한다. 원 명시적 inspector 인자 복사와 auth 지연 읽기는 유지된다. `environment-regression.test.mjs:19–25`의 명명된 거절이 focused와 final에서 통과했다. |
| OW-SPEC-002 / Low | CLOSED | [SPEC.md:4](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v02/SPEC.md#L4)와 [API.md:22](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v02/API.md#L22)가 동기 current-control/cancellation/source/plan/finite-wiring/A-policy 검사와 비동기 원 formal/local-proof/environment gate를 분리한다. `runner.mjs:45–57,74,93–95` 및 `bindings.mjs:40,54–57`의 실제 경로와 일치한다. 전체 동적 proof read set을 동기 재검사한다는 과장은 제거되었으며 새 mid-call proof 의무를 추가하지 않았다. |

OW-SPEC-001의 red는 실제 미수정 v01 경로에서 원래 finding을 재현한다. 인증한 `proof/red-v01-extra-simulation/stdout.tap`는 명명된 거절을 기대한 assertion이 0/1로 실패했고, 저장 관측은 Worker 1개, auth 0, 환경 디렉터리 없음, local dispatch 0, actual model 0이다. 오류는 `authored_local_no_live_authority`와 `fixed_live156`의 불일치다. 금지 인자가 원래 검사 전에 제거되어 뒤의 다른 gate에 도달했다는 근거이며, live 권한 우회가 아니다.

v02의 focused 2/2와 final의 해당 두 검사는 새 환경 함수와 실제 inspector를 사용한다. 테스트의 Worker 계수기는 원 Worker를 상속하고 `super(...args)`를 호출하므로 성공을 반환하는 가짜 inspector로 대체하지 않는다(`environment-regression.test.mjs:8–17`). 최종 `extra-simulation-observation.json`에는 `Live simulationEvidenceRef forbidden`, Worker/auth/local dispatch/actual model 각각 0, 환경 디렉터리 false, source_version=v02가 기록되어 있다. 옵션을 실제로 삭제한 두 번째 검사는 원 Worker와 원 `inspectPlan`의 `automatic_retries=0` 조건에 도달하고 종료를 관찰했다(`:27–32`; 원 `preflight.mjs:48–49`). 따라서 옵션 부재를 일괄 성공 처리하거나 원 gate를 우회하는 수정이 아니다. 긍정적인 live admission을 검증한 시험은 아니다.

red와 green의 작은 계획은 test source만 고정했다. red snapshot의 실행된 첫 검사 본문은 유지되며, red에서 선택되지 않았던 두 번째 검사는 green 전에 `undefined` 속성 전달에서 실제 속성 삭제로 보강되었다. 그 과거 snapshot을 현재 test source와 같다고 주장하지 않는다. 전체 runtime과 실행 증거의 결합은 새 final53의 source inventory·snapshot으로 확인했다.

**의도하지 않은 변경과 기존 경계**

직접 byte 비교 결과, 생산 모듈 변경은 환경 함수의 assert 한 줄뿐이다. runner·inspection-worker·inspection-worker-entry·report·bindings·slot-binding 6개 모듈과 contract JSON은 v01과 byte-identical이다. runtime inventory 167개도 자기 소유 경로를 v02로 바꾼 것과 environment의 새 hash/bytes 외에 다른 변경이 없다. 유지한 네 test 파일과 fixture helper는 runtime 참조의 v01→v02 변경만 있다. 기존 51개 scenario의 이름·정의는 새 계획의 처음 51개와 같고 새 환경 scenario 2개가 뒤에 추가되었다.

| 유지된 계약 | v02에서 확인한 근거와 범위 |
|---|---|
| 원 admission·Worker | `runner:35–64`, `inspection-worker:7–63`, entry `:2–16`의 실제 원 plan/source/formal/8-role proof/environment/permission/current-control 호출·whitelist·소유 Worker 종료를 유지한다. 환경은 `:17–19`의 수정 이후 원 검사로 위임하고 auth는 `:30`까지 읽지 않는다. |
| 정확한 A·scope·P3와 live 계획 | `bindings:30–52`의 고정 출력 대조와 실제 parent/child validator 호출이 그대로다. v02의 정확한 wiring descriptor는 args·plan·permission에서 일치해야 한다. contract bytes가 같아도 v01 경로의 descriptor로 대체할 수 없다. fixed v05 26종/156순서와 authored simulation의 권한 구분은 유지된다. |
| 원 provider/factory와 최종 결합 | `runner:94–114`, `slot-binding:11–39`의 원 대화·P3 wrapper, 네 보강 role/세 불변 role, 원 factory summary와 별도 최종 prompt summary, receipt-keyed 일대일 대응, role/arm/slot/case/repeat/conversation 소유 및 지원되는 turn/request 검사가 그대로다. audit 그룹 순서를 dispatch 순서로 해석하지 않는다. |
| 실패·품질·계수 | `runner:118–139`와 원 O4 관측기가 완료 raw/receipt/알려진 계수와 미확인 null을 구분한다. 온전한 FINAL 품질 violation/undetermined만 다음 독립 사례를 허용하고 제품 채택·전달·후속 사용은 차단한다. 중간/F01/routing/형식·출처·전송·누락·현재 제어 실패는 계속 중단한다. B와 N05 행, 정상 보류·미실행을 오류0으로 바꾸지 않는다. |
| 비동기 보고의 마지막 장벽 | `report:21–43,62–120`의 trace 없는 구 결과 거절, O4와 새 shared/slot/summary/trace/audit/receipt/material 참조 수집, row await 후와 save await 후 동기 재검사가 동일하다. 늦은 실패의 current unavailable/next=false/null 비교 및 recorded 결정·계수·이미 읽은 품질 사실·not_run 보존은 새 final53의 유지 시나리오에서 다시 검사되었다. |

이 표는 v01의 판정을 새 실행으로 합산한 것이 아니다. 동일한 원 코드 경계와 새 경로·해시 연결을 대조하고, 유지 시나리오가 v02에서 실제 실행된 고정 증거를 확인했다. `C10/wiring-fixed-case-identity-readcheck-v01.json`의 고정 v05 26개 case/data/ledger ID도 실제 JSON과 정적으로 대조해 26/26 일치를 확인했다. 이는 `slot-binding:14`와 고정 case 자료의 호환성 확인이며 runtime test 수나 승인에 추가하지 않는다.

**고정 proof와 보존 인증**

최종 plan/result/TAP/stderr/journal을 직접 읽어 **53 tests / 53 pass**, fail/cancelled/skipped/todo=0, exit=0, signal/error=null, stderr=0 bytes를 확인했다. 실제 이름의 중복 포함 집합은 고정된 53개와 정확히 일치한다. 계획은 한 번 실행·자동 재시도 없음·name filter 없음이며 v02의 5개 test 파일을 가리킨다. journal 243행은 모두 명시적 authored simulation, actual model 0이다. v01의 51개나 원 구성요소 135/36/76을 더한 수치가 아니다. 이번 재검토에서는 suite를 다시 실행하지 않았다.

현재 source/test/material 268개의 해시와 계획의 source_sha256, 기록된 before/after를 대조했다. 251개 snapshot은 현재 source와 byte 단위로 같고 reference-only 17개, runtime 167개, finite scope closure 74개의 현재 해시도 일치한다. 명시적 보존 목록 600개는 현재 hash와 before/after가 같으며, 과거 source↔snapshot 259건은 당시 snapshot의 hash/bytes에 대해 확인했다. 259개 snapshot은 이미 600개 목록 안에 있으므로 추가 파일 수로 합산하지 않는다. 600개와 새 inventory 268개의 중복은 244개, 합집합은 624개다. 이 624개는 그 두 목록의 합집합이며 새 proof snapshot·별도 검토 문서까지 포함한 총 읽기 파일 수를 뜻하지 않는다.

v01의 원 소스·최종51·실패 기록·handoff·독립 FAIL MD/JSON은 보존되었다. v01 boundaries-001의 네 준비 순서 실패도 성공으로 고치지 않았다. 보존 범위는 명시한 목록과 snapshot이며 전체 기록 트리·과거64k 재해시·전체 분기 실행률 검증이 아니다.

| 핵심 고정 자료 | SHA-256 |
|---|---|
| I2/handoff.json | `4c62284b20d106641e3caa19b761ab234df91ec6cfc7905dba57a1fb607d3b1c` |
| I2/result.json | `3995613ce5d5057de3d20aea405e743d873c99a56194c9beab30d777b8c9bf01` |
| I2/proof/final-fixed-001/plan.json | `d6d76ab092bbdf51c7f029e11fd23b2c5a2efe3465d8594adb33200fb90df468` |
| I2/proof/final-fixed-001/result.json | `6151068102a04357552391b634232aad3db14390d79334e02bbd7ed3663b375b` |
| I2/proof/final-fixed-001/stdout.tap | `a9310daefd420e566758bf9118e535e0ae880a84fb3fb9280faa7bfa3d333446` |
| I2/proof/final-fixed-001/extra-simulation-observation.json | `599ece771bb10278dc1c2d9e227bccb892da517d806f07eea3d593e1e9acaba0` |
| W2/environment.mjs | `304031307be352f08ece98b4a2112e13da9bcdc60b0240e19f58215f9caaf91a` |
| W2/SPEC.md | `18acc27c47fad1274df2bb1e711d70c8724deebc7fd32651761a36af2045cd20` |
| W2/API.md | `1a6a3d67bee249d7aa4de5e0c966823c1f7edbef90e577fc4e6e31de20bc242e` |

**남은 작업과 한계**

이 재검토는 새 MD/JSON만 작성했다. 모델·auth·probe·실제 prepare/execute·게시·subagent·생산 fs hook·광범위 탐색은 수행하지 않았다. 원 정책과 검증기를 바꾸거나 과거 proof를 재발급하지 않았다. 로컬 증거는 연결과 실패 경계의 근거이며 실제 의미 정확성이나 지침 효과의 근거가 아니다.

다음은 별도의 독립 품질 검토다. 새 진입점, 전체 실행 source/8개 논리 역할 proof, meaning-adoption/formal-core09 연결, 고정156 live preflight와 실제 평가의 의무는 아직 남아 있다. 따라서 이 PASS만으로 진입점 연결 준비 완료 또는 실행 권한을 승인하지 않는다. 기존 실제 시험은 CLOSED: 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries이며 재개·결합·재판정하지 않았다. D10·D11의 한정 확인과 A안의 FINAL 단계 허용을 새 출력의 의미 승인으로 확대하지 않는다.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`. 비용 `record_only`, 자동 재시도0, 임의 전체 실행 deadline 없음 유지.
