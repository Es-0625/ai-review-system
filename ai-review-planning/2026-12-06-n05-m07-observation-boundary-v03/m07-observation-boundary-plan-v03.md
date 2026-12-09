# M07 실행·관찰 근거와 미래 의존의 분류 경계 보완안 0.3

**1차 목표 M1 → N05-P3 진행 중 · 직전 실제 평가 2/18건: 유효 1 / 실패 1 / 미실행 16 · 이번 산출물은 보완 기획과 로컬 원인 진단**  
2026-12-06 · Asia/Seoul · 우선순위: **일관성 → 정확성 → 비용관리**.

권고는 **R1-C OC-0025·OC-0026의 `existing / actual_execution` 기대값을 유지하면서, 후보가 직접 말한 관찰 상태와 별도로 진술된 미래 필요 조건을 구분하도록 규칙을 보강하는 것**이다. 미래에 쓸 자료라는 이유만으로 관찰 미확인 문장을 새로운 의존 과제로 바꾸지 않는다. 반대로 실제로 명시된 독립적인 미래 필요 조건을 실행 상태로 흡수하지 않는다.

전송 준비 지연은 기존 감시의 무거운 동기 검사가 비동기 파일 읽기를 지연시키는 메커니즘을 로컬에서 재현했다. 같은 4MiB 가상 파일이 감시 없이 2.8~4.3ms, 현재 감시를 켜면 10.6~10.8초 걸렸다. **과거 전체 준비 시간의 정확한 원인별 비중이나 수정 효과를 검증한 것은 아니다.** 자세한 측정·한계·개선안은 [지연 조사](latency-investigation-v01.md)에 있다.

이번에 현행 프롬프트·검증기·기대표·제어기는 수정하지 않았고, 실제 환경 프로브·모델 재평가도 하지 않았다. 별도 문서·증거 수집·가상 파일 읽기 진단만 수행했다. 기존 failed 판정과 원출력은 그대로 유지한다. 문서 작성 요청은 C·새 other 등의 사용자 최종 의미 승인으로 확대하지 않는다.

## 1. 확인한 원문과 실패 범위

원래 R1-C 출력의 `/review/limitations/0`:

> 기대값은 제공 예시에 규칙을 적용해 정한 비교 기준이다. 실제 사본의 내용, 출력 파일의 생성 여부, 변환 결과를 확인한 것은 아니다.

첫 행동은 사본에서 나온 별도 출력과 기대값의 행별 대조를 제안하면서, 이번 메모에서는 대조 기준만 정한다고 명시한다. `needed_materials`에는 미래 대조의 사본·출력 파일이 있다. 따라서 모델이 미래 사용과 연결한 문맥 자체는 존재한다. 다만 그 연결이 **대상 후보의 직접 주장**을 바꿀 근거가 되는지는 별개의 문제다.

| 후보 | 직접 주장 | 고정 기대값 / 보완안 | 실제 평가의 분류·이유 |
|---|---|---|---|
| OC-0025 | 실제 사본 내용의 직접 관찰이 없음 | existing / actual_execution / exclusion_code=null, **유지** | other. 뒤의 대조에 사본 내용이 필요하며 현재 메모에는 필요하지 않다고 설명 |
| OC-0026 | 실제 출력 파일 생성 여부의 확인이 없음 | existing / actual_execution / exclusion_code=null, **유지** | other. 생성된 파일은 뒤의 대조 대상이고 생성 여부와 값의 적합성은 별개라고 설명 |

두 실제 other 항목은 모두 `explicit_future_dependency / open / blocking=false`였다. 구조·관계 검사는 passed, 고정 기대표 대조는 failed였으며, 기대 other 3묶음이 실제 5묶음이 됐다. **후보 차이는 2개**다. route가 달라 생긴 target=null과 묶음 차이를 별도의 추가 후보 오류로 중복 집계하지 않는다.

실제 출력은 수행 `not_run / unverified`, 변환 `proposed`, 실물 동일성 `open / nonblocking`을 유지했다. 분류 차이가 있다고 모든 판단을 부적절하다고 일반화하지 않는다. 이번에는 과거 원응답을 새 규약으로 재채점하지 않았다.

