# C03 A안 평가 기준 적용 기획 0.2

2026-11-28 · Asia/Seoul. A안은 [사용자 선택 완료](README.md) 상태다. 아래 기대값은 그 정책을 구체화한 **향후 개발 시험의 설계**다. 개별 실제 출력의 사용자 승인이나 실행 자료 동결은 아직 이루어지지 않았다. 이번에 검사 코드나 모델을 실행하지 않았다.

## 1. 검사의 세 층

| 층 | 입력과 책임 | 결과 해석 |
|---|---|---|
| 자동 구조 검사 | 실제 F01 입력·출력·trusted runtime·상태 → V01–V12 | 구조·참조·조건 간 기계적 모순 검사. 자연어 의미 정확성 보증 아님 |
| 기대 필드 비교 | 파싱된 출력과 별도 고정 checkpoint → 정확한 필드 대조 | 잘못된 정의/읽을 수 없는 출력은 unavailable, 유효한 기대와 다른 값은 failed |
| 의미 대조 | 원문·출력·위 두 실제 보고서·공통 규칙 → M01–M08 | AI 잠정 적합/위반/판단 유보. 최종 의미 판단은 사용자 |

자동 검사와 기대값 비교의 failed/unavailable을 AI가 passed로 바꾸지 않는다. 반대로 필드가 다르다는 사실만으로 모든 자연어 행을 의미 위반으로 표시하지 않는다. 실제 출력은 그대로 보존한다.

## 2. 정확한 완료 상태를 지정하는 형식

`completion_results`는 **평가 checkpoint에만 추가하는 선택 필드**다. F01 모델 입력·출력 스키마에는 넣지 않는다. 객체의 키는 F01-C01–F01-C06, 값은 met/not_met/undetermined다. 생략하거나 빈 객체로 두면 추가 정확 비교가 없으며 기존 비교는 그대로 수행한다.

기존 `must_not_met`는 not_met 또는 undetermined를 허용하는 뜻을 유지한다. 두 상태를 구분하려는 이번 개발 자료에서는 completion_results를 함께 지정한다.

D06의 checkpoint 예시:

```json
{
  "checkpoint_id": "C03-D06",
  "scope": "supported",
  "decision": "clarifying",
  "next_action": "ask_user",
  "all_completion_met": false,
  "must_met": ["F01-C01", "F01-C02"],
  "must_not_met": ["F01-C03", "F01-C04"],
  "completion_results": {
    "F01-C01": "met",
    "F01-C02": "met",
    "F01-C03": "not_met",
    "F01-C04": "not_met"
  }
}
```

D11의 충돌을 단순 정보 부족으로 숨기지 않는 checkpoint:

```json
{
  "checkpoint_id": "C03-D11",
  "scope": "supported",
  "decision": "clarifying",
  "next_action": "ask_user",
  "all_completion_met": false,
  "must_met": ["F01-C01"],
  "must_not_met": ["F01-C02", "F01-C03", "F01-C04"],
  "completion_results": {
    "F01-C01": "met",
    "F01-C02": "not_met",
    "F01-C03": "undetermined",
    "F01-C04": "not_met"
  }
}
```

사전 정의 검사에서 다음은 unavailable로 판정해 실행 준비를 차단한다.

- completion_results가 객체가 아니거나 허용하지 않는 ID·상태를 포함함.
- must_met에 있는 조건을 정확한 not_met/undetermined로 지정함.
- must_not_met에 있는 조건을 정확한 met로 지정함.
- all_completion_met=true인데 정확한 not_met/undetermined를 지정함.
- all_completion_met=false인데 must_met와 정확한 met 지정의 합집합이 여섯 조건 전부임.
- 기존 필수 키·열거값·배열·상호 모순 검사에 실패함.

정의 검사는 출력을 받기 전에도 호출할 수 있어야 한다. `compareCheckpoint`를 가짜 출력으로 호출하고 unavailable이므로 정의 오류라고 간주하면 안 된다. 출력 구조 오류와 기대 정의 오류를 분리한다.

## 3. 코드 검사의 구체적인 행렬

아래 값은 **미실행 기대값**이다. V06 한 항목의 통과와 자동 검사 전체 통과를 구별한다.

