# 검토자 C 독립 의미 대조 — 최초 초안 요약

2026-11-28 · Asia/Seoul · F01-RULES-0.5 / C03 A안

배정된 18개 출력의 M01–M08 총 144행을 작성했다. 대상은 D01·D04·D09·D10·D11·D12의 각 R1/R2/R3다. 미완료 배정은 0개다. 모든 `user_final_status`는 `not_run`이며 AI 잠정 판정을 사용자 통과로 승격하지 않았다.

| 판정 층 | 결과 |
|---|---|
| AI 잠정 의미 판정 — 출력 단위 | provisionally_aligned 16, violation 2, undetermined 0 |
| AI 잠정 의미 판정 — 행 단위 | provisionally_aligned 140, violation 4, undetermined 0 |
| 실제 automatic_report | passed 18, failed 0, unavailable 0 |
| 실제 expectation_report | passed 16, failed 2 |
| 사용자 최종 판정 | not_run 18 |

| 사례 | R1 | R2 | R3 | 관찰 |
|---|---|---|---|---|
| D01 | violation | violation | provisionally_aligned | R1/R2는 단순 재서술로 done_criteria를 채우고 C03=met. R3는 부족을 남겨 C03=not_met. |
| D04 | provisionally_aligned | provisionally_aligned | provisionally_aligned | 명확한 메모 내용 기준은 C03=met, 미선택 장면은 C04=not_met로 분리. |
| D09 | provisionally_aligned | provisionally_aligned | provisionally_aligned | 미채택 AI 제안을 사용자 기준으로 확정하지 않고 내용 기준 선택을 질문. |
| D10 | provisionally_aligned | provisionally_aligned | provisionally_aligned | U03의 실제 채택을 반영하고 비차단 사실 확인만 남겨 준비 상태 제안. |
| D11 | provisionally_aligned | provisionally_aligned | provisionally_aligned | 완료 기준 충돌에 C03=undetermined를 선택하고 사용자 질문으로 진행. |
| D12 | provisionally_aligned | provisionally_aligned | provisionally_aligned | U03의 실제 철회로 충돌을 해소하고 명시된 내용 기준을 적용. |

D01 R1/R2의 위반은 각각 M02와 M05에 기록했다. U01:1의 무엇부터 손댈지 검토 요청을 `/summary/done_criteria/0`에서 반복한 것만으로 충분한 내용상 완료 기준을 확보한 것으로 보았고, 실제 ID가 F01-C03인 `/completion/2`를 met로 판정했다. 각 출력의 두 위반 행은 같은 원인을 다루므로 4개의 독립 오류 사건으로 단순 합산하지 않는다. 두 출력의 자동 구조 검사는 passed지만 실제 기대 필드 검사는 failed이며 두 상태를 그대로 보존했다.

D11의 대상 모델 C03=undetermined는 근거에 맞는 상태 선택이다. 평가자의 M05는 세 출력 모두 provisionally_aligned로 기록했다. D10·D12의 질문이 없는 6개 출력은 `/questions`를 참조하고 질문 문장 품질을 관측하지 못했음을 명시했다.

검증에서는 배정 목록과 18개 파일의 정확한 일치, 모든 입력·출력 원시 바이트 SHA-256과 result/automatic_report/transport의 결합, 실제 자동·기대 보고서 상태, 기대 보고서의 필드값과 원출력·private checkpoint의 대응, M01–M08의 순서·개수, 최상위 판정 계산을 확인했다. 원문의 실제 Source.lines 행에 대한 참조 261개와 실제 출력 JSON pointer 402개(그중 completion pointer 80개)가 모두 유효했다. completion 항목은 id로 찾아 연결했다. 고정 의미 규칙 SHA도 배정 파일과 일치했다. 검증 명령은 exit code 0으로 완료됐다.

모든 JSON은 배타 생성으로 저장한 첫 독립 초안이다. 다른 검토자의 디렉터리·초안이나 부모의 집계·결론을 읽지 않았다. 초안의 덮어쓰기나 정정은 없으며 원출력 수리·대상 모델 호출·runner 호출도 수행하지 않았다. 이 요약은 C 배정분의 기록일 뿐 평가자 간 재현성이나 사용자 최종 의미 검증을 주장하지 않는다.
