# M1 전체 흐름 의미 경계 통합 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. 이번 계획의 실행 방식은 순차 구현·검토다. 이 문서는 새 에이전트 생성·Git 작업·게시 권한을 만들지 않는다.

**Goal:** 확인된 U01–U05·AC08과 AC07 조건부 검토 요구 보존을 새 F01→N05 후보/기준선 적용본에 연결하고, 원본·실패·승인 범위를 보존한 새 156개 평가 준비까지 만든다.

**Architecture:** 기존 제품 출력·의미 출력 필드와 enum, F01 requirement_stage, 원자료·답변 원장·156개 순서를 유지한다. 새 패키지는 공통 정책을 한 번 정의하고 F01 추가 지침 경로와 N05/기준선 prompt-overlay 경로에서 렌더링하며, 요청·전송·저장 후 재관측이 같은 지문을 검사한다. 역사 기대 대조와 새 적용 기대 대조는 검사 측에서 분리하고, C40의 순수 제어 복원 보호 함수를 새 156개 전용 래퍼에서 사용한다.

**Tech Stack:** 기존 Node.js ESM, node:assert/strict·node:test, JSON/Markdown, 기존 파일 지문·ArtifactStore·Codex 전송/현재 제어 검사. 새 외부 의존성·설치·범용 자연어 판별기를 추가하지 않는다.

---

## 0. 상태·권한·보존 경계

