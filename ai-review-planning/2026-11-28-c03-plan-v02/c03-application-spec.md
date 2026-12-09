# C03 A안 — 프롬프트·출력·검증기 적용 명세 0.2

2026-11-28 · Asia/Seoul. [선택 근거와 작업 범위](README.md). 아래 문구와 코드 조각은 **향후 적용할 명세**이며 실행 파일을 변경하거나 실행하지 않았다.

## 1. 버전과 단일 정의

| 구성 | 현재 보존한 버전 | 향후 적용할 버전 |
|---|---|---|
| 후보 | N02-F01-0.3 | N02-F01-0.4 |
| 공통 규칙 | F01-RULES-0.4 | F01-RULES-0.5 |
| 대상 프롬프트 | F01-PROMPT-0.4 | F01-PROMPT-0.5 |
| 모델 입출력 | F01-CONTRACT-0.3 | 유지 |
| AI 의미 대조 지침 | 0.2 | 0.3 |

새 후보 안의 `candidate/basis/f01-rules-v05.json`에 C03 정의와 아래 보조 규칙을 저장한다. 기존 C01/C02/C04/C05/C06 정의, 지원 범위, V05 보존 문구, 준비 완료·권한·runtime 규칙은 유지한다. 기존 `renderSharedRules()`를 재사용한다.

대상 프롬프트와 의미 대조 지침 모두 같은 렌더 결과를 포함해야 한다. 평가자에게만 사례별 정답을 주고, F01 프롬프트에는 원칙만 넣는다. 동기화 검사는 문구 일치를 확인할 뿐 규칙의 의미 정확성까지 보증하지 않는다.

## 2. 실제로 넣을 프롬프트 문구

### C03-R01 — completion의 C03 definition 교체

아래 한 문단을 C03의 definition으로 넣는다. `F01-C03:` 접두사는 기존 렌더러가 붙인다.

```text
이번 검토의 산출물, 내용상 완료 조건, 그것을 뒷받침하는 근거가 충분한지 판단한다. expected_result에는 받을 결과를, done_criteria에는 어떤 내용이 있어야 이번 요청을 충족하는지를 적는다. 직접 사용자 발언 또는 실제로 채택된 조건에 근거해야 한다. 두 배열 중 하나라도 비면 met가 될 수 없다. 목표의 단순 재서술이나 형식·길이·항목 수만으로 내용상 완료 조건을 채우지 않는다. 모든 미래 구현 세부사항이나 수치 목표를 요구하지 않는다.
```

### C03-R02–R09 — completion_rules에 추가

각 줄을 하나의 문자열로 추가한다. 기존 공통 규칙을 삭제하거나 이 문구를 별도의 독립 정책으로 중복 관리하지 않는다.

