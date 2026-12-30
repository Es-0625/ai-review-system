# Task 3 상태명 대응 보완 범위 0.1

독립 명세 검토의 상태명 문제를 원 스키마와 대조하면서, 부모 작업자의 최초 수정 지시에 있던 “review의 provisionally_aligned” 전제가 부정확함을 확인했다. 그 지시는 실제 계약 대신 적용하지 않는다. 원 지시·검토·59/59 결과는 보존하고 이 정정 기록을 덧붙인다.

| 실제 위치 | 원 계약의 개별 행 상태 |
|---|---|
| F01 의미 출력 ai_rows[].ai_result | provisionally_aligned / violation / undetermined |
| N05 의미 출력 verdicts[].status | aligned / violation / undetermined |
| 기준선 의미 출력 understanding[].status | aligned / violation / undetermined |
| 기준선 의미 출력 review.verdicts[].status | aligned / violation / undetermined |

원 N05 schema는 `general-m07-candidate-proposal-v02/plan/prompts/meaning-output-schema.json#/properties/verdicts/items/properties/status/enum`, 기준선 review schema는 `wholeflow-baseline-proposal-v02/contract.json#/definitions/MeaningOutputV03/properties/verdicts/items/properties/status/enum`이다. 기준선 `wholeflow-baseline-meaning-proposal-v03/contract.mjs:14,48`은 understanding 상태를 검사하고, 72행은 검사 후 집계한 semantic_status에 provisionally_aligned를 사용한다. 개별 모델 행과 호스트 집계를 혼동하지 않는다.

따라서 n05_meaning·baseline_meaning의 역할 설명에서 공통 J02가 말하는 잠정 적합의 의미를 각 기존 개별 행의 aligned로 대응시킨다. 공통 J/SB 원문·renderer, F01 필드, 원 출력 schema·validator는 변경하지 않는다. 호스트 집계값이나 원 schema의 다른 필드도 일괄 치환하지 않는다.

검사는 실제 원 validator와 schema로 N05 verdict·기준선 understanding·review verdict에 잘못 들어간 provisionally_aligned를 거부하는지 확인한다. 유효한 전체 기준선 응답과 review=null은 유지한다. 역할 설명·실제 전송·저장 후 재검사가 같은 보완 지문을 사용해야 한다.

이 문제는 프롬프트와 계약의 모호성이다. 이전 합성 시험 통과를 실제 모델에서 잘못된 enum이 발생했다는 증거로 바꾸지 않는다. 실패 재현·수정 후 검사·독립 재검토를 별도 기록한다.
