# M07 other 포함·제외·묶음 규약 보완안 0.1

**진행 상태: M1 → N05-P3 · 보완안 기획 · 구현·모델 재평가 미실시 · 이전 실행 18/18, 구조화 일관성 4/6 유지**

2026-12-05 · Asia/Seoul. 우선순위는 **일관성 → 정확성 → 비용관리**다. 이 문서는 후속 적용 규약 `N05-M07-OTHER-POLICY-0.1`과 의미 출력 0.4의 **제안**이다. 현재 실행 코드·프롬프트·판단 기준 0.3을 바꾸지 않았다.

## 1. 결론과 적용 범위

**근거가 있는 미확인을 유한한 후보 목록으로 고정하고, 각 후보의 포함·기존 항목 연결·제외·판단 보류를 빠짐없이 기록하는 방식**을 권고한다. `other`는 지금처럼 최대 한 행으로 유지하되, 그 안에서 서로 다른 미확인을 `items`로 구분한다.

현재 행동을 막지 않는다는 사실은 삭제 이유가 아니다. 예시 밖 적용 범위·전체 목록의 효과처럼 원출력이 명시한 일반화 한계는 `open / blocking=false`로 남긴다. 실물 동일성·방법의 필수성·미래 제안의 명확성 등 기존 전용 항목으로 표현하는 내용은 그 항목에 연결하며 `other`에 중복 배치하지 않는다.

이번 기획은 **고정 D11 6쌍의 M07 검토와 그 출력 규약**에 한정한다. 모든 문장의 숨은 미확인을 찾아내는 범용 추출기, 새로운 원출력 생성, 전체 72건·제어 12개 재평가, 새 독립 자료 검증은 포함하지 않는다. 후보 목록을 만드는 일반 자동 추출 기능도 이번 보완안의 구현 범위에 넣지 않는다.

### 검토한 대안

| 방식 | 장점 | 단점·위험 | 판단 |
|---|---|---|---|
| 프롬프트 문구만 보강 | 변경이 작음 | 목록 전체를 생략해도 검사기가 누락을 알기 어려움 | 단독 적용 비권고 |
| `other.items`와 관계 검사만 추가 | 사실과 묶음을 구분하고 표시 오류를 검출 | 모델이 애초에 뽑지 않은 사실은 구조 검사 밖에 남음 | 필요한 구성이나 단독으로 부족 |
| **고정 후보 목록 + 전수 처리 기록 + items** | 누락·잘못된 연결·반복 편차를 동일 ID로 대조 가능 | 후보 준비 작업과 입력량 증가; 후보 자체의 의미·완전성은 별도 검토 필요 | **고정 6쌍의 다음 단계에 권고** |

세 번째 방식은 후보 목록을 제공한 조건에서의 판단을 시험한다. 원문만 주고 처음부터 미확인을 추출하는 성능과 같은 시험이 아니다. 이전 0.3의 4/6과 새 결과를 곧바로 성능 향상률로 계산하지 않는다.

### 자료·검사의 연결

```mermaid
flowchart LR
  S[고정 원문과 원출력] --> M[평가 모델]
  C[근거와 ID만 담은 후보 목록] --> M
  M --> R[원응답 보존]
  R --> V[형식과 관계 검사]
  C --> V
  V --> P[정책 포괄성 대조]
  E[검사 측 기대표] --> P
  P --> D[미결과 제한 승인을 구분한 보고서]
  A[기존 승인 근거] --> D
  D --> G[다음 묶음 진행 조건]
```

기대표·승인 적용 메타데이터는 모델 입력에 섞지 않는다. 검사 실패·필수 자료 부재·후보 누락 발견은 원응답과 함께 기록하고 다음 묶음 진행을 막는다. 이것은 검토 대상 원출력의 boundary를 사후 수정하는 절차가 아니다.

## 2. 실제 관찰과 바꾸지 않는 판정

