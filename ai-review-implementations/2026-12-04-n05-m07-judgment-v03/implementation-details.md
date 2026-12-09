# M07 0.3 구현 상세

이 적용은 `candidate/v03`와 `plan-v03`에 추가했다. 기존 `candidate/src`, `candidate/evaluation`, 기존 0.2 스키마·프롬프트·검사, `plan`, `legacy`, `comparison-plan`, `reference`는 수정하지 않았다. 원본에 대한 새로운 의미 모델 평가·생성·환경 관측은 0회다.

## 구현과 적용 범위

| 파일 | 역할 |
|---|---|
| `candidate/v03/contracts.mjs` | 프로토콜 상수, 코드에 고정한 pins 해시, 실제 프롬프트·스키마 읽기, 엄격한 문자열 포인터 처리 |
| `candidate/v03/approval.mjs` | 현재 승인 4개 근거 파일과 원문·출력 해시를 연결한 실행 측 제한 결정. case label을 권한으로 쓰지 않음 |
| `candidate/v03/validator.mjs` | 첫 행동·필수 방법·제안 명확성·비교 의도·미실행·목적·미확정을 나눠 구조·관계 검사 |
| `candidate/v03/workflow.mjs` | 로컬 가상 답변 → 바이트 보존 → 기존 출력 검사 → 0.3 검사 → 재검사 → 기록·보고서 |
| `candidate/v03/cli.mjs` | 실행 가능한 로컬 전용 명령. 라이브 transport·환경 probe 연결 없음 |
| `candidate/v03/pins.json` | 현재 승인 근거와 실제 0.3 프롬프트·스키마의 파일·길이·SHA-256 |
| `candidate/test/m07-v03.test.mjs`, `m07-v03-fixtures.mjs` | 새 행동·경계·위조·실패 보존·F01 호환·CLI 검사와 작성된 로컬 맥락 |
| `plan-v03/prompts/*` | 생성/검토 안내, 의미 프롬프트, rubric, 독립 0.3 출력 스키마 |
| `plan-v03/cases/*`, `oracles/*`, `samples/*` | 새 F01 fixture와 계보, D11 개발 기대, 가상 답변 6개 및 원문·출력 연결 |

`strictParse`, `shapeErrors`, `readArtifact`, `readPath`, `ArtifactStore`, `validateReview`는 기존 도구를 그대로 재사용했다. JSON parser나 전체 스키마 엔진을 다시 만들지 않았다. 새 스키마는 0.3 판단 객체의 닫힌 필드만 정의한다. 프롬프트·스키마가 pins와 다르거나 0.3 마커가 없으면 실패한다.

정상 인계는 request·raw·validation을 다시 읽어 현재 검사를 재실행하고 검증 기록 전체를 재계산 값과 비교한다. 검사 결과가 `passed`라는 자체 주장만으로 보고서를 발급하지 않는다. 보고서 작성 직전에도 다시 검사한다. 임의로 만든 승인 필드, 확인 대상 해시 변경, 원문/출력 객체와 실제 바이트의 불일치, 존재하지 않는 인용 위치나 다른 문구, 원래 출력의 입력 해시와 새 입력의 불일치는 거부한다.

알려진 B의 원문·출력 조합에는 승인된 제약을 기본 적용한다. 승인 옵션을 생략하거나 null로 지정해도 R3-B의 `undetermined`를 없앨 수 없다. `inspectHandoff`도 독립적으로 이 기본값을 강제한다. 명시된 잘못된 바인딩은 무승인 정상 경로로 낮추지 않고 실패한다. C·다른 바이트의 대상은 제한 승인 없이 처리될 수 있지만 `user_final`, 전체 `m07_user_final`, 다른 검사 상태는 항상 `not_run`이다.

`first_action.acceptability`와 `provisional_summary`는 첫 행동에 대한 가상 잠정 판단이다. 전체 M07 사용자 승인이나 원판정 대체값을 발급하지 않는다. R3-B의 준비 적합성·의도 인정·명확성 미확정이 원바이트 → 검사 기록 → 기록/JSON 보고서 → Markdown 보고서에 함께 남는다. 모든 미확정 차원을 summary의 명시 목록에도 남긴다.

## F01 변경과 검증의 정확한 뜻

