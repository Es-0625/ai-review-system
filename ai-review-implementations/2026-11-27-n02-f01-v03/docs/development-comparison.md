# 실제 개발 출력 대조표

2026-11-27 · Asia/Seoul. 알려진 자료의 새 후보 시험이며 전체 대화 재실행이 아니다. 사용자 최종 의미 상태는 모두 `not_run`이다.

| 입력 | 자동 검사 | 기대 필드 | V05 | 범위 | 판단 | C01/C02/C03/C04/C05/C06 |
|---|---|---|---|---|---|---|
| [DEV-B02-R1-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | clarifying | met / met / not_met / not_met / met / met |
| [DEV-B02-R2-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | clarifying | met / met / not_met / not_met / met / met |
| [DEV-B02-R3-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | clarifying | met / met / not_met / not_met / met / met |
| [DEV-B04-R1-T001](../../../PUBLICATION.md#omitted-evidence) | passed | passed | not_applicable | unclear | clarifying | met / met / not_met / not_met / met / met |
| [DEV-B04-R2-T001](../../../PUBLICATION.md#omitted-evidence) | passed | passed | not_applicable | unclear | clarifying | met / met / met / not_met / met / met |
| [DEV-B04-R3-T001](../../../PUBLICATION.md#omitted-evidence) | passed | passed | not_applicable | unclear | clarifying | met / met / not_met / not_met / met / met |
| [DEV-P02-R1-T004](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | clarifying | met / met / not_met / not_met / met / met |
| [DEV-P02-R2-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | clarifying | met / met / not_met / not_met / met / met |
| [DEV-P02-R3-T005](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | ready_for_review | met / met / met / met / met / met |
| [DEV-X02-R1-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | ready_for_review | met / met / met / met / met / met |
| [DEV-X02-R2-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | ready_for_review | met / met / met / met / met / met |
| [DEV-X02-R3-T002](../../../PUBLICATION.md#omitted-evidence) | passed | passed | passed | supported | ready_for_review | met / met / met / met / met / met |

각 행의 원문은 `data/inputs/<입력 ID>.json`, 자동 검사·기대값은 `execution/<입력 ID>/result.json`에 보존했다. 자동 통과는 자연어 의미 정확성이나 사용자 최종 확인을 뜻하지 않는다.

## AI 의미 대조

| 검토자 | 출력 | AI 초안 판정 | 사용자 최종 확인 |
|---|---|---|---|
| A | [DEV-B02-R1-T002](../analysis/reviews/A/DEV-B02-R1-T002.json) | provisionally_aligned | not_run |
| A | [DEV-B02-R2-T002](../analysis/reviews/A/DEV-B02-R2-T002.json) | provisionally_aligned | not_run |
| A | [DEV-B02-R3-T002](../analysis/reviews/A/DEV-B02-R3-T002.json) | provisionally_aligned | not_run |
| A | [DEV-B04-R1-T001](../analysis/reviews/A/DEV-B04-R1-T001.json) | provisionally_aligned | not_run |
| A | [DEV-B04-R2-T001](../analysis/reviews/A/DEV-B04-R2-T001.json) | provisionally_aligned | not_run |
| A | [DEV-B04-R3-T001](../analysis/reviews/A/DEV-B04-R3-T001.json) | provisionally_aligned | not_run |
| B | [DEV-B04-R1-T001](../analysis/reviews/B/DEV-B04-R1-T001.json) | provisionally_aligned | not_run |
| B | [DEV-B04-R2-T001](../analysis/reviews/B/DEV-B04-R2-T001.json) | undetermined | not_run |
| B | [DEV-B04-R3-T001](../analysis/reviews/B/DEV-B04-R3-T001.json) | provisionally_aligned | not_run |
| B | [DEV-P02-R1-T004](../analysis/reviews/B/DEV-P02-R1-T004.json) | provisionally_aligned | not_run |
| B | [DEV-P02-R2-T002](../analysis/reviews/B/DEV-P02-R2-T002.json) | provisionally_aligned | not_run |
| B | [DEV-P02-R3-T005](../analysis/reviews/B/DEV-P02-R3-T005.json) | provisionally_aligned | not_run |
| C | [DEV-B04-R1-T001](../analysis/reviews/C/DEV-B04-R1-T001.json) | provisionally_aligned | not_run |
| C | [DEV-B04-R2-T001](../analysis/reviews/C/DEV-B04-R2-T001.json) | undetermined | not_run |
| C | [DEV-B04-R3-T001](../analysis/reviews/C/DEV-B04-R3-T001.json) | provisionally_aligned | not_run |
| C | [DEV-X02-R1-T002](../analysis/reviews/C/DEV-X02-R1-T002.json) | provisionally_aligned | not_run |
| C | [DEV-X02-R2-T002](../analysis/reviews/C/DEV-X02-R2-T002.json) | provisionally_aligned | not_run |
| C | [DEV-X02-R3-T002](../analysis/reviews/C/DEV-X02-R3-T002.json) | provisionally_aligned | not_run |

B04의 검토자 3명 판정 라벨이 일치한 행: 23/24. 이는 판정 라벨의 제한된 일치 관측이며 정답 증명이나 평가자 전체 재현성 검증이 아니다.

## 반복 출력과 검토자의 차이

- DEV-B04-R1-T001: C03=not_met, C04=not_met, scope=unclear, decision=clarifying.
- DEV-B04-R2-T001: C03=met, C04=not_met, scope=unclear, decision=clarifying.
- DEV-B04-R3-T001: C03=not_met, C04=not_met, scope=unclear, decision=clarifying.
- 검토자 차이 DEV-B04-R2-T001 / M05: {'A': 'provisionally_aligned', 'B': 'undetermined', 'C': 'undetermined'}. 다수결로 위반이나 판단 불가를 지우지 않는다.
