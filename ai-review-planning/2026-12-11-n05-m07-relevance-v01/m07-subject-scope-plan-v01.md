# M07 대상·범위·일반화 관련성 보완안 0.1

**2026-12-11 Asia/Seoul · M1 미완료 · N05-P3 · 설계 제안 완료 · 제품 적용·회귀·실제 재평가 미실시.**

## 1. 권고와 판단의 지위

**같은 단어보다 ‘어떤 대상의 어떤 사실인가’를 먼저 판별하고, 일반화 한계에는 현재 검토와의 연결 근거를 요구한다.** OC-0034는 두 입력 행이 가리키는 실물의 동일성으로 연결하도록 기대표 수정안을 제안한다. OC-0015는 전체 실물 수를 뜻하며, 현재 이름 표기·행 보존 검토의 대상 지표가 아니므로 제외 유지안을 제안한다. 제외는 원문 삭제나 사실 해소가 아니다.

현재 개발 기대표는 두 항목 모두 excluded/outside_relevance다. 새 제안은 **결정 1개 변경, 1개 유지·이유 보완**이다. 실제 자동 판정은 기존 failed 그대로다. 새 제안의 의미 권위는 `AI_development_expectation`, 사용자 최종 확인은 `not_run`이다. 사용자의 이번 “권고대로 진행”은 기준 검토와 보완안 작성의 지시로 연결하며 아직 제시하지 않은 새 의미 결론의 사전 승인으로 보지 않는다.

기존 실패를 설명하는 세 요소를 분리한다.

- **확인된 사실:** 실제 R3-B는 OC15를 other/generalization_limit, OC34를 existing/physical_identity로 답했고, 당시 기대표와 달라 failed였다.
- **규칙의 공백:** O04의 ‘명시적인 일반화 한계’는 넓고 O07의 관련성 경계는 충분히 구체적이지 않다. OC15의 실제 답변은 이 문구로 설명 가능하다.
- **기대표 검토:** OC34를 ‘현재 행 수 계산에 불필요’하다는 이유로 제외하면, 비차단이라는 이유만으로 기존 동일성 사실을 지우지 말라는 O02/O07과 문맥이 어긋난다. 이는 모델을 고치기 전에 기대표를 재검토할 이유다.

원문과 실제 이유는 [근거 대조](evidence-review-v01.md)에 인용했다. 모델 내부 원인을 입증했다고 주장하지 않는다.

## 2. 비교한 대안

| 안 | 장점 | 단점·위험 | 권고 |
|---|---|---|---|
| 명시된 모든 한계를 other로 남김 | 누락 위험이 작고 O04의 넓은 문구와 가까움 | 목표와 무관한 실제 수량·보관 위치까지 늘어남. ‘일반화할 수 없다’는 표현만으로 관련성이 생김 | 단독 기준으로 비권고 |
| 현재 첫 행동에 꼭 필요한 미확인만 남김 | 목록이 짧고 판단이 간단함 | 전체 효과·빈도·정확도 한계와 비차단 동일성까지 없어질 수 있음 | 비권고 |
| **대상·범위를 구분하고, 목표·선택된 행동·그 효과 주장과 관련된 한계를 보존** | 비차단 한계는 남기면서 무관한 확장을 구분함. 같은 사실은 기존 차원에 연결 | 관련성 자체는 의미 판단이며 자동 구조 검사만으로 증명할 수 없음 | **권고** |

세 번째 안은 비용 절감을 위한 축약이 아니다. 같은 문맥에는 같은 기준을 적용하고, 기준이 틀렸을 때 수정 근거를 드러내기 위한 것이다. ‘새 요구를 만들지 않는다’와 ‘관련된 한계를 기록하지 않는다’도 다르다. 일반화 한계의 기록만으로 별도 수행 과제나 현재 차단 조건을 만들지 않는다.

## 3. 대상·범위와 관련성 정의

### RB09 — 같은 사실의 문맥

각 후보가 직접 말하는 **대상, 범위, 속성/지표, 시점, 연결 과제**를 원문에서 확인한다. 이 항목들은 의미 대조 기준이며 새 필수 모델 출력 필드를 뜻하지 않는다.