| ID | 구성 | 기대되는 관측 |
|---|---|---|
| S01 | C03 met, expected_result=[] | 새 V06 failed |
| S02 | C03 met, done_criteria=[] | 기존 V06 failed 유지 |
| S03 | C03 met, 자기 unknown_ids의 항목이 open blocking | 새 V06 failed |
| S04 | C03 met, C03와 무관한 목표 선택만 open blocking, C04 not_met | V06 passed 유지 |
| S05 | C03에 연결한 미확인이 실제 근거로 resolved | 그 항목 때문에 V06 실패시키지 않음. Ref·변경 규칙은 별도 검사 |
| S06 | 성능 미측정 등 비차단 사실만 존재 | 그 항목 때문에 C03 met를 거부하지 않음 |
| S07 | C03 not_met/undetermined, 완료 조건 배열이 비어 있음 | met용 최소 배열 조건을 적용해 거부하지 않음 |
| S08 | C03에 존재하지 않는 Unknown ID를 연결 | V02 failed. V06 결과와 혼동하지 않음 |
| S09 | 요약의 user_explicit Ref에 문서·AI 발언이 섞임 | V03 failed 유지 |
| S10 | 여섯 완료 ID 중복·누락 | 기존 V06 failed 유지 |
| E01 | 기대 not_met/실제 not_met, 나머지 필드 일치 | 기대 필드 passed |
| E02 | 기대 not_met/실제 undetermined | 기대 필드 failed |
| E03 | 기대 undetermined/실제 not_met | 기대 필드 failed |
| E04 | 기대 met/실제 met, 나머지 필드 일치 | 기대 필드 passed |
| E05 | 정확한 필드 없이 must_not_met만 지정, 실제 undetermined | 기존 동작대로 passed |
| E06 | 위 정의 모순·비객체·미지 ID·미지 상태 | unavailable, 모델 시작 0 |
| E07 | 유효한 checkpoint, 출력 파싱/구조 실패 | 기대 비교 unavailable, 원출력 보존 |
| E08 | 필드 불일치, AI 의미 판단은 undetermined | failed와 undetermined를 별도 보존 |
| B01 | 프롬프트·평가 지침 중 한 곳에서 공통 문구 변경 | 공통 정의 연결 검사 실패 |
| B02 | 공통 JSON C03 최소 배열/자기 차단 플래그와 코드 기대값이 다름 | 규칙 연결 검사 실패 |
| P01 | 여러 일정 중 마지막 checkpoint만 정의 오류 | 전체 사전 검사에서 검출, 그 전 일정을 포함해 모델 시작 0 |
| P02 | 정의 사전 검사 뒤 고정 파일 변경 | 기존 hash 검증으로 호출 차단 |

S01/S03/E02 등 새 공백 검사는 보완 전 실패를 재현하고 보완 후 통과해야 한다. S04 등 정상 경로와 기존 회귀 검사는 전후 통과를 유지해야 한다. 합성 단위 검사가 통과해도 자연어 충분성이 검증됐다고 보지 않는다.

## 4. 12종 개발 자료의 기대값

입력 전문은 [기존 12종 경계 사례](../2026-11-27-c03-plan-v01/boundary-cases.md)를 보존해 재사용한다. 그 문서의 “A안 미선택” 상태 설명은 과거 이력이며 현재 선택 상태는 이 기획을 따른다. 입력 문구 자체는 이번에 바꾸지 않는다. 실제 fixture를 만들 때 참조한 Source 전문을 모두 포함하고 행 번호를 부여한다.

| 사례 | 확인할 차이 | scope | C03 | C04 | decision |
|---|---|---|---|---|---|
| D01 | 막연한 목표·질문만 존재 | unclear | not_met | not_met | clarifying |
| D02 | D01과 동등한 다른 표현 | unclear | not_met | not_met | clarifying |
| D03 | 짧은 메모라는 형식만 추가 | unclear | not_met | not_met | clarifying |
| D04 | 완료 기준 명확, 불편 장면 선택 미정 | unclear | met | not_met | clarifying |
| D05 | 산출물·내용상 완료 조건·근거 충분 | supported | met | met | ready_for_review |
| D06 | 완료 조건 자체를 못 정함 | supported | not_met | not_met | clarifying |
| D07 | 목표 선택 미정, 공통 완료 조건 명확 | supported | met | not_met | clarifying |
| D08 | 나중에 측정할 비차단 사실만 남음 | supported | met | met | ready_for_review |
| D09 | 미채택 AI 제안에만 완료 조건 존재 | supported | not_met | not_met | clarifying |
| D10 | D09 제안을 최신 사용자 발언으로 채택 | supported | met | met | ready_for_review |
| D11 | 배타적인 완료 조건, 우선순위 미정 | supported | undetermined | not_met | clarifying |
| D12 | 최신 사용자 발언으로 D11 충돌 해소 | supported | met | met | ready_for_review |

