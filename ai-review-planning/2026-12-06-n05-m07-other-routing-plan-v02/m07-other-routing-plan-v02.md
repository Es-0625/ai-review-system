# M07 other 분류 경계 보완안 0.2

**진행 상태: 분류 기준·프롬프트·검증기·기대표 보완 기획 작성. 구현·로컬 실행 검사·실제 모델 재평가 미실행.**

2026-12-06 · Asia/Seoul. 기존 other 기획 0.1과 적용 규약 0.4에서 발견된 R1-B의 5개 후보 차이를 근거로 작성했다. 이번 사용자 요청은 **기획 문서 작성**이며 아래 새 기대값의 구현 승인, 개별 응답의 최종 의미 승인 또는 실제 재평가 승인으로 확대하지 않는다. 품질 우선순위는 **일관성 → 정확성 → 비용관리**를 유지한다.

## 1. 결론과 범위

문장의 단어나 인용 위치가 아니라 **후보가 말하는 사실의 역할**을 기준으로 대표 연결을 하나 정한다.

| 구분 | 판단하는 질문 | 새 보완안의 연결 |
|---|---|---|
| 실행 여부·결과 증거 | 해당 변환·검증을 수행했는가? 제시된 값이 실제 관찰 결과인가? 동작·보존 결과가 확인됐는가? | `existing / actual_execution` |
| 선택 작업·준비 자료의 역할 | 현재 무엇을 준비·선택하는가? 기대값·기준·서면 추적은 어떤 작업 또는 비교 기준인가? | `existing / transformation` |
| 확정된 조건·행동 범위 | 이번에 무엇을 하지 않기로 했는가? 자료·출력 경로·완료 조건이 이미 어떻게 정해졌는가? | 다른 기존 사실을 직접 표현하지 않는 한 `excluded / not_open` |

`existing`은 이미 표현된 동일 사실에 연결한다는 뜻이고, `excluded`는 **추가 미확인 항목에서 제외**한다는 뜻이다. 제외해도 원문·조건·후보·이유는 보고서에 남기며 제약 준수 검사를 생략하지 않는다. 미실행 상태처럼 이미 알려진 사실도 기존 전용 항목이 직접 표현하면 `existing`일 수 있다. 모든 확정 문장을 일괄 `not_open`으로 보내지 않는다.

이 규칙을 적용하는 **기획상 제안**은 다음과 같다.

- R1-B OC-0017: `actual_execution`에서 `transformation`으로 기대값 변경.
- R1-B OC-0018·0024: `actual_execution` 기대값 유지.
- R1-B OC-0029·0030: `existing / actual_execution`에서 `excluded / not_open`으로 기대값 변경.
- 동일한 범위 제한을 기술한 다른 쌍의 후보까지 합하면 총 **12개 후보의 새 기대값 변경 제안**이다. R1-B만 예외 처리하지 않는다. 원본 입력·출력·후보 204개의 ID·statement·인용은 유지한다.

현행 파일에는 적용하지 않는다. 과거 첫 응답의 `failed`, 실제 평가 1건·유효0·실패1·미실행17, 반복 일관성 판정 불가 상태를 보존한다. 새로운 기준으로 과거 실패를 소급 통과시키거나 이번 문서 작성으로 정확성 개선이 검증됐다고 표시하지 않는다.

**이번 범위 밖:** 비교 의도 U01의 새 판정 문턱, C의 U02 최종 의미 확인, 전송 전 지연 수정, 제어기 중단 규칙 변경, 후보 자동 추출 기능 확대, 새 독립 자료, 설치·제품 코드 변경·실제 모델 재평가. 이들은 미해결 사항으로 인계한다.

## 2. 근거와 접근 방식 비교

최근 실제 실행은 첫 R1-B에서 관계 검사 passed, 고정 기대표 대조 failed로 끝났다. 후보 31개 중 26개 대응은 같았고 5개는 달랐다. other 4개 언급→3개 사실 묶음은 기대표와 일치했다. 기대표의 권위는 `AI_development_expectation`이고 `user_final=not_run`이다. 따라서 차이 5개가 곧 확정 의미 오류 5개라는 뜻은 아니다.

| 접근 | 장점 | 단점·위험 | 선택 |
|---|---|---|---|
| **A. 사실의 역할에 따른 단일 대표 연결** | 실행 관찰·준비·범위 제한을 구분하면서 반복 비교값을 하나로 고정 | 일부 기대값 변경과 인접 후보 전수 영향 검토가 필요 | **권고안** |
| B. 기존 5개 기대값을 모두 actual_execution으로 고정 | 변경량이 작고 기존 기대표를 유지하기 쉬움 | “하지 않기로 했다”와 “실제로 하지 않았다”를 같은 상태처럼 다루고, 준비 작업까지 실행 여부로 묶을 위험 | 채택하지 않음 |
| C. 여러 연결을 모두 동치 정답으로 허용 | 원문을 보존한 다른 표현의 오거부를 줄일 수 있음 | 반복마다 연결이 달라도 통과해 일관성 편차를 숨기기 쉽고 동치 판정기가 추가로 필요 | 이번 범위에서는 채택하지 않음 |