- 데이터 행 수는 파일의 기록 개수다. 실제 공구 수는 현실 대상의 개수다. 두 행이 같은 공구를 가리키는지는 두 기록 간 동일성 관계다. 숫자나 ‘수’라는 말이 같아도 서로 대체하지 않는다.
- 같은 과제의 설명·영향·방법·비차단 이유에 나오는 지시 표현은 그 과제 문맥에서 해석한다. OC34에서는 두 행과 인계된 동일성 과제가 직접 연결된다.
- 같은 문장이나 인용에 같이 나왔다는 이유로 다른 후보의 사실을 가져오지 않는다. 반대로 근거가 있는 지시 표현을 문맥에서 떼어 낱말만 분류하지 않는다.
- 같은 사실이 기존 physical_identity 등에 표현돼 있으면 existing으로 연결한다. 현재 비차단 여부는 그 사실의 보존 여부와 다르다. 이름·위치 문자열·변환 성공으로 실물 동일성을 해소하지 않는다.
- 대상이 원문으로 결정되지 않으면 추측으로 physical_identity나 outside_relevance를 고르지 않는다. 관련성 자체가 미정이면 O06, 후보 분해·대상 준비가 미완료면 기존 준비 pending/catalog_gaps 경로를 사용한다. target 선택의 어려움을 관련성 미정으로 위장하지 않는다.

### RB10 — 검토와 연결되는 일반화 한계

일반화 한계는 다음 두 조건을 모두 충족할 때 other/generalization_limit으로 남긴다.

1. 예시 밖 적용성·정확성·분포·효과 등의 미확인 또는 증거 한계가 원문에 명시돼 있다.
2. 그 속성/지표가 **사용자 목표, 선택된 현재/후속 행동, 또는 그 행동의 입력 범위·품질·효과에 관한 실제 검토 주장**과 연결된다. 무엇을 과도하게 일반화하면 안 되는지 구체적으로 설명할 수 있어야 한다.

연결 근거는 해당 한계 문장의 ‘알 수 없다’라는 표현 자체만으로 만들지 않는다. 같은 문서·목록에 등장한다는 사실도 충분하지 않다. 원문에 없는 목표·후속 행동·효과 주장을 만들어 연결하지 않는다.

이 D11에서는 표기 규칙의 예시 밖 적용, 공백 빈도, 처리 정확성, 정리 효과·시간 절감, 같은 입력 필드의 전체 내용에 대한 일반화는 관련된다. 전체 공구의 현실 수량이나 실제 보관 위치는 별도 조사 목표가 없고 표기·행 보존의 품질을 뜻하지 않는다. 다만 사용자 목표가 실제 재고 수량 검증으로 바뀐다면 동일한 수량 미확인의 관계를 새 범위에서 다시 판정해야 한다. **‘수량은 항상 제외’ 같은 키워드 규칙을 만들지 않는다.**

원문에 명시된 기존 동일성 과제는 RB09/O02에서 별도로 보존한다. RB10의 일반화 관련성 기준을 통과시키려고 기존 차원의 사실을 other로 옮기지 않는다. 범위 밖 사실의 제외 이유도 ‘비차단이라서’가 아니라 어떤 지표가 어떤 목표와 연결되지 않는지 설명한다.

## 4. 두 후보의 제안 기대값

| 대상 | 원문에서 구분한 사실 | 현재 기대 | 다음 버전 제안 | 표시·과제 처리 |
|---|---|---|---|---|
| R3-B OC-0015 | 예시 두 행은 전체 목록의 현실 실물 수를 증명하지 않음 | excluded / null / outside_relevance | **같은 결정 유지**, RB10에 맞춰 이유 보완 | 미확인 사실은 원문·결정 기록에 보존. 새 other나 수량 확인 과제 생성 없음 |
| R3-B OC-0034 | 동일성 과제의 두 입력 행이 한 실물인지 여러 실물인지 모름 | excluded / null / outside_relevance | **existing / physical_identity / null로 변경 제안** | 기존 open·비차단 동일성에 연결. other 중복·실물 수 확정·행 병합 없음 |

OC15의 제외 권고는 0.6 문구만으로 확정된 유일한 정답이 아니다. 다음 버전에서 관련성 경계를 구체화한 **정책 선택**이다. OC34는 같은 과제의 문맥에 근거한 **기대표 수정 제안**이다. 둘을 모두 모델 오류나 모두 기대표 오류라고 묶지 않는다.