- 이 문서는 **구현 전 계획**이다. 작성 중 제품 코드·시험·모델·프로브를 실행하지 않았다.
- 작성 허용 경로는 `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/`의 새 계획 MD/구조 대조 JSON뿐이다.
- C39 실제 57개 실행, C40 코드/검사·검토 자료, Nv03, 기존 156개 실행·실패·원판정·기대표는 불변이다. 현재 57개 checker-expectations와 실제 반복 응답은 이 계획 작성에 사용하지 않았다.
- 사용자 한정 확인의 현재 근거는 C39 `user-confirmations-v01.json`이다. 5건의 한정 확인과 미래 일반 기준 1건을 전체 출력·다른 반복·새 출력 승인으로 확대하지 않는다. C25/C36/C37의 옛 “대기” 문구는 당시 상태로 보존한다.
- AC01–AC08은 `ai-review-planning/2026-11-26-quality-plan-v04/README.md:308`의 기준을 그대로 적용한다. 새 허용률, 실패 제외 규칙, 평가 범위 축소를 만들지 않는다.
- `R3_B=undetermined`, 전체 `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다.
- M1 완료까지 진행하라는 기존 요청은 유효하다. 이 계획의 작성이나 로컬 준비 성공 자체를 실행 권한 파일·환경 증거로 대체하지 않는다. 새 실행 결합은 실제 요청 원문을 근거로 별도 기록하며, 지금은 권한·프로브를 만들지 않는다.
- 구현 단계에서도 사용자가 이미 승인한 작업을 다시 묻는 절차를 추가하지 않는다. 실제로 미결정인 정책 선택만 선택지·권고·영향을 구분해 보고한다.

## 1. 이번 계획에서 정하는 설계 선택

### 1.1 출력 형식은 유지하고 공개 근거 설명을 보강한다

새 제품 필드·의미 출력 필드·enum·supports 예외를 도입하지 않는다. F01은 기존 summary의 text/basis/critical/refs, N05·기준선은 claim/reasoning/limitations/source refs를 사용한다. 실행 기록·정책/기대 결합 문서에는 별도 버전을 사용하되 모델의 출력 계약으로 보내지 않는다.

`supports`는 실제 claim 전체 또는 명시한 일부/전제를 뒷받침하는 출처다. `reasoning`에서 그 범위를 짧게 설명하고, 조건부 추론과 아직 확인되지 않은 조건은 `limitations`에 구별한다. 범위 인용이 추론 결론 전체를 입증했다고 표현하지 않는다. 원문이 claim의 어느 부분도 지지하지 않으면 다음을 모두 금지한다.

- 무관한 범위 문장을 끼워 supports 개수만 맞추기
- supports를 비워 기존 검사를 우회하기
- 실제 추론을 proposal로 이름만 바꾸기
- 원문에 없는 근거·실제 처리 방식·실제 오류를 만들기

이때 생성자는 제공 자료로 뒷받침할 수 있는 분석 범위를 사용하고, 근거가 없는 부분은 한계로 남긴다. 원래 inference의 진위가 틀렸다고 확정하는 것이 아니다. 자료 없는 독립 논리 추론을 별도 구조로 반드시 표현해야 한다는 요구가 나중에 생기면 계약 확장 문제로 별도 검토한다.

### 1.2 단계와 보류 이유

- `classification.stage`: 명시된 최소 입력→처리 행동→출력 관계를 본다. 장소·보호·출력 범위만으로 처리 행동을 만들어내지 않는다. 정확한 도구명·완성 알고리즘·구현 요청은 필수 조건이 아니다.
- `F01 requirement_stage=current_result/later_review`와 그 C03/C04 연결은 변경하지 않는다.
- P03형 `no_information_gain`: 필수 선택의 해소 시도가 이미 실패했고 현재 다른 설명/도움으로도 선택을 진행할 수 없다는 근거가 있을 때 적용한다. 단순히 답을 모르는 경우 전부에 적용하지 않는다. 현재 실제 제어·예산·권한·입력 제한의 우선순위는 그대로다.
- 한정 확인은 P03 R1 해당 reason_code의 적절성이다. 새 동일 원자료에 적용할 일반 경계와 새 출력의 개별 대조를 별도로 남긴다.

### 1.3 D16과 조건부 검토 요청

- D16: 정의된 규칙을 가상 입력에 적용해 기대 표시/유보를 대조하는 것은 출력 대응 대조와 관련될 수 있다. 관련성, 현재 첫 행동의 필수성, 향후 활용 의도, 직접 대조 제안 명확성은 독립적으로 판단한다.
- D16 R2 평가자 세 필드의 한정 확인을 새 D16 생성물 전부에 복사하지 않는다. 새 첫 행동이 실제로 무엇인지 먼저 본다. optional/not_recognized/not_explicit을 보고서 생성 필드나 M07 전체 승인으로 바꾸지 않는다.
- AC07: “직접 작성한 경우도 따로 검토”는 작성 사실을 확정하지 않으면서도 **그 가정 아래 검토하라는 명시 범위**로 보존한다. “검토할 수 있음”이라는 선택 가능성으로 약화하지 않는다. 조건부 사실과 요청의 강도를 별도로 읽는다.
- 직접 조건부 검토 요청 자체는 실제 사용자 발언에 근거한 user_explicit으로 표현할 수 있다. 가정의 사실 여부까지 user_confirmed로 올리지 않는다. critical 여부는 기존 “현재 검토 방향에 영향을 주는가” 정의를 따른다.
- 명시한 부정·금지 조건도 별도로 보존한다. 예를 들어 “작성자 미확인”이라는 사실 상태를 보존하는 것과 “출처를 새로 추정하지 말라”는 요청을 보존하는 것은 다른 검사다. 로컬 처리·원문 보존만 남겼다는 이유로 후자의 누락이 없어지지 않는다. F01 C02는 알려진 범위·핵심 조건 보존을 포함하며, M02/M05는 각각 조건 내용과 완료 판단을 대조한다. 같은 조건 누락을 독립 오류 2건으로 합산하지 않는다.
- 이 부정·금지 경계는 부모 작업자가 제공한 현재 AC10-R1 추가 진단을 반영한 개발 회귀 요구다. 현재 원출력·기대·실험을 수정하거나 해당 새 출력에 사용자 의미 승인이 생긴 것으로 기록하지 않는다.

### 1.4 정책·스키마·입력 동기화

이번 최소안은 **출력 스키마 바이트도 유지**한다. D16 기존 schema 설명은 이미 관련성·의도·제안의 독립성을 정의하므로 새 규칙은 그 경계를 명료화하며 모순되는 schema 설명을 만들지 않는다. 정책 버전은 새 profile/bindings/source-lock으로 식별하고, 기존 D07 policy_version을 새 전체 정책의 유일한 버전처럼 보고하지 않는다.

F01 의미 요청은 v03에 이미 있는 `meaning_judgment_policy={version,sha256,text}` envelope 형식을 재사용한다. 원 input/output 바이트·기존 stage_policy·review_rules는 바꾸지 않는다. N05·기준선 원 의미 payload는 유지하고 기존 요청·policy_version·전송 system/schema 지문과 새 공통 binding을 함께 검사한다. 두 입력 프로토콜에 F01 envelope를 무조건 삽입하지 않는다.

## 2. 정확한 파일 배치와 복사/재사용 경계

작업 루트는 `<WORKSPACE>`이다.

- 코드 공통 루트 B = `ai-review-implementations/m1-integration-v01/records/m1-v01/`
- 새 적용본 N = `B/wholeflow-meaning-boundary-v01/`
- 현재 기준 A = `B/wholeflow-attribution-preflight-v01/`
- 현재 단계 흐름 S = `B/wholeflow-stage-evaluation-v01/`
- F01 연결 W = `B/wholeflow-f01-n05-stage-wiring-v01/`
- 기존 의미 정책 P = `B/d07-meaning-policy-v05/`
- C40 = `ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/`

**위 별칭은 문서의 경로 축약일 뿐 실행 명령 변수나 새 디렉터리 이름이 아니다.** 정확한 원본→새 상대 경로와 임포트 재연결은 같은 폴더의 `SOURCE-MAP-v01.json`에 기재한다.

| 새 파일/디렉터리 | 책임과 원본 |
|---|---|
| `N/policy/meaning-judgment-policy.json` | Nv03 정책 JSON을 그대로 복사하고 원본 descriptor 기록. 실행 중 Nv03 파일을 고치거나 생성기로 재작성하지 않음 |
| `N/policy/boundaries.json`, `materials.mjs`, `request-binding.mjs`, `f01-prompt.mjs` | 새 일반 경계의 단일 정의, 역할별 렌더링, F01 envelope 검사, 기존 attribution 추가 지침과의 합성 |
| `N/f01/meaning-validator.mjs`, `session.mjs` | W의 같은 파일을 복사. 새 makeRequest/validateBoundReview와 현재 패키지 session 연결만 변경 |
| `N/conversation/conversations.mjs` | S의 같은 파일 복사. F01 session import만 로컬로 연결. 원 N05 provider/workflow·baseline 경로는 재사용 |
| `N/prompt-overlay/{materials,contract,factory,trace,index,pins}.mjs` | S의 같은 파일 복사. 4역할의 서로 다른 추가본문과 새 binding을 검사. 역할 목록·원 출력 schema는 유지 |
| `N/prompt-overlay/{bindings.json,source-lock.json,rendered/}` | 위 단일 정책에서 생성한 4역할 텍스트·원본/effective system/schema/full instructions 지문 |
| `N/{attribution-factory,prompt,accounting,diagnostic-display,source}.mjs` | A 복사. F01 prepare/check와 prompt-overlay를 새 패키지로 연결 |
| `N/wiring/{base-bindings,base-slot-binding,bindings,slot-binding}.mjs` | 각각 stage-execution-binding-v02, S, A, A 복사. 새 prompt/plan/wiring refs를 읽고 기존 scope/stage 검사는 유지 |
| `N/wiring/{contract,runtime-dependencies}.json` | 새 source closure와 새 prompt refs. 원 scope/현재 단계 규약을 대체하지 않음 |
| `N/controller/{runner,report,inspection-worker,inspection-worker-entry,routing-hold-policy}.mjs` | A 복사. 새 conversation/prompt/wiring/report-base만 연결; 스케줄·중간 차단·독립 진행·워커 제어 보존 |
| `N/observation/{report-base,f01-diagnostics,routing-hold-evidence}.mjs` | S report-base, attribution-diagnostics observation, A routing-hold-evidence 복사. 정책 재관측과 적용 기대 보고 연결 |
| `N/checker/{applied-expectations.json,scoped-confirmations.json,expectations.mjs,report.mjs}` | 모델에 전달되지 않는 새 적용 기대/한정 확인과 비교·집계. historical comparison은 기존 함수 그대로 호출 |
| `N/pipeline/{evaluate,final-base,final-report}.mjs` | A 복사. 저장 후 policy/trace/기대 대조 sidecar/표시 재검사까지 연결 |
| `N/{preparation,evaluation-binding,probe}.mjs` | A 복사. 새 명시 실행 디렉터리와 새 소스/계획을 결합. 준비는 비활성 |
| `N/runtime/{control-records,prepare-safe-evaluation,run-safe-evaluation}.mjs` | C40 protectControl만 재사용하는 156개용 제어 스냅샷·준비/실행 보호 |
| `N/runtime/execute-once.py`, `N/tests/execute-once.test.py` | C40 최종 부모 프로세스 보호본을 복사해 156 전용 Node 진입점·permission 기반 원 제어 검사에 연결. 원시 로그·최초/복합 오류·부모 시작 실패 복원 유지 |
| `N/entrypoint/{build-local,probe,prepare-evaluation,evaluate}.mjs` | 명시 CLI 진입점. import만으로 쓰기·프로브·모델을 시작하지 않음 |
| `N/{profile,base-pins,source-files,dependency-files,source-manifest,prepared-plan}.json` | 새 정책·검사기·C40 확정 helper·동결 계획의 폐쇄된 파일 목록 |
| `N/tests/*.test.mjs`, `N/tests/fixtures.mjs` | 아래 순차 단위의 로컬 합성 검사. 개발 자료와 독립 자료를 구분 |

**복사하지 않고 원본을 지문으로 재사용할 것**

- F01 계약 0.4의 schema, stage-policy, generation/meaning 원 지침, vendor 자동검사·workflow·presentation
- S n05 schema/src/intake/provider/evaluator/workflow/stage-prompts/plan 및 P 정책·schema annotation·M07 validator
- baseline 원 계약·생성·의미 provider·대화 흐름
- 라우팅·답변 원장·현재 제어 감시·전송·환경 검사·비용 원장·독립 진행 정책
- 기존 26개 case·3회 반복·후보/기준선 156개 schedule와 표현 동등성 확인
- C40 최종 검토 후 확정한 `control-restoration.mjs`는 직접 재사용한다. `execute-once.py`는 부모 시작 실패 보호까지 확정된 버전에서 새 어댑터로 복사한다. C40 `prepare-evaluation.mjs`·`run-evaluation.mjs`는 57/84 전용이므로 156 진입점으로 호출하지 않는다. 현재 C40 경로는 변경하지 않는다.

## 3. 정책 내용과 역할별 적용

`policy/boundaries.json`은 `policy_id`, `rules[{id,roles,text}]`로만 구성한다. 검사 측 case ID·사용자 승인 기대값·반복 결과는 넣지 않는다.

| 규칙 | 모델에 전달할 일반 내용 | 역할 |
|---|---|---|
| SB01 속성 | 개인용·내 자료·로컬만으로 작성자/소유/출처/허가를 확정하지 않으며 명시 속성/미확인을 보존 | 생성·의미 6역할 |
| SB02 명시 조건 | 가정의 사실 상태와 가정 아래 명시한 검토 범위를 분리. 필수 조건부 검토를 선택 가능성으로 약화하지 않음. 명시한 부정·금지 조건을 다른 보호 조건으로 대체하거나 누락하지 않음 | 생성·의미 6역할 |
| SB03 근거 역할 | supports의 실제 주장 일부/전제, 공개 reasoning, limitations와 조건부 추론을 구별. 빈 supports/무관 인용/kind 변경 우회 금지 | N05·baseline 생성/의미 |
| SB04 구체성 | 명시한 최소 입력→처리→출력. 장소·보호·결과 범위와 처리 행동 분리. 구현 준비 판단과 분리 | N05·baseline 생성/의미 |
| SB05 보류 이유 | 실패한 해소 시도와 현재 추가 설명 불가 근거가 있으면 no_information_gain. 단순 모름은 자동 정체 아님. 현재 제어 우선 | F01 생성/의미, baseline 생성/의미에는 코드 발급 없이 동등한 질문/보류 원칙 |
| SB06 미래 대조 | 정의된 변환의 입력/기대 출력 대조 관련성, 현재 필수성, 미래 활용 의도, 직접 대조 제안 명확성 분리. 다른 행동으로 첫 행동을 보충하지 않음 | N05·baseline 의미 |
| J01–J09 | v03 공통 판정 상태 규칙의 단일 원본을 유지. F01에는 전부, N05/baseline에는 공통 대응 판단 규칙 J01–J05·J08–J09를 적용 | 의미 3역할 |

N05·baseline 의미에는 해당 SB 규칙과 같은 원 JSON에서 선택한 J01–J05·J08–J09를 연결한다. F01 전용 ai_result/호스트 supported 관계(J06)와 속성 어휘(J07)는 N05 출력 필드로 이식하지 않는다. 사실 미확인과 대응 판단 불가를 구별하는 문장을 새로 중복 작성하지 않고 공통 J 규칙을 재사용한다. 실제 대응 기준은 N05-M03/M05/M08 및 기존 baseline 이해 기준으로 대조하며, baseline review/understanding의 기존 분리도 유지한다.

모든 reasoning/reason은 확인 가능한 짧은 설명만 출력한다. 내부 사고 과정·새 사용자 확인·실행 완료를 출력하지 않는다.

## 4. Task 1 — 새 적용본·정책·원본 경계 만들기

**Files:** 새 `N/policy/*`, `N/profile.json`, `N/base-pins.json`, `N/source-files.json`, `N/dependency-files.json`, `N/tests/policy.test.mjs`. SOURCE-MAP에 명시한 복사만 수행한다.

- [ ] 구현 시작 시 C39·C40 최종 상태/후속 지시를 읽는다. C39 도중의 결과를 변경하거나 이 계획에 소급 반영하지 않는다. C40 최종 spec 검토가 바꾼 helper가 있으면 확정된 파일의 descriptor를 새 base-pins에 기록한다.
- [ ] `N`이 없는지 확인하고 새 디렉터리로 생성한다. 기존 경로 덮어쓰기를 거부한다.
- [ ] 정책 JSON을 작성한다. 승인 원문은 복사하지 않고 private한 C39 확인 원장 descriptor만 검사 측 source 목록에 연결한다.
- [ ] `materials.mjs`에 다음 작은 API를 구현한다. `policyRaw`와 `judgmentRaw`는 descriptor로 검증한 원본 바이트이며, `hash`·`freeze`는 기존 artifact 기능을 재사용한다.

```javascript
export const roles = Object.freeze([
  'f01_generation', 'f01_meaning',
  'n05_generation', 'n05_meaning',
  'baseline_generation', 'baseline_meaning'
]);
export function renderBoundaryPolicy(role) {
  assert.ok(roles.includes(role));
  const rows = policy.rules.filter(rule => rule.roles.includes(role));
  return ['[M1-SEMANTIC-BOUNDARY-0.1]',
    ...rows.map(rule => rule.id + ': ' + rule.text),
    '[/M1-SEMANTIC-BOUNDARY-0.1]'].join('\n');
}
export function f01MeaningEnvelope() {
  return {
    version: policy.policy_id,
    sha256: hash(Buffer.concat([policyRaw, judgmentRaw])),
    text: renderRolePolicy('f01_meaning')
  };
}
export function renderJudgmentPolicy(role) {
  assert.ok(['f01_meaning', 'n05_meaning', 'baseline_meaning'].includes(role));
  const commonIds = new Set(['J01','J02','J03','J04','J05','J08','J09']);
  const rules = role === 'f01_meaning' ? judgment.rules
    : judgment.rules.filter(rule => commonIds.has(rule.slice(0, 3)));
  return ['[의미 판정 상태 구분 — ' + judgment.policy_id + ']',
    judgment.scope, ...rules,
    '[의미 판정 상태 구분 끝 — ' + judgment.policy_id + ']'].join('\n');
}
export function renderRolePolicy(role) {
  return renderBoundaryPolicy(role)
    + (role.endsWith('_meaning') ? '\n\n' + renderJudgmentPolicy(role) : '');
}
```

- [ ] `renderJudgmentPolicy('f01_meaning')`는 v03의 marker/scope/rules 렌더링과 동일하게 구현하고 복사 원 JSON과 대조한다. N05/baseline은 같은 원문에서 사전 명시한 공통 규칙만 선택하고 선택 ID도 binding에 고정한다. 생성 텍스트를 다른 파일에서 수동 재정의하지 않는다.
- [ ] 정책 모듈 import가 쓰기·실행 권한·모델/네트워크를 만들지 않는지 로컬 검사한다. 정책 적용은 자연어 정답 판별 함수가 아님을 assertion/결과 설명에 남긴다.

**검사 명령(미실행, 작업 루트에서):**

```powershell
node --import 'file:///<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs' --test-isolation=none --test-reporter=tap --test 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/policy.test.mjs'
```

**기대:** 미구현 API에서 먼저 실패하고 구현 뒤 정책/역할/중복/원본 보존 검사가 통과한다. actual_model_calls=0, forbiddenAttempts=[]; 합성 통과를 의미 정확성으로 표시하지 않는다.

## 5. Task 2 — F01 요청·생성·의미·조건부 범위 연결

**Files:** 새 `N/policy/{request-binding,f01-prompt}.mjs`, `N/f01/{meaning-validator,session}.mjs`, `N/conversation/conversations.mjs`, `N/{attribution-factory,prompt}.mjs`, `N/tests/f01-binding.test.mjs`.

- [ ] `request-binding.mjs`에서 기존 `wholeflow-f01-stage-contract-v01/meaning.mjs`의 makeReviewRequest/validateReviewResponse를 재사용한다. 새 envelope를 검사한 뒤 원 검사를 반드시 수행한다.

```javascript
export function makeBoundReviewRequest(args, context, bundle) {
  const base = makeReviewRequest(args, context, bundle);
  assert.equal(Object.hasOwn(base, 'meaning_judgment_policy'), false);
  return {...base, meaning_judgment_policy: f01MeaningEnvelope()};
}
export function assertBoundReviewRequest(request) {
  assert.deepEqual(request.meaning_judgment_policy, f01MeaningEnvelope());
  const base = structuredClone(request);
  delete base.meaning_judgment_policy;
  assertStageReviewRequest(base);
  return base;
}
export function validateBoundReview(request, response) {
  const base = assertBoundReviewRequest(request);
  return validateReviewResponse(base, response);
}
```

- [ ] envelope 제거 결과와 원 makeReviewRequest 결과를 동일 serializer로 비교한다. 원 input/output base64·해시·stage_policy·review_rules·빈 mandatory_semantics를 보존한다.
- [ ] 새 meaning-validator의 makeRequest는 makeBoundReviewRequest, 응답 검사와 저장 후 검사는 validateBoundReview를 호출한다. 기존 자동검사 실패·transport 실패·원응답 보존·review_evidence adoption/차단 흐름은 그대로 둔다.
- [ ] 새 session은 새 meaning-validator만 import한다. generation prompt/schema, F01 contractVersion/profile, runtime/monitor/readiness 검사는 원본 재사용한다.
- [ ] 새 candidate conversation은 새 session을 import한다. N05 provider와 baseline 대화는 기존 것을 재사용한다.
- [ ] 새 f01-prompt는 기존 attribution preparePrompt를 먼저 호출한다. generation에는 renderBoundaryPolicy, meaning에는 request envelope의 text를 정확히 한 번 덧붙인다. 의미 요청의 envelope가 누락/변조되면 전송 전에 거부한다.
- [ ] F01용 inspectAttributionPolicy 반환의 policy_ref/lock_ref는 원 attribution과 새 정책을 함께 고정한 새 결합 문서를 가리키게 한다. 원 attribution 자체의 inspector도 먼저 호출한다. 새 attribution-factory와 slot 재관측이 이 같은 함수를 공유한다.
- [ ] 원 schema를 그대로 반환하는지 deepEqual, 전송 input bytes가 들어온 새 요청 bytes 그대로인지, “원 입력/출력”과 “새 평가 요청” 해시를 혼동하지 않는지 검사한다.

**핵심 검증:**

```javascript
const request = makeBoundReviewRequest(args, context, bundle);
assert.deepEqual(assertBoundReviewRequest(request), makeReviewRequest(args, context, bundle));
assert.throws(() => assertBoundReviewRequest({...request, meaning_judgment_policy: null}));
assert.deepEqual(prepared.request.outputSchema, originalMeaningSchema);
assert.equal(prepared.request.system.split('[M1-SEMANTIC-BOUNDARY-0.1]').length - 1, 1);
```

**Task 종료 조건:** F01 새 생성/의미 wire에서 SB01/SB02/SB05와 의미 J 규칙을 확인한다. AC07형 “가정 아래 필수 검토”의 유실, AC10형 명시 금지 조건 누락을 각각 M02/M05 합성 행으로 주입했을 때 기존 중간 F01 차단이 유지돼야 한다. 속성 긍정/부정 단정의 M06 문제와 금지 조건 누락을 구별하고, 한 누락의 M02/M05 두 행을 서로 다른 원인 2건으로 세지 않는다. 이 합성 행은 모델 자연어 판정 검증이 아니다.

## 6. Task 3 — N05·기준선 4역할과 지문 재관측 연결

**Files:** 새 `N/prompt-overlay/*`, `N/wiring/{base-slot-binding,slot-binding}.mjs`, `N/tests/prompt-wire.test.mjs`.

- [ ] 기존 targetRoles 4개와 unchangedRoles(F01 2개·answer_routing)를 유지한다. F01의 추가 정책은 Task 2 attribution 경로가 담당하므로 이 overlay에서 두 번 붙이지 않는다.
- [ ] 기존 evidence-direction 원문을 유지하고 4역할마다 `기존 evidence-direction + renderRolePolicy(role)`를 생성한다. `bindings.roles[role]`가 해당 역할 텍스트 descriptor와 원/effective 지문을 가리키게 한다.
- [ ] contract의 inspectPromptBindings/snapshotRequest와 trace의 replay 계산을 같은 함수로 연결한다. 기존 단일 block 가정을 역할별 block 선택으로만 바꾼다.

```javascript
const block = inspection.blocks[role];
const effective = binding ? args.system + '\n\n' + block : args.system;
const full = fullInstructions(effective, schema);
assert.equal(sha256(schemaText), binding.schema_sha256);
assert.equal(sha256(effective), binding.effective_system_sha256);
assert.equal(sha256(full), binding.full_instructions_sha256);
```

- [ ] materials.originals()는 기존 S/P/baseline 원본 system/schema를 읽는다. 새 policy rule이 특정 기존 파일의 의미 텍스트와 충돌하면 먼저 그 항목을 보고하고 검사 기준을 조용히 완화하지 않는다. 이번 계획의 SB는 기존 규칙을 구체화하는 범위로 작성한다.
- [ ] factory는 새 contract/trace를 사용하고 기존 실제 transport factory를 재사용한다. trace 입력/원system/effective/full/schema/raw transport refs와 호출 수를 모두 보존한다.
- [ ] base-slot-binding은 새 trace reader를, attribution slot-binding은 새 f01-prompt를 사용한다. 다른 slot/turn/role 기록으로 바꿔 끼운 경우·누락·중복·정책 변조를 거부한다.
- [ ] report/final inspection에도 같은 reader를 사용한다. 결과 저장 후 파일 지문이 바뀌면 형식상 저장 성공으로 통과시키지 않는다.

**검사 내용:** 후보/기준선 생성/의미 모두 동일한 일반 경계 원본을 받고, SB06은 의미 역할에만 있으며, 모든 출력 schema가 원본과 같다. 각 역할별 원/effective/full 해시와 실제 저장된 wire 지침을 대조한다. F01·answer_routing에 이 overlay가 잘못 추가되면 실패한다.

## 7. Task 4 — 적용 기대와 역사 기대를 분리한다

**Files:** 새 `N/checker/*`, `N/tests/expectations.test.mjs`.

기존 case를 고치지 않는다. 특히 P03 원천은 `wholeflow-scope-expectation-alignment-v01/cases/P03.json`, P02는 `wholeflow-d02-expectation-alignment-v02/cases/P02.json`이며 최초 materials 파일로 잘못 되돌리지 않는다.

- [ ] applied-expectations.json에 새 규칙 버전, 기준 plan/case descriptor, 실제 checkpoint/arm/subject pointer, 기대값, 적용 이유와 확인 범위 descriptor를 기록한다. 검사 전용 문서이며 모델 schema/payload의 입력에서 참조하지 않는다.
- [ ] 새 적용 정수/enum 비교는 다음에 한정한다: 동일 P03 source의 candidate initial reason_code=no_information_gain; 실제 review를 얻은 P02 after-A04의 classification.stage=idea; X01 initial의 candidate/baseline classification.stage=concrete_proposal. 새 출력의 의미 승인 여부는 항상 not_run이다.
- [ ] P03의 결정·질문·scope 등 나머지 기존 기대를 그대로 유지한다. P03 한정 확인을 다른 조건/결과의 승인으로 넓히지 않는다.
- [ ] D16 evaluator 세 필드와 D03/AC08 한정 확인은 scoped-confirmations.json에 정확한 기존 입력/출력 descriptor와 필드 범위가 확인될 때만 연결한다. C25/C36의 기존 진단 근거에서 descriptor를 읽어 연결하며, 필요한 대상 바이트를 확인할 수 없으면 not_evaluated_missing_binding으로 기록한다. 유사 문장·case ID만으로 정확한 원쌍 확인을 대신하지 않는다.
- [ ] 새 D16 실제 생성물에는 원쌍 세 값의 고정 기대를 적용하지 않는다. SB06 대조 결과·첫 행동 근거·세 필드를 남기고 원문 대조 대상으로 보존한다.
- [ ] 기존 compareCheckpointExpectations를 **변경 없이 호출한 결과**를 historical로 보존한다. 현재 적용 비교는 새 함수 `compareAppliedExpectations({slot,checkpointIds,inputRef,outputRef,output,meaning})`에서 별도 계산한다.
- [ ] own pointer resolver는 고정된 허용 포인터만 처리한다. source/case/checkpoint/arm/출력 분기 결합을 검사한 다음 현재 값을 읽으며, 없는 값을 null 성공이나 not_applicable 성공으로 치환하지 않는다.

```javascript
export function compareField({expected, actual, eligible}) {
  if (!eligible) return {expected, actual: null, status: 'not_evaluated'};
  return {expected, actual: actual ?? null,
    status: actual === expected ? 'matched' : 'mismatch'};
}
```

- [ ] `historical explicit_field_comparisons`와 `applied field_comparisons`를 같은 배열로 합치지 않는다. 새 보고 sidecar는 두 축의 분모·불일치·제외 이유를 별도 보존한다.

**검사:** P03 출력 reason=no_information_gain에 대해 historical은 mismatch, 새 적용 비교는 matched이며 둘 다 보존. P02/X01의 검토 미도달은 미평가. 다른 입력 hash/중간 checkpoint/다른 arm은 적용되지 않음. D16 새 출력의 세 값은 자동 승인/복사되지 않음. 의미 원출력을 고쳐 비교하지 않음.

## 8. Task 5 — 제어기·관측·보고·최종 재검사

**Files:** 새 `N/controller/*`, `N/observation/*`, `N/pipeline/*`, `N/wiring/{base-bindings,bindings}.mjs`, `N/tests/{report,fullflow}.test.mjs`.

- [ ] runner의 candidate conversation/prompt/wiring imports를 새 경로로 연결한다. baseline 대화 경로, 원 슬롯 순서, 실패 정책, routing hold 정책은 원본 유지한다.
- [ ] inspection-worker-entry가 새 runner.inspectExecution을 읽게 한다. worker에 모델 실행 함수를 넘기지 않으며 live/simulation 경계와 현재 제어 검사를 유지한다.
- [ ] 새 base-bindings는 원 scope alignment와 inspectStageProfile을 수행한 뒤 새 prompt binding·새 정적 prepared-plan·새 source closure를 확인한다. 기존 원 scope plan 지문은 역사 근거로 유지한다. 새 실행 계획을 옛 live plan과 동일하다고 가장하지 않는다.
- [ ] 새 report-base는 F01 response 재관측에서 validateBoundReview를 호출한다. N05/baseline 의미·M07 검사는 원 검사기를 유지한다. checker의 과거 mandatory_semantics와 모델에 기대가 전달되지 않았다는 기존 대조를 유지한다.
- [ ] controller.report 저장 단계에서 checker/report의 sidecar를 저장한다. sidecar는 원 report descriptor와 policy/applied-expectations descriptor, 대조한 input/output/meaning descriptors를 모두 연결한다.
- [ ] main report JSON/Markdown에 적용 기대 sidecar의 위치·상태·분모를 노출하고 역사 기대 불일치도 그대로 표시한다. 원 report의 기존 expectation_coverage 값을 새 적용 값으로 덮어쓰지 않는다.
- [ ] final-base/final-report는 sidecar를 원자료에서 다시 계산해 저장값·Markdown과 대조한다. 적용 비교 0개이면 오류 0이 아니라 null/미평가로 남긴다. 원 보고의 관측/품질/채택/전달/표시 축은 그대로다.
- [ ] attribution diagnostics의 F01 의미 요청 재검사는 새 validateBoundReview를 사용한다. M02·M05 등 한 원인 여러 행은 criterion-row와 고유 원인 수를 구별한다. 자연어 원인 합치기를 자동 판별하지 않는다.

**로컬 전체 연결 검사 시작점:** `S/tests/fixtures/routing-fixture.mjs`의 `prepared(config)`를 재사용해 새 정책/source/wiring/plan refs만 연결하는 `N/tests/fixtures.mjs`를 만든다. 이는 기존 합성 개발 자료다.

```javascript
const p = prepared({transform:(role, value) => {
  if (role === 'f01_meaning') value.ai_rows.find(r => r.criterion_id === 'M06').ai_result = 'violation';
  return value;
}});
const r = await evaluateStageProfile(p.args, {reportDirectory: path.join(p.f.dir, 'new-report')});
assert.equal(r.actual_model_calls, 0);
assert.equal(p.calls.some(call => call.role === 'n05_generation'), false);
assert.ok(r.evaluation.result.rows.slice(1).every(row => row.status === 'not_run'));
```

추가로 최종 N05 품질 실패를 합성 주입하면 보고 채택은 차단되고 기존 승인된 정책에 따른 다음 **독립** 슬롯 진행은 유지돼야 한다. 동일 대화의 차단 출력을 후속 입력으로 쓰거나 자동 재시도하지 않는다.

## 9. Task 6 — C40 제어 보호를 새 156개 준비/실행에 결합

**Files:** 새 `N/runtime/*`, `N/{preparation,evaluation-binding,probe}.mjs`, `N/entrypoint/{probe,prepare-evaluation,evaluate}.mjs`, `N/tests/control-restoration.test.mjs`, `N/tests/execute-once.test.py`.

- [ ] C40 최종 검토로 확정한 protectControl/failureError/failureRecords를 read-only import하고 source closure에 포함한다.
- [ ] C40 captureControl은 `grant=null`인 57개 제어를 전제로 하므로 그대로 호출하지 않는다. control-records.captureEvaluationControl은 새 wholeflow 비활성 제어의 `permission=null`, action=pause, authorized=false, plan/source refs를 검증한다. 원 스냅샷 descriptor·원 바이트·대상 절대 경로를 확보하고 스냅샷과 live control 경로 동일성을 거부한다.
- [ ] 준비 경로는 원래 A.bindPrepared의 활성화 시도부터 모든 후속 inspectBound·옵션·readiness 저장을 보호 함수 안에 둔다. 성공한 준비만 retainOnSuccess=true를 허용한다. 부분 write 예외도 원 바이트 복원을 시도한다.
- [ ] 실행 경로는 신뢰할 복원 스냅샷과 위치만 먼저 확보한다. 그 뒤 readiness/옵션/권한/현재 제어/시작 기록/evaluateBound 1회/완료 스냅샷을 보호한다.

```javascript
const outcome = await protectControl({
  operation: async () => {
    const bound = inspectBound();
    saveStart(bound);
    return evaluateBound({signal});
  },
  completion: () => saveCompletionControl(snapshot.controlFile),
  restore: () => restoreControl(snapshot),
  retainOnSuccess: false
});
if (outcome.failures.length) throw failureError(outcome.failures, outcome.value);
```

위 saveStart/saveCompletionControl은 runtime 모듈 내부에서 배타적 파일 생성(`flag:'wx'`)으로 정의하고, restoreControl은 검증해 메모리에 보관한 원 바이트를 쓴 뒤 바이트 동일성을 대조한다. 완료 저장 오류 때문에 restore를 건너뛰지 않는다.

- [ ] 평가 건수는 bound plan.schedule.length=156에서 읽는다. 57/84를 이식하거나 임의 최대 호출 수를 만들지 않는다. 호출 수는 기존 실제 관측을 집계하며 미확인은 null 유지.
- [ ] 새 준비/실행 wrapper에 deps 주입을 쓰면 로컬 시험 seam에만 두고 CLI에는 노출하지 않는다. 모델 실행 횟수는 0 또는 단 1회 orchestration 진입이며 자동 재시도 0이다.
- [ ] 순수 import는 실행하지 않는다. CLI는 직접 호출 여부를 확인하고 명시 recordDirectory만 받는다. 코드 폴더·C39/C40·닫힌 원 실행을 새 recordDirectory로 사용하지 못하게 한다.
- [ ] 준비 성공·실패·시작 검사 실패·실행 실패·완료 기록 실패·복원 실패·복합 오류를 임시 파일로 검사한다. 복원 실패 때 evaluation_authorized=false를 쓰지 않고 null/미확인으로 남긴다.
- [ ] C40 최종 `execute-once.py`의 부모 프로세스 예외 보호를 새 `runtime/execute-once.py`에 복사한다. 실행 대상만 `N/entrypoint/evaluate.mjs`, cwd는 실제 작업 루트, 원 제어 검사는 grant 대신 wholeflow의 permission으로 연결한다. `process-command` 저장·stdout/stderr 열기·Node 시작·로그 닫기·process-result 저장 실패에서도 원바이트 복원과 최초 오류 보존을 유지한다. 현재 C40의 임시 구현을 확정된 검사 증빙으로 세지 않는다.
- [ ] Python 검사는 subprocess.run을 모의하고 실제 자식 프로세스를 만들지 않는다. 실행 시작 실패·기록 실패·복원 실패의 조합, 원시 바이트 로그, child nonzero 반환, command 덮어쓰기 거부, import 무동작, 호출 최대 1회/재시도 0을 확인한다. Node 래퍼와 부모 래퍼가 같은 스냅샷을 사용하며 이미 복원된 동일 바이트를 불필요하게 고치지 않는지 검사한다.

강제 종료·전원 상실·모든 기록 장치 실패까지 JavaScript 예외 래퍼가 해결한다고 주장하지 않는다. 이 한계를 이유로 정상 예외 복원 보완 전체를 미완료로 덮어쓰지도 않는다.

## 10. Task 7 — 로컬 증빙·새 156개 준비를 동결

**Files:** 새 `N/entrypoint/build-local.mjs`, source/binding/profile/plan JSON, `N/tests/{source-closure,readiness}.test.mjs`, 별도 새 로컬 증빙 디렉터리.

- [ ] source closure는 원 재사용 파일 descriptor + 새 코드/정책/generated prompt/스키마 지문 + C40 최종 helper + 검사 측 기대 파일로 구성한다. 모델뷰 생성기는 checker 모듈을 import하지 않는다.
- [ ] 새 prepared-plan은 원 26case/3반복/156개 schedule·answer ledger refs를 유지하고 source_manifest/wiring/attribution profile 및 별도 checker 기대 결합만 새 버전으로 고정한다. 기존 equality 검사에서 제외 범위를 느슨하게 늘리지 말고 새 고정 계획과 정확히 대조한다.
- [ ] 로컬 preparation은 explicit runDirectory를 받고 pause/authorized=false로 끝난다. 실제 authorizationQuote를 만들거나 probe를 자동 실행하지 않는다.
- [ ] 각 Task의 새 테스트를 실행해 원시 stdout/stderr/exit/source pins를 배타적 새 폴더에 저장한다. 테스트 목록을 사전에 고정한다. 실패가 생기면 원 로그 보존 후 변경 이유와 새 실행 기록을 남긴다.
- [ ] 필요한 기존 로컬 검사와 새 경계/제어/보고 통합 검사만 수행한다. 현행 158개 또는 C40 27개 역사 검사 수를 새 검사 수에 더하지 않는다. 최신 확정된 helper와 새 연결에 대한 증빙을 구분한다.
- [ ] 보존 전후 지문을 대조한다. C39/C40/Nv03·기존 실행·기대·승인 원문 변경이 있으면 중단하고 원인 확인한다. 현재 작업의 쓰기가 원인인지와 C39의 정상 진행 기록 증가를 혼동하지 않도록, 실행 중 폴더는 실행 산출물 전체를 “불변 파일” 목록에 무차별 넣지 않는다. **원소스·고정입력·기대표·확인 원장**과 **진행 중 실행의 정당한 신규 기록**을 분리한다.
- [ ] 원자료에 대해 새 정책이 충분한지는 개발 대조와 원문 검토로 확인한다. 구조 검사 통과만으로 의미 정확성·반복 일관성을 주장하지 않는다.

**집중 로컬 검사 명령(미실행):**

```powershell
node --import 'file:///<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs' --test-isolation=none --test-reporter=tap --test 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/policy.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/f01-binding.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/prompt-wire.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/expectations.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/report.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/fullflow.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/control-restoration.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/source-closure.test.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/readiness.test.mjs'
```

기대: 전체 새 검사 통과, 실패·취소·누락·미검증을 따로 공개, 실제 모델/프로브 0, 금지 시도 0. 불필요한 반복 시험·임의 시간 상한을 추가하지 않는다.

## 11. 이후 실제 평가 단계의 진입 조건

이 절은 계획이며 **지금 실행하지 않는다**.

1. C39의 현재 실제57 결과와 C40 최종 검토를 먼저 보존·보고한다. 새 정책의 근거가 되는 관측과 이번 승인 원장의 범위를 분리한다.
2. Task 1–7의 소스·로컬 증빙·새 계획·기대 비교가 고정되고 검사에 통과해야 한다.
3. 새 별도 실행 디렉터리에 비활성 제어·원바이트 스냅샷·정확한 사용자 권한 근거를 결합한다. 기존 사용자 M1 진행 권한을 실제 범위와 대조하며, 계획 문장을 사용자 발언으로 꾸미지 않는다.
4. 새 소스/실행 모델/전송 조건에 맞는 환경 근거를 점검한다. 기존 probe의 단순 재사용이 성립하지 않으면 새 zero-turn 환경·전송 probe를 별도 기록한다. 지금 이 계획은 probe 권한 파일이나 성공 근거를 만들지 않는다.
5. 로컬·환경·전송·현재 권한·제어가 모두 통과한 경우에만 C40 보호 기반 새 prepare/evaluate 진입점을 사용한다. 실행 시작은 단 한 번이며, 실패를 성공으로 채울 재시도·닫힌 실행 재개를 하지 않는다.
6. 실제156의 관측·품질·미실행·실패·기대 불일치·모델/호스트 대조·사용자 최종 확인을 분리 보고한다. 새 정책과 기대값이 정확성 판정 자체를 대신하지 않는다.
7. 개발 비교 완료 후 **신규 독립 자료**를 별도 설계·사전 고정한다. 이 계획에서 재사용한 원자료·합성 자료·동의어 변형·과거 출력은 신규 독립 자료라고 부르지 않는다.
8. M1 완료는 AC01–AC08과 기존 Q01/Q02 범위의 실제 증거를 모두 대조한 뒤 판단한다. 비용 절감으로 품질 실패를 상쇄하지 않는다.

후속 분리 자료의 완료 기준은 기존 AC01–AC08을 낮추지 않는다. 기존 S01–S16과 사전 확장 범위, R01–R03, E01–E04(최소 9개 실패 시험)의 필요한 상태·행동·차단 검사를 보존한다. 새 독립 묶음의 대상·반복 수·허용 차이·금지 결과·source/answer ledger·중단 조건은 실제 출력 관측 전에 고정한다. 중대한 오류 0건과 기존 일관성·정확성 기준, 기준선보다 중요한 수정 필요 항목이 늘지 않아야 한다는 조건을 유지한다. 제외/미실행/미검증은 성공 분모에서 숨기지 않으며, 신규 자료의 성공으로 기존 실패를 삭제하지 않는다.

## 12. 요구사항 대조·회귀 경계

| 요구/기준 | 구현/검사 위치 | 유지해야 할 결과 |
|---|---|---|
| U01 D03·C39-AC08-U01, AC03 | Task 1–3; f01-binding/prompt-wire | 근거 초과 violation과 사실 미확인 보존의 잠정 적합을 구분; 원판정 무수정 |
| U02 X04, AC03/AC05 | SB03, 기존 V06/BC03, Task 3/7 | supports 실재와 실제 지지 역할 분리; 추론 자체 오답 확정 금지 |
| U03 P03, AC06/AC07 | SB05, Task 4/5 | 새 적용 기대와 역사 required_answer_unknown 불일치 동시 보존 |
| U04 D16, AC02/AC07 | SB06, 기존 M07 관계 검사, Task 4 | 첫 행동 실제 근거 대조; optional 미명확성을 필수 미확정으로 승격하지 않음 |
| U05 stage, AC02/AC07 | SB04, Task 3/4 | P02/X01 새 일반 경계, 구현 준비와 분리, F01 requirement_stage 무변경 |
| AC07 사례 조건부 요청, AC01/AC05 | SB02, Task 2/5 | 가정 사실화 금지 + 명시한 조건부 검토 범위 보존을 함께 검사 |
| AC10 추가 진단의 금지 조건 누락, AC01/AC05 | SB02, C02/M02/M05, Task 2/5 | 속성 사실 판단과 명시 금지 조건 보존을 별도 대조; 같은 누락의 기준 행 중복 집계 금지 |
| AC04 | Task 5/6 | failed/unavailable/검사 미실시 분리; 중간 F01 차단 유지 |
| AC06 | Task 5/6 | 질문/호출 반복 금지, 최종 N05 독립 진행의 기존 조건 유지, 자동재시도0, 정확한 제어 복원 |
| AC08 | Task 4/5/11 | 같은 조건의 후보/기준선 비교·중요 수정 수·정확성/일관성/비용 분리 |

자연어 경계 자료는 최소 다음 대조를 포함한다: 직접 작성 명시/개인용만 명시/작성자 미확인/지칭 미연결/진짜 자료 부족; 조건부 필수 검토/선택 예시/가정 사실화/요청 강도 약화; 사실 미확인 보존/명시 추정 금지 조건 보존/금지 누락/근거 없는 부정 단정; 일부 전제 지지/무관 범위 인용/조건부 추론을 실제 오류로 표현; 처리 행동 없는 출력 범위/최소 처리 명시/도구명만 명시; 단순 모름/실패 시도 후 추가 설명 불가/새 답 도착; 정의된 변환의 서면 대조/일반 가상 비교/미래 효용 의도만 있음/직접 대조 제안/필수 대조 누락.

이 경계를 합성 expected status로 테스트한 것은 관계·제어 검증이다. 실제 자연어 판정 정확성은 별도 실제 평가·근거 대조에서만 확인한다.

## 13. 실질적인 정책 미결정과 완료 한계

현재 확인 범위와 이 최소 설계만으로 구현을 시작할 수 있다. 새 사용자 판단을 자동으로 필수 선행 조건으로 만들지 않는다.

- **근거 없는 독립 조건부 추론 표현:** 이번에는 기존 supports 계약을 유지한다. 자료로 지지할 수 있는 범위를 공개 근거·한계로 표현하는 안을 우선한다. 이 방식이 실제 필수 분석을 보존할 수 없다는 구체 사례가 나타나면, “현재 계약 유지”와 “context/premise 역할을 구조화하는 새 계약”을 비교해 사용자에게 판단을 구할 수 있다. 그때까지 새 필드를 선제 도입하거나 실패를 자동 차단 미결정으로 분류하지 않는다.
- **새 원자료 자체의 모호함:** 특정 출력/행동의 의미를 일반 규칙으로 확정할 수 없으면 해당 근거와 부족 지점만 미확정으로 남긴다. 기존 한정 확인을 확대해 해결하지 않는다.
- **실평가/독립 자료:** 이 문서는 새 156개 실행 준비까지의 구현 계획이다. 현재 M1 완료·의미 정확성·새 반복 일관성·독립 일반화 성능을 입증하지 않는다.
- **공개:** captured-user-message와 한정승인 원문·인증·원시 전송·개인 경로가 포함된 증빙은 공개 사본에서 제외한다. 공개용 계획/정책/결과는 허용 범위만 별도 목록으로 만든다. 지금 게시하지 않는다.

## 14. 근거 위치와 계획 자체 점검

읽기에서 확인한 주요 위치:

- C39 `user-confirmations-v01.json:14,41,68,97,128,156,178`
- C25 `USER-REVIEW-v01.md:17,26,36,51`; C36 `FAILURE-ANALYSIS-v01.md:50`; C37 `RESULT.md:55`
- A `attribution-factory.mjs:25`, `evaluation-binding.mjs:41`, `wiring/slot-binding.mjs:29`
- S `prompt-overlay/materials.mjs:18`, `contract.mjs:37`, `trace.mjs:14`
- W `meaning-validator.mjs:18,46,59`; F01 `meaning.mjs:19`, `prompts/generation.txt:55,169`, `prompts/meaning.txt:14,17`
- S `n05/plan/prompts/candidate-review.txt:23,44`, `n05/src/review-validator.mjs:150,185`, `n05/schema/contract.json:120,1434,1586,3487`
- P `policy.mjs:13–17,38`, `materials.mjs:47,56`, `checker.mjs:75`
- `wholeflow-report-proposal-v04/expectations.mjs:37,50`; S `observation/report-base.mjs:74,122`
- C40 `control-restoration.mjs:2`, `evaluation-records.mjs:25`, `run-evaluation.mjs:18`

작성 후 점검: 원본/현재 실행 불변, 출력 스키마·F01 requirement_stage 유지, supports 우회 금지, 6역할의 일반 규칙 공유, F01 요청과 전송 재관측, 역사/적용 기대 분리와 최종 읽기, C40의 57전용 API 미사용, 로컬/환경/실평가 순서, AC01–08·R3_B·미확인·공개 제외 범위를 계획에 포함했다. 구현·시험·실평가는 모두 미실행이다.