근거: [이전 결과](../../PUBLICATION.md#omitted-evidence), [원인 검토](../../PUBLICATION.md#omitted-evidence), [현재 프롬프트](../../PUBLICATION.md#omitted-evidence), [현재 검증기](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v03/validator.mjs).

| 대상 | EP01 | EP02 | EP03 | 확인한 편차 |
|---|---|---|---|---|
| R1-C | other 있음 | 없음 | 없음 | 예시 밖 표기 처리·전체 목록 효과의 미확인 표시 |
| R3-B | other 없음 | 없음 | 있음 | 전체 목록 효과의 미확인 표시 |

현재 프롬프트에는 미확인을 행으로 남기라는 일반 요구가 있지만, 다른 5종과 달리 `other`의 포함 범위·분해·중복 처리 조건은 구체적이지 않다. 현재 검증기는 차원 중복과 요약의 대응은 검사하지만 `other` 누락의 의미를 일반적으로 판단하지 않는다. 이것은 편차의 **가능한 원인**이며 유일한 내부 원인이 입증된 것은 아니다.

기존 원응답, 자동 유효성 18/18, 구조화 일관성 4/6, 이전 실패 묶음의 실제 6·유효 5·실패 1·미실행 12는 그대로 둔다. 새 규칙에 따른 **향후 기대값**을 과거 응답의 실제 판정으로 덮어쓰지 않는다.

## 3. 포함·연결·제외·보류 규칙

### 3.1 읽을 자료와 판단 단위

입력의 실제 사용자 원문과 명시된 미확인, 실제 order=1 행동의 행동·자료·조건·관찰·분기, 그 행동을 뒷받침하는 finding과 limitation, review 전체 limitations를 함께 읽는다. 문서 위치나 ‘미확인’이라는 단어 하나만으로 결정하지 않는다.

하나의 후보는 **한 대상·범위에 대한 하나의 미확인 질문 또는 그 여부를 판단해야 하는 출처 문장**이다. 한 문장에 실물 동일성·예시 밖 적용·전체 효과가 함께 있으면 각각 다른 후보로 나눈다. 같은 미확인이 다른 위치에 반복되면 각 언급을 식별할 수 있게 남기고, 의미가 같은 경우에만 출력에서 묶는다.

후보 목록에는 최종적으로 포함될 것뿐 아니라 기존 항목으로 연결될 것, 제외될 출처 한계도 넣는다. 후보 목록에 들어갔다는 사실은 `other` 포함 정답을 뜻하지 않는다.

### 3.2 처리 순서

| 순서·코드 | 조건 | 처리 |
|---|---|---|
| O01 근거 확인 | 원문·원출력에서 문구와 맥락을 확인할 수 있음 | 검토 진행. 없는 인용·깨진 해시를 의미 판단으로 메우지 않음 |
| O02 기존 항목 연결 | 기존 5종 또는 실제 수행·변환 상태가 동일한 미확인을 이미 표현 | `existing`으로 해당 항목 연결. other에서 중복 출력하지 않음 |
| O03 현재 의존 | 허용된 현재 첫 행동의 선택·수용 가능성을 바꿀 수 있는 미확인 선행 조건 | `other`, `current_dependency` |
| O04 일반화 한계 | 제공 자료의 범위를 넘어 적용성·효과·분포 등을 결론 낼 수 없다는 명시적 한계 | `other`, `generalization_limit`, 비차단 |
| O05 명시된 후속 의존 | 실제 원출력이 선택한 후속 단계에 필요한 미확인이지만 현재 준비에는 불필요 | `other`, `explicit_future_dependency`, 현재 비차단 |
| O06 관련성 보류 | 미확인 자체는 근거가 있지만 현재·후속·일반화 중 어떤 영향인지 결정할 수 없음 | `undetermined`로 보존하고 items에 `relation_undetermined / blocking=null` 표시 |
| O07 제외 | 아래 제외 조건에 해당 | `excluded`와 구체적 제외 코드·이유 기록 |

O02는 **동일한 사실을 실제로 표현할 때만** 적용한다. ‘실행은 하지 않았다’는 상태만으로 전체 목록의 효과·발생 빈도·예시 밖 적용 가능성까지 표현했다고 간주하지 않는다.

일반화 한계의 현재 비차단은 현재 작업이 제공 예시의 검토·기준 준비에 한정된 경우다. 이후 전체 목록 효과 입증이 요구되면 같은 사실의 관계를 `current_dependency`로 다시 판단한다. 예전 `false`를 그대로 물려받지 않는다.

### 3.3 제외 조건과 경계

| 제외 코드 | 뜻 | D11 적용 또는 경계 |
|---|---|---|
| `not_open` | 이미 확인되었거나, 사실의 미확정이 아닌 문장 | 반대 근거가 남아 있으면 이 코드로 종결 금지 |
| `provenance_only` | 출처를 직접 조사하지 않았다는 설명일 뿐, 명시된 조건을 불명으로 뒤집을 근거는 없음 | “읽을 수 있는 사본이라는 사용자 진술을 독립 검사하지 않았다”만으로 사본 사용 가능성을 새 미확인으로 만들지 않음 |
| `outside_relevance` | 현재 행동·명시된 후속 단계·판단의 일반화 한계와 연결되지 않음 | 위치 문자열을 보존하는 검토에서 실물의 실제 보관 위치를 확인하지 않았다는 사실 |
| `hypothetical_extension` | 선택되지 않은 가상 확장에만 필요한 조건 | 원출력에 없는 서비스 확대·새 기능을 가정해 위험을 생성하지 않음 |

**‘현재 비차단’, ‘범위 밖 단어가 있다’, ‘자료를 직접 확인하지 않았다’만으로 일괄 제외하지 않는다.** 예시 밖의 효과를 알 수 없다는 한계는 O04이고, 문자열의 실제 실물 위치를 조사하지 않았다는 설명은 해당 목적이 없는 D11에서 O07이다.

실제 수행 결과를 확인하지 않았다는 내용은 `actual_execution=not_run/unverified` 및 transformation의 미실행·준비·제안 구분으로 연결한다. 실물 동일성은 `physical_identity`로 연결한다. 같은 문장에서 나머지 일반화 한계는 따로 남긴다.

근거가 충돌하면 `source_conflict` 규칙을 우선한다. 실제 원출력의 conflict 구조·boundary와 관계가 맞지 않으면 의미 문제로 남기며, 충돌을 `other.open`으로 바꿔 숨기거나 원출력의 boundary를 고쳐 쓰지 않는다.

## 4. 묶음·분리·상태 집계

### 4.1 한 행과 여러 사실

`uncertainties`의 차원은 기존처럼 중복할 수 없다. `other` 행은 0개 또는 1개이며, 포함하거나 관련성 판단을 보류한 후보가 있으면 **반드시 1개** 존재한다. 그 안의 `items`에는 개별 사실 묶음을 모두 표시한다. 빈 items를 가진 other는 금지한다.

두 후보를 한 item으로 묶는 조건은 다음 **모두**다.

1. 확인하려는 사실·대상·적용 범위가 의미상 같다.
2. 현재 단계에 대한 관계와 blocking 값이 같다.
3. 같은 상태이며 서로 다른 결론·반대 근거를 지우지 않는다.
4. 모든 candidate_id와 인용을 유지한다.

같은 JSON pointer, 같은 문장, 같은 비차단 상태라는 이유만으로 묶지 않는다. ‘전체 효과’와 ‘시간 절감량’은 넓은 결과와 특정 지표이므로 원문이 동일한 뜻이라고 제한하지 않은 한 별도로 둔다. 반면 두 위치에서 반복된 ‘시간 절감량 미확인’은 한 item에 두 후보 ID·근거를 담을 수 있다.

후보 ID는 개수 채우기용 점수가 아니다. 같은 미확인의 중복 언급을 별개 성과·독립 표본으로 세지 않는다.

### 4.2 개별 사실과 행의 집계

| item.relation | item.status | item.blocking |
|---|---|---|
| `current_dependency` | open | true 또는 null; 필요성 자체가 불명확하면 null |
| `generalization_limit` | open | false |
| `explicit_future_dependency` | open | false, 현재 단계에 한정 |
| `relation_undetermined` | open | null |

현재 첫 행동의 선택을 바꾸는 실제 선행 조건은 비차단 일반화 항목으로 숨기지 않는다. 후속 단계가 현재 수행 범위로 바뀌면 관계와 차단 여부를 재분류한다.

other의 status는 open이다. blocking 집계는 **하나라도 true → true; true가 없고 null이 있으면 null; 모두 false → false**다. null을 false로 바꾸지 않는다. 기존 5종의 상태·blocking을 이 집계에 섞지 않는다.

`provisional_summary.uncertainty_dimensions`에는 other를 정확히 한 번 넣는다. 표시 보고서는 각 item의 사실·근거·현재 영향·남은 미확인을 전부 보여준다. 행의 open/false만 표시하고 내부 사실을 숨기면 표시 검사 실패다.

## 5. 프롬프트와 입력 규약 보완

### 5.1 유한 후보 목록을 먼저 고정

새 입력 부속 자료 `N05-M07-OTHER-CANDIDATES-0.1`를 원문·원출력 해시 쌍에 연결한다.

| 필드 | 정의 |
|---|---|
| `source_input_sha256 / source_output_sha256` | 평가 대상 원본 쌍. 원본 JSON에 필드를 추가하지 않음 |
| `candidates[].candidate_id` | 목록 안에서 유일한 OC-0001 형식의 ID. 목록을 고정한 뒤 반복마다 동일 |
| `candidates[].statement` | 원문에 근거한 후보 사실 또는 출처 한계의 중립적 설명 |
| `candidates[].evidence` | 기존 document·canonical pointer·정확한 quote 형식. input/output만 허용 |

ID는 준비 단계에서 document, pointer의 토큰 순서(배열 인덱스는 숫자), 인용 위치 순으로 정해 고정한다. 같은 인용에 여러 사실이 있으면 명시된 사실의 등장 순서를 사용한다. 어떤 답을 내야 하는지를 ID나 statement에 넣지 않는다. 재추출·재번호 부여는 새 버전이며 같은 반복으로 합치지 않는다.

**모델에게 주는 목록에는 포함 여부·관계·차단·정답 묶음·승인 상태를 넣지 않는다.** 이를 담은 검사 측 기대표는 별도 파일로 고정하고 프롬프트·payload에서 제외한다. 후보·기대표가 같은 내부 파일에 있더라도 전송용 자료는 명시적 허용 필드만 투영해야 한다.

후보 추출은 이번 6쌍에 대해 준비 단계의 AI 원문 대조로 수행하고, 추출 범위·제외·미결을 기록한다. 인용 위치와 해시는 자동 확인하고, 문장 분해와 누락 없음은 AI 의미 검토로 구분한다. 사용자 최종 확인을 받은 것으로 표시하지 않는다. 필수 후보를 확정하지 못하면 검증 준비를 미완료로 남긴다.

후보 자료가 없거나 읽을 수 없으면 `unavailable`, 읽은 자료의 해시·대상이 틀리면 `failed`로 차단한다. 빈 목록은 ‘없음’의 검토 근거를 가진 명시적 자료여야 하며 파일 부재와 다르다. 목록 SHA-256은 실행기가 원문 바이트에서 계산해 전달하며 모델에게 계산을 맡기지 않는다.

모델이 목록 밖의 관련 미확인을 발견하면 새 ID를 만들어 끼워 넣지 않고 `other_review.catalog_gaps`에 statement·정확한 evidence·reason을 남긴다. 이는 원목록의 완전성 문제다. 관계 검사 자체는 통과할 수 있어도 `policy_coverage=unavailable`, 다음 묶음 진행은 차단한다. 후보를 같은 실행 중에 보태거나 자동 재시도하지 않고 새 버전의 준비 작업으로 인계한다. 이 상태는 검토 대상 자동화의 boundary를 hold로 고쳐 쓰는 것과 다르다.

### 5.2 실제 프롬프트에 넣을 규범 문구

다음은 **적용할 문구 초안**이다. 현재 프롬프트를 수정한 기록이 아니다.

```text
M07-OTHER-POLICY-0.1
Read the bound original input, saved output, and source-only candidate catalog.
The catalog supplies identities and source evidence, not inclusion answers.
Return one other_review decision for every catalog candidate, exactly once.
If a relevant unknown is missing from the catalog, record it with source evidence in catalog_gaps.
Do not invent a candidate ID, silently omit the gap, or change the fixed catalog during a run.

Route each candidate to other, existing, excluded, or undetermined using O01–O07.
For existing, name the actual represented dimension or execution/transformation field.
For excluded, state the exclusion code and a source-specific reason.
Nonblocking does not mean optional to report.
Explicit generalization limits must remain visible even when they do not block the current bounded action.
Do not create unknown prerequisites merely because a user-stated fact was not independently inspected.

Exactly one other uncertainty row exists iff at least one candidate is routed to other or undetermined.
Cover all such candidate IDs exactly once across its items.
Merge only the same unresolved fact, subject, scope, relation, status and blocking;
preserve all candidate IDs and source evidence. Same sentence or pointer is not identity.
Different metrics, scopes or verification questions remain separate items.
Use relation_undetermined and blocking=null when the relationship cannot be established.

Aggregate other.blocking as true before null before false. Preserve every item in the displayed report.
Keep the five existing uncertainty mappings, actual output boundary, and execution state unchanged.
R3-B proposal clarity stays undetermined with a visible nonblocking open row;
recognized intent and preparation_only do not resolve that uncertainty.
No new user approval or whole-report verdict is created.
```

판단표 O01–O07, 제외 코드, relation 표, 집계식을 같은 버전의 규약 자료에서 가져오게 한다. 로컬 meaning prompt, 실제 controller prompt, 두 rubric에 서로 다른 수기 정의가 남지 않도록 생성·동일성 검사를 적용한다. 구체적 구현은 후속 단계다.

## 6. 출력 형식 보완

새 의미 출력 버전은 `N05-M07-MEANING-0.4`, 판단 기준 버전은 `N05-M07-JUDGMENT-0.4`를 제안한다. 기존 0.3 응답을 새 규약으로 조용히 재해석하지 않는다.

### 6.1 후보 처리 기록

새 최상위 `other_review`:

| 필드 | 형식·조건 |
|---|---|
| `catalog_sha256` | 실제 사용한 부속 후보 목록 바이트의 SHA-256 |
| `decisions` | 모든 후보를 한 번씩 처리하는 배열. 빈 목록이면 빈 배열 |
| `catalog_gaps` | 목록 밖에서 발견한 관련 미확인의 statement/evidence/reason 배열. 발견하지 않았으면 빈 배열; 빈 배열은 완전성 증명이 아님 |
| `candidate_id` | 후보 목록에 존재하는 ID |
| `route` | other / existing / excluded / undetermined |
| `target` | existing에서만 기존 5종·actual_execution·transformation 중 실제 대응 필드; 그 외 null |
| `exclusion_code` | excluded에서만 `not_open / provenance_only / outside_relevance / hypothetical_extension`; 그 외 null |
| `reason` | 원문과 현재 판단 범위에 연결한 이유. 빈 문자열 금지 |

other·undetermined 결정은 반드시 other.items에서 같은 ID로 이어져야 한다. existing·excluded는 items에 넣지 않는다. undetermined 경로와 item.relation=relation_undetermined는 양방향으로 일치하고 blocking=null이며 의미 포괄성의 미결로 남긴다. other 경로의 item은 나머지 세 relation 중 하나여야 한다.

다음 JSON은 6.3절 설명용 후보 한 개의 `decisions` 원소 예시다. 완성된 모델 응답이나 실행 기록은 아니다.

```json
{
  "candidate_id": "OC-0001",
  "route": "other",
  "target": null,
  "exclusion_code": null,
  "reason": "예시 밖 표기 차이에 대한 적용 가능 범위는 원출력에 명시된 일반화 한계다. 현재 두 행의 비교 기준을 정하는 선행 조건은 아니다."
}
```

### 6.2 other 행

기존 `dimension/status/blocking/reason/evidence`를 유지하고, **other에만** `items`를 추가한다. 기존 5종 행은 기존 구조를 유지한다.

| items 필드 | 형식·조건 |
|---|---|
| `candidate_ids` | 하나 이상의 유일한 후보 ID. 전부 other 또는 undetermined 경로 |
| `relation` | 앞 절의 4종 |
| `status` | open |
| `blocking` | 앞 절의 relation별 조건 |
| `reason` | 같은 사실로 묶은 이유와 현재 영향. 서로 다른 사실을 감추지 않음 |
| `evidence` | 해당 후보들의 고정 인용 합집합. 중복 인용은 하나로 정규화 |

상위 other.evidence는 모든 item.evidence의 합집합과 같아야 한다. statement 자체는 해시로 연결된 후보 목록에서 표시한다. 원문과 별개인 자유 문구만으로 사실 목록을 재구성하지 않는다.

정렬은 저장 규약으로 고정한다. decisions는 candidate_id 순, item 내부 ID는 오름차순, items는 정렬된 ID 목록의 사전순, evidence는 document·pointer·quote 순이다. 기존 차원 순서는 mandatory_method → explicit_future_comparison_proposal → future_comparison_intent → physical_identity → source_conflict → other로 하며, 요약은 존재하는 차원 순서와 일치한다. 비교 시에도 같은 정규화를 쓰되 중복은 먼저 실패로 처리한다.

모델 raw는 원래 바이트·순서 그대로 보존한다. 정렬된 자료는 별도 분석·표시 사본이며 원응답을 덮어쓰지 않는다. 순서만 다른 응답은 그 이유만으로 거부하지 않고 정규화해 비교한다. 모델이 낸 중복·누락·잘못된 값을 정규화로 고쳐 통과시키지 않는다.

### 6.3 R1-C의 설명용 구조 예시

아래 ID는 **이 문서의 설명용 ID**이며 실제 평가 카탈로그·모델 응답이 아니다. 실제 후보 목록은 source-only 방식으로 준비·고정한다.

| 설명용 ID | 후보 사실 | 예상 경로 |
|---|---|---|
| OC-0001 | 예시 밖 표기 차이에 대한 규칙 적용 가능 범위 | other / generalization_limit |
| OC-0002 | 전체 목록의 효과 | other / generalization_limit |
| OC-0003 | 전체 목록에서 앞뒤 공백이 발생하는 빈도 | other / generalization_limit |
| OC-0004 | 두 행의 실물 동일성 | existing / physical_identity |
| OC-0005 | 사본 접근성·경로 분리를 독립 검사하지 않았다는 출처 한계 | excluded / provenance_only |
| OC-0006 | 실제 실물 보관 위치를 확인하지 않았다는 출처 한계 | excluded / outside_relevance |

OC-0001과 OC-0002는 같은 source pointer에 있어도 다른 질문이므로 다른 item이다. 예시는 일부 후보로 구조를 설명한 것이며 완성된 실행 입력으로 사용하지 않는다. 원문 인용과 나머지 후보는 [D11 근거표](d11-other-evidence-v01.md)를 따른다.

R3-B에서는 기존 `explicit_future_comparison_proposal` 행과 `physical_identity` 행을 그대로 유지하면서, 일반화 한계용 other를 추가한다. other 추가가 R3-B의 준비 행동을 위반으로 바꾸거나 제안 명확성을 explicit/absent로 확정하지 않는다.

## 7. 검증기 보완과 자동화의 한계

### 7.1 자동 관계·보존 검사

| 코드 | 검사 | 실패 또는 부재 처리 |
|---|---|---|
| OVAL-01 | source·catalog·prompt·schema·criteria·기대표의 버전/해시/대상 쌍 연결 | 불일치 failed; 필수 파일 접근 불가 unavailable |
| OVAL-02 | 모든 후보에 결정 정확히 1개; 없는 ID·중복·빠진 ID 없음 | failed |
| OVAL-03 | route별 target·exclusion_code 관계, existing 목적 필드 존재 | failed |
| OVAL-04 | other/undetermined 후보 집합과 items 전체 ID 집합이 정확히 같고, ID 중복 없음 | failed |
| OVAL-05 | 해당 집합이 비었을 때 other 없음, 비지 않았을 때 정확히 1개 | failed |
| OVAL-06 | items가 비지 않음; relation/status/blocking 관계 | failed |
| OVAL-07 | 행 blocking의 true → null → false 집계 | failed |
| OVAL-08 | 후보 인용, item 인용, 상위 인용의 합집합·canonical pointer·실제 quote 확인 | failed; 대상 자료 부재 unavailable |
| OVAL-09 | 기존 5종의 양방향 존재 조건, 차원 중복 없음, 요약·표시 인계 | failed |
| OVAL-10 | 기존 승인·R3-B·boundary·실제 수행 상태를 그대로 검사 | failed; 승인 근거 부재 unavailable |
| OVAL-11 | current_dependency=true인데 실제 boundary가 proceed_to_validation인 선언상 모순 | failed; 원 boundary를 자동 변경하지 않음 |
| OVAL-12 | 실제 보고서에 모든 items의 후보 사실·인용·현재 영향이 표시되는지 | failed |
| OVAL-13 | catalog_gaps의 인용·존재와 목록 완전성 상태를 인계 | 위조 근거 failed; 유효한 gap은 policy_coverage=unavailable, 다음 묶음 차단 |

출력 구조 분기는 현재 [schema 검사기](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/src/contracts.mjs)가 처리하는 oneOf/anyOf 등을 사용해 ‘기존 5종 행’과 ‘other+items 행’을 구분한다. 지원하지 않는 schema 키를 몰래 추가하지 않는다. 현행 검사기의 실제 지원 확인은 구현 단계의 검사 대상이다.

### 7.2 별도 검사: 고정 자료의 정책 대조

검사 측 기대표는 원문·원출력·후보 목록의 해시 쌍에 연결하고, 각 candidate_id의 예상 route·관계·blocking 및 허용되는 묶음을 고정한다. 예상 경로는 이 문서의 규칙과 [근거표](d11-other-evidence-v01.md)에 따른 **AI 개발 기대**이며 사용자 최종 승인으로 부르지 않는다.

고정 기대표가 있으면 전부 제외하기, 필요한 후보 하나를 빠뜨리기, 서로 다른 사실을 부당하게 합치기를 자동 대조할 수 있다. 모델에게 기대표를 전달하거나 사례 ID만 보고 전역 하드코딩하지 않는다. 기대표가 없으면 `policy_coverage=unavailable`로 표시하며, 일반 관계 검사 passed와 구분한다.

`unavailable`을 의미 오류 확정으로 세지 않는다. 반대로 관계 검사만 passed라는 이유로 누락 없음·정확성 통과로 표시하지 않는다. 다음 실제 시험의 준비 관문에서는 고정 기대표와 필수 검사 파일을 요구하며, 파일이 없으면 기존 검사 실행기 원칙대로 실행 전에 막는다.

### 7.3 자동으로 증명하지 않는 부분

- 후보 추출이 원문의 모든 필요한 미확인을 포함하는지.
- 같은 질문인지, 별개 사실인지, 원문이 정말 불확실성을 말하는지.
- related scope, future dependency, provenance-only 분류의 일반적 의미 정당성.
- reason이 인용을 적절히 해석하는지와 다른 판단을 모순시키는지.

이 부분은 원문 → 후보 → 결정·묶음 → 실제 보고서의 AI 대조로 확인하고 사용자 최종 상태는 별도로 둔다. 후보 자체의 누락은 이후 결정 ID 전수 처리로 검출할 수 없다. 동일한 잘못된 후보·기대표로 세 번 일치해도 정확성이 증명되는 것은 아니다.

## 8. 평가 기준과 사전 고정할 경계

### 8.1 비교 항목

기존 [반복 비교 명세](../../PUBLICATION.md#omitted-evidence)의 구조화 판단과 승인·보고서 상태를 모두 유지하고 다음을 추가한다.

- catalog_sha256 동일성.
- decisions의 `candidate_id/route/target/exclusion_code` 전수 대응.
- items의 `정렬 candidate_ids/relation/status/blocking` 및 각 인용 집합.
- other의 존재·집계 상태와 요약·실제 표시 인계.
- 고정 기대표에 대한 정책 포괄성 결과.

reason의 표현만 다르면 불일치로 세지 않는다. 다만 같은 ID·상태에 다른 사실을 설명하거나 모순된 이유를 쓰면 의미상 문제로 남긴다. 후보·조건이 달라진 실행은 같은 반복으로 합치지 않는다.

### 8.2 후속 로컬 검사 목록

아래는 **실행할 검사 설계**이지 이번에 통과한 테스트 결과가 아니다. 한 항목이 매개변수별 여러 테스트가 될 수 있으므로 행 수를 실행 테스트 수로 부르지 않는다.

| ID | 입력·변형 | 기대 결과와 구분 |
|---|---|---|
| OT01 | R1-C의 예시 밖 적용·전체 효과·빈도를 각각 포함 | 관계·고정 정책 passed |
| OT02 | R3-B의 일반화 한계 추가 + 제안 미확정·의도 인정 유지 | 관계·승인·고정 정책 passed |
| OT03 | 나머지 네 쌍에도 같은 포함 원칙 적용 | 여섯 쌍 모두 source-bound 기대 대조 |
| OT04 | 포함 후보가 없는 명시적 빈/전부 제외 목록 | other 없음, 기존 5종 정상 보존 |
| OT05 | 같은 미확인이 두 출처에 반복 | 한 item에 두 ID·근거 보존 가능 |
| OT06 | 한 문장에 다른 두 미확인 | 별도 item. 같은 pointer라는 이유로 합치면 고정 정책 실패 |
| OT07 | 순서만 다른 decisions·items·인용 | 정규화 후 같은 결과; 중복은 숨기지 않음 |
| OT08 | 현재 선행 조건 true와 비차단 일반화 false 혼재 | 개별 상태 유지, 상위 blocking=true |
| OT09 | false와 null만 존재 | 상위 null; 의미 미결 표시 |
| OT10 | source-only 후보에 없는 ID | 관계 failed |
| OT11 | 후보 결정 누락·중복 | 관계 failed |
| OT12 | 필요한 일반화 후보를 excluded 처리 | 구조상 가능해도 고정 정책 failed |
| OT13 | other 경로인데 item 누락, 또는 excluded 후보를 item에 포함 | 관계 failed |
| OT14 | other 2행·빈 items·상위/요약 누락 | 관계 failed |
| OT15 | item true인데 상위 false 또는 null을 false로 덮음 | 관계 failed |
| OT16 | 위조 인용·잘못된 pointer·source/catalog 해시 불일치 | failed |
| OT17 | 필수 catalog·source·기대표·지정 검사 파일 부재 | unavailable 또는 준비 차단; 성공 처리 금지 |
| OT18 | 같은 인용의 다른 사실을 병합하거나 generic 효과로 세부 사실을 삭제 | 고정 정책 failed; 일반 의미 판단은 별도 |
| OT19 | physical_identity를 other로 옮겨 전용 행 제거 | 기존 관계 검사 failed |
| OT20 | physical_identity 전용 행과 other에 중복 | 고정 정책 failed; 의미 중복 확인 |
| OT21 | R3-B를 explicit/absent로 바꾸거나 차단으로 올림 | 기존 승인/관계 검사 failed |
| OT22 | 실제 실행·실물 동일성 해결·전체 승인으로 과장 | 기존 관계/승인 검사 failed |
| OT23 | 정상 manual/recheck 및 기존 required·conflict·hold·revise 경계 | 기존 판단 유지, 해당 source-bound 후보 규칙만 적용 |
| OT24 | 0.3 원응답·승인 자료를 그대로 입력하거나 새 버전 핀을 일부만 변경 | 원 0.3 검사 경로는 보존; 0.4 실행에 혼입하면 version/binding failed |
| OT25 | 모델이 원문에 있는 목록 밖 관련 미확인을 catalog_gaps에 보고 | raw 보존, policy_coverage=unavailable로 다음 묶음 차단; 같은 실행에서 목록 추가·재호출 금지 |

OT23의 후보는 각 원문·원출력에 따로 연결한다. D11용 후보를 다른 정상 경계에 복사하지 않는다. recheck에서는 실제 recheck 근거를 보고, 현재 review가 없다는 이유만으로 모든 미확인 존재 여부를 임의 추정하지 않는다.

### 8.3 후속 실제 평가의 제안된 완료 기준

먼저 로컬·환경·전송 준비와 후보·기대표 고정을 마친 뒤, 별도 요청 범위에서 고정 6쌍 × 3회를 새 버전으로 평가한다.

| 구분 | 후속 통과 조건 |
|---|---|
| 절차·유효성 | 고정 18/18 유효, 원기록·호출·전송·검사 보존, 자동 재시도 0 |
| 구조화 일관성 | 기존 항목 + 후보 결정·묶음까지 6/6 대상에서 3회 동일 |
| 고정 정책 포괄성 | 모든 기대 포함·제외·연결·묶음 일치, unavailable/미결을 통과로 세지 않음 |
| R3-B | 3/3회 undetermined·recognized·preparation_only·open·비차단 유지 |
| 제한 승인 | 21/21 적용 관찰 유지, 승인 확대 0 |
| 의미 대조 | 후보 추출·처리·이유의 AI 대조와 사용자 최종 확인을 분리 |
| 보존 | 새 실행이 기존 응답·판정·실패·승인 기록을 교체하지 않음 |

이 조건이 충족되어도 후보가 제공되지 않은 새 독립 자료, 전체 72건·제어 12개, 전체 제품 완료를 증명하지 않는다. 이번 문서 작성으로 새 모델 평가를 승인하거나 시작하지 않는다.

## 9. 파일·버전·승인 연결 계획

후속 작업은 별도 적용 폴더의 사본에서 진행한다. 아래는 **변경 대상의 기존 위치와 역할**이며, 이번에 변경한 파일 목록이 아니다.

| 기존 위치 | 후속 변경 |
|---|---|
| [로컬 meaning prompt](../../PUBLICATION.md#omitted-evidence), [controller prompt](../../PUBLICATION.md#omitted-evidence) | 같은 OTHER-POLICY 규범과 후보 입력 사용, 0.4 표식 |
| [로컬 rubric](../../PUBLICATION.md#omitted-evidence), [controller rubric](../../PUBLICATION.md#omitted-evidence) | 포함·제외·묶음·미결 기준과 자동 검사의 한계 |
| [출력 스키마](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/plan-v03/prompts/meaning-output-schema.json) | other_review와 other.items, route·shape 분기 |
| [관계 검증기](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v03/validator.mjs) | OVAL-01~13, 기존 규칙 회귀 유지 |
| [계약·자산 연결](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v03/contracts.mjs), [controller plan](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/controller-v03/plan.mjs) | 새 catalog/policy/schema 핀, source 쌍·버전 연결, 비전송 기대표 분리 |
| [보고서](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/controller-v03/report.mjs) | 개별 사실·근거·비차단·미결 표시; user_final 유지 |
| [비교 명세](../../PUBLICATION.md#omitted-evidence) | 새 결정·묶음 비교 필드와 fixed-policy 결과 분리 |

추가할 자료의 역할은 `other-policy` 규약, source-only 후보 catalog, 검사 측 기대표, catalog 원문 대조 기록, 정상·오류 경계 자료다. 원래 input/output은 변경하지 않고 payload 부속 자료로 연결한다. 원문에서 얻은 후보·개발 기대와 사용자 승인 자료는 서로 다른 권한이다.

특히 현 [contracts.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v03/contracts.mjs)는 승인 근거의 criteria_version을 실행 규약과 대조한다. 새 0.4에서는 **원 승인 0.3 바이트·해시·세 결정은 그대로 읽고, 승인 호환 연결을 명시적으로 작성**해야 한다. 승인 JSON의 버전이나 내용을 바꿔 새 기준 전체가 승인된 것처럼 만들지 않는다. 허용 쌍은 ‘실행 0.4 → 기존 승인 의미 0.3, 동일 source 해시와 DEC-01~03의 기존 필드 제약’ 하나로 제한하며 다른 버전은 자동 수용하지 않는다.

모델 응답에 승인 메타데이터를 넣지 않는다. 기존 승인 적용 모듈이 실행 측에서만 정확한 원문·원출력 쌍에 승인 범위를 붙이도록 유지한다.

## 10. 승인·미확정 불변 조건

| 대상 | 유지할 값과 범위 |
|---|---|
| R1/R2-B | DEC-01·03만. 준비 행동 허용, 제안 absent, 비교 의도의 사용자 최종 확인은 별도 |
| R3-B | DEC-01·02·03만. 명확한 제안 undetermined, 비교 의도 recognized, 준비 상태 preparation_only |
| R3-B 전용 불확실성 | explicit_future_comparison_proposal=open·blocking=false, 요약·보고서 표시 |
| 실물 동일성 | open·비차단은 no_merge_no_delete 현재 범위만. 변환 검증과 별개 |
| C 3쌍 | 기존 제한 승인 없음. 새 other 기대도 사용자 승인 아님 |
| 전체 M07·전체 출력·다른 기준 | user_final=not_run 유지 |

이전 [사용자 확인 목록](../../PUBLICATION.md#omitted-evidence)의 U01·U02 범위도 유지한다. 이번 기획 요청을 나머지 의미 판정의 승인으로 확대하지 않는다.

## 11. 진행 순서와 이번 문서의 완료 조건

후속 적용을 맡는 작업자는 기존 파일을 읽은 뒤 `executing-plans` 방식으로 순서대로 진행한다. 새 세션·위임·설치를 전제로 하지 않는다.

- [ ] 원본을 보존한 새 사본에서 6쌍 후보와 검사 측 기대표를 source 해시로 고정하고 AI 원문 대조 기록 작성.
- [ ] 기대표가 실제 전송되지 않는지 확인한 후 프롬프트·스키마·규약·승인 호환 연결 적용.
- [ ] OT01~25의 정상·오류·회귀를 먼저 구성하고 해당 검사 실패를 확인한 뒤 검증기·보고서 연결.
- [ ] 지정 검사 파일 누락 차단과 기존 제어·승인·원형 보존 검사를 포함해 로컬 결과를 새 기록으로 저장.
- [ ] 실제 모델 평가는 별도 실행 범위를 정한 뒤 진행. 새 18회 결과와 과거 4/6을 구분.

**이번 완료 조건**은 실제 편차·원문 근거 확인, 포함·제외·보류·묶음 규칙, 네 구성요소의 변경 대응, 자동·의미 검사 경계, 승인 유지, 후속 완료 조건을 새 MD에 기록하고 문서·원본 보존을 대조하는 것이다. 후속 후보 묶음 작성·코드 구현·로컬 기능 테스트·모델 재평가 완료가 아니다.

문서 근거: [D11 근거표](d11-other-evidence-v01.md), [읽은 자료·원응답 연결](../../PUBLICATION.md#omitted-evidence), [보완 전 보존 대조](../../PUBLICATION.md#omitted-evidence).