현재 원응답을 이 제안과 문서상 대조하면 OC34의 차이는 해소될 방향이지만, OC15의 other 분류와 파생 묶음 차이는 남는다. 이번에는 새 검증기로 원응답을 재판정하지 않았고 실패를 통과로 바꾸지 않았다.

## 5. 프롬프트·출력·검증기 변경 계획

### 모델에 전달할 정책 문안 — 미적용 초안

다음 문안은 O02/O04/O07을 구체화한다. 기존 RB01–RB08의 실행/관찰·준비·범위·미래 의존 구분과 충돌 우선 규칙은 유지한다. 실제 ID와 private 기대값은 모델 요청에 넣지 않는다.

```text
RB09 — Identify the asserted entity, scope and property in source context.
Distinguish dataset row count, population-wide physical quantity and the
identity relation between the specific records under discussion. Shared
wording does not make them the same fact. Resolve references using the
linked task and its source-supported context; do not import a neighboring
candidate's independent claim. Connect a fact to an existing dimension only
when that dimension represents this same fact. Nonblocking does not mean
irrelevant or resolved. Preserving rows or matching names does not establish
physical identity.

RB10 — Require a source-supported relevance link for generalization limits.
Keep an explicit limit as other/generalization_limit when its property is
about the stated goal, a selected action, or that action's input population,
quality or effect. Identify what claim the limited evidence cannot support
beyond the examples. A negative limitation alone, shared vocabulary or
presence in the same document does not establish that relevance link.
Do not invent a goal, selected step or quality claim to create the link.
Keep relevant prevalence, applicability, accuracy, time and effect limits
even when they do not block the bounded current preparation.
Exclude an unrelated real-world property with outside_relevance and a
specific scope-based reason, while retaining the source statement and all
binding constraints. A retained limit does not itself create a new required
task. Never use a keyword rule that always includes or excludes quantities.

Apply existing O06 and catalog-preparation rules when the source cannot
resolve relevance or the candidate-owned fact. Keep one decision per
candidate, existing citation/group rules, and separate user final review.
In reason, briefly identify the candidate's fact and the source-supported
connection or missing connection. A rule name or self-declared confidence
is not evidence of semantic correctness.
```

### 구체적인 변경 대상

| 대상 | 후속 적용 내용 | 유지할 것 |
|---|---|---|
| `plan-v06/prompts/other-policy.txt`의 별도 새 버전 | O04에 RB10의 관련성 조건, O07에 비차단과 무관함의 차이, RB09/10 추가 | 원문 근거·후보별 단일 결정·기존 차원·묶음·충돌·미결 차단 |
| `meaning-comparison.txt`, `meaning-rubric.txt` | 같은 사실·대상 범위·일반화 연결에 대한 지침과 이유 대조 기준 동기화 | R3-B 보호 및 일관성→정확성→비용 우선 |
| `meaning-output.schema.json` | 새 의미 버전 상수·설명 일치 | decision의 candidate_id/route/target/exclusion_code/reason 및 items 구조 유지. 자기 채점 필드 추가 없음 |
| private expected/derivation 및 스키마 | OC34 before/after 변경, OC15 유지 이유 보강, rule_ids에 RB09/10 허용 | authority=AI_development_expectation, user_final=not_run, before는 실제 보존된 v06 기대 참조 |
| `candidate/v06/expected.mjs`, contracts의 새 버전 | 새 정책·도출·기대표 버전/해시·이전 기대 연결 검사 | 단일 결정, 인용 정확성, pending·누락·gap 차단. 자연어 키워드 분류기 추가 없음 |
| coverage/diagnostics/report의 새 버전 | 현재 구체적 후보·묶음 차이와 기대/실제 이유 표시 유지, 새 정의/버전에 연결 | failed 우선, 검사 자체 호출 0과 평가 호출 구분, 사용자 승인과 개발 기대 구분 |
| request builder·subject index·pins·계획·승인 bridge | 새 문안·버전·해시 정합성 및 private 자료 전송 금지 검사 | 원입력/원출력의 동일성, B에 한정한 기존 승인, C/other의 새 승인 없음 |