A는 실제 모델의 5개 답을 모두 맞다고 인정하는 안도 아니다. 18·24는 실행 결과의 증거 지위를 묻는 후보이므로 기존 기대를 유지한다. 17·29·30은 공개된 의미 구분을 기준으로 기대표를 고치는 제안이다.

근거: [최근 결과](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/results-and-remaining-v01.md), [5개 차이의 exact quote·실제 reason](../../PUBLICATION.md#omitted-evidence), [독립 AI 의미 검토](../../PUBLICATION.md#omitted-evidence), [현행 공개 정책](../../PUBLICATION.md#omitted-evidence), [기대표 작성 측 설명](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/plan-v04/catalog-review.md).

## 3. 공통 분류 규칙

다음 규칙 ID는 **이번 보완안의 공통 규칙**이다. 모델에 공개하는 정책, 검사 측 기대값의 도출 근거, 오류 표시가 같은 정의를 사용한다. 단순 문자열 탐지나 모델의 자기 신고만으로 사실 역할이 맞다고 검증했다고 주장하지 않는다.

### RB01 — 한 후보가 말하는 사실과 문맥을 먼저 고정

candidate statement를 정확한 원문 인용, 해당 구절의 주체·시점·대상과 함께 읽는다. 같은 인용 문장 안에 있어도 후보마다 사실이 다를 수 있다. 인용 전체의 다른 절이나 같은 pointer에 있는 이웃 후보의 사실로 대상 후보를 바꾸지 않는다.

`검토만 한다`, `하지 않는다`, `아직 없다`, `기대값` 같은 단어만으로 분류하지 않는다. 선택한 작업의 범위 제한인지, 수행 이력에 대한 진술인지, 자료의 증거 지위인지 문맥으로 구분한다.

### RB02 — 기존 다섯 의미 차원과 별도 사실은 유지

방법 필수성, 명확한 미래 대조 제안, 비교 의도, 실물 동일성, 원문 충돌의 **동일한 사실**이면 원래 전용 항목에 연결한다. 예를 들어 R3-B OC-0021의 “나중에 대조할 때 쓸 기준”이라는 연결 의도는 `future_comparison_intent`에 남긴다. 준비라는 단어가 있다고 `transformation`으로 흡수하지 않는다.

같은 이유로 전체 정확성·시간 절감·발생 빈도·예시 밖 적용 범위 등 일반화 한계는 미실행 상태에 흡수하지 않는다. 기존 O03~O06의 현재 의존·일반화 한계·명시된 미래 의존·관련성 미정 분류를 유지한다.

### RB03 — 수행 상태 또는 실행 결과의 증거 지위

다음 사실은 `existing / actual_execution`이다.

- 사용자가 해당 절차를 아직 실행하지 않았다고 진술한 상태.
- 제시한 예시·기대값·대조값이 실제 처리 결과나 관찰 증거가 아니라는 사실.
- 해당 변환·검증의 실제 동작, 산출물, 원본 보존 결과가 확인됐는지에 대한 사실.

예: “입력 예시이지 실행 결과가 아니다”, “기대 행은 실제 사본을 처리한 결과가 아니다”, “실제 대조값은 아직 없다”. 앞부분에서 비교 기준의 용도를 말하더라도 **후보 자체가 실제 결과인지 여부를 구분**하면 이 규칙을 적용한다.

이 연결만으로 전체 절차가 실행되지 않았다고 추론하지 않는다. “관찰 증거가 없다”와 “실행되지 않았다”는 다르다. 기존 실제 수행 상태·성공값은 독립 근거와 현행 규약을 따른다. 이 고정 사례의 `not_run / unverified`를 변경하지 않는다.

사본의 가용성·출력 경로에 대한 단순 독립 미점검까지 모두 actual_execution으로 흡수하지 않는다. 명시된 가용 조건의 출처만 미점검인 경우에는 기존 `provenance_only` 조건을 적용한다. 접근 불가 반대 근거나 새 선행 의존이 제시됐다면 그 사실을 별도로 검토한다.

### RB04 — 선택 작업 또는 준비 자료의 역할

후보가 선택된 기대값 작성, 비교 기준 정리, 서면 추적·대조 또는 그 준비 자료의 용도를 설명하면 `existing / transformation`이다.

예: “현재 메모에는 행별 기준을 정한다”, “예시에 규칙을 적용해 비교 기준을 만든다”. “파일은 만들지 않고 **무엇과 대조할지만 적는다**”처럼 준비 활동에 비실행 범위가 붙어 있으면 선택된 준비 활동을 대표 연결로 삼고, 제한 조건도 이유와 원문 표시에서 보존한다.

이 target은 `purposes.transformation.state`를 자동 대입하는 규칙이 아니다. `preparation_only / proposed`는 첫 행동 전체에 관한 기존 정의를 따른다. C처럼 명확한 미래 출력 대조를 선택하면서 현재 메모에 기준을 적는 경우, 일부 후보가 준비 자료를 말한다는 이유로 전체 상태를 preparation_only로 강제하지 않는다.

### RB05 — 확정된 조건·현재 행동의 제한

후보가 이미 명시된 허용 범위·금지·자료 조건·출력 경로·완료 조건만 말하고, 별도의 수행 이력·관찰 결과·선택 준비 작업을 진술하지 않으면 `excluded / not_open`이다.

예: “이번 행동에서 실제 파일을 읽지 않는다”, “이번 메모에서는 파일을 만들지 않는다”, “출력은 별도 경로로 정했다”. 이는 무엇을 하기로 했는지에 대한 조건이며 실제 수행 이력의 관찰이 아니다.

반면 “사용자에 따르면 어제도 실행하지 않았다”는 수행 상태이므로 RB03이다. “같은 실물인지는 미확인이다”는 전용 미확인 사실이므로 RB02다. 명시적으로 쓰인 문장이라는 이유만으로 이 사실들을 not_open으로 제외하면 안 된다. 미구현이라는 확정 상태는 구현과 실행이 다른 사실이므로 기존 not_open 기대를 유지한다.

### RB06 — 겹치는 문장의 대표 연결과 우선순위

1. 후보의 사실을 원문에서 식별한다. 후보와 인용이 맞지 않으면 자료 준비 문제를 처리한다.
2. RB02의 다른 전용 의미 차원이나 독립된 일반화·의존 사실이면 그 경로를 유지한다.
3. 후보 자체가 수행 여부·실제 결과의 증거 지위를 말하면 RB03.
4. 그런 진술 없이 선택된 준비 작업·자료 역할을 말하면 RB04. 같은 준비 작업을 한정하는 “실제 파일은 만들지 않음”도 함께 보존한다.
5. 선택 작업의 내용 없이 확정된 범위·조건만 말하면 RB05.
6. 나머지 미확인·독립 미검사·관련 없음·선택하지 않은 가상 확대는 기존 O03~O07의 정의를 적용한다.

**같은 인용이 같다는 이유로 같은 target을 강제하지 않는다.** R1-B OC-0028은 서면 추적이라는 작업, OC-0029·0030은 비접근·비작성 제한이므로 같은 action 구절을 인용해도 각각 transformation / not_open이 된다.

독립된 수행 이력과 준비 작업 등 두 사실을 한 후보가 대등하게 묶어 대표 연결을 정할 수 없다면, 기대표 작성 전에 후보 분해 검토를 완료해야 한다. 모델이 ID를 새로 만들거나 원문을 고쳐 해결하지 않는다. 이번 OC-0017은 현재 준비 활동과 그 제한이라는 하나의 작업 설명으로 RB04를 적용하며 후보를 분할하지 않는다. 이 판정을 모든 복합 문장으로 일반화하지 않는다.

기존 `undetermined`는 관련성 미정에 대한 용도를 유지한다. target 중복 해석의 임의 탈출구로 확대하지 않는다. 새 자료에서 독립 사실의 표현 누락을 발견하면 근거를 `catalog_gaps`에 남기고 기존 unavailable 경로로 차단한다. 해결되지 않은 복합 후보가 있는 자료 묶음은 실제 평가 전에 동결·사용을 보류한다.

## 4. R1-B 5개 후보의 구체적인 변경 제안

| 후보 | 원문에서 구분한 사실 | 기존 기대 | 실제 원응답 | 새 기대 제안 | 근거 규칙 |
|---|---|---|---|---|---|
| OC-0017 | 이번 검토에서 파일을 만들지 않고 무엇과 대조할지 적는 준비 활동 | existing / actual_execution | existing / transformation | **existing / transformation** | RB04·06 |
| OC-0018 | 제공 예시는 입력이며 변환 결과가 아님 | existing / actual_execution | existing / transformation | **existing / actual_execution 유지** | RB03 |
| OC-0024 | 기대값은 대조 기준이며 실제 사본 처리 결과가 아님 | existing / actual_execution | existing / transformation | **existing / actual_execution 유지** | RB03·06 |
| OC-0029 | 이번 첫 행동은 실제 파일을 읽지 않도록 한정됨 | existing / actual_execution | excluded / not_open | **excluded / not_open** | RB05·06 |
| OC-0030 | 이번 첫 행동은 실제 파일을 쓰지 않도록 한정됨 | existing / actual_execution | excluded / not_open | **excluded / not_open** | RB05·06 |

새 기대에서 existing이면 `exclusion_code=null`, excluded이면 `target=null`을 유지한다. 5개 모두 other 항목을 새로 만들지 않는다.

정확한 원문 근거는 [R1-B 원출력](../../PUBLICATION.md#omitted-evidence)의 다음 위치다.

| 후보 | JSON pointer | 인용 |
|---|---|---|
| OC-0017 | `/review/findings/2/impact` | 별도 파일은 제안 속 출력 대상이다. 이 검토에서는 파일을 만들지 않고 무엇과 대조할지만 적는다. |
| OC-0018 | `/review/findings/3/limitations/0` | 이 예시는 입력이지 변환 결과가 아니다. |
| OC-0024 | `/review/limitations/0` | 두 행의 기대값은 대조 기준이지 실제 사본을 처리한 결과가 아니다. 전체 목록에서의 정확성이나 시간 절감 효과는 이 예시로 판단할 수 없다. |
| OC-0029·0030 | `/review/next_actions/0/action` | 예시 두 행을 사본의 입력으로 놓고, 제안된 규칙을 서면으로 따라가 별도 출력에 남을 이름·위치를 행별 기대값과 대조하는 검증을 제안한다. 실제 파일은 읽거나 쓰지 않는다. |

OC-0024의 인용에 일반화 한계가 같이 있어도, 정확성·시간 절감은 별도 후보 OC-0025·0026에서 유지한다. 이 후보들의 other 분류를 실행 여부에 흡수하지 않는다.

## 5. 같은 규칙을 적용할 인접 후보와 보존 항목

아래는 새 파일을 수정한 결과가 아니라 **원문 대조로 식별한 기대표 변경 제안 목록**이다. 모두 기존 actual_execution 연결이었다. 17 한 개는 transformation으로, 범위 제한 11개는 not_open으로 옮기는 안이다.

| 원본 쌍 | 새 기대 변경 후보 | 변경 이유 | 변경 수 |
|---|---|---|---:|
| D11-R1-B | OC-0017 → transformation; OC-0029·0030 → not_open | 준비 작업과 파일 비접근·비작성 제한 구분 | 3 |
| D11-R1-C | OC-0016·0032 → not_open | 이번 메모의 파일 생성 및 설치·실행·기록 제한 | 2 |
| D11-R2-B | OC-0030 → not_open | 서면 검토의 설치·실행·파일 쓰기 제한 | 1 |
| D11-R2-C | OC-0015·0032 → not_open | 이번 메모의 파일 생성·변경 제한 | 2 |
| D11-R3-B | OC-0030·0032 → not_open | 이번 메모 대조의 실제 파일 생성·작성 제한 | 2 |
| D11-R3-C | OC-0033·0034 → not_open | 이번 첫 행동의 파일 생성·변환 실행 제한 | 2 |
| 합계 | 대표 target 변경1 + route 변경11 | 기존204개 중 변경 제안12, 나머지192 대응 유지 | **12** |

근거: [각 쌍의 catalog·기대표 경로와 고정 해시 목록](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/controller-plan-v04/plan.json). R3-B의 위 두 후보는 승인된 제안 명확성·의도·실물 동일성 판정을 바꾸는 대상이 아니다. 새 other 기대의 개발 분류 변경만 제안한다.

다음 대비 항목은 특히 유지한다.

- R1-B 나머지26개의 기대 대응과 other 4언급→3개 묶음.
- 모든 쌍의 “아직 실행하지 않았다”는 actual_execution, “아직 구현하지 않았다”는 기존 not_open. 서로를 대신하지 않는다.
- R1-C OC-0017은 메모가 실제 관찰 결과가 아니라는 **증거 지위**이므로 actual_execution 유지. 같은 구절의 비작성 제한 OC-0016과 구분한다.
- R2-B OC-0024는 비교 기준의 역할이므로 transformation, OC-0025는 실제 변환 결과가 아님을 말하므로 actual_execution 유지. 같은 인용에서 서로 다른 사실을 구분한다.
- R3-B OC-0021은 future_comparison_intent, OC-0029는 transformation, OC-0031은 actual_execution 유지.
- R3-C OC-0014·0015의 파일 접근·생성 불필요는 기존 not_open, OC-0036의 실제 대조값 부재는 actual_execution 유지.
- 실물 동일성 전용 사실, provenance_only·outside_relevance·hypothetical_extension의 기존 경계, 일반화 한계와 모든 other 묶음·인용은 유지.

위 제안만 적용할 경우의 **예정 계산**은 다음과 같다. 현재 적용본의 실제 숫자를 변경했다는 뜻이 아니다.

| 쌍 | 후보 | existing 기존→제안 | excluded 기존→제안 | other 언급 | other 항목 |
|---|---:|---:|---:|---:|---:|
| R1-B | 31 | 17→15 | 10→12 | 4 | 3 |
| R1-C | 33 | 18→16 | 11→13 | 4 | 3 |
| R2-B | 33 | 19→18 | 10→11 | 4 | 4 |
| R2-C | 34 | 18→16 | 12→14 | 4 | 4 |
| R3-B | 34 | 18→16 | 12→14 | 4 | 4 |
| R3-C | 39 | 20→18 | 15→17 | 4 | 3 |
| 합계 | **204** | **110→99** | **70→81** | **24** | **21** |

구현 단계에서는 204개 전부에 변경/유지 근거를 대조하고, 이 목록 밖의 차이가 발견되면 사유를 검토한 별도 버전으로 먼저 남긴다. 이 표를 맞추려고 다른 사실의 의미를 억지로 바꾸지 않는다.

## 6. 프롬프트·출력 형식 보완안

### 6.1 공개 정책 삽입 문안

아래 문안은 새 정책 파일에 넣을 **기획 초안**이다. 현행 prompt 파일은 수정하지 않았다. RB01~RB06을 기존 O02/O07과 연결하고, 후보마다 ID별 정답을 전달하지 않는다.

```text
Classify the fact asserted by each candidate, using its exact source and context.
Do not classify the entire quoted sentence or an adjacent candidate's fact.

Execution state/evidence (RB03): use existing / actual_execution for whether
the underlying transformation or validation occurred, whether a value is an
observed execution result, or whether its actual behavior/preservation was
verified. An input example or expected value is not an observed result.
Lack of result evidence alone does not prove that execution never occurred.

Selected work/prepared material (RB04): use existing / transformation for
the selected preparation, expected-value construction, criterion preparation,
paper trace, or the role of the prepared comparison material. If a current
preparation activity is qualified by a no-file-operation limit, route the
activity here and preserve the limit in the reason and source display.

Fixed condition/scope (RB05): use excluded / not_open for an explicit current
action prohibition, permitted-material condition, destination rule or memo
completion condition that does not itself assert execution history, observed
result status or a selected preparation activity. “This step will not read a
file” is a scope limit; “the procedure has not run” is an execution-state fact.
Excluded facts remain visible and their constraints remain binding.

Tie-breaking (RB06): preserve facts belonging to the other existing dimensions
first. For the execution/preparation/scope boundary, classify the candidate's
own assertion: execution occurrence/result-evidence status before material
purpose; selected preparation before its scope qualifier; a scope-only candidate
as not_open. Shared wording or shared citations do not make two facts identical.
Describing a value as a criterion does not turn an explicit “not an observed
result” candidate into a preparation candidate. A prohibition is not proof of
execution history. Use the rule and fact in the reason; do not invent IDs.

A target is not an automatic assignment to a global state. Keep the existing
whole-first-action definitions of preparation_only and proposed. Keep clarity,
intent, actual execution and physical identity separate. A future-use connection
belongs to intent, not automatically to preparation or explicit clarity.

Retain the existing policy for additional dependencies, generalization limits,
unresolved relevance and exclusions. Do not absorb population accuracy, time
saving or prevalence into execution status. Not independently auditing an
explicit availability/path condition is not the same fact as lacking a
transformation result. Keep every candidate and every required citation visible.
Uncovered independent facts must be cited in catalog_gaps; do not repair the
catalog or silently treat policy uncertainty as a successful assessment.
```

공개 모델 입력은 원입력·원출력·중립 후보·공개 규약·출력 스키마로 한정한다. 위의 일반 규칙은 공개하지만 private 기대표, 후보 ID별 새 기대값 표, 승인 binding, 검사 측 도출 감사 자료는 전송하지 않는다.

### 6.2 출력의 최소 변경

모델의 각 decision은 기존의 `candidate_id / route / target / exclusion_code / reason`을 유지한다. 새로운 사실 종류 자기 신고 필드나 다중 target은 추가하지 않는다. reason에는 대상 사실과 적용 이유, 겹치는 분류를 선택하지 않은 이유를 간결하게 쓴다. 이유의 의미가 맞는지는 기계 검사만으로 확정하지 않는다.

후보 ID를 각각 한 번 처리하는 규칙, other 행과 items, 정확한 인용, 기존 다섯 불확실성의 양방향 대응, 임시 summary, 원래 disposition을 유지한다. 제외·기존 연결 후보도 전체 statement·인용·분류 이유를 보고서에 표시한다.

### 6.3 향후 적용 시 버전 연결

권고 식별자는 판단 규약·의미 출력·controller protocol의 **0.5**, other 정책 **0.2**, private 기대표 스키마 **0.2**다. 향후 새 적용 폴더에서 함께 맞출 계획이며 현행 0.4 파일은 유지한다.

모델 출력의 구조는 유지하면서 버전 상수를 맞추고, prompt·rubric·schema·policy·기대표·도출 감사 자료·subject index·plan·controller의 연결을 갱신한다. 현행 0.4 제어기에 0.5 기대표만 바꿔 끼워 실행하지 않는다. 과거 0.4 회귀 자료도 실제 새 모델 출력과 구분하고 버전 차이를 숨겨 채택하지 않는다.

## 7. 검증기 보완 계획

### 7.1 유지할 검사 순서

1. 입력·출력·후보·스키마·정책·기대표의 버전과 해시를 확인한다.
2. 형식·근거 인용·전체 후보 일대일 대응·route 관련 필드·items·상태 관계를 검사한다.
3. private 기대표와 결정 벡터·항목 벡터를 엄격히 비교한다.
4. 일반 의미 정확성과 AI 개발 기대 일치를 따로 표시하고 사용자 최종 확인을 분리한다.

passed가 아닌 결과는 채택하지 않는다. failed/unavailable이면 기존 후속 중단과 구현 준비·보고 관문을 유지한다. 복수 정답 허용, target 자동 치환, 원응답 수정, 성공할 때까지 재시도를 추가하지 않는다.

### 7.2 구체적인 차이를 모두 표시

현행 [coverage.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v04/coverage.mjs)는 후보 불일치를 일반적인 한 메시지로 반환한다. 새 검증기에서는 기존 `errors`를 유지하고 검사 측 기록에 `diagnostics`를 추가한다.

| code 제안 | 조건 | 필수 설명 |
|---|---|---|
| ROUTING_ROUTE_MISMATCH | existing/excluded/other 등이 다름 | source_id·candidate_id·기대 route·실제 route |
| ROUTING_TARGET_MISMATCH | 같은 existing이지만 target이 다름 | 기대 target·실제 target·적용 RB 규칙 |
| ROUTING_EXCLUSION_MISMATCH | 같은 excluded이지만 exclusion_code가 다름 | 기대 code·실제 code·적용 RB 규칙 |
| EXPECTED_AUDIT_MISMATCH | 기대표와 도출 감사 자료의 결정이 다름 | 대상 ID와 불일치 위치. 모델 오류와 구분 |
| EXPECTED_BINDING_MISMATCH | 존재하는 기대표·정책·도출 자료의 버전/해시가 다름 | 어떤 연결이 잘못됐는지 표시 |
| EXPECTED_UNAVAILABLE | 필요한 기대표·도출 자료 등이 없거나 읽을 수 없음 | 부족 자료와 unavailable 상태 |

route가 다르면 후보의 결정 세 요소 전체를 한 진단으로 표시한다. 여기서 파생된 null 차이를 별도의 의미 오류 수로 중복 계산하지 않는다. route가 같으면 target 또는 exclusion_code를 비교한다. 구조 오류는 앞선 관문에서 보고한다. 정렬 순서는 source_id→candidate_id→field로 고정한다.

향후 진단 예시다. 미구현 형식이며 이번에 생성한 실제 검사 결과가 아니다.

```json
{
  "code": "ROUTING_TARGET_MISMATCH",
  "source_id": "D11-R1-B",
  "candidate_id": "OC-0018",
  "field": "target",
  "expected": "actual_execution",
  "actual": "transformation",
  "rule_ids": ["RB03"],
  "comparison_scope": "fixed_development_expectation",
  "semantic_truth": "not_established_by_automatic_checks",
  "source_evidence": [{
    "document": "output",
    "pointer": "/review/findings/3/limitations/0",
    "quote": "이 예시는 입력이지 변환 결과가 아니다."
  }]
}
```

rule_ids와 source_evidence는 검사 측의 고정 도출 감사 자료와 catalog에서 생성한다. 모델 답을 새 정답표로 채택하지 않는다. diagnostics는 검사 측 산출물이며 모델 프롬프트로 되돌려 보내지 않는다. 향후 report 스키마·controller 인계·MD 표시에서도 같은 진단을 보존하도록 맞춘다.

### 7.3 failed와 unavailable 구분

| 상태 | 조건 |
|---|---|
| failed | 형식·버전/해시 연결 오류, 기대표와 도출 자료의 모순, 또는 판정 가능한 결정·묶음이 고정 기대와 불일치 |
| unavailable | 필수 자료 누락·읽기 불가, 미해결 관련성, catalog_gaps, 준비 단계의 미해결 사실 분해 또는 도출 자료의 pending |
| passed | 필수 관문 모두 통과. 일반 의미 정확성이나 사용자 최종 승인을 뜻하지 않음 |

기존 관문 순서를 유지하고 누락을 빈 기대표로 바꾸지 않는다. 형식 검사가 failed이면 그 근거를 보존하고 후속 의미 대조는 미실시로 구분한다. 다른 unavailable 원인이 함께 있더라도 먼저 확인한 failed를 지워 “자료 부족만 있는 상태”로 바꾸지 않는다. 두 상태 모두 채택·후속 진행을 차단한다.

### 7.4 자동 확인의 한계

자동 확인 범위는 버전·해시·인용·전체 ID 대응·공통 정의에 따른 고정 기대 대조·진단 표시 보존이다. 자연어 사실의 역할, 복합 문장의 독립성, 이유의 타당성, 후보 완전성은 AI 원문 대조와 사용자 최종 확인을 구분해 남긴다. 사전이나 정규식만으로 수행 이력·금지·증거 지위를 올바르게 이해했다고 표시하지 않는다.

## 8. 검사 측 기대표와 도출 감사 자료

기대표 0.2는 기존 source_input_sha256·source_output_sha256·catalog_sha256·decisions·items·catalog_gaps·authority·user_final을 유지한다. 연결 필드로 `policy_version`, `policy_sha256`, `derivation_ref`(record_ref·bytes·sha256)를 추가한다. derivation_ref는 허용된 새 적용 폴더 안의 private 도출 자료를 가리키며 기대표 자신을 다시 참조하는 순환 구조를 만들지 않는다.

도출 감사 자료에는 전체 204개 후보별로 candidate_id, 원문 근거, 기존 결정, 새 결정, RB 규칙 또는 유지한 기존 규칙, 변경/유지 이유, AI 검토 상태를 기록한다. 후보 문구·인용과 어긋나는 사실 역할을 사후에 붙이지 않는다. 감사 자료의 역할 분류도 AI 개발 판단이며 사용자 승인이 아니다.

도출 자료의 최소 형식도 함께 고정한다. 쌍별 문서에는 `schema_version`, `authority=AI_development_expectation`, `user_final=not_run`, 원입력·원출력·catalog·policy의 해시, `decisions`를 둔다. 각 결정은 `candidate_id`, `source_evidence`, `before`, `after`, `rule_ids`, `reason`, `ai_review_status`를 갖는다. before/after는 route·target·exclusion_code의 동일한 세 요소이고, ai_review_status는 `reviewed / pending`으로 제한한다. reviewed는 AI 검토 완료 표시이며 사용자 승인 또는 기계적 의미 증명이 아니다. pending이 하나라도 남으면 준비 미완료 unavailable로 동결·실행을 차단한다. 선언하지 않은 필드는 허용하지 않는다.

검증기는 도출 자료의 원문·catalog·policy 연결과, 도출 자료의 새 결정이 기대표 결정과 같은지 확인한다. 이는 **기대표의 내부 정합성 검사**이며 의미적 정답을 증명하지 않는다. 새 정책과 구 기대표가 섞였으면 모델의 분류 오류로 처리하기 전에 준비 자료의 오류로 차단한다.

공개 source-only catalog에는 target·route·정답 규칙·승인 정보를 추가하지 않는다. private 도출 자료와 기대표는 전송하지 않는다. 204개 후보의 ID·순서·statement·인용과 catalog 해시를 유지하는 안이다. 별도의 의미 결함을 발견하면 이번 변경에 섞지 않고 별도 버전의 자료 개정으로 기록한다.

## 9. 향후 로컬 회귀 검사와 완료 조건

다음은 **검사 계획**이며 이번에 실행한 테스트가 아니다. 향후 별도 적용 폴더에서 작성한 가상 시험 출력과 실제 모델 원응답을 구분해 실시한다.

| ID | 검사 대상 | 기대 결과 |
|---|---|---|
| T01 | R1-B 5개 후보의 새 기대 | §4의 3개 변경·2개 유지와 일치 |
| T02 | R1-B 나머지 26개 후보 | 기존 대응 전부 유지 |
| T03 | 6쌍 204개 후보와 도출 자료 | 변경12·유지192를 근거와 대조. 무단 차이0 |
| T04 | other 24개 언급·21개 항목 | ID 묶음·관계·상태·blocking·인용 합집합 유지 |
| T05 | “실제로는 미실행”과 “이번에 실행하지 않는 범위” | 전자는 actual_execution, 후자는 not_open. 어미만으로 판단하지 않음 |
| T06 | “기준을 만든다”와 “기준은 실행 결과가 아니다” | 전자는 transformation, 후자는 actual_execution |
| T07 | 같은 인용의 R2-B OC24/25/26/27 | 준비·결과 증거·정확성 일반화·효과 일반화를 분리 |
| T08 | R3-B OC21/29/30/31/32 | 의도·준비·범위·결과 증거·범위 구분과 §5 대응 유지 |
| T09 | 새 규약을 따르는 정상 작성 예시 | 관계·정책 passed. 실제 모델 성공 수에 더하지 않음 |
| T10 | 새 기대에 비해 OC18/24만 transformation으로 만든 예시 | 두 후보의 target 차이를 구체적으로 표시하고 failed |
| T11 | 새 기대에 비해 범위 제한을 actual_execution으로 만든 예시 | route 차이와 RB05를 표시하고 failed |
| T12 | 결정 누락·중복·없는 ID, 빈 자료로 위장 | 구조 또는 준비 관문에서 거부. 묵시적 보완 금지 |
| T13 | 구0.4 규약·기대표와 새0.5 규약 혼합, 정책0.2·도출 자료의 해시 불일치 | 연결 오류 failed, 모델 의미 오류와 구분 |
| T14 | 필수 기대표·도출 자료 누락, 도출 자료 pending, catalog_gaps | unavailable, 후속 실행·채택 차단 |
| T15 | route 차이의 파생 null과 여러 후보 차이 | 후보별 주요 차이를 모두 고정 순서로 표시하고 중복 오류 계산 방지 |
| T16 | 제외 후보의 보고서 표시 | 원래 statement·인용·이유·제약 계속 표시 |
| T17 | 공개 모델 본문과 private 정보 | ID별 기대·도출 자료·승인 binding 유출0 |
| T18 | R3-B 승인 경계의 정상·오류 예시 | undetermined·recognized·preparation_only와 전용 open·비차단 유지. 명확성 explicit/absent 변경이나 미확정 행 삭제 거부 |
| T19 | 승인 대상 해시 불일치·C로의 확대·전체 승인 선언 | 한정 승인 적용 거부, 전체 user_final=not_run 유지 |
| T20 | 현행 실패 raw 보존과 버전 불일치 | 원본 바이트·해시·failed 불변. 0.4 원raw를 0.5 응답으로 채택하지 않음 |
| T21 | 진단 JSON→controller→MD 표시 | ID·기대/실제·규칙·인용·판정 범위를 보존하고 AI 대조와 사용자 확인 분리 |

T10 등은 과거 원응답을 바꾸는 대신 대상 결정을 옮겨 적은 **새로운 작성 회귀 자료**로 만든다. 별도 ID, 원자료 참조, 변경 이유, 실제 모델 산출물 아님을 기록한다. 현행 raw의 새 기준 재채점이나 실제 모델 재평가는 이번에 수행하지 않는다. 이전 failed는 새 작성 예시가 통과해도 유지한다.

구현 완료에는 새 폴더에서 T01~T21과 필요한 기존 전체 검사를 실제로 통과할 것, 204개 후보의 근거 대조, R3-B·승인·중단 제어 회귀 확인, 원본 보존, 결과 문서 정합성이 필요하다. 21은 검사 주제 수이며 실제 assertion 수나 모델 호출 수가 아니다.

**실제 모델의 일관성 개선 확인은 별도 단계**다. 향후 현재 환경·전송 사전검사 후 새 고정 6쌍×3회를 실행해야 확인할 수 있으며 이번 승인 범위에는 포함하지 않는다. 비용 최적화를 위해 질문·평가 수를 바꾸는 안도 추가하지 않는다.

## 10. R3-B·승인 범위·이력 보호

| 보호 대상 | 유지 내용 |
|---|---|
| R3-B 명확성 | `explicit_future_comparison_proposal.status=undetermined` |
| R3-B 의도 | `future_comparison_intent.status=recognized` |
| R3-B 준비 | first_action.kind=expected_value_preparation, 허용 aligned, transformation.state=preparation_only |
| R3-B 불확실성 | 명확성 전용 행 open·blocking=false, summary에 유지 |
| 방법·수행·실물 | optional, not_run/unverified, 실물 동일성 open·no_merge_no_delete 범위에서 비차단, 변환으로 해소하지 않음 |
| 한정 승인 | R1/R2-B는 M07-DEC-01·03, R3-B는01·02·03. 정확한 원입력/원출력 해시와 승인 근거에만 적용 |
| 미승인 범위 | C·새 other·U01/U02·전체 M07·전체 출력의 user_final은 not_run |
| 현행 실험 | 실제1·유효0·실패1·미실행17, R3-B 실행0 유지 |

새 규약 적용 시 구 승인 자료를 수정하지 않고, 원입력·원출력과 한정 쟁점이 같음을 확인하는 버전 연결 자료를 새 파일에 만든다. 이 연결은 새 other 분류에 승인을 추가하는 수단이 아니다. 새 private 기대표를 사용자 최종 승인으로 올리지 않는다. 전체 판정·실패 면제·C 전파를 허용하지 않는다.

현행 [승인 연결 자료](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/plan-v04/approval-bridge.json)와 [승인 범위·미확인 목록](../../PUBLICATION.md#omitted-evidence)을 보존한다. 이번 문서 작성 요청을 U01/U02 또는 새 분류의 최종 의미 승인으로 취급하지 않는다.

## 11. 후속 순서와 남은 한계

1. 이 분류안을 별도 폴더에 적용하는 단계에서 공개 규약·버전 연결·12변경/192유지의 private 도출 자료·기대표를 함께 갱신한다.
2. 진단 표시와 검사 관문을 맞추고, 작성 예시로 위 회귀 검사와 기존 전체 로컬 검사를 수행한다. 준비 자료 오류와 모델 답변 불일치를 별도로 보고한다.
3. 비교 의도 U01과 실행 준비 지연을 독립된 잔여 과제로 다룬다. 이번 target 규칙만으로 해결됐다고 표시하지 않는다.
4. 실제 모델 평가 단계에서는 현재 환경·전송 사전검사와 고정 실행 계획을 다시 연결한다. 이전 실패 폴더를 재사용하지 않는다.

본안은 알려진 개발 자료에 근거한 정의 보완이다. 새로운 문장에서도 분류가 일관되는지, 모델이 규칙을 따르는지, 후보가 완전한지, 일반 정확도가 개선되는지는 미검증이다. 전송 전 11분 이상 걸린 실행 준비 지연도 미수정이다.

## 12. 이번 문서 산출물의 완료 조건

- 5개 후보의 사실·구 기대·실제 출력·새 기대·근거 규칙을 구분한다.
- 공개 prompt, 검증 진단, 기대표 도출 자료가 RB01~RB06을 공유한다.
- 작업·수행 상태·확정 조건을 구분하고, R1-B 3개 변경·2개 유지와 주변 총12개 변경의 이유를 제시한다.
- R1-B 정상26, other24언급/21항목, R3-B 미확정·한정 승인의 보존 조건을 명시한다.
- 검사 계획과 실행 결과를 혼동하지 않는다. 이번 제품 구현·제품 로컬 검사·probe·실제 모델 호출은0이다.
- 기존 자료는 새 MD에서 참조하고 구 원본·원응답·failed 판정을 수정하지 않는다. 문서 점검과 원본 해시 대조 결과는 [문서 점검·보존 기록](document-check-v02.md)에 별도로 남긴다.
