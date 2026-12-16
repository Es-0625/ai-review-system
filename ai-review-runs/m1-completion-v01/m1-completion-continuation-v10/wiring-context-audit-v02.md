# 다음 통합 작업의 연결 문맥 감사0.1

**다음 작업은 검토가 끝난 관측 모듈에 고정된 네 역할의 지침 보강, 검사 기대 v05, 새 실행 진입점·소스·로컬 증명을 연결하는 일이다. 기존 제품 채택 조건이나 M07 정책0.5를 바꿀 필요는 없다.** 이 문서는 작업 문맥 감사이며 진행 중인 `wholeflow-observation-quality-v01` 구현의 사양·품질 승인이나 실제 호출 허가가 아니다.

버전 메모(v02): v01은 보존하고 머리말의 불필요한 날짜 표기만 바로잡아 제거했다. 기술 내용과 실행 타임스탬프는 변경하지 않았다.

이 문서만 새로 작성했다. 지정 파일, 그 파일이 명시한 경로, 지정 디렉터리의 비재귀 목록을 읽었다. 원본 변경, 테스트·검증 프로그램 실행, 모델 호출, 인증 읽기, 환경 probe, 실제 prepare/execute, 게시, 하위 에이전트 생성은 하지 않았다. 진행 중인 관측 구현과 그 테스트는 열지 않았다. 아래 테스트 언급은 소스·기존 기록을 읽은 결과다.