현재 출력 구조로 대조가 가능하므로 새 의미 자기 신고 필드를 늘리지 않는다. 후보 목록의 ID·순서·statement·기본 인용과 원문은 우선 그대로 유지하고 전체 문맥 읽기를 명시한다. 관련 문맥은 이 근거표와 private 도출 이유에서 추적한다. 구현 시 후보가 그 자체로 복합적이거나 부족하다고 확인되면 임의로 순정답을 만들지 않고 별도 준비 검토를 남긴다.

제안 버전은 **판단/의미 0.7, other 정책·private 기대/도출 0.4**다. 실행 제어 버전은 별도 축이며 이번에 바꾸거나 새 모델·전송 설정을 선택하지 않는다. 아직 어떤 새 제품 버전도 적용·동결하지 않았다.

### 자동 확인과 남는 한계

자동 검사는 버전·해시, source 인용, 후보 포괄성, route 관계, 정해진 기대 벡터와 묶음, 승인 연결, 실패 차단을 확인한다. 대상 지시어의 의미나 일반화 한계의 타당성을 일반적으로 증명하지 않는다. `reason`에 관련 문구가 있다는 이유로 의미 통과를 선언하지 않는다. 관련성·같은 사실 여부·후보 누락은 원문 대조와 사용자 최종 확인을 분리해 남긴다.

## 6. 기대표와 인접 사례 영향

현재 6쌍의 후보는 204개, existing 99·excluded 81·other 24, other 묶음 21개다. 제안된 OC34 한 개만 바꾸면 existing 100·excluded 80·other 24·묶음 21이 된다. 이 숫자는 **계획상 산술 결과**이며 새 기대표가 실제로 작성됐거나 204개의 의미를 새로 확정했다는 뜻은 아니다.

24개 일반화 후보와 실물 관련 인접 후보를 원문 문장·기대 연결로 대조했다. [근거표](evidence-review-v01.md)에는 OC14(전체 입력 내용), 빈도·시간·효과·정확성, 동일성, 실제 보관 위치의 경계를 남겼다. 기존 일반화 24언급/21묶음은 유지 권고이며, 구현 시 새 모순이 드러나면 숫자 보존을 위해 무시하지 않는다.

이번 계획의 의도된 결정 변경은 OC34 한 개다. 나머지 203개는 유지 대상으로 대조하고 추가 변경이 필요하면 근거·영향을 따로 기록한다. 계획 수치를 검사기 코드에 보편 규칙으로 하드코딩하지 않는다. 고정 회귀 자료의 예상 변화만 검사한다.

## 7. 완료 조건과 다음 단계

이번 **기획 완료** 조건은 두 후보의 근거·대안·권고, 같은 정의의 프롬프트/기대표/검사 계획, 인접 정상 경계, 미확인·승인 범위, 원본 보존 및 문서 정합성을 남기는 것이다. [경계 검사 계획](boundary-check-plan-v01.md)은 향후 확인할 내용이며 이번 통과 결과가 아니다.

후속 **적용·로컬 검사 완료**는 별도 폴더에서 새 문안·버전·해시·기대표 도출을 연결하고, 계획된 정상/오류 회귀와 해당 변경에 필요한 기존 검사를 통과했을 때다. 다음 실제 평가의 준비 완료는 그 뒤 현재 실행 제어 연결·환경/전송 조건을 확인하는 별도 단계다. 과거 1519/1519를 변경된 코드의 검사 결과로 재사용하지 않는다.

실제 의미 정확성·3회 일관성은 이후 새 실행으로 확인한다. 이번 원응답을 새 버전과 비교하는 회귀는 원본 재판정 기록일 뿐 새 모델 호출 성공이나 반복 일관성의 증거가 아니다. 중단된 실행의 남은 13건에 새 버전을 이어 붙이지 않는다.

AC02/03에는 대상 분류·근거 해석 보완을, AC04/05에는 실패 미채택·표시 보존을, AC06에는 제한 승인·자동 재시도 금지를, AC07/08에는 미평가와 새 기준의 비교 영향 구분을 연결한다. AC01의 요청 범위 보존도 유지한다. 이번에 완료로 바꾼 AC는 없다.

권고 순서는 **별도 적용·로컬 검사 → 현재 경로 연결 및 새 실행 조건 확인 → 고정 반복 평가 → 영향받는 기존 비교·사용자 의미 확인·M1 종합**이다. 전체 72건·제어 12개의 재실행은 변경 영향에 맞춰 범위를 정한다. 독립 자료 검증은 연기 상태를 유지한다.