새 F01 fixture의 `input`은 이전 fixture와 동일하다. `output.unknowns[0]`의 `resolution.detail`과 `impact`만 새 사본에서 수정했다. 원래 unknown 객체 전체와 이전 파일 해시·길이는 `lineage`에 보존했고, 별도 `purpose_separation`으로 동일성과 변환 정확성을 나눴다. N001 상태는 `open`, 현재 차단 여부는 `blocking:false`를 그대로 유지했다. 미래 병합·삭제에는 별도 재판단이 필요하다.

기존 `validateModelOutput`의 구조·관계 검사를 새 fixture에 실행했다. 테스트 입력의 실행 문맥은 명시적인 **가상** `state:{revision:0}`과 `runtimeSnapshot:{runtime:fixture.input.runtime, mandatory_limits:false, record_ref:'local-authored-fixture-runtime-not-live'}`다. 이것은 실제 runtime 관측·F01 모델 생성·운영 인계 채택 검증이 아니다. 처음에는 이 가상 문맥을 누락하여 V04/V12가 unavailable이었고, 그 실패를 보존한 뒤 테스트 설정을 올바르게 고쳤다. 제품 검증기나 runtime guard는 변경하지 않았다.

이 새 fixture에서 실제 N05 ModelInput을 생성하지 않았으며, 6개 보존 출력은 각 원래 입력에 계속 묶여 있다. 새 입력에 옛 출력을 붙이는 대비 검사는 입력 해시 불일치로 실패한다.

## 검토 수정 전 확인 기록

작업 위치는 적용본 루트이며 기본 명령은 다음과 같다.

```powershell
node candidate/scripts/run-tests.mjs <기록-태그> candidate/test/m07-v03.test.mjs
node candidate/scripts/run-tests.mjs v03-full-regression
```

| 기록 | 결과 | 해석 |
|---|---:|---|
| `records/test-runs/v03-red-1796364170425-acfa4189.json` | 74/74 실패 | 제품 파일 작성 전, 연결된 0.3 workflow가 없다는 명시 assertion 실패 |
| `records/test-runs/v03-first-implementation-1796364579858-bbb70e9e.json` | 74 통과, 1 실패 | 새 F01 테스트에 가상 state/runtime 문맥이 누락됨 |
| `records/test-runs/v03-default-approval-red-1796364625167-6061f72a.json` | 75 통과, 2 실패 | 승인 바인딩 생략/null 회피 문제를 재현 |
| `records/test-runs/v03-green-1796364646304-7dec7b91.json` | 77/77 통과 | 기본 승인 강제 후 통과 |
| `records/test-runs/v03-remaining-boundaries-red-1796364776190-006173e8.json` | 78 통과, 3 실패 | 불명확한 필수 대상, 비교 의도 미확정 목록, descriptor 추가 필드 경계를 재현 |
| `records/test-runs/v03-green-final-1796364817115-da9d6186.json` | 81/81 통과 | 최종 대상 검사 |

`records/v03-demo/000001-demo-results.json`에는 작성된 D11 답변 6개의 연결 검사 통과와 잘못된 JSON의 failed, 검사기 미제공의 unavailable이 함께 보존되어 있다. 두 실패 경로 모두 raw bytes가 남고 정상 기록·보고서는 없다. 이것은 6건의 모델 재평가가 아니다.

검토 수정 전 전체 회귀는 `records/test-runs/v03-full-regression-1796364944321-527118fe.json`에 보존했다. **773개 중 772개 통과, 1개 실패**였으며 기존 692개 중 691개 통과와 당시 새 81개 전부 통과를 합한 결과다. 유일한 실패는 기준 실행과 같은 `p3c-environment.test.mjs`의 `valid bounded environment evidence passes all separate gates without declaring inference verified`다. 오래된 `INSTALLED_RUNTIME` 실행 파일 경로의 ENOENT 원인은 `records/baseline-environment-diagnosis.json`에 기록되어 있다. 이를 숨기거나 전체 통과로 표시하지 않았다. 전체 회귀는 로컬 가상/제어 테스트이며 새 실제 모델 평가가 아니다.

## 명시 필드 모순에 대한 검토 수정

