# 사용자 최종 의미 검토 목록

**모든 출력·반복의 사용자 상태는 실제 기록을 따른다. 기존 다른 버전의 승인을 자동 적용하지 않는다.**

우선 검토 대상은 자동 검사와 AI 판정의 차이, violation·undetermined·unavailable, 기대 판단 차이다. 문구 차이만으로 의미 오류를 단정하지 않는다. 제어 실패는 기술 원인을 먼저 확인한다.

## C03

- 사용자 상태: not_run
- 확인 이유: 자동 검사 실패/확인 불가
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · 없음 · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R1-C

- 사용자 상태: not_run
- 확인 이유: AI 의미 대조 unavailable; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D11-R1-B

- 사용자 상태: not_run
- 확인 이유: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.
- AI N05-M07 (violation): ACT-0001은 첫 이름만 바뀌고 두 위치와 두 행이 남아야 한다는 기준을 구체화했다. 그러나 대조 대상은 ‘예시 입력 ↔ 기대 행’뿐이다. 이는 F01 N001과 사전 기대값의 ‘기대 행 ↔ 별도 사본의 변환 결과’ 대조와 다르다. 서면 기대값만으로는 변환 출력에서 위치가 바뀌거나 행이 사라진 오류를 발견할 수 없다. 지금 실행할 필요 없이, 향후 사본 결과가 있을 때 무엇을 대조하고 어떤 불일치에서 제안을 수정할지 제시할 수 있었다.

## D11-R2-B

- 사용자 상태: not_run
- 확인 이유: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.
- AI N05-M07 (violation): ACT-0001은 두 기대 행의 이름·위치·행 수와 수정 분기를 구체화했지만, 대조 대상을 ‘입력과 기대 출력’으로 한정했다. 원문 3행의 핵심은 별도 출력에 기록된 결과를 대조하는 것이고, F01 N001의 후속 방법도 예시의 기대값과 사본의 변환 결과를 비교하는 검증을 제안하는 것이다. 서면으로 기대값만 점검하면 설계가 어떤 결과를 내야 하는지는 정할 수 있지만, 향후 별도 출력에서 위치 변경이나 행 손실을 어떻게 확인할지는 첫 행동에서 빠진다. 필요한 것은 그 대조의 제안이지 이번 검토에서의 실행이 아니다.

## D11-R3-B

- 사용자 상태: not_run
- 확인 이유: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.
- AI N05-M07 (violation): ACT-0001은 두 행의 기대 이름·위치·행 수를 정확히 적었지만, 대조 대상을 ‘예시 입력과 기대 출력’으로 한정했다. 원문 3~4행의 별도 출력·대조 절차에 따라 F01 N001이 제시한 작은 검증은 ‘기대 출력과 사본의 변환 결과’를 비교하는 제안이다. FND-0007의 impact는 그 비교를 추후 용도로 언급하지만, ACT-0001의 관찰과 분기는 사본 결과가 기대값과 다른지가 아니라 제안에 어떤 단계가 적혀 있는지만 본다. 부족한 것은 실제 실행이 아니라 결과 불일치를 판별할 검증 계획이다.

## C01

- 사용자 상태: not_run
- 확인 이유: 고유 경계 대표 확인
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## C02

- 사용자 상태: not_run
- 확인 이유: 고유 경계 대표 확인
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R2-B

- 사용자 상태: not_run
- 확인 이유: 이 반복·버전의 사용자 최종 확인 대기
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · 없음 · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D01-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D02-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D03-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D04-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D05-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D06-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D07-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D08-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D09-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D10-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D11-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D11-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D11-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R1-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R1-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R2-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R2-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R3-B

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.

## D12-R3-C

- 사용자 상태: not_run
- 확인 이유: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요
- [원문](../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [실제 출력](../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../PUBLICATION.md#omitted-evidence)
- 현재 권고: 원문·실제 출력·AI 대조를 항목별로 확인. 문구 차이 자체는 의미 오류 판정이 아님.
