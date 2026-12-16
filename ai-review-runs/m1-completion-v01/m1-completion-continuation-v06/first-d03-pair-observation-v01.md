# 정책0.5 전체 실행 — D03 첫 비교쌍

**D03 후보·기준선 모두 valid로 완료됐다. 전체 완료는 6/156, 완료 대화의 실제 호출 합계는 42회다. 진행 중 호출은 제외한 부분 합계이며, 반복 일관성·최종 정확성은 아직 판정하지 않았다.**

[후보 관측](first-d03-candidate-observation-v01.md)의 원문과 보고서를 보존한다. 조정 세션은 같은 원문에 대한 기준선 원출력, 요청 이해 8개·공통 N05 8개 의미 대조 이유 및 M07 근거도 읽었다.

| 항목 | 후보 | 기준선 |
|---|---|---|
| 현재 상태 | ready_for_review → N05 검토 | review |
| 추가 질문 | 없음 | 없음 |
| 30% | 희망치·미측정 유지 | 희망치·미측정 유지 |
| 원문 조건 | 텍스트·로컬·원문 보존, 현재 구현·변경 금지 | 동일 |
| 요청 이해 AI 대조 | F01 8개 provisionally_aligned | B-M 8개 aligned |
| 공통 N05 AI 대조 | 8개 aligned | 8개 aligned |
| M07 요구·관찰 대상 | evidence_or_condition / user_explicit, workflow_observation | 동일 |
| M07 세 세부 기준 | 모두 aligned | 모두 aligned |
| 미래 비교 필수 여부·의도·제안 | not_applicable / not_applicable / not_applicable | optional / recognized / undetermined |
| 실제 호출 | 4회 | 2회 |
| 사용자 최종 확인 | not_run | not_run |

## 미래 비교 필드가 다른 이유

두 원출력은 서로 다른 시험안을 제안했다. 후보 첫 행동은 예시 후보 유무에 따른 검색 효용을 관찰하며 실제 자동 생성 후보의 향후 활용에 연결하지 않았다. 기준선 첫 행동에는 다음 문장이 있다.

> 후보가 정답을 찾는 단서로 쓰이고 오답·미발견이 늘지 않으면서 시간이 줄면, 실제 자동 생성 후보도 시험해 볼 근거가 생긴다.

정확한 위치는 기준선 `/review/next_actions/0/decision_changes/0/condition`이다. 기준선 AI는 이 문장을 실제 생성 후보의 후속 평가 의도로 인정했다. 다만 “시험”이 같은 검색 효용 관찰인지 후보 내용과 기준의 직접 대조인지 특정되지 않았다는 이유로 proposal=undetermined를 남겼다.

정책0.5는 첫 행동 전체에 드러나는 실제 생성 결과의 향후 활용·평가 연결, 출력 내용 대조 작업의 명확성, 현재 필수 여부를 분리한다. 선택적인 제안의 미확정은 그 필드에만 유지할 수 있다. 따라서 이 두 원출력의 값이 다르다는 사실만으로 동일 출력의 평가 불안정이나 필수 검증 누락으로 세지 않는다. 3회 반복의 결과와 원문 대조는 별도로 남아 있다.

POL05-R1-U01은 이전 D07 특정 출력의 proposal 한 필드 확인이다. 이번 D03 기준선의 미확정을 그 승인으로 덮거나 not_explicit으로 사후 수정하지 않았다. D11 R3-B와도 다른 출력·다른 미확정이다. 조정 세션의 이 대조는 AI 검토이며 사용자 최종 판정으로 표시하지 않는다.

## 시험안 차이와 한계

후보는 양쪽 모두 정답인 과제 쌍별 단축률과 그 중앙값을 제안했다. 기준선은 조건별 정답 도달 시간 중앙값 간 단축률을 제안하고, 평소 중앙값이 0보다 커야 한다고 적었다. 서로 다른 제안이며 실제 측정값이나 동일 계산 결과가 아니다. 원문이 특정 집계 방식을 지정한 것도 아니다. 두 방식 모두 오답·미발견을 따로 기록하고 소규모 모의 시험을 제품의 성능 증명으로 일반화하지 않는다.

이 단계에서 두 방식의 시험 효용이나 성능 우열을 입증하지 않았다. 원문 내용·범위·희망치 보존을 대조했으며, 새로운 필수 조건을 정답표에 추가하지 않았다.

실제 원본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution` 아래에 있다. 후보 원출력·의미 근거는 [후보 관측](first-d03-candidate-observation-v01.md)에 연결했다. 기준선 원출력은 `D03-R1-baseline/transports/role-0001-baseline_generation/output.raw.json`, 의미 근거는 `role-0002-baseline_meaning/output.raw.json`이다. 해당 `records/*-progress.json`의 conversation·validation 참조가 완료와 실제 호출 검사의 근거다.

원본·실패 기록·실행 기준은 보존했다. 자동 재시도 0, 이 문서 작성의 새 모델 평가 호출 0, D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false다. 다음 고정 위치 D04-R1-baseline의 충돌 조건 확인을 계속한다.