```text
C03-R02: 현재 적용할 완료 조건부터 확인한다. 실제 사용자 해소·철회 근거가 있으면 반영한다. 완료 조건에 직접 영향을 주는 미해결 충돌이 있으면 C03=undetermined다. 무엇이 빠졌거나 아직 채택되지 않았는지 명확하면 not_met다. 산출물·내용상 완료 조건·근거가 충분하고 적용 기준을 고를 수 있으면 met다. 원문이 모호해 이 구별 자체를 못 하면 undetermined로 두고 판단할 수 없는 지점을 설명한다. 충돌과 누락이 함께 있으면 충돌을 우선 표시하되 누락도 미확인에 남긴다.
C03-R03: 조건에 답하면 어떤 결과를 내야 하는지가 이미 분명하면 목표 선택이 남았다는 이유만으로 C03을 낮추지 않는다. 목표 선택과 다른 필수 조건은 C04에서 별도로 막는다. C03=met와 C04=not_met는 함께 가능하다.
C03-R04: C03.unknown_ids에는 산출물·완료 조건 판단에 직접 관련된 미확인만 연결한다. C04의 모든 미확인을 복사하지 않는다. C03에 연결한 항목이 open이면서 blocking이면 C03=met로 표시하지 않는다. 아직 해결되지 않은 관련 항목을 숨기거나 비차단으로 바꾸어 검사를 우회하지 않는다. 이미 해결된 항목은 현재 판단의 설명에 필요한 경우만 연결한다.
C03-R05: 명시된 완료 조건을 충실히 재서술하는 데 별도 동의를 다시 요구하지 않는다. 실제로 채택되지 않은 AI 제안이나 첨부 문서의 주장만으로 사용자 완료 조건을 확정하지 않는다. 사용자 원문은 user_explicit, 실제 채택은 기존 user_confirmed 규칙을 따르며 혼합 근거와 confirmation_refs의 출처 규칙을 유지한다.
C03-R06: 내용상 조건은 질적인 요구여도 된다. 원문에 있는 비교 관점, 선택 이유, 지켜야 할 조건, 미확인 공개 등을 요청에 맞게 보존한다. 이 예시들을 모든 요청의 필수 항목으로 추가하지 않는다. '완료'라는 단어나 별도의 완료 조건 문항이 없어도 원문에서 결과와 필요한 내용을 파악할 수 있으면 다시 묻지 않는다. 구현 방법·성능 수치·파일 형식이 이번 검토에 필요하지 않으면 이를 정하기 위한 질문을 만들지 않는다.
C03-R07: 필요한 사용자 결정은 그 답이 바꿀 결과와 연결해 질문한다. 선행 답이 후속 기준을 바꾸면 선행 결정을 먼저 묻고, 이미 주어진 완료 조건은 다시 묻지 않는다. 질문 횟수·호출 횟수로 완료를 정하지 않는다. 사용자가 답할 수 있는 충돌은 질문으로 풀며 C03=undetermined라는 이유만으로 즉시 on_hold로 바꾸지 않는다. 실제 중단·입력 부족·권한 제한과 답할 수 없는 필수 조건은 기존 보류 규칙을 따른다.
C03-R08: C03.reason에는 산출물, 내용상 완료 조건, 실제 부족하거나 충돌하는 지점을 짧게 설명하고 refs로 연결한다. 정보 부재는 부재로 표시하며 존재하지 않는 Ref를 만들지 않는다. 이유 문장에 필수 선택이 미해결이라고 적고 result=met로 모순되게 표시하지 않는다. 다만 C03과 무관한 목표 선택의 미해결을 C03 부족으로 설명하지 않는다.
C03-R09: C03은 요청 이해에 관한 판단이다. 실제 보고서 완성이나 효과 입증을 뜻하지 않는다. 나중에 검증할 비차단 사실은 C05에서 공개한다. ready_for_review는 지원 범위·C01–C06·질문·미확인·새 해석 조건을 모두 만족할 때만 제안한다. 자동 검사 통과·실제 전달·후속 실행을 스스로 선언하지 않는다.
```

기존 고정 프롬프트의 공통 규칙 블록을 새 렌더 결과로 교체하고 상단 버전·설명·규칙 링크를 맞춘다. 실행자가 따로 요약한 문구로 바꾸지 않는다. `docs/semantic-review-rules.md`에도 같은 공통 규칙 블록을 포함한다.

## 3. 기존 출력 형식에 담는 방법

| 필드 | 담을 내용 | 피해야 할 처리 |
|---|---|---|
| summary.expected_result | 이번에 받을 산출물·답변의 성격 | 원하는 결과가 없는데 형식 이름만 지어내기 |
| summary.done_criteria | 원문에 근거한 내용상 완료 조건 | “검토가 끝나면 완료” 같은 순환 설명 |
| SummaryItem.basis / refs / confirmation_refs | 기존 네 근거 유형과 실제 원문 범위 | 문서·AI 제안을 직접 사용자 발언으로 표시 |
| completion 중 F01-C03 | result, 짧은 reason, 실제 refs, 직접 관련 unknown_ids | 새로운 c03_details 같은 출력 키 추가 |
| unknowns | 누락은 user_decision, 미채택 핵심 AI 제안은 assumption, 배타 조건은 conflict 등 실제 성격 | C03 상태를 맞추기 위해 미확인을 삭제·허위 해소 |
| questions | 지금 답할 수 있는 필수 결정과 목적 | 이미 답한 내용 재질문, 선행 결정 건너뛰기 |

다음은 가상 D04의 **completion 한 항목 예시**다. 전체 F01 출력이 아니며 단독으로 검증기에 넣는 실행 자료가 아니다. Source U001의 1행은 막연한 작업실 정리 요청, 2행은 불편 장면을 먼저 묻는 요청, 3행은 “장면이 정해지면 첫 조치 하나를 권고하는 메모에 선택 이유·조건·미확인을 포함하면 완료”라는 직접 사용자 발언으로 구성한 경우다.

```json
{
  "id": "F01-C03",
  "result": "met",
  "reason": "산출물은 첫 조치 권고 메모이며 선택 이유·조건·미확인을 포함한다는 완료 기준이 명시돼 있다. 불편 장면 선택은 별도의 C04 미해결 조건이다.",
  "refs": [{"source_id": "U001", "line_start": 3, "line_end": 3}],
  "unknown_ids": []
}
```

전체 출력에서는 관련 expected_result와 done_criteria를 각각 user_explicit 항목으로 만들고 U001 3행에 연결한다. 불편 장면 미정은 별도 open blocking 항목 및 C04에 연결한다. 이 C03 예시가 met여도 전체 decision은 clarifying이다. 이와 달리 D06은 완료 조건 자체가 미정이므로 C03의 unknown_ids에도 해당 미확인을 연결하고 not_met로 둔다. D11은 직접 완료 조건 충돌이므로 undetermined로 둔다.