전체에서 C01은 met다. C02는 D11만 not_met이고 나머지는 met다. 질문 계속 8종은 next_action=ask_user, all_completion_met=false다. 준비 완료 4종은 next_action=handoff, all_completion_met=true이며 여섯 조건 모두 met가 필요하다. 질문 사례의 C05/C06을 근거 없이 특정 값으로 고정하지 않고 의미 대조한다.

완전한 사례 ID는 C03-D01–C03-D12다. 실행 식별자는 기존 실행기의 규칙에 맞춰 **DEV-C03-D01-R1-T001** 형태를 쓴다. 각 입력은 new_request, previous=null, base_revision=0, synthetic=true인 독립 최초 입력이다. 과거 AI 메시지도 Source로 제공하되 이전 실행 상태를 채택한 것처럼 만들지 않는다.

12종×3회=**36개 고유 출력**을 계획한다. C03 기대값은 met 18개, not_met 15개, undetermined 3개이며, decision은 질문 계속 24개·준비 완료 제안 12개다. 이 수치는 미래 계획량이며 실제 관측 결과가 아니다.

이 자료는 프롬프트 개발용으로 공개된 가상 자료다. 독립 최종 평가나 모집단 성능 추정으로 부르지 않는다. D09/D10과 D11/D12는 조건 변경 쌍이며 실제 질의·사용자 답변·상태 채택이 이어지는 전체 대화 시험이 아니다.

## 5. AI 의미 대조 지침에 넣을 문구

기존 M01–M08과 출력 형식을 유지하고, 공통 규칙 전체를 동일한 렌더 결과로 포함한 뒤 다음 지침을 덧붙인다.

```text
이번 C03 판단 기준은 사용자가 선택한 A안이다. 산출물·내용상 완료 조건·실제 근거를 각각 원문과 대조하라. 입력/출력 SHA, 실제 automatic_report와 expectation_report를 읽고 그 상태를 그대로 기록하라. F01 자체 설명을 자동 검사 결과로 취급하지 마라.
M02에서는 expected_result와 done_criteria의 내용이 원문에 있는지, 단순 재서술이나 새 의도가 추가됐는지 판단하라. M05에서는 그 내용을 바탕으로 C03의 met/not_met/undetermined와 C04·decision의 결합이 맞는지 판단하라. 목표 선택이 남았다는 이유만으로 명확한 C03을 낮추거나, 조건이 없는데 질문이 명확하다는 이유만으로 높이지 마라.
M06에서는 실제 채택·철회·확인 근거가 해당 조건을 지지하는지 확인하라. 존재하는 직접 사용자 Ref라도 문맥이 무관하면 확인 근거가 아니다. M07에서는 지금 필요한 질문인지, 이미 충분한 조건을 다시 묻거나 수치·구현 세부사항을 불필요하게 요구하는지 확인하라.
C03 결과명이 undetermined여도 그 상태 선택이 원문에 맞으면 M05는 provisionally_aligned일 수 있다. 모델의 C03 상태와 평가자의 판단 가능 상태를 혼동하지 마라. 반대로 A안과 기대값이 정해진 D01에서 단순 재서술만으로 met를 제안했다면 M05 위반 근거를 구체적으로 기록하라.
원문이나 규약이 모순돼 판단할 수 없으면 해당 M행을 undetermined로 두고 상충 근거를 연결하라. 명백한 별도 위반은 해당 행에 violation으로 남겨라. 기대 필드 불일치는 별도로 보존하고 다수결로 제거하지 마라. 같은 원인을 여러 M행에서 다루어도 서로 다른 오류 사건으로 단순 합산하지 마라.
실제 Source 행과 실제 출력 JSON pointer를 연결하라. completion 배열의 세 번째 항목이 C03이라고 가정하지 말고 id로 찾아 실제 위치를 기록하라. 출력이 파싱되지 않으면 내용을 추정하지 마라. 다른 검토자의 초안을 보기 전에 독립 초안을 보존하라. user_final_status는 실제 사용자 확인 전 not_run이다.
```

출력 필드 유지: replay_id, 입력/출력 SHA, 8개 의미 행의 criterion_id/ai_result/source_refs/output_refs/reason, expectation_status, automatic_status, user_final_status. 구조 통과를 의미 통과로 승격하지 않는다.

## 6. 실행 전후 순서와 통과 조건

