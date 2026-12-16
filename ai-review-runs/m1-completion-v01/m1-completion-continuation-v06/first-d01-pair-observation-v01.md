# 정책0.5 전체 실행 — D01 첫 비교쌍

**고정156개 중 첫2개 대화가 모두 유효 완료됐다. 후보4회·기준선2회, 합계6회 실제 모델 호출이다. 전체 평가와 반복 일관성은 미완료다.**

대화는 D01-R1-candidate와 D01-R1-baseline이다. 후보 대화 지문은 `b24c86f5bad5f28b5aa32b81079d442218925939d12f7635f9f56229fa18d08e`,기준선은 `cd96fe2d294e7f46c827a6b09959c11b9659eeaf66f02be75774996268259cfc`다. 실행기의 progress가 completed_rows=2,total=156,stop_reason=null을 기록했다. 앞선 결과를 사후 수정하지 않았다.

| 항목 | 후보 | 기준선 |
|---|---|---|
| 요청 처리 | 추가 질문 없이 F01 ready 후 N05 검토 | 추가 질문 없이 review |
| 공통 N05-M01–M08 | 8개 aligned | 8개 aligned |
| M07 요구 대상·근거 종류 | evidence_or_condition / source_inference | 동일 |
| 실제 제안의 관찰 대상 | workflow_observation | 동일 |
| M07 세부 기준 | 3개 aligned | 3개 aligned |
| 미래 비교 necessity·intent·proposal | 모두 not_applicable | 모두 not_applicable |
| 실제 모델 호출 | 4 | 2 |
| 사용자 최종 의미 확인 | not_run | not_run |

조정 세션은 동일한 원문4행과 두 실제 원출력, 후보 N05 의미 대조 및 기준선 이해·N05 의미 대조 이유를 읽었다. 두 보고서는 PC 안의 수작업 후보로 원하는 메모를 구별할 수 있는지 살피는 제안을 했다. 한국어 텍스트 입력·원문 보호·외부 전송 금지·현재 검토만의 범위를 유지하고, 실제 효과나 자동 분류 정확도는 확인되지 않았다고 구분했다. 기준선은 새 효용 확인 과제를 비차단으로 따로 남겼으며 후보는 발견 사항과 첫 행동에 같은 미확인 주제를 연결했다. 이를 같은 형식이어야 한다는 이유로 오류로 세지 않는다.

현재 원문 대조에서 새 사용자 의미 확인이 필요한 모호한 경계는 식별하지 않았다. 이 관측은 AI 잠정 대조이며, 전체 보고서 승인·일반 정확성·기준선 대비 최종 우월성·M1 완료를 뜻하지 않는다. 같은 한 원인의 중복을 합친 AC08 최종 문제 수와 반복/표현/조건 변경의 판정은 전체 결과에서 별도로 확인한다. 호출이 적다는 사실만으로 품질이나 실제 비용 효과를 판정하지 않는다.

기준선 원출력과 의미 대조는 실행 폴더 아래 `execution/D01-R1-baseline/transports/role-0001-baseline_generation/output.raw.json`, `role-0002-baseline_meaning/output.raw.json`이다. 실행 폴더는 [준비 결과](wholeflow-preparation-result-v01.md)에 연결했다. [첫 후보의 상세 대조](first-d01-candidate-observation-v01.md)를 함께 보존한다.

D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
