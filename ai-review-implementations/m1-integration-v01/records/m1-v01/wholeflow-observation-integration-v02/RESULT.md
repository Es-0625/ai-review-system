# Runtime wiring v02 — local correction result

독립 규격 검토의 OW-SPEC-001·002를 제한된 v02 변경으로 처리했고, 새 경로에서 고정한 최종 검사 **53/53**이 통과했다. 상태는 `LOCAL_VERIFIED_PENDING_INDEPENDENT_REVIEWS`다. v02 규격 재검토와 품질 검토는 아직 확정하지 않았다. 실제 평가·모델·인증·프로브·prepare·execute·공개는 수행하지 않았다.

제품 코드의 바이트 변경은 `environment.mjs`의 조기 거부 검사 한 줄이다. 입력의 `simulationEvidenceRef`가 있으면 첫 await, 인증 접근, Worker 생성, 환경 디렉터리 생성 전에 `Live simulationEvidenceRef forbidden`으로 거부한다. runner·Worker·Worker entry·report·bindings·slot-binding 6개 모듈과 contract JSON 바이트는 v01과 동일하다. 새 소유 경로에서 실행되므로 경로를 포함하는 참조와 runtime inventory는 v02에 맞게 고정했다. 원 O4/S/P3 및 providers/policies는 수정하지 않았다.

SPEC/API의 동기 검사 설명은 현재 제어·취소, source manifest, 원 plan reader, 유한한 wiring 참조, A 정책으로 한정했다. 원 formal-core·8개 역할 local-proof·environment 검사는 `checked()/readCurrent`를 통한 비동기 소유 Worker 경로에서 수행한다. 새로운 호출 중간 전체 proof 장벽을 추가하지 않았다.

| 증거 | 관측 결과와 의미 |
|---|---|
| `red-v01-extra-simulation` | 실제 미수정 v01에서 명명된 거부 검사가 실패했다. 실제 Worker 1개가 생성되어 다른 `fixed_live156` 조건에 막혔고, 인증·환경 디렉터리·dispatch는 0이었다. 권한 우회를 입증한 것은 아니다. |
| `green-environment-correction` | 2/2. 명명된 조기 거부에서 Worker·인증·환경 디렉터리·dispatch 0을 확인했다. 옵션을 실제로 제거한 별도 검사는 원 Worker와 `inspectPlan`의 자동 재시도 금지 검사까지 도달했다. |
| `final-fixed-001` | 유지한 51개 시나리오와 새 2개를 v02에서 한 번 실행해 53/53, exit 0, signal/error null, fail/cancelled/skipped/todo 0, stderr 0 bytes를 확인했다. 로컬 runner 기록 243건, 실제 모델 호출 0. |

최종 TAP의 53개 고유 검사 이름이 실행 전 목록과 정확히 일치한다. runtime source/material 167개, 전체 source/test/material 268개를 고정했다. 그중 251개는 바이트 스냅샷이며 17개는 과거 raw/proof/report 등 참조 전용 자료다. `source_sha256`의 절대 경로·해시와 실제 바이트, 모든 스냅샷, 종료 후 소스를 대조했다. 동결 후 실행 중 소스·목록 변경이나 최종 suite 재호출은 없다. 이 수는 코드 문장별 검사율이나 실제 의미 정확성을 나타내지 않는다.

원본 보존은 명시한 현재 참조 600개와 과거 source↔snapshot 연결 259개를 대조했다. 새 inventory와 겹치는 현재 참조는 244개, 합집합은 624개다. 개발 당시 소스의 해시는 당시 스냅샷과 대조했으며, 나중에 변경된 동일 경로의 최종 소스와 같다고 주장하지 않았다. 원 v01 소스·증거·결과·handoff와 규격 FAIL MD/JSON이 그대로다. 레코드 트리 전체 검색이나 old64k 재검사는 하지 않았다.

과거 v01 `boundaries-001`의 26/30 중 4건은 목표 검사 본문 진입 전 준비 순서 오류다. 당시 `source_unchanged:true`는 작은 test-only 계획에만 해당하며 runtime inventory 불변 증거가 아니다. 원 실패와 별도 재검사, 최종 51/51은 그대로 보존했다. v02 보존 수집기의 첫 시도 역시 과거 개발 소스와 최종 동일 경로를 비교하다 읽기 전용으로 중단되었고, before 기록 작성 전에 참조 범위를 바로잡았다. red/green의 작은 계획도 test source만 고정하며, 전체 runtime 고정 증거는 새 final53이다. red에서 실행한 명명된 거부 검사 본문은 green과 같다. 실행되지 않은 별도 no-option 검사는 green 전에 undefined 값 대신 실제 속성 삭제로 보강했다.

주요 SHA-256:

| 자료 | SHA-256 |
|---|---|
| integration `result.json` | `3995613ce5d5057de3d20aea405e743d873c99a56194c9beab30d777b8c9bf01` |
| 최종 proof result | `6151068102a04357552391b634232aad3db14390d79334e02bbd7ed3663b375b` |
| 최종 proof plan | `d6d76ab092bbdf51c7f029e11fd23b2c5a2efe3465d8594adb33200fb90df468` |
| stdout TAP | `a9310daefd420e566758bf9118e535e0ae880a84fb3fb9280faa7bfa3d333446` |
| local-call journal | `d9d96d0464b08d5819e02b549ffd7865b3064818e36fc48e1399f59263a2471e` |
| inventory | `61d468cb97930f781cbcd85bb826872f4e92d3967600c260239ddab4ad9d905d` |
| preservation-after | `33eb99a226d53e6b4e59e49a3c3f9ebb4400b20aa101e1e05bddd988a0d2713f` |
| final-readcheck | `6afb28099a855aa145050eafb75a231037637445164c78aebfc18adb6323cdaa` |
| runtime environment | `304031307be352f08ece98b4a2112e13da9bcdc60b0240e19f58215f9caaf91a` |

호출자 계약과 report 필드는 [API](../wholeflow-observation-wiring-v02/API.md), 변경 전후 참조는 [change-map](change-map.json), 명시적 scope reader 자료 74개는 [prerequisite-closure](prerequisite-closure.json)에 있다. 현재 wiring descriptor는 v02 contract의 정확한 `{record_ref,sha256,bytes}`다. 바이트가 v01과 같아도 경로를 바꾸어 대체해서는 안 된다. args `wiringRef`, plan·permission의 `wiring`이 이 참조와 같아야 하며 A `policyRef`와 기존 필수 조건도 유지한다. 보고서 API는 비동기이며 await가 필요하다.

다음 작업인 entrypoint, 전체 실행 source manifest, 8개 논리 역할 proof, meaning-adoption/formal-core09 연결과 실제 156 preflight/prepare/execute는 시작하지 않았다. 긍정적인 live admission, 모델 의미 정확성, prompt 효과도 미검증이다. 과거 실제 실행은 156 예정·21 valid·1 invalid·134 not_run·102 calls·0 retries 상태로 닫혀 있으며 재개·결합·재등급화하지 않았다. 우선순위는 consistency > accuracy > cost(record_only)다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.