경로 약어: `R = ai-review-implementations/m1-integration-v01/records/m1-v01`, `C10 = ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. 아래 `파일:행`은 별도 표시가 없으면 R 아래다. 작업 루트는 `<WORKSPACE>`이다.

**현재 권한과 보존 경계**

- A안은 온전하고 신뢰할 수 있는 마지막 검토의 품질 violation/undetermined를 유효한 관측으로 남기고 다음 독립 사례로 진행할 수 있게 한다. 채택·전달·같은 대화의 후속 사용은 계속 차단한다. 중간 질문/F01 인계, 누락 검사, 형식·출처·해시·전송 실패, 취소·권한 변경·보존 실패에는 적용하지 않는다. `C10/observation-policy-confirmation-v01.json:21–35`, `C10/next-evaluation-conditions-v01.md:24–32`.
- 이전 실제 시험은 21 valid / 1 invalid / 134 not_run, 102 calls, execution_completed=false다. `wholeflow-baseline-contract-actual-v03/driver-summary.json:27–51`. 기존 성공을 합치거나 종료 위치부터 이어 실행하지 않는다. `C10/next-evaluation-conditions-v01.md:7–9`.
- A안 확인은 개별 의미 승인이나 새 실행 계획을 대신하지 않는다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다. `C10/observation-policy-confirmation-v01.json:7–10,32–35`.

**현재 진입점과 필수 연결**

| 위치 | 현재 연결과 다음 작업의 의미 |
|---|---|
| `prepare-baseline-contract-wholeflow-v03.mjs:21–54` | 실제 meaning-adoption → D02/P02 checker boundary → formal-plan-09/formal-run-09 → input-v04 → 기존 source/proof → reporter 계약을 검사한다. 새 prepare도 이 검사를 유지하며 새 policy/prompt/checker 바인딩을 추가해야 한다. `:63–66`은 비동기 runtime 확인 뒤 alignment 재검사와 새 실제 폴더만 허용하는 규칙이다. |
| `prepare-baseline-contract-wholeflow-v03.mjs:73–105` | 입력 계획과 실행 권한을 분리하고 plan/permission/control/coordinates/provenance를 묶는다. 새 관측·지침 계약도 이 사슬에 들어가야 한다. 기존 실제 경로와 provenance를 덮어쓰면 안 된다. |
| `execute-baseline-contract-wholeflow-v03.mjs:6–10,18–34` | environment-v12, controller-v14, report-v09를 호출한다. 저장된 provenance를 읽고 실제 meaning-adoption을 다시 확인한 뒤 alignment와 실제 plan의 cases/schedule을 대조한다. |
| `wholeflow-controller-proposal-v14/runner.mjs:14–28,99–104` | 현재 validity는 후보·기준선 제품 accepted/aligned까지 요구하며 최초 invalid 뒤를 중단한다. 여기의 평가 측 판정을 검토 완료된 observer로 연결해야 한다. 제품 채택 reader를 완화해서 해결하면 안 된다. |
| `wholeflow-controller-proposal-v14/runner.mjs:31–58,67–89` | live formal/source/local-proof/permission/environment와 현재 제어를 검사한다. 역할별 dispatch 전에도 재검사한다. 새 관측·prompt 계약이 이 검사에서 빠지면 prepare만 통과한 이후 변경을 막지 못한다. |
| `wholeflow-controller-proposal-v14/inspection-worker.mjs:7–8,24,39`, `inspection-worker-entry.mjs:2,11` | Worker에는 고정 whitelist의 식별 자료만 전달되며 실제 runner의 inspectExecution을 호출한다. 새 참조를 args로 전달하면 whitelist도 함께 연결해야 한다. 이미 전달되는 planRef에서 읽는 설계라면 불필요한 새 옵션은 필요 없다. 완료·현재 제어·소유 Worker 종료 검사는 유지한다. |
| `wholeflow-environment-proposal-v12/environment.mjs:7,15–28` | 이전 Worker를 import한다. 새 inspector로 연결한 격리 사본이 필요하다. 사전검사 실패는 인증 접근·process spawn 이전에 일어나야 한다. |
| `wholeflow-report-proposal-v09/report.mjs:11,60–64,95–124` | 이전 validity를 재사용하고 invalid 행은 검토 비교에서 빠진다. 검토 완료된 관측 reporter에 연결하되, 새로운 품질·채택·전달·렌더링 상태를 JSON/Markdown에 같은 뜻으로 보존해야 한다. |
| `execute-baseline-contract-wholeflow-v03.mjs:60–98,123–137` | 모든 156개 행의 관측 valid와 정확한 순서·개수·원기록 결합을 요구한다. A안에서도 이 완전성 검사는 유지할 수 있다. 다만 valid를 품질 pass나 제품 채택으로 재해석하지 않도록 새 필드를 추가 대조해야 한다. |

formal gate는 현재 원 candidate snapshot과 원 proof를 다시 대조한다(`wholeflow-controller-proposal-v10/preflight.mjs:11–23`). source gate는 명시된 모든 파일의 해시를 확인하고(`:25–29`), local proof는 8개 역할 및 모든 frozen source의 실행된 검사 계획 결합을 요구한다(`:31–46`). 이 세 함수를 passed 상수나 새 작은 smoke-test로 대체하면 안 된다. 의미 채택 gate도 현재 정확한 경로·prerequisite 해시·검사 원문을 유지한다(`wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs:50–63,78–82`).

**네 프롬프트 경로: provider 복사 없이 가능한 최소 연결**

| 역할 | 현재 원 지침의 출처·호출 | 현재 원문/receipt 결합 |
|---|---|---|
| 후보 생성 `n05_generation` | `wholeflow-conversation-proposal-v08/conversations.mjs:75,80–83`가 plan의 shared-mandatory-rules, shared-output-checks, candidate-review 세 파일을 순서대로 합쳐 promptText 전달. `wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs:167–169,197`가 ModelOutput schema와 함께 호출. | workflow `:169`는 **호출자가 공급한 원 system**을 prompt-package에 저장한다. `:212–215` receipt 검사는 input/output/calls를 확인하며 원 system hash 동등 비교는 하지 않는다. |
| 후보 의미 `n05_meaning` | conversations `:76–79`; `wholeflow-n05-meaning-proposal-v04/provider.mjs:6,31–37`의 `commonInstructions`와 policySchema. 실제 문구는 `d07-meaning-policy-v05/materials.mjs:34–48`. | provider `:29` request는 policy/data/subject를 묶고 `:50–53`은 input/output/dispatch를 확인한다. system hash를 원 prompt hash와 비교하지 않는다. |
| 기준선 생성 `baseline_generation` | `wholeflow-baseline-workflow-proposal-v11/turn.mjs:17–18,131–134`; `baseline-contract-alignment-v01/instructions.mjs:6–12`가 원 baseline-prompt와 baseline-contract를 고정 hash로 읽는다. | 제품 outcome은 `turn.mjs:70–74`의 input/raw/check/transport 등을 보존한다. `wholeflow-baseline-workflow-proposal-v06/bound-transport.mjs:47–66`은 input/output/calls 결합이며 원 system hash 비교가 아니다. |
| 기준선 의미 `baseline_meaning` | `wholeflow-baseline-meaning-proposal-v07/provider.mjs:7,52–55`; `d07-meaning-policy-v05/baseline-contract.mjs:2` → `materials.mjs:50–60`의 baselineInstructions/schema. | provider reader `:18–31`은 정확한 meaningRequest, validation, bridge, wire를 대조한다. 원 system hash 비교는 없다. |

기존 132-file manifest가 명시한 `.mjs` 경로만 대상으로 prompt/instructions hash 사용을 확인했다. 네 역할 모두 `wholeflow-dispatch-connection-proposal-v01/factory.mjs:6,27–41`에서 같은 실제 transport에 도달한다. `wholeflow-dispatch-proposal-v01/n05.mjs:62–65`는 **전달받은 system + OUTPUT_SCHEMA + 고정 반환 안내**를 합친 전문을 `instructions.txt`와 `instructions_sha256`로 보존한다. 실제 app-server도 같은 instructions를 baseInstructions로 사용하고 invocation에 hash를 기록한다(`appserver.mjs:22–33,57–60,186–197`). 기존 role audit는 input/output/dispatch 결합을 확인하며 prompt 계약의 대용은 아니다(`wholeflow-conversation-audit-proposal-v03/audit.mjs:22–34`).

따라서 **고정된 역할별 transport factory wrapper가 provider 사본을 줄일 수 있는 코드 경로상 최소안이다.** 지침 추가만을 위해 conversations, 두 meaning provider, baseline turn, M07 policy0.5를 복사해야 하는 기존 hash 동등 조건은 발견하지 못했다. 실제 새 wrapper의 caller/effective 추적은 아직 구현·검증되지 않았다. 단순 지침 덧붙이기나 caller가 임의 지침을 주입하는 옵션은 불충분하며, 다음을 새 계약·검사에 포함하는 조건이다.

1. 새 `wholeflow-prompt-overlay-v01/`에 일반 설명 원문, 고정 역할별 binding JSON, wrapper/검사 모듈을 둔다. 사례 ID·기대 정답·기존 출력 없이 `C10/evidence-direction-plan-v01.md:3–13`의 설명만 한 번 적용한다. `n05_generation`, `n05_meaning`, `baseline_generation`, `baseline_meaning` 네 역할과 arm 조합을 고정한다. F01 생성·F01 의미·answer_routing은 변경하지 않는다.
2. 역할마다 원 지침 material descriptors, **original caller system hash**, 원 schema의 정확한 직렬화 hash, overlay hash, **effective system hash**, 최종 **effective full instructions hash**를 고정한다. full instructions 계산은 현재 `n05.mjs:62`의 직렬화·구분자까지 일치해야 한다. 네 전체 프롬프트가 서로 같다는 검사가 아니라 동일 보강 블록이 각 원 지침에 정확히 한 번 들어간다는 검사다.
3. wrapper는 실제 invoke 직전 caller system/schema가 고정된 원 값과 일치하는지 확인하고 effective 값을 계산한다. 계획에 묶인 고정 hash와 다르면 호출 전에 차단한다. inputBytes/input hash, schema 내용, 사건·출처, current-control callback, onEvent/signal, runner 선택, 재시도 규칙은 그대로 전달한다. 기존 factory의 live runner-injection 금지를 유지한다(`factory.mjs:11–19`).
4. 원 caller system과 effective system/full instructions를 **서로 다른 단계의 자료**로 원문·hash 보존한다. 특히 N05의 기존 prompt-package는 원 호출 요청이라는 사실을 새 trace/보고서에 명시하며 실제 전송 전문이라고 표시하지 않는다. 기존 파일을 덮어쓰거나 그 hash를 새 지침 hash로 바꾸지 않는다. 역할·호출 순번·input hash·원 transport descriptor로 둘을 연결한다.
5. 응답을 caller에 돌려주기 전에, 실제 저장된 instructions 전문·wire.instructions_sha256·원 transport/input/output 참조가 계획의 effective binding과 일치하는지 재검사한다. live에서는 연결된 원 app-server invocation/요청 지침 hash도 대조한다. 원 receipt를 새로 합성하거나 그 descriptor를 대체하지 않는다. 불일치·trace 보존 실패는 채택과 다음 독립 사례를 모두 차단하며 원응답·실패·호출 수를 보존한다.
6. 검사 결과는 controller의 슬롯 기록과 reporter가 다시 읽을 수 있는 불변 참조로 남긴다. 성공 라벨만 붙인 sidecar는 증거가 아니다. source/policy/prompt 계약의 비동기 구간 변경을 기존 dispatch/current-control 경계에서 다시 검사한다. caller의 원 schema 객체는 검사한 복사본과 실제 전달값이 달라질 수 없게 다룬다.

이 방안은 원 prompt-package와 실제 전송 전문의 **이중 계보를 명시하는 설계**다. 이후 계약이 “기존 prompt-package 자체가 반드시 최종 전송 전문이어야 한다”고 요구하면 이 최소안은 맞지 않으며 호출 지점의 새 사본이 필요하다. 현재 읽은 reader에는 그 동등 조건이 없었다. 그 경우의 대안은 conversations/두 provider/baseline turn 및 그 import 연결만 새 버전으로 복사하는 것이며, formal-plan이나 기존 plan prompt hash를 수정하는 방식은 아니다. 새 보강 문구의 실제 오류 감소 효과는 로컬 배선 검사로 입증할 수 없다.

**D10·D13·P03 checker 기대 v05의 정확한 파생**

기준은 원 v02가 아니라 **현재 v04 plan**이다. v04에는 이미 D02/P02 새 case와 P02 continuity가 들어 있다(`wholeflow-input-contract-v04/records/000002-input-contract-candidate.json:29–36,196–221`). 이 참조를 그대로 보존하고 아래 세 포인터만 각 D10/D13/P03의 새 case에서 바꾼다.

- `/provenance/original_checkpoints/0/scope`: supported → unclear.
- `/schedule/checkpoints/0/mandatory_semantics/1/description`: 초기 STATE 문자열의 scope 기대를 unclear로 정합화.
- `/mandatory_semantics/1/description`: 동일 초기 STATE의 fallback 문자열도 같은 scope 기대 사용.

기존 세 파일의 schedule STATE는 모두 `wholeflow-materials-v01/cases/{D10,D13,P03}.json:66–67`, fallback은 D10/D13 `:140–141`, P03 `:115–116`에 있다. `initial_sources`, ledger, SOURCE 항목, 실제 답변·사건, 후속 checkpoint, 나머지 모든 필드는 유지한다. 전체 객체를 정확한 허용 delta로 비교하는 `wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs:15–34` 패턴을 재사용하되 D02/P02 전용 gate를 고치지 않는다.

새 checker gate는 기존 `inspectCheckerAlignment()`를 그대로 통과시킨 뒤 v04→v05의 세 case 참조와 P03 continuity만 허용한다. 기존 gate의 `:64,88–96`은 D02/P02에 고정되어 있으므로 metadata hash만 바꿔 v05를 받게 해서는 안 된다. summary 역시 v04의 D02/P02 파생 기록을 삭제하지 말고 원 v04 summary/plan descriptor를 연결한 새 파생으로 남긴다. checker 자료는 model payload가 아니다.

기존 `inspectPlan`은 알려진 schedule/case/permission 관련 필드를 검사하지만 새 observation-policy나 prompt 계약의 내용을 검사하지 않는다(`preflight.mjs:48–57`). 새 descriptor 필드를 plan에 넣는 것만으로 적용 검사가 생기지 않는다. 새 inspectExecution/prepare/execute가 해당 계약을 명시적으로 검증해야 하며, 그 새 plan의 실제 preflight 수용 여부는 이번 감사에서 실행 확인하지 않았다.

P03 원 확인은 **base_case=D10**, 원 case hash `60d4fa680b8733c2be5d4f55413fae30cf421f945f0d03f8a9a5eda36e60e195`, scope=expression_equivalence다(`ai-review-runs/m1-completion-v01/records/r02-equivalence-confirmation-v01/P03.json:3–22`). 새 `P03-confirmation-continuity.json`은 이 원 확인·원 case·새 case·정확한 허용 delta를 연결하고 quote/source/승인 범위를 보존해야 한다. P02용 validator의 `approved_case_ids=['P02']`, `base_case='D02'`를 그대로 쓰면 안 된다(`alignment-boundary.mjs:37–50`). 원 네 확인 참조와 기존 P02 continuity 모두 보존하고, P03 새 사용자 확인이나 출력 승인을 만들지 않는다. 실제 `inspectPlan`의 case hash·확인 원문·고정 순서 검사를 통과해야 한다(`preflight.mjs:48–56`).

**최소 새 파일 묶음 — 이름은 제안이며 감사 시점에 모두 없음을 확인**

| 새 경로 | 필요한 내용 |
|---|---|
| `wholeflow-prompt-overlay-v01/` | 위 일반 원문·고정 binding JSON·factory wrapper/receipt 검사. 기존 네 caller/provider와 M07 policy 파일은 재사용. |
| `wholeflow-scope-expectation-alignment-v01/` | 세 case 사본, P03 continuity, 정확한 metadata와 새 checker boundary, 변경 목록·원본 보존·focused tests. |
| `wholeflow-input-contract-v05/` | v04에서 제한적으로 파생한 plan/summary/validation. 26종·156개 순서·D02/P02·네 표현 확인 범위를 유지. |
| `wholeflow-observation-wiring-v01/` | 검토 완료된 observation runner/worker/report의 **연결 변경이 필요한 파일만** 사본으로 고정하고, environment-v12의 inspector import를 새 사본에 연결. runner는 위 고정 factory를 사용하고 reporter는 prompt trace를 재검사. 진행 중인 observer 파일을 동시에 수정하지 않음. |
| `prepare-observation-wholeflow-v01.mjs`, `execute-observation-wholeflow-v01.mjs` | v03 진입점을 새 policy/prompt/checker/runtime/report/source/proof에 연결한 불변 새 실행 경로. 새 concrete 실행 계획 전에는 실제 호출하지 않음. |
| `wholeflow-observation-integration-v01/`, `wholeflow-observation-entrypoint-v01/` | 정확한 production/test map, dependency 수집·고정 계획·보존 목록과 새 진입점 sealed harness. |
| `wholeflow-observation-source-v01/`, `wholeflow-observation-proof-v01/` | 새 실제 import/material closure와 새 실행된 검사에 결합한 proof. 변경 없는 옛 증거는 역사적 재사용임을 명시. |

`wholeflow-observation-actual-v01/`도 없음을 확인했다. 이 경로는 향후 실제 실행 위치의 후보일 뿐 지금 만들거나 실행할 대상이 아니다. 새 이름의 부재는 작성 직전 다시 확인하고 exclusive create를 유지해야 한다.

현재 dependency 수집기의 `ENTRYPOINTS`는 예전 provider/workflow/conversation/controller/environment/report 버전을 고정한다(`wholeflow-baseline-contract-integration-v01/dependencies.py:8–20`). literal import만으로는 planDirectory 동적 읽기를 다 찾지 못하므로 현재도 네 plan material과 F01 rules를 별도 등록한다(`:55–86`). 새 수집기는 reviewed observer, 실제 wrapper/receipt checker, 고정 overlay/material, 실제 inspector/environment/report 연결을 포함해야 한다. 검사 기대·과거 출력·승인 정답을 모델 입력에 넣는 방식으로 closure 문제를 해결하지 않는다.

기존 source는 132 files(`wholeflow-baseline-contract-proof-v01/summary.json:13–22`), 기존 통합 기록은 89 executed tests(`wholeflow-baseline-contract-integration-v01/result.json:323`)다. 둘 다 **과거 증거**다. 원 formal core proof 역시 새 policy adapter를 인증하지 않는다고 범위를 제한한다(`wholeflow-baseline-contract-proof-v01/formal-core-reuse.json:26–27`). 새 파일을 옛 실행 proof의 covered_sources에 뒤늦게 추가해서는 안 된다. `prepare-version.py`는 예전 import 이름과 실제 폴더를 생성하는 script이므로 그대로 재실행할 수 없다(`wholeflow-baseline-contract-integration-v01/prepare-version.py:17–42,98–123`).

**재사용할 테스트 소스와 실제 실행 전에 새로 필요한 증거**

| 읽은 기존 소스 | 다음 로컬 검사의 재사용 범위 |
|---|---|
| `wholeflow-baseline-contract-integration-v01/tests/{baseline,conversations,controller,inspection,environment,integration}.test.mjs` | 제품 위반/undetermined 채택 차단(baseline `:94–119`, conversations `:42`), 중간 질문/ledger/routing 차단(conversations `:27–39`), 권한·source·formal·8-role proof(controller `:45–78`), Worker 취소·변경 재검사(inspection `:23–55`), auth 전 거절(environment `:10–27`). 새 observation-valid 기대와 기존 product-block 기대를 분리하여 맞춰야 함. |
| `wholeflow-baseline-contract-integration-v01/contract-flow.test.mjs:42–78,81–126` | 실제 bound factory의 지침·schema·입력 캡처와 material 누락/변조 차단. 기존 “candidate instructions 전체가 byte-identical” 기대는 새 네 역할의 original/effective 이중 계보 및 보강 블록 일치 검사로 바꾸고, 비대상 역할·입력 동일성은 유지. |
| `wholeflow-dispatch-coupling-proposal-v06/coupling.test.mjs:35–72` | 실제 factory의 candidate 7-role/baseline 5-role 연결, receipt/accounting, late pause. 새 wrapper를 통해 실제 capture 경계를 검사하는 데 적합. |
| `wholeflow-n05-policy-runtime-local-v03/semantic-boundary.test.mjs:49–84` | policy0.5 model-view/출처·원문·raw/receipt binding 변조와 oracle 유입 차단. 원 validation 정책은 변경 없이 유지하고 새 wrapper가 이를 훼손하지 않는지 연결 검사. |
| `wholeflow-d02-expectation-alignment-v02/{alignment,criteria-prose,expectation-regression}.test.mjs` | whole-object 허용 delta, scheduled/fallback 실제 comparator, 원 확인 연속성, 26/156/order, 이전 mismatch 보존. D10/D13/P03로 제한적으로 확장. 다른 case의 원출력을 fixture로 쓰면 실제 그 case의 관측/의미 승인으로 주장하지 않음. |
| `wholeflow-baseline-contract-entrypoint-v03/{prepare-harness,driver-harness,adoption-harness,driver.test}.mjs` | 정확한 wrapper source를 VM에서 실행하는 sealed harness. prepare의 진짜 checker/inspectPlan과 가상 runtime을 분리(`prepare-harness.mjs:85–112`), 156 결과/누락/중복/저장불일치·adoption·late alignment drift(`driver.test.mjs:25–144`). 새 import allowlist와 policy/prompt/새 checker 참조에 재결합. 원 소스 문자열을 고쳐 실행하는 우회는 사용하지 않음. |

필수 fresh 범위는 다음과 같다. 기존 통과 수를 복사하거나 진행 중인 observer 단위 테스트만으로 통합 완료라고 하면 안 된다.

1. **네 역할 실제 전달**: 동일 일반 블록의 정확히 한 번 전달, 역할별 original/effective/full hash, 원 schema·input 보존, F01/routing 불변, 실제 saved instructions와 원 receipt 일치. wrong role/original/schema, overlay 누락·중복·변조, 계획 참조 불일치, 비동기 중 material 변경, 사후 trace/receipt 변조를 fail-closed로 검사.
2. **관측·제품 경계의 결합**: 두 arm의 final aligned/violation/undetermined를 새 runner→report→driver에서 비교. 후자의 제품 채택·전달·후속 입력은 차단한 채 다음 독립 사례만 진행. 중간 질문/F01 인계·남은 사건·missing checks·format/source/hash/transport·현재 cancel/revocation은 여전히 중단. 새 prompt 검사 실패도 관측 예외로 통과시키지 않음.
3. **checker 파생**: 정확히 세 case의 세 포인터만 변경, D02/P02 참조·continuity 불변, P03 원 확인 연속성, 실제 comparator의 scheduled/fallback STATE 일치, 그 외 case·입력·ledger·사건·26/156/order 불변. v04의 역사적 mismatch는 그대로 보존.
4. **sealed prepare/execute와 현재 제어**: 실제 새 source bytes를 사용해 모든 policy/prompt/checker/adoption 참조의 누락·변조·잘못된 scope·비동기 이후 drift를 auth/probe/model 전에 차단. live에 가상 proof/runner를 넣을 수 없음. old actual 폴더 재사용, 준비 전 취소, prepare 이후 권한·계획 변경도 차단.
5. **완전한 보고**: JSON/Markdown의 observation/quality/adoption/delivery/rendering 동일 의미, 156 위치·52 repeat groups·R02/R03 분모와 비교 불가 사유, undetermined/missing을 pass나 오류0으로 바꾸지 않음. criterion violation 행 수와 원인별 수정 필요 수의 의미를 구분. 종료 summary가 관측 완전성과 제품 품질을 혼동하지 않음.
6. **새 증거 고정**: 테스트 이름·개수·실행 위치·source snapshot을 실행 전에 고정하고 원 stdout/stderr/exit·실패·보존 결과를 새 경로에 남김. 모든 변경 source와 역할의 fresh 계획 결합을 확인. 기존 형식의 고정 TAP·정상 종료·skip/todo/cancelled 없음·자동 재시도 없음은 `wholeflow-baseline-contract-integration-v01/run-local-checks.py:15–26,44–92`를 참고하되 예전 55라는 개수는 새 suite에 맞춘 근거로 바꿔야 함.

변하지 않은 formal core, dispatch 등은 원 해시·실행 범위가 정확히 유지되는 부분만 역사적 증거로 재사용할 수 있다. 새 연결 경계를 검사하지 않은 옛 통과를 fresh로 세지 않는다. 최종 사양 검토 후 품질 검토, 새 로컬 증거와 preflight 연결이 갖춰진 다음에만 정확한 파일 hash·실행 위치를 별도 계획에 고정한다(`C10/next-evaluation-conditions-v01.md:3,11–18`). 이 감사는 닫힌156 재실행이나 새 모델 호출을 제안하지 않는다.

**남은 차단 사항과 선택적 작업**

- 관측 구현의 최종 API·파일명·schema·policy-ref 위치·검토 결과는 이번 감사에서 확인하지 않았다. 검토 완료본을 받아 위 binding 방법을 확정해야 한다. 미완성본을 이 감사의 승인으로 채택하면 안 된다.
- 새 prompt contract/receipt checker, checker v05, fresh source/local-proof와 wrapper 검사는 아직 없다. 기존 132/89·42 proof는 이를 충족하지 않는다. exact effective instructions hash도 아직 만들거나 검증하지 않았다.
- mandatory는 위 연결·불변성·로컬 검증이다. provider 전면 복사, M07 정책 변경, formal-plan 재작성, 전체 아키텍처 개편, 과거 기록 디렉터리 재탐색·일괄 재검사는 필요하지 않다. 레거시 테스트 제목·문서 정리는 기능·증거 정확성에 영향을 주는 항목만 별도 선택 작업으로 다룬다.

**이 감사에서 직접 읽고 계산한 주요 SHA-256**

| 자료 | SHA-256 |
|---|---|
| C10 observation-policy-confirmation-v01.json | `42e782b067bc1f90294b62253d46e60e786e7cc579845637338a1d6c84611ab8` |
| prepare-baseline-contract-wholeflow-v03.mjs | `7b081df42b0430860b9218ae74401ecb3f23b50c36ab1d3c7628d6d49bbd4caa` |
| execute-baseline-contract-wholeflow-v03.mjs | `b6eef73ce4b7e42737a7e74c13b81326aba709f8a3ba6383dc5b30bf71e86099` |
| wholeflow-input-contract-v04/records/000002-input-contract-candidate.json | `2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9` |
| wholeflow-baseline-contract-source-v01/manifest.json | `ee9c90fbe87b7b0782296e36bd506468ac8ff4d7b3e062265c7e54591783cc4e` |
| wholeflow-baseline-contract-proof-v01/summary.json | `1f81c8e2eb1429ce5bde9c9c2bdd698cc5dc05946319e07702a9b40b09914dff` |
| wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs | `1764811301126cd87a218faaba54bff295a07cfe19d5791df8a8f49288c1b1a8` |
| d07-meaning-policy-v05/policy.mjs | `65c2a130751a2dfaeb23d7cc97ed930e0f9b69d4916ca9651a8d0ef405a1537f` |
| d07-meaning-policy-v05/materials.mjs | `824ce698a493ca8da9af5520cc4d6d8c1feeb30a51a0ec4e38a04519b07dbd1a` |
| wholeflow-baseline-contract-actual-v03/driver-summary.json | `76c844bca78a0f520502230733dd49a9ecbeb39ad61b3029f17103a99150c3bc` |

원 전체 파일 집합을 다시 해시하거나 실행 검증한 결과는 아니다. 해시는 위 특정 파일의 이번 읽기 기준 식별값이다.