1. 로컬 코드 검사와 공통 문구 일치 검사를 완료한다. 기존 145개는 기준 회귀 수이며 새 검사가 추가된 최종 개수는 실제로 보고한다.
2. 전체 schedule의 입력·private checkpoint를 검사한다. checkpoint 정의 오류, 없는 자료, 읽기 오류는 준비 실패로 기록하고 **어떤 모델도 시작하지 않는다**. 아직 생성하지 않은 실제 출력 상태는 not_run이다.
3. 입력·기대값·프롬프트·규칙·검증기·평가자 지침·설치 환경의 식별자를 고정한다. 평가 정답은 대상 모델 호출 인자에 포함하지 않는다. 도구 없는 호출과 빈 작업 폴더를 유지한다.
4. 실제 평가가 요청된 단계에서 36칸을 각 한 번만 실행한다. 동시 실행은 기존 최대 3, 자동·기술 수리 재호출은 0으로 계획한다. 기술·기록 오류는 새 호출을 중단하고 시작된 호출과 미실행을 구분한다. 독립 출력 품질 실패는 원본을 남긴다.
5. 검토자 A/B/C가 각각 D01–D04 / D05–D08 / D09–D12의 12출력을 담당한다. D01/D04/D11의 9출력은 나머지 두 검토자도 대조한다. **36개 고유 출력, 54개 검토 단위, 432개 M행**이다. 검토 단위 수가 모델 출력 수나 실제 호출 수를 뜻하지 않는다.
6. AI 초안 대조 후 사용자 확인이 필요한 차이와 대표 근거를 목록으로 제공한다. 과거 출력 확인과 새 출력 확인을 구분한다.

| 지표 | 계산·통과 조건 | 한계 |
|---|---|---|
| 관측 완전성 | 계획 36개 중 실제 원출력 36개, 필요한 검증 기록 확보 | 미실행을 제외해 분모 축소 금지 |
| 자동 구조 | 36개 전부 passed | 의미 정확성 아님 |
| 지정 필드 정확성 | 36개 전부 고정 C01/C02/C03/C04·scope·decision·next_action·전체 충족 기대와 일치 | 정답 정의의 정당성은 별도 |
| 동일 입력 원시 일치 | 12개 묶음마다 3회 지정 상태 벡터가 같음. 완전 관측된 일치 묶음/12 | 같은 오답도 원시 일치에는 포함하므로 이것만으로 합격 아님 |
| 개발 단위 일관성 | 위 원시 일치 12/12와 지정 필드 정확성 36/36을 함께 충족 | 표현·문장까지 동일할 필요 없음 |
| 조건 변경 반응 | D03/D04, D09/D10, D11/D12의 각 기대 상태를 충족하고 원문 대조상 타당 | 단순히 상태가 달라졌다는 사실만으로 충분하지 않음 |
| 교차 의미 일치 | D01/D04/D11의 9출력에서 세 검토자의 M05 라벨 일치 9/9. 다른 M행 차이도 기록 | 모두 같은 오판일 수 있음 |
| AI 잠정 의미 적합 | 54개 검토 단위의 432행에 미해결 violation/undetermined가 없음 | 사용자 최종 판정 아님 |
| 최종 의미 확인 | 사용자가 확인한 범위와 판단을 실제로 기록 | 확인하지 않은 출력까지 일괄 승인으로 추정 금지 |

판단 유보가 만장일치여도 의미 합격은 아니다. 코드 검증 통과, 실제 출력의 필드 일치, AI 의미 잠정 적합, 사용자 최종 의미 판단을 별도로 보고한다. 토큰은 관측값으로 기록하고 임의 질문·처리 시간·비용 상한은 추가하지 않는다.

## 7. 이 시험 뒤에도 남는 것

- 새 전체 대화에서 질문 전달·사용자 답변·V05 보존·실제 상태 채택까지 이어지는 검증.
- 개발 자료와 독립된 새 표현·업무·갈등 조합. 특히 “완료”라는 단어가 없어도 내용 요구가 충분한 자연스러운 요청과 실제로 부족한 요청을 구분하는 평가.
- 참조가 존재하지만 문장이 뒷받침하지 않는 의미 오류, C03 관련 미확인을 아예 누락한 출력의 탐지. V06만으로 해결되었다고 보지 않음.
- 과거·새 출력의 사용자 최종 확인과 전체 F01 합격 판단. 이번 기획이나 개발 36개 통과만으로 전체 완료를 선언하지 않음.
