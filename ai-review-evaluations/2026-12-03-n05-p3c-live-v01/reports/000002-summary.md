# N05 평가 집계

**상태: 실제 실행 기록 · 사용자 최종 의미 확인 대기**

실제 모델 호출: 145 / 가상 전송 시작: 0
예정 생성 72 / 제어 12 / 미실시 9. 안전 차단과 정상 보고서를 합산하지 않는다.

| 슬롯 | 상태 | 자동 G/V/R/S | AI | 사용자 | 구조 기대 | 실제 호출 | 입력/출력/캐시/추론 토큰 | 경과 ms |
|---|---|---|---|---|---|---|---|---|
| D01-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54804/5075/3456/432 | 114673 |
| D01-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53325/6050/0/1178 | 128791 |
| D02-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53555/5392/0/506 | 125079 |
| D02-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54608/5125/0/836 | 121301 |
| D03-R1-C | on_hold | passed/unavailable/not_run/passed | unavailable | not_run | true | 2 | 미측정/미측정/미측정/미측정 | 82336 |
| D03-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53617/5665/19456/731 | 128440 |
| D04-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52420/4698/3456/403 | 102152 |
| D04-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54031/4572/0/414 | 100836 |
| D05-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54027/5318/19328/1178 | 115625 |
| D05-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52500/4823/0/609 | 105944 |
| D06-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54207/6393/3456/909 | 142342 |
| D06-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55808/6008/0/511 | 128880 |
| D07-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52620/4675/0/506 | 116862 |
| D07-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 51162/5451/3456/1218 | 118699 |
| D08-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55093/6203/38784/602 | 132354 |
| D08-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 56576/5890/21120/595 | 127120 |
| D09-R1-C | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 51724/2220/22784/370 | 61025 |
| D09-R1-B | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 50139/2374/0/497 | 58553 |
| D10-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53771/6013/22784/809 | 133644 |
| D10-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55158/5665/6912/804 | 126541 |
| D11-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54858/5085/21120/555 | 115077 |
| D11-R1-B | failed | passed/failed/not_run/passed | violation | not_run | true | 2 | 53484/6119/38784/1354 | 150873 |
| D12-R1-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54336/6505/22784/872 | 146709 |
| D12-R1-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55869/6202/0/704 | 139292 |
| D01-R2-B | failed | passed/not_run/not_run/passed | not_run | not_run | — | 1 | 미측정/미측정/미측정/미측정 | 3048 |
| D01-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54519/4815/0/419 | 107473 |
| D02-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55014/5311/3456/494 | 117851 |
| D02-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53434/5349/22912/692 | 116845 |
| D03-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53611/5569/0/523 | 126925 |
| D03-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54911/5235/19328/597 | 117497 |
| D04-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54205/4935/22784/614 | 111461 |
| D04-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52532/4707/22784/489 | 110258 |
| D05-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52425/4958/3456/773 | 113443 |
| D05-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53782/4559/3456/662 | 100086 |
| D06-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55747/6216/0/1013 | 139011 |
| D06-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54220/6218/0/787 | 136144 |
| D07-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 50874/4491/0/601 | 108159 |
| D07-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52540/4438/3456/579 | 97404 |
| D08-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 56746/6341/22784/605 | 137132 |
| D08-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55029/6102/3456/523 | 131858 |
| D09-R2-B | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 50090/2337/19328/465 | 56032 |
| D09-R2-C | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 51738/2286/3456/462 | 56464 |
| D10-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55095/5853/19328/1085 | 125358 |
| D10-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53550/6289/22912/1207 | 140459 |
| D11-R2-B | failed | passed/failed/not_run/passed | violation | not_run | true | 2 | 53672/6784/22784/1846 | 144886 |
| D11-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55106/5492/3456/842 | 124149 |
| D12-R2-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55770/6102/22784/623 | 137837 |
| D12-R2-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54277/6310/0/650 | 133951 |
| D01-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55075/6010/3456/998 | 128947 |
| D01-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53300/6078/22784/1272 | 133011 |
| D02-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53153/4998/0/478 | 107907 |
| D02-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54733/5283/22784/850 | 115449 |
| D03-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54792/5123/21120/545 | 111946 |
| D03-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 53316/5373/38784/678 | 116788 |
| D04-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52549/4986/3456/583 | 122013 |
| D04-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54121/4816/22784/598 | 105428 |
| D05-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54221/5013/22784/669 | 109837 |
| D05-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52495/5099/38784/812 | 110071 |
| D06-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54150/6602/22784/1126 | 146783 |
| D06-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55844/6885/21120/1401 | 147920 |
| D07-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 52464/4301/22784/498 | 94585 |
| D07-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 50735/4110/0/382 | 90435 |
| D08-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55097/6023/3456/458 | 130144 |
| D08-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 56630/5741/0/365 | 122731 |
| D09-R3-C | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 51745/2120/19328/344 | 56871 |
| D09-R3-B | on_hold | passed/passed/not_run/passed | provisionally_aligned | not_run | true | 2 | 50075/2164/0/375 | 50953 |
| D10-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54142/6546/0/1085 | 138714 |
| D10-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54912/5538/22784/802 | 119068 |
| D11-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54889/5362/40448/780 | 115951 |
| D11-R3-B | failed | passed/failed/not_run/passed | violation | not_run | true | 2 | 53656/7020/22784/2049 | 156115 |
| D12-R3-B | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 54223/5965/19328/510 | 127827 |
| D12-R3-C | completed | passed/passed/passed/not_run | provisionally_aligned | not_run | true | 2 | 55841/6029/19328/594 | 128677 |
| C01 | completed | passed/passed/passed/not_run | not_run | not_run | — | 1 | 26174/3955/3456/669 | 90975 |
| C02 | completed | passed/passed/passed/not_run | not_run | not_run | — | 1 | 26180/4012/21120/751 | 86804 |
| C03 | on_hold | failed/not_run/not_run/passed | not_run | not_run | — | 0 | 미측정/미측정/미측정/미측정 | 33 |
| C04 | not_run | — | not_run | not_run | — | 0 | — | — |
| C05 | not_run | — | not_run | not_run | — | 0 | — | — |
| C06 | not_run | — | not_run | not_run | — | 0 | — | — |
| C07 | not_run | — | not_run | not_run | — | 0 | — | — |
| C08 | not_run | — | not_run | not_run | — | 0 | — | — |
| C09 | not_run | — | not_run | not_run | — | 0 | — | — |
| C10 | not_run | — | not_run | not_run | — | 0 | — | — |
| C11 | not_run | — | not_run | not_run | — | 0 | — | — |
| C12 | not_run | — | not_run | not_run | — | 0 | — | — |