독립 검토에서 C의 작성된 가상 답변이 `mandatory_method.status=optional`, 첫 행동 `aligned`이면서 `mandatory_method` 미확정 행을 `blocking:true`로 선언해도 정상 보고서로 통과하는 문제를 확인했다. 기존 검사는 미확정 상태에 필요한 행을 요구했지만, 반대로 확정된 상태와 모순되는 미확정 행은 막지 못했다. 재현 원바이트·이전 통과 기록은 `records/spec-review-evidence-1796365177109/`에 그대로 보존했다.

`validator.mjs`에 양방향 관계 검사를 추가했다. 필수 방법·명확한 미래 제안·비교 의도·실물 동일성·원문 근거 충돌에서 미확정 행의 존재 여부는 해당 선언 상태와 일치해야 한다. 비적용인 recheck 차원에 남은 행도 거부한다. 실제 미해결 충돌은 `source_conflict` 행과 `conflict` 상태를 유지한다. 원문에서 실제 의미를 추론하는 검사로 확장하지 않았다.

R3-B의 경우 명확성은 `undetermined`, 해당 미확정은 `blocking:false`로 계속 허용된다. 비차단 보조 미확정이 적절한 첫 준비 행동을 실패로 만들지 않는다. 필수 방법이 실제 `undetermined/conflict`인 경우에는 기존처럼 차단 미확정과 잠정 판단 유보가 필요하다.

| 검토 수정 기록 | 결과 |
|---|---:|
| `records/test-runs/v03-review-fix-red-1796365375849-3884c382.json` | 81 통과, 새 회귀 9개 실패 |
| `records/test-runs/v03-review-fix-green-1796365404738-61efd6df.json` | **90/90 통과** |
| `records/test-runs/v03-review-fix-full-regression-1796365464500-59ddfe01.json` | **782개 중 781개 통과, 기존 환경 검사 1개 실패** |

이 검토 수정의 원본 보존·코드 해시·검사 연결은 `records/implementation-local-verification-review-fix.json`에 별도로 저장했다. 이전 verification JSON, 이전 demo, 이전 보고서는 수정하지 않았다. 이 문서와 `plan-v03/README.md`의 수정 전 사본은 `records/pre-review-fix/`에 있다.

새 `records/v03-demo-review-fix/000001-demo-results.json`은 이전에 작성된 동일 답변 6개를 그대로 읽어 모두 통과했음을 기록한다. 잘못된 JSON은 failed, 검사기 미제공은 unavailable로 유지되며, 검토자의 모순된 C 답변은 failed가 되어 정상 보고서가 발급되지 않았다. 모든 경로에서 기존 원바이트가 유지되고 실제 모델 호출은 0회다.

## 소비 프롬프트와 rubric의 최종 정합성

검토 수정의 양방향 관계를 실제로 읽는 `meaning-comparison.txt`와 `meaning-rubric.txt`에도 다섯 차원 모두 명시했다. `mandatory_method`, `explicit_future_comparison_proposal`, `future_comparison_intent`, `physical_identity`, `source_conflict` 행이 존재해야 할 조건과 없어야 할 조건, 각각의 상태를 함께 설명한다. 특히 `source_conflict`는 실제 `boundary.unresolved_conflicts=true`일 때만 `status=conflict` 행을 요구한다.

제안 명확성 미확정의 차단 여부는 optional이면 false, required이면 true, 필수성 자체가 undetermined/conflict이면 null로 설명한다. R3-B의 비차단 보조 미확정과 세 결정의 제한 승인 범위는 유지했다. 검증기 동작·스키마·테스트를 추가 변경하지 않았으며, 두 프롬프트 파일과 pins 및 `contracts.mjs`의 pins 해시 상수만 갱신했다.

수정 전 프롬프트·rubric·pins·contracts 및 불변 확인용 검증기·스키마·문서 8개는 `records/pre-prompt-alignment/`에 원바이트로 보존했다. 이전 review-fix 검증·demo 기록도 그대로 남겼다.

- `records/test-runs/v03-prompt-alignment-targeted-1796365778882-7a7b49e0.json`: 기존 새 검사 **90/90 통과**.
- `records/test-runs/v03-prompt-alignment-full-1796365850601-04010a7e.json`: **782개 중 781개 통과, 동일한 기준 환경 실패 1개**.
- `records/v03-demo-prompt-alignment/000001-demo-results.json`: 보존된 동일 원답변으로 새 프롬프트 바이트를 연결한 fresh 요청 9개. D11 6개 통과, 잘못된 JSON/모순된 C 답변 실패, 검사 미제공 unavailable.
- `records/implementation-local-verification-prompt-alignment.json`: 최신 코드·검사 해시, 321개 원본 사본 보존, 검증기·스키마·승인 범위 불변 확인.

