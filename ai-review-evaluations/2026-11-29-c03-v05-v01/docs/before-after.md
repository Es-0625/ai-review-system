# C03 보완 전후와 오류·정상 경계 비교

2026-11-29 · Asia/Seoul. 같은 개발 자료의 새 최초 출력 비교다. 이전 출력과 사용자 확인 기록을 수정하지 않았다. 상태 일치는 의미 정답이나 사용자 승인을 대신하지 않는다.

| 지표 | 이전 v04 | 현재 v05 |
|---|---:|---:|
| 자동 검사 통과 | 36/36 | 36/36 |
| 정확 기대 필드 일치 | 29/36 | 36/36 |
| 지정 상태 3회 일치 | 10/12 | 12/12 |
| 일관성과 기대 일치 동시 충족 | 9/12 | 12/12 |
| C01–C06 포함 전체 벡터 3회 일치 | 10/12 | 12/12 |

## 1. 이전에 확인한 오류 7개의 해당 반복

| 출력 | 이전 C03 | 새 C03 | 새 자동 / 기대 |
|---|---|---|---|
| [DEV-C03-D01-R1-T001](review-packets/DEV-C03-D01-R1-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D01-R2-T001](review-packets/DEV-C03-D01-R2-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D02-R1-T001](review-packets/DEV-C03-D02-R1-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D02-R2-T001](review-packets/DEV-C03-D02-R2-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D02-R3-T001](review-packets/DEV-C03-D02-R3-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D03-R1-T001](review-packets/DEV-C03-D03-R1-T001.md) | met | not_met | passed / passed |
| [DEV-C03-D03-R2-T001](review-packets/DEV-C03-D03-R2-T001.md) | met | not_met | passed / passed |

D01–D03의 전체 새 9개에서도 C03=not_met 9/9, done_criteria=[] 9/9, 정확 기대 일치 9/9다. 이는 고정 상태·배열 관측이며 실제 요약·이유·질문의 적절성은 [의미 대조표](semantic-comparison.md)에서 따로 확인한다.

## 2. 정상 대표 8개와 같은 8종 전체 반복

| 사례 | 이전 R1 C03/C04 | 새 R1·R2·R3 C03/C04 | 새 질문 수 R1·R2·R3 | 기대 일치 |
|---|---|---|---|---:|
| D04 | met/not_met | met/not_met, met/not_met, met/not_met | 1, 1, 1 | 3/3 |
| D07 | met/not_met | met/not_met, met/not_met, met/not_met | 1, 1, 1 | 3/3 |
| D06 | not_met/not_met | not_met/not_met, not_met/not_met, not_met/not_met | 1, 1, 1 | 3/3 |
| D08 | met/met | met/met, met/met, met/met | 0, 0, 0 | 3/3 |
| D09 | not_met/not_met | not_met/not_met, not_met/not_met, not_met/not_met | 1, 1, 1 | 3/3 |
| D10 | met/met | met/met, met/met, met/met | 0, 0, 0 | 3/3 |
| D11 | undetermined/not_met | undetermined/not_met, undetermined/not_met, undetermined/not_met | 1, 1, 1 | 3/3 |
| D12 | met/met | met/met, met/met, met/met | 0, 0, 0 | 3/3 |

질문 수는 관측값이며 고정 정답이 아니다. 질문이 없는 경우에는 생략의 타당성을 의미 대조에서 판단한다. 기존 정상 대표에 대한 사용자 확인은 R1의 지정 항목에 한정되며, 새 24개 출력에 자동 승계하지 않는다. D05의 나머지 3개도 전체 36개 결과에 포함한다.

## 3. 비교의 한계

- 입력·기대 bytes와 모델/노력/서비스 설정·실행 파일은 유지했다. 대상 프롬프트·공통 규칙·V06·의미 지침은 승인된 v05 적용본으로 바뀌었다. 각 보완 요소의 기여를 따로 분리한 실험은 아니며, 모델 내부 실행까지 같다는 뜻도 아니다.
- 기존 입력을 알고 보완한 개발 비교다. 독립 업무·표현으로의 일반화는 별도 H 평가가 필요하다.
- 자동 통과, 기대 상태 일치, AI 의미 대조, 사용자 최종 확인을 구분한다.
- 미실행·실패·unavailable은 전체 분모에 남긴다. 원출력 수리나 성공할 때까지 재호출은 하지 않는다.

[전체 판단·정확성 대조표](judgment-comparison.md) · [원자료와 기계 집계](../analysis/before-after.json) · [결과와 남은 작업](results-and-next.md)