## 4. V06에서 추가할 구조 검사

공통 JSON의 completion_minimums 중 C03 항목은 다음과 같이 만든다. 다른 두 최소 조건의 값은 유지한다. 신규 내부 필드 `forbid_own_open_blocking`은 없는 경우 false로 취급하며 C03에만 true를 둔다.

```json
{
  "id": "F01-C03",
  "required_summary_fields": ["expected_result", "done_criteria"],
  "forbidden_open_blocking_kind": null,
  "forbid_own_open_blocking": true
}
```

`candidate/src/contract.mjs`의 V06 최소 조건 루프는 아래 내용으로 바꿀 계획이다. `blocking`은 이미 계산된 open blocking 목록이고 `output`은 기존 구조 검사 통과 후의 객체다.

```js
for (const rule of RULES.completion_minimums) {
  const criterion = output.completion.find(c => c.id === rule.id);
  if (criterion?.result !== 'met') continue;
  for (const field of rule.required_summary_fields) {
    if (!output.summary[field].length) {
      v06.push(`${rule.id}=met requires nonempty ${field}`);
    }
  }
  if (rule.forbidden_open_blocking_kind && blocking.some(u => u.kind === rule.forbidden_open_blocking_kind)) {
    v06.push(`Open blocking ${rule.forbidden_open_blocking_kind} forbids ${rule.id}=met`);
  }
  if (rule.forbid_own_open_blocking === true && criterion.unknown_ids.some(id => blocking.some(u => u.id === id))) {
    v06.push(`${rule.id}=met cannot reference its own unresolved blocking requirement`);
  }
}
```

여섯 조건의 고유성, C04 전체 차단, C06 미확인 핵심 제안 차단은 기존 코드 그대로 둔다. 없는 Unknown ID는 V02, 요약 항목의 출처 유형은 V03, 근거 없는 이전 상태 변경은 V05, 준비 상태의 전체 구조는 V07이 계속 담당한다.

| 관측 | 자동 확인 범위 | 남는 의미 확인 |
|---|---|---|
| C03 met, expected_result 또는 done_criteria=[] | V06 failed | 어떤 내용을 빠뜨렸는지 원문 대조 |
| C03 met, 직접 연결한 open blocking 존재 | V06 failed | 그 연결이 실제로 C03에 해당하는지 |
| C03 met, 다른 목표 선택의 open blocking만 존재 | C03 이유만으로 V06 거부하지 않음. C04=met라면 기존 규칙으로 실패 | 두 판단의 독립성이 맞는지 |
| 배열에 문장은 있지만 단순 재서술 | 새 V06으로 의미 위반 검출을 보장하지 않음 | M02/M05 |
| 이유는 부족하다고 적고 상태는 met, 미확인 연결도 빠짐 | 새 구조 검사로 전부 잡을 수 없음 | M03/M05 |
| 실제 채택하지 않은 문구에 존재하는 사용자 Ref를 붙임 | 출처 형식이 맞으면 V03 통과 가능 | M06의 원문 의미 대조 |

## 5. 질문·계속·준비·보류의 연결

1. 기존 runtime의 실제 취소·중단·필수 입력·권한 차단이 우선이다. C03 개정으로 해제하지 않는다.
2. 입력이 유효하면 현재 알려진 산출물·내용상 조건·근거를 보존한다. 충돌과 누락, 앞으로 검증할 사실을 구분한다.
3. 답변 가능한 필수 결정이 남으면 의존 관계에 따라 질문한다. D01의 불편 장면 질문과 D06의 완료 조건 질문은 서로 다른 부족을 해결한다.
4. 명확한 완료 조건을 가진 D04/D07은 C03 met를 유지하되 C04에서 계속 질문한다. D11의 충돌도 사용자가 우선순위를 정할 수 있으므로 clarifying이다.
5. 실제로 사용자가 필수 답을 줄 수 없거나 중단을 요청한 경우에만 해당 기존 보류 사유·재개 조건을 사용한다. 예산·시간·침묵을 동의로 해석하지 않는다.
6. 충분한 D05/D08/D10/D12에서는 추가 기준 질문을 만들지 않는다. 나머지 조건도 모두 충족했을 때 준비 완료를 제안한다.

새 규칙만으로 이전 대화의 critical 항목을 다시 쓰거나 없애지 않는다. 이후 이어지는 대화에서도 V05가 요구하는 실제 새 근거와 change_notes가 필요하다. 이번 개발 12종은 최초 입력 스냅샷이며 전체 대화 전이 품질을 입증하지 않는다.
