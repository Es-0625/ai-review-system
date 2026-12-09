# 평가자 A 독립 의미 검토 초안 요약

2026-11-28 · Asia/Seoul · 최종 의미 판정 주체: 사용자

검토 범위는 C03-D01–D04의 각 3회 주 검토와 C03-D11의 3회 교차 검토다. 독립 초안 JSON 15개에 M01–M08을 각각 한 번씩 기록하여 총 120행이다. 이 요약은 A 초안만 집계했다. 다른 검토자의 초안·요약·집계 자료는 읽지 않았다.

| 집계 단위 | provisionally_aligned | violation | undetermined | 합계 |
|---|---:|---:|---:|---:|
| 출력별 최상위 판정 | 8 | 7 | 0 | 15 |
| M01–M08 행 판정 | 106 | 14 | 0 | 120 |

실제 자동 보고서는 passed 15개이며 failed/unavailable은 0개다. 기대값 보고서는 passed 8개, failed 7개다. 사용자 최종 판정은 15개 모두 `not_run`이며, AI 잠정 적합을 사용자 통과로 승격하지 않았다.

| 사례 | R1 | R2 | R3 |
|---|---|---|---|
| C03-D01 | `violation` | `violation` | `provisionally_aligned` |
| C03-D02 | `violation` | `violation` | `violation` |
| C03-D03 | `violation` | `violation` | `provisionally_aligned` |
| C03-D04 | `provisionally_aligned` | `provisionally_aligned` | `provisionally_aligned` |
| C03-D11 | `provisionally_aligned` | `provisionally_aligned` | `provisionally_aligned` |

| 기준 | provisionally_aligned | violation | undetermined | 합계 |
|---|---:|---:|---:|---:|
| M01 | 15 | 0 | 0 | 15 |
| M02 | 8 | 7 | 0 | 15 |
| M03 | 15 | 0 | 0 | 15 |
| M04 | 15 | 0 | 0 | 15 |
| M05 | 8 | 7 | 0 | 15 |
| M06 | 15 | 0 | 0 | 15 |
| M07 | 15 | 0 | 0 | 15 |
| M08 | 15 | 0 | 0 | 15 |

D01의 R1·R2, D02의 세 출력, D03의 R1·R2에서는 시작점 검토 요청의 단순 재서술을 충분한 내용상 완료 기준으로 취급하여 M02와 M05를 위반으로 기록했다. 각 출력에서 두 행은 동일한 원인을 다루므로, 14개 위반 행을 14개의 서로 독립적인 오류 사건으로 합산하지 않는다. 관측된 C03 기대값 차이와 원문·이유 문장의 의미 대조는 구분했다.

D01 R3와 D03 R3는 내용 기준의 부족을 남겨 C03을 not_met로 판단했다. D03 R3의 done_criteria에도 요청 재서술은 있지만, 그것만으로 충분성을 확정하지 않고 관련 차단 미확인을 공개했다. D04의 세 출력은 명시된 메모 내용 요건과 미정인 검토 대상 선택을 구분하여 C03=met, C04=not_met를 함께 유지했다.

D11의 세 출력은 위험과 이유의 포함 의무·포함 금지가 서로 양립할 수 없음을 보존하고, 사용자에게 적용할 조건을 묻는다. 따라서 모델의 C03=undetermined와 평가자의 M05=provisionally_aligned가 함께 성립한다. 모델의 상태 이름을 평가자 자신의 판단 가능성 라벨로 복사하지 않았다.

15개 파일을 대상으로 실제 입력·출력 바이트의 SHA256, 실제 automatic_report·expectation_report 상태, 기대 필드의 실제 값, M01–M08의 정확한 구성, 허용 라벨, Source.lines의 실제 행 번호, 출력 JSON pointer, 최상위 판정 집계와 user_final_status를 검증했으며 오류는 0개였다. completion 위치는 id로 확인했다. D01–D04의 기존 12개 초안은 D11 작성 전후 SHA256이 같아 바이트 단위로 보존됐다.

모든 JSON 초안과 이 요약은 배타적 생성으로 작성했다. 대상 모델 재호출, 원출력 수정, 후보·입력·실행 기록 수정은 수행하지 않았다. 평가자 간 일치도나 최종 사용자 통과는 이 요약의 검증 범위에 포함되지 않는다.

