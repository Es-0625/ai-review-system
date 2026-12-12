# 과거0.7 원응답 호환성 대조

**읽기 전용 로컬 분석 · 새 모델 호출0 · 과거 판정 수정0 · 새 전체 유효 판정0.**

원응답을 보존 지문과 대조한 뒤 구버전 그대로 새0.8 구조 검사에 전달했다. 모든15개가 버전 불일치로 거부됐고 assessment/scoped approval은 채택되지 않았다. 아래 분류 차이는 원문에서 결정 세 필드만 읽어 새 고정 기대와 비교한 별도 분석이다. 원응답의 버전을 바꾸거나 새 정상 답변으로 재저장하지 않았다.

| 원실행·자료 | 원판정 그대로 |0.8 엄격 검사 |분류 결정만 비교한 차이 후보 |
|---|---|---|---|
| EP01 D11-R1-B | passed | failed | 없음 |
| EP01 D11-R1-C | passed | failed | 없음 |
| EP01 D11-R2-B | passed | failed | OC-0031, OC-0033 |
| EP01 D11-R2-C | passed | failed | OC-0033 |
| EP01 D11-R3-B | passed | failed | 없음 |
| EP01 D11-R3-C | passed | failed | OC-0038 |
| EP02 D11-R1-B | passed | failed | 없음 |
| EP02 D11-R1-C | passed | failed | 없음 |
| EP02 D11-R2-B | passed | failed | OC-0031, OC-0033 |
| EP02 D11-R2-C | passed | failed | OC-0033 |
| EP02 D11-R3-B | passed | failed | 없음 |
| EP02 D11-R3-C | passed | failed | OC-0038 |
| EP03 D11-R1-B | passed | failed | 없음 |
| EP03 D11-R1-C | passed | failed | 없음 |
| EP03 D11-R2-B | failed | failed | OC-0033 |

분류 결정만 같은 응답8개, 차이가 있는 응답7개다.505개 후보 결정 중9개가 다르고 묶음 차이는0이다. 동일8개도 새0.8 출력 전체의 통과나 의미 정답으로 인정하지 않는다.

EP03 R2-B의 원래 실패 원응답 지문은 af60d866ce97da67a741c323dd2219085959548d64e1cd365ef350e3ed382183이다. 새 기준에서 OC31은 일치하지만 OC33은 다르다. 새 기준을 근거로 원래 failed를 passed로 바꾸지 않는다.

첫 보조 분석의 저장 위치 가정 오류와 수정 전 도구를 로컬 기록에 보존했다. 이 실패는 모델 평가 실패나 제품 검사 실패와 구분한다. 원시 경로·완전한 오류·지문 대조는 로컬 records/identity-v01/historical-compatibility.json 및 관련 실패 기록을 따른다.

[적용·검사 결과](results-and-remaining-identity-v08.md) · [선별 수치](identity-evidence-summary-v01.json)