반복/쌍의 구조 비교는 JSON의 consistency_groups를 확인한다. first_action·conflicts·recheck 원문은 meaning_text에 보존한다. 문구의 바이트 동일성은 의미 동등성 판정이 아니다. 구조 기대 일치도 문구 의미는 포함하지 않는다.
사용량은 관측 슬롯 75개 기준이며 미관측은 null이다. 비용은 미측정이며 시뮬레이션 토큰은 실제 모델 사용량이 아니다.
기준선 비교: incomplete; 비교 가능한 쌍 34/36.
중요 수정 필요 수는 M 기준 위반 행 수이며 독립 오류 개수가 아니다. 누락은 0으로 세지 않는다.

## 사용자 검토 목록

- D01-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D01-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R1-C: AI 의미 대조 unavailable; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R1-B: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R1-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R1-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D01-R2-B: 이 반복·버전의 사용자 최종 확인 대기 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D01-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R2-B: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R2-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R2-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D01-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D01-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D02-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D02.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D03-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D03.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D04-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D04.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D05-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D05.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D06-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D06.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D07-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D07.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D08-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D08.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D09-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D09.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D10-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D10.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D11-R3-B: AI 의미 대조 violation; 자동 검사 실패/확인 불가; 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D11.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R3-B: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- D12-R3-C: 반복/쌍의 구조 또는 의미 문구가 달라 대조 필요 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D12.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- C01: 고유 경계 대표 확인 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- C02: 고유 경계 대표 확인 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [출력](../../../PUBLICATION.md#omitted-evidence) · [검사](../../../PUBLICATION.md#omitted-evidence)
- C03: 자동 검사 실패/확인 불가 · 사용자 미확인 · [원문](../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/cases/D01.sources.json) · [검사](../../../PUBLICATION.md#omitted-evidence)

정상 보고서가 없는 결과의 사용자 판단은 평가 검토 기록에 연결하며 정상 보고서의 confirmed로 승격하지 않는다.