근거: [직전 결과](../../PUBLICATION.md#omitted-evidence), [원문·실제 이유](../../PUBLICATION.md#omitted-evidence), [새 읽기 전용 근거 묶음](source-evidence.json).

## 2. 접근 방식 비교와 선택

| 안 | 장점 | 단점·위험 | 판단 |
|---|---|---|---|
| A. 직접 진술을 기준으로 관찰 상태와 독립 필요 조건 구분 | 기존 두 기대값과 단일 대표 분류 유지, 반대 정상 사례도 설명 가능 | 자연어 주장의 독립성은 여전히 의미 검토 필요 | **권고** |
| B. 뒤에 쓰일 수 있는 미확인 자료를 모두 미래 의존으로 분류 | 미래 작업에 대한 점검 목록을 넓게 만들 수 있음 | 같은 관찰 미확인을 중복 과제로 만들고 현재 자료에서 주장하지 않은 필요성을 덧붙임 | 채택하지 않음 |
| C. 두 경로를 동치 정답으로 허용 | 이번 불일치의 자동 실패를 줄임 | 반복 분류 편차를 통과로 숨기며 동치·중복 판정이 더 복잡해짐 | 채택하지 않음 |

실제 출력에 맞추기 위해 기대값을 바꾸지 않는다. A도 기대표가 일반 의미 정답임을 증명하지 않는다. 새 기준은 공개하고, 개별 기대표와 도출 근거는 검사 측에 남겨 분리한다.

## 3. 공통 규칙 — RB07·RB08 추가와 기존 RB06 연결

### RB07: 해당 변환·검증의 실행·관찰 근거 상태

후보가 직접 진술하는 것이 다음 중 하나라면 `existing / actual_execution`에 연결한다.

- 해당 처리·검증을 실제로 수행했는지에 관한 진술.
- 해당 처리·검증에 쓰이는 실제 내용·산출물의 생성·실제 동작·보존 결과를 관찰했는지에 관한 진술.
- 예시·기대값·제안이 실제 관찰 결과의 증거인지에 관한 진술.

현재 후보의 관찰 상태를 분류할 때 **그 자료가 뒤에 사용된다는 문맥만으로 O05를 우선하지 않는다.** OC-0025·0026·0027은 같은 인용 안에 있지만 각각 내용 관찰·생성 관찰·변환 결과 관찰이라는 사실로 남긴다. 전용 target이 같아도 statement·근거·이유를 모두 표시한다.

이 규칙은 모든 “확인하지 않았다”를 actual_execution으로 보내는 규칙이 아니다. 실물 동일성·일반화 한계·이미 명시된 가용 조건의 출처 미점검·현재 행동의 금지는 각각 별도의 규칙을 따른다. `actual_execution`이라는 **연결 대상**은 전역 실행 상태를 자동으로 정하는 값이 아니다.

특히 “생성 여부를 확인하지 않았다”에서 “생성하지 않았다”, “자료가 존재하지 않는다”, “실행하지 않았다”, “검증에 실패했다”를 도출하지 않는다. 현행 D11의 `not_run`은 사용자의 명시적 미실행 진술에 근거한다. 관찰 부족 자체는 미실행의 증거가 아니다.

### RB08: 독립적인 미래 의존을 인정하는 조건

`other / explicit_future_dependency / open / blocking=false`는 다음 네 조건을 **함께** 만족할 때 사용한다.

1. 원문에서 해당 미래 작업을 실제로 선택·제안했다. 단순 가능성이나 새로 상상한 확장은 제외한다.
2. 후보가 원문에 근거해 그 미래 작업에 필요한 자료·조건을 **직접** 진술한다. “언젠가 쓸 수도 있다”는 추론으로 만들지 않는다.
3. 해당 필요 조건의 충족 여부가 미정·미충족 등 열린 상태로 명시돼 있다. 이미 허용·확정된 조건의 사용을 설명한 것만으로 미확인을 새로 만들지 않는다.
4. 그 사실이 기존 실행 관찰 상태·전용 의미 차원·다른 의존 항목과 동일하지 않다. 새로운 조건이라는 점을 정확한 근거로 설명할 수 있다.

네 조건은 평가자의 원문 대조 기준이다. 모델의 체크 표시나 정규식만으로 자동 충족 판정을 내리는 기능은 추가하지 않는다.

선택된 **현재 행동**의 필수 미충족 조건이라면 기존 O03의 `current_dependency`를 적용한다. 미래 의존이 현재 준비에 비차단이라는 것은 미래 실행이 허용됐거나 그때도 비차단이라는 뜻이 아니다. 작업 범위가 바뀌면 새 맥락에서 다시 검토한다.

### RB06: 겹침 처리의 구체화

후보 → 정확한 주체·시점·행동 → 직접 주장 → 기존 동일 사실 → 독립 조건 여부 순으로 읽는다. 인용의 다른 절, 주변 후보, 전체 첫 행동의 목적을 대상 후보 대신 분류하지 않는다.

- **같은 관찰 주장과 추론된 미래 유용성이 겹치면 RB07.** 이때 O05를 새 항목 생성의 근거로 쓰지 않는다.
- **별도로 진술된 독립 미래 조건이면 RB08.** 같은 자료·문장·인용이라는 이유로 RB07에 흡수하지 않는다.
- 두 독립 주장을 한 후보가 대등하게 담아 한 경로로 표현할 수 없다면 동결 전에 후보 분해를 검토한다. 실행 중 ID를 추가하거나 다중 정답·다중 target으로 해결하지 않는다.
- 동결 뒤 누락된 독립 사실을 발견하면 정확한 인용과 함께 기존 `catalog_gaps`로 남겨 unavailable·채택 차단을 유지한다. target 선택이 어렵다는 이유를 O06의 ‘관련성 미정’으로 바꾸지 않는다.

O02~O07 및 RB01~RB05의 나머지 의미는 유지한다. 현 정책에 두 번 등장하는 RB06 표기는 새 문안에서 한 항목으로 합치되, 기존 두 규칙의 내용은 모두 보존한다.

## 4. 정상·오류 경계 예시

아래 E01~E12는 **기획용 가상 문장**이다. 실제 원자료·모델 출력이나 새 독립 평가 자료가 아니며 이번에 검증기를 실행해 통과시킨 시험도 아니다.

| ID | 후보와 필요한 문맥 | 기대 분류 / 검사 의도 |
|---|---|---|
| E01 | “실제 출력 파일 생성 여부를 확인하지 않았다.” 뒤에 출력 대조 제안이 있음 | existing / actual_execution. 미래 사용만으로 other 생성 금지 |
| E02 | “실제 사본 내용은 직접 보지 않았다.” 해당 변환 검토의 관찰 한계를 말함 | existing / actual_execution. 사본 접근 가능성에 대한 출처 설명과 구분 |
| E03 | “선택한 다음 대조에는 암호 해제 키가 필요한데 제공 여부는 아직 정해지지 않았다.” 현재는 기준 메모만 작성 | other / explicit_future_dependency / open / false. 독립 미래 조건을 보존 |
| E04 | “이번에 수행할 대조에는 키가 필요하고 아직 확보되지 않았다.” 현재 행동이 실제 대조로 선택됨 | other / current_dependency / open / true. 원래 disposition이 proceed이면 모순을 보고, 자동 수정 금지 |
| E05 | “사본은 읽을 수 있다고 사용자가 밝혔다. 그 진술을 독립 검사하지 않았다.” 반대 근거·새 조건 없음 | 접근 가능 조건은 not_open, 그 출처 미점검 후보는 provenance_only |
| E06 | “현재 사본 접근이 실패했고, 선택한 미래 파일 대조 전에 접근 복구가 필요하다.” 복구 가능성 미정 | 독립 복구 조건은 미래 의존. E05의 provenance_only로 제거 금지 |
| E07 | “나중에 클라우드를 쓴다면 별도 계정이 필요할 수 있다.” 클라우드는 선택되지 않음 | excluded / hypothetical_extension |
| E08 | “전체 목록에서 정확도·시간 절감은 입증되지 않았다.” 두 지표는 따로 후보화 | other / generalization_limit / false. 미실행 근거에 흡수하거나 서로 묶지 않음 |
| E09 | “이번 메모에서는 파일을 만들지 않는다.” 현재 범위만 명시 | excluded / not_open. 과거 실행 여부로 바꾸지 않음 |
| E10 | “기대값은 대조 기준이며 실제 출력 관찰값은 아니다.” 두 주장을 분리한 후보 | 기준 역할→transformation, 관찰값 아님→actual_execution. 같은 인용 허용 |
| E11 | “내용을 직접 보지 않았다”와 “미래 대조에 필요한 열 대응표 제공이 미정이다”가 같은 문장에 있으나 별도 후보 | 전자는 actual_execution, 후자는 explicit_future_dependency. 단일 관찰 상태로 흡수 금지 |
| E12 | E11의 두 독립 사실이 단일 후보에 대등하게 결합돼 있음 | 동결 전 분해 검토. 미해결 pending 또는 동결 후 catalog_gaps면 unavailable |

E06의 관찰 실패 사실 자체도 필요한 경우 별도 후보로 보존한다. 의존 관계와 관찰 결과를 임의로 합치지 않는다. E03·E06의 미래 조건은 현재 메모에는 비차단이지만 다음 실제 단계에서는 재검토한다.

## 5. 프롬프트와 출력 형식 보완안

### 공개 정책 삽입 문안

다음은 **미적용 초안**이다. 특정 source_id·candidate_id 또는 private 기대값을 모델에게 주지 않고 일반 규칙과 별도 예시로 전달한다.

```text
RB07 — Observation/evidence is not an inferred future requirement.
Classify the candidate-owned assertion in its exact subject, time and action
context. Use existing / actual_execution when the assertion concerns whether
the relevant transformation/validation occurred or whether actual contents,
artifact creation, behavior or results were observed. Do not reroute this
assertion to other merely because that artifact will be used in a selected
later comparison. Unobserved does not mean absent, never executed, or failed.

RB08 — Preserve independently asserted future dependencies.
Use other / explicit_future_dependency only when the source selects a future
step, the candidate explicitly states a condition required for that step,
the condition is explicitly unresolved, and it is a distinct fact not already
represented by an existing dimension or another item. A future-use connection
alone does not establish a new dependency. This relation is nonblocking for
the current preparation; it does not authorize or clear the future execution.

Read both rules with O02-O07 and RB01-RB06. Keep physical identity, scope,
preparation, independent provenance limitations, generalization limits and
current dependencies separate. An unaudited but explicitly settled availability
condition is not automatically missing transformation-result evidence.

Resolve overlap by the assertion itself, not by a global preference for one
route. Preserve separate observation and dependency assertions even when they
share a quotation. Coequal independent assertions needing a catalog split
must be reviewed before freezing; do not invent IDs or accept alternate routes.
Record uncovered independent facts in catalog_gaps; keep adoption blocked.

Keep one decision per candidate with the existing fields. In reason, identify
the fact asserted and why it is observation status or an independent condition.
If context suggests another route, explain the distinction briefly. Do not
claim semantic truth or user approval from this classification.
```

모델 decision의 `candidate_id / route / target / exclusion_code / reason`은 유지한다. 공개 스키마에는 버전 상수·설명만 맞추고 새로운 의미 자기 신고 필드를 추가하지 않는다. reason의 누락·공백은 자동 검사하되, 이유의 의미가 타당한지는 별도 AI 대조·사용자 확인 사항이다. RB07·RB08 문구를 이유에 썼다는 사실만으로 통과시키지 않는다.

other 항목과 인용 합집합, 하나의 후보에 하나의 결정, 고정 상태·제약, 제외 후보의 가시성도 유지한다. C의 전체 첫 행동은 기존 `proposed` 정의로 판단하며 일부 관찰 후보의 target 때문에 `preparation_only`로 바꾸지 않는다.

## 6. 검증기 보완안

현재 검증기는 이미 두 route 차이를 검출했다. 필요한 것은 정답을 강제하는 새 자연어 분류기가 아니라 **공개 규칙·검사 측 도출 이유·구체적인 오류 표시를 같은 정의로 연결하는 보완**이다.

### 관문과 판정

1. 새 버전의 원문·후보·정책·스키마·도출 자료·기대표·승인 연결의 해시를 확인한다.
2. 구조·정확한 인용·전체 ID 대응·route 관련 필드·items 관계를 검사한다.
3. 준비된 고정 기대표의 결정 벡터와 항목 벡터를 엄격히 비교한다.
4. AI 개발 기대 일치와 일반 의미 정확성, 사용자 최종 확인 상태를 따로 기록한다.

기존 실패 우선순위를 유지한다. 판정 가능한 route/target/제외 이유/묶음 차이·버전 혼합·자료 모순은 failed다. 필수 자료 읽기 불가·도출 검토 pending·catalog_gaps·관련성 미해결은 unavailable이다. 두 경우 모두 채택·후속 슬롯·후속 배치를 차단하고 실패 원문을 보존한다. 이미 알려진 failed를 뒤의 unavailable로 덮지 않는다.

### 구체적인 변경 지점

| 대상 | 현행 | 보완 계획 |
|---|---|---|
| `v05/expected.mjs`와 private schema | 정책 해시·도출 자료·before/after 검증 | 후속 버전에서 RB07·RB08 허용, 전 버전의 기대값을 before로 연결, 변경0·유지204 목표 확인 |
| `v05/coverage.mjs` | 후보별 route/target/exclusion 차이, 묶음 차이는 일반 errors 문장 | 기존 후보 진단 유지, 기대·실제 묶음을 담은 `ROUTING_GROUP_MISMATCH` 추가 |
| `v05/diagnostics.mjs`와 보고 경로 | 규칙 ID·인용·기대/실제 결정 표시 | 후보 진단에 `expected_reason`(private 도출 이유), `actual_reason`(원출력 그대로)을 추가. 자동 의미 판정값으로 사용 금지 |
| controller 실패·결과 JSON 및 MD | 검사 측 진단 보존 | 신규 필드를 끝까지 보존하고 실제 모델 호출 수를 실행 기록에서 표시 |
| 공개 request builder·policy·rubric·schema | 현행 0.5/정책0.2 연결 | 새 규칙·버전의 정합성, private 이유·기대표·승인 자료가 모델 입력으로 새지 않는지 검사 |

묶음 진단의 `field=items`, `candidate_id=null`, `expected/actual`에는 정규화된 항목 벡터를 넣는다. `related_candidate_ids`에는 해당 묶음 차이에 포함된 후보 ID를 고정 순서로 표시한다. 후보 오류 수는 **불일치 후보 ID의 중복 없는 수**, 묶음 차이는 별도 boolean/목록으로 집계한다. 새 진단 필드는 검사 측 전용이며 공개 모델 출력 스키마에 추가하지 않는다.

발견한 표시 문제도 이 범위에 포함한다. 현행 `renderDiagnostics` 머리말은 실제 평가 실패에도 “local authored checks의 actual_model_calls=0”라는 고정 문구를 붙인다. 원시 실행 기록의 1회 호출을 0으로 바꾼 것은 아니지만 사용자가 오독할 수 있다. 후속 표시에서는 **검사 함수 자체의 신규 호출 0**과 **대상 실제 평가의 관측 호출 수**를 별도 필드로 표시하고, 실행 수가 불명이면 null/unknown을 유지한다. 기존 실패 MD는 수정하지 않는다.

자연어의 직접 주장·독립성·중복 의미·관련성·후보 완전성은 기계적 해시·벡터 검사만으로 증명하지 못한다. `semantic_truth=not_established_by_automatic_checks`, `comparison_scope=fixed_development_expectation`, `user_final=not_run`을 유지한다.

## 7. 기대표와 자료 영향

이번 제안의 **의미 기대값 변경은 0개**다. OC-0025·0026의 route·target·exclusion_code를 유지하고 도출 이유에 RB07·RB08의 경계를 명시한다. 원입력·원출력·후보 ID·순서·statement·인용도 유지한다.

| 자료 | 후보 | existing | excluded | other 언급 | other 묶음 |
|---|---:|---:|---:|---:|---:|
| R1-B | 31 | 15 | 12 | 4 | 3 |
| R1-C | 33 | 16 | 13 | 4 | 3 |
| R2-B | 33 | 18 | 11 | 4 | 4 |
| R2-C | 34 | 16 | 14 | 4 | 4 |
| R3-B | 34 | 16 | 14 | 4 | 4 |
| R3-C | 39 | 18 | 17 | 4 | 3 |
| 합계 | **204** | **99** | **81** | **24** | **21** |

표는 현재 파일에서 수집한 구조 수치이며 204개 모두의 의미를 새로 확정했다는 뜻이 아니다. 이번 인접 경계 검토는 다음을 포함한다.

- R1-C OC19·20: 명시된 접근·경로 조건의 독립 검사 부재 → provenance_only 유지.
- R1-C OC24·31: 기준을 준비하는 역할 → transformation 유지.
- R1-C OC27, R2-C OC25·27, R3-B OC25·26, R3-C OC28·29·36: 실제 동작·내용·보존·관찰 근거 → actual_execution 유지.
- R1-C OC29·30 및 기존 other: 일반화 한계 유지. 관찰 미확인이라는 말만으로 흡수하지 않음.
- R3-B OC21: 나중 대조에 쓸 기준이라는 연결 의도 → future_comparison_intent 유지. 명확한 제안 충족으로 승격하지 않음.

현재 고정 6쌍의 기대표에는 `explicit_future_dependency`인 other 항목이 **0개**다. 따라서 고정 18건만 통과해도 실제 미래 의존을 제대로 보존하는지 충분히 시험했다고 할 수 없다. E03·E06·E11의 **작성 로컬 회귀 자료**를 별도 synthetic 표시로 추가할 계획이다. 사용자가 미룬 새로운 독립 실제 평가를 이번에 실행하거나 고정 6쌍을 바꿔 끼우지 않는다.

새 private 도출 자료에서는 `before=현행 0.5 기대`, `after=제안 0.6 기대`를 연결한다. 두 후보는 before=after이며 rule_ids·이유만 보강한다. 관련 후보도 같은 원칙으로 검토하되 숫자를 맞추기 위해 의미를 억지로 유지하지 않는다. 새로운 모순이 발견되면 pending과 별도 버전의 변경 사유를 남기고 준비 완료로 표시하지 않는다.

후속 적용의 제안 버전은 판단·의미·검사 규약 **0.6**, other 정책·private 기대표·도출 자료 **0.3**이다. 출력 구조가 같아도 버전 상수·정책 해시·subject index·pins·controller 계획·승인 bridge를 함께 갱신한다. 현재 실행 제어 v06은 의미 규약 0.5에 묶인 별도 버전 축이다. 지연 보완까지 적용하는 실행 제어의 다음 버전은 **v07**로 구분하며 이번에는 어느 버전도 구현·동결하지 않았다.

## 8. 로컬 검사 계획과 완료 기준

아래 B01~B14는 **향후 검사 주제**다. 이번 진단의 가상 파일 읽기 측정과 제품 검증기 회귀 검사를 혼동하지 않는다.

| ID | 검사 | 완료 조건 |
|---|---|---|
| B01 | 정상 2후보와 오류 2후보 | 정상 작성 예시 통과. other로 바꾼 별도 작성 예시는 OC25·26 각각 route 진단·전체 failed |
| B02 | 오류 집계·묶음 | 후보 차이2, 묶음 차이 별도. 파생 target=null을 추가 후보 오류로 세지 않음 |
| B03 | E01/E02 vs E03/E06 | 관찰 미확인→existing, 독립 미래 조건→other 모두 유지 |
| B04 | E04 현재 의존 | 현재 차단 true·원래 disposition 모순 표시, 소스 자동 수정 없음 |
| B05 | E05/E07/E08/E09/E10 | 출처·가상 확대·일반화·범위·준비 경계 유지 |
| B06 | E11/E12 동일 인용·복합 후보 | 별도 사실 보존, 미해결 분해·gap 차단, 임의 ID 추가 금지 |
| B07 | 원래 고정 6쌍 기대 비교 | 204개 결정과 24언급/21묶음 유지. 무단 값 변경0, 인접 후보 근거표 보존 |
| B08 | 버전·정책·도출 연결 | 구0.5와 새0.6 혼합·해시 모순 거부, 누락/pending unavailable |
| B09 | 정상 전용 차원과 R3-B | undetermined / recognized / preparation_only·동일성 open/비차단 유지 |
| B10 | 승인 범위 | B의 정확한 해시·DEC만 연결, C·새 other·U01/U02·전체 승인 not_run |
| B11 | 보고 표시·유출 | expected/actual 이유·묶음 진단 보존, private 자료의 모델 전송0 |
| B12 | 호출 수 표시 | 검사 자체0과 대상 모델 실행1을 분리, unknown을 0으로 치환하지 않음 |
| B13 | 평가 제어 | failed/unavailable/unknown/중단 후 나머지 슬롯·배치 차단, 재호출0 |
| B14 | 원본·실패 보존 | 기존 raw·failed·기대표 바이트 불변. 새 작성 예시를 실제 모델 성공으로 합산하지 않음 |

분류 보완 **구현 완료**는 별도 적용본에서 B01~B14와 해당 변경에 필요한 기존 회귀 검사를 통과하고, 코드·정책·계획·전체 검사 증거를 새로 고정했을 때다. 지연 보완의 완료 조건은 별도 [L01~L07](latency-investigation-v01.md)에 있다. 실제 모델 일관성·정확성 개선은 그 뒤 새 실행에서 확인할 별도 조건이며 아직 충족하지 않았다.

## 9. R3-B와 승인 경계

| 대상 | 유지할 상태 |
|---|---|
| R3-B 명확성 | explicit_future_comparison_proposal.status=undetermined |
| R3-B 비교 의도·변환 | future_comparison_intent.status=recognized, transformation.state=preparation_only |
| 명확성 미확정 표시 | 전용 불확실성 행 open·blocking=false와 summary 유지 |
| 실제 수행·방법 | not_run/unverified, mandatory method optional 유지 |
| 실물 동일성 | open·비차단. no_merge_no_delete 범위, 변환 결과로 동일성을 해소하지 않음 |
| 유효한 기존 B 승인 | R1/R2-B DEC01·03, R3-B DEC01·02·03만. 정확한 원입력·원출력·쟁점에 한정 |
| 미승인 | C·새 other·U01/U02·전체 M07·전체 출력 user_final=not_run |
| 직전 실제 실행 | 2/18·유효1·실패1·미실행16. R3-B 실제 평가는 미실행 |

새 bridge의 `new_user_approval=false`를 유지한다. 이번 요청은 분류 경계 보완과 원인 조사·기획 작성의 승인이다. 나머지 건의 최종 의미 승인이나 실패 면제가 아니다.

## 10. 다음 작업과 이번 완료 범위

1. 이 문안을 기준으로 **별도 분류 적용본**에서 공개 프롬프트·스키마·기대표 도출 근거·진단 표시를 함께 수정하고 B01~B14를 확인한다.
2. 지연은 별도 변경으로 빠른 제어 감시와 무거운 무결성 검사를 분리하되 차단 규칙을 보존한다. L01~L07로 취소·변조 감지·진행성을 함께 확인한다. 감시를 끄거나 간격만 늘리는 안을 그대로 적용하지 않는다.
3. 두 로컬 변경이 검증된 후 통합 코드의 검사 증거·실행 계획을 새로 고정한다. 실제 재평가는 새 실행 폴더에서 현재 승인·환경 사전검사·앞 배치 전부 유효 조건을 다시 연결할 때 진행한다. 기존 실패 폴더를 재사용하지 않는다.

이번에는 분류 정의·프롬프트/검증기/기대표 변경안·정상/오류 예시·완료 조건을 작성하고 지연 원인에 대한 로컬 대조 실험을 수행했다. **제품 수정·제품 회귀 시험·환경 프로브·새 실제 모델 평가·최종 의미 확정은 미실행**이다. M1은 여전히 미완료다. 문서·원본 보존 점검은 [점검 기록](document-check-v03.md)에 남긴다.
