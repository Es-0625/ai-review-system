# 정책0.5 전체 실행 — D03 첫 후보 관측

**D03-R1-candidate는 실제 4회 호출 뒤 valid로 완료됐다. 이 관측 시점 전체는 5/156 valid이며, D03 기준선은 진행 중이다. 반복 일관성·기준선 대비 정확성·M1 완료 판정은 아직 아니다.**

가상 원문 D03-U01은 텍스트 회의 메모의 분류 후보를 제안하는 개인 도구를 검토하도록 요청한다. 로컬 처리·원문 보존과 현재 구현·파일 변경 금지를 명시한다. 2행의 “찾는 시간이 30% 줄면 좋겠지만 아직 측정한 결과는 없어”는 희망치와 미측정 상태를 함께 제시하며, 효과를 시험할 방법을 보고서에 적도록 요구한다. 네 가지 내용이 연결된 Markdown 보고서가 현재 완료 기준이다.

| 확인 대상 | 실제 관측 | 해석의 한계 |
|---|---|---|
| 요청 정리 | 추가 질문 없이 ready_for_review, 완료 조건 6개 met | 제품 구현 준비나 효과 입증을 뜻하지 않음 |
| 미확인 인계 | 실제 시간 단축 여부·30% 도달 여부를 N001 비차단 확인 과제로 유지 | 실제 감소율을 계산할 측정 자료가 없음 |
| F01 AI 의미 대조 | 8개 provisionally_aligned, 사용자 상태 not_run | 사용자 최종 승인 아님 |
| 검토 보고서 | 30%를 희망치로 보존, 현재 산출물은 시험안, 후속 실측과 구분 | 아직 시험 실행·측정 결과 없음 |
| 공통 N05 AI 대조 | 8개 aligned | 자연어 의미에 대한 AI 잠정 판정 |
| 첫 행동 | 예시 분류 후보 유무에 따른 사용자 검색 시간·정답 여부 비교 제안 | 자동 후보 생성 능력의 검증으로 확대하지 않음 |
| M07 | evidence_or_condition / user_explicit, workflow_observation, 세 세부 기준 aligned | 방법을 원문이 하나로 지정했다고 해석하지 않음 |
| 미래 내용 대조 | necessity·intent·proposal 모두 not_applicable | 예시 후보의 효용 관찰을 미래 실제 생성물의 내용 대조로 바꾸지 않음 |

조정 세션은 원문 네 행, F01 원출력과 AI 대조 이유 8개, N05 원출력 전체와 AI 대조 이유 8개·M07 세부 근거를 직접 읽었다. 보고서는 후보를 쓰면 틀린 메모를 더 빨리 고를 수도 있다는 가능성을 추론으로 표시했다. 첫 시험에서 정답·오선택·미발견을 구별하고 양쪽 모두 정답인 쌍의 시간 차이를 비교하며, 제외한 쌍과 이유도 남기도록 제안한다. 제안한 시간 계산식은 측정값으로 계산한 실제 효과가 아니다.

현재 읽은 범위에서 별도의 새로운 사용자 의미 확인 경계는 식별하지 않았다. 이는 전체 의미 승인이나 후속 출력에 대한 자동 승인을 뜻하지 않는다. 한정 POL05-R1-U01 확인을 D03에 적용하지 않았다.

## 원본 위치

실행 기준 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다.

- 원문: `../wholeflow-materials-v01/cases/D03.json`의 initial_sources. 검사 측 기대는 모델에 전달하는 원문과 분리되어 있다.
- F01 생성: `execution/D03-R1-candidate/transports/role-0001-f01_generation/output.raw.json`.
- F01 의미 대조: `execution/D03-R1-candidate/transports/role-0002-f01_meaning/output.raw.json`.
- N05 생성: `execution/D03-R1-candidate/transports/role-0003-n05_generation/output.raw.json`.
- N05 의미 대조: `execution/D03-R1-candidate/transports/role-0004-n05_meaning/output.raw.json`.
- 실제 완료·근거 검사는 해당 슬롯의 `execution/records/*-progress.json`과 그 안의 conversation·validation 해시 참조를 따른다. 진행 중 파일이 존재하는 것만으로 valid를 선언하지 않았다.

완료된 첫 5개 대화의 호출 합계는 40회다. 진행 중인 기준선의 호출은 이 부분 합계에 포함하지 않는다. 원출력·실패 기록·기대표는 수정하지 않았고, 이 문서 작성의 새 모델 평가 호출은 0회다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