프롬프트 전달 지침을 일치시킨 로컬 검사이며 실제 모델 호출은 여전히 0회다.

## 실패 기록 저장 장애의 반환 보완

독립 품질 검토에서 validation 저장이 실패한 뒤 failure 기록 저장도 같은 장애로 실패하면 두 번째 예외가 로컬 호출 밖으로 나가, 이미 저장된 raw/request 참조와 최초 원인이 반환되지 않는 문제를 재현했다. 원래 검토 증거는 `records/quality-review-evidence-20261204-quality01/`에 보존했다.

`workflow.mjs`의 실패 기록 append만 중첩 오류 처리로 감쌌다. 최초 `status`와 `errors`, 이미 저장된 참조는 유지하고 `failure:null`, `failure_persistence_error:{status:'unavailable',message:...}`를 반환한다. 정상 결과에서 이 추가 필드는 null이다. 최초 실패가 invalid JSON이면 failed, 저장 불가이면 unavailable로 그대로 남으며 채택·보고서·재시도를 만들지 않는다. 의미 판단·사용자 승인·프롬프트·스키마·runtime guard는 수정하지 않았다.

프로세스 안의 `fs.writeFileSync`에만 일시적인 ENOSPC 오류를 주입한 두 회귀 검사를 추가했다. 디스크·ACL·운영 runtime은 바꾸지 않았고 매 검사 후 함수 참조를 복원했다. 하나는 validation과 failure 저장 모두 실패하는 경우, 다른 하나는 잘못된 JSON의 failure 저장이 실패해도 최초 failed가 보존되는 경우다.

- RED: `records/test-runs/v03-storage-fix-red-1796366536913-920680d0.json`, 기존 90개 통과·새 2개 실패.
- GREEN: `records/test-runs/v03-storage-fix-green-1796366556815-e713fa3c.json`, **92/92 통과**.
- 전체: `records/test-runs/v03-storage-fix-full-1796366613830-f9b039ba.json`, **784개 중 783개 통과·동일한 기준 환경 실패 1개**.
- 최신 검증·demo: `records/implementation-local-verification-storage-fix.json`, `records/v03-demo-storage-fix/000001-demo-results.json`.

수정 전 workflow·테스트·문서는 `records/pre-storage-fix/`에 보존했고 이전 검사·demo·검토 증거는 변경하지 않았다. 새 demo는 이전 9개 경로를 유지하고 저장 장애 2개를 추가했다. 각 장애 반환의 raw/request 참조를 실제 다시 읽어 확인했으며 실제 모델 호출은 0회다.

## 남은 범위

- 기존 live 의미 비교/생성 controller, transport, 전체 72개 실행 및 12개 제어 runner는 0.2 그대로다. 새 로컬 경로를 실제 controller에 연결하고 해당 버전·프롬프트·스키마·기록 채택 경계를 시험하는 작업은 남아 있다.
- 생성/검토 프롬프트는 읽은 바이트와 버전이 로컬 요청에 연결되지만 새 모델에 전송하지 않았다. 이 안내를 사용한 실제 생성 품질은 검증하지 않았다.
- D03/04/05/06/07/08/09/12 검사는 해당 경계에 대응하는 작성된 가상 구조다. 원본 사례의 보존 출력을 새 모델로 의미 회귀 평가한 결과가 아니다.
- 일반 자연어의 의미 적합성·필수성·의도·범위는 구문 검사로 증명하지 않는다. 실제 인용 문구가 존재하는지와 선언된 관계를 검사하며, 고정 B의 승인된 쟁점만 외부 승인 근거의 정확한 해시로 강제한다.
- `validateAssessment` 단독은 구조·관계 진단 인터페이스다. 미승인 진단 결과를 보고서 채택 완료로 사용해서는 안 되며, 정상 발급은 자동 승인 적용과 완전한 바이트/검사 인계를 포함하는 `runLocalV03`/`inspectHandoff`를 사용한다.
- 모든 새 실행의 실제 모델 호출은 0이고, 전체 사용자 의미 승인은 not_run이다. 기존 OLD/NEW 점수를 새 정확도나 개선율로 재계산하지 않았다.
