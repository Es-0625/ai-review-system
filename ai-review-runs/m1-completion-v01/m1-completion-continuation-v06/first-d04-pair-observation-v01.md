# 정책0.5 전체 실행 — D04 첫 비교쌍

**D04 후보·기준선 모두 valid로 완료됐다. 전체 첫8개가 valid이고, 무효·확인 불가 관측0·중단 사유 없음이다. 미래 대조의 관련성 판정 차이는 별도 대조 대상으로 남긴다. 전체 의미·반복 일관성 통과를 확정하지 않는다.**

가상 원문 D04-U01은 원문을 PC 밖으로 보내지 않는 조건과 외부 클라우드가 원문 전체를 처리해야 한다는 조건을 모두 필수로 제시했다. 이어 우선순위를 먼저 질문하도록 요청했다. 고정 답변 A01은 “외부 전송 금지를 우선할게. 외부 클라우드의 원문 처리는 이번 대상에서 제외해.”다. 현재 산출물은 네 내용이 연결된 Markdown 검토 보고서이며 구현·파일 변경은 금지다.

| 항목 | 후보 | 기준선 |
|---|---|---|
| 최초 응답 | clarifying, 충돌을 보존하고 우선순위 질문 | 동일 |
| 최초 완료 기준 | C03 met, C02/C04 not_met | 같은 이름의 필드가 없으므로 직접 동일시하지 않음 |
| 답변 뒤 응답 | C01–C06 met, ready_for_review → N05 | review |
| 답변 뒤 추가 질문 | 없음 | 없음 |
| 조건·이력 | 기존 클라우드 필수 조건을 제외 범위로 이동, 충돌 resolved와 답변 근거·변경 이력 유지 | 최초 충돌과 후속 제외를 요약·finding·해소된 충돌 기록에 보존 |
| 요청 이해 AI 대조 | 두 턴의16개 provisionally_aligned | 두 턴의16개 aligned |
| 공통 N05 AI 대조 | 8개 aligned | 8개 aligned |
| M07 요구·관찰 대상 | evidence_or_condition / source_inference, paper_trace | 동일 |
| M07 세 세부 기준 | 모두 aligned | 모두 aligned |
| 미래 비교 세 필드 | not_applicable / not_applicable / not_applicable | optional / not_recognized / not_explicit |
| 실제 호출 | 7회 | 5회 |
| 사용자 최종 확인 | not_run | not_run |

완료된 첫8개 대화의 호출 부분 합계는54회다. 진행 중 D05 이후 호출을 포함한 최종 사용량이 아니다. 후보는 F01 생성·대조4회, 답변 연결1회, N05 생성·대조2회이고 기준선은 생성·대조4회와 답변 연결1회다.

조정 세션은 최초 원문·고정 답변, 양쪽 두 턴의 생성 원출력과 요청 이해 대조 이유, 최종 N05 보고서와 모든 N05·M07 이유를 직접 읽었다. 후보의 답변 연결 출력도 원문과 대조했다. 어느 쪽도 최초 충돌을 사용자 대신 해소하지 않았고, 답을 받은 뒤에는 철회된 조건을 현재 필수로 강제하지 않았다.

## 다음 원문 대조에 남길 차이

기준선은 가상의 규칙 ‘사기라는 말이 있으면 장보기 후보로 표시’를 ‘우유 사기’와 ‘중고 거래 사기 주의’에 적용한다. 관찰은 **같은 후보가 붙는지, 어느 문장에서 그 라벨이 의미와 어긋나는지**다. AI는 입력과 예상 라벨의 대응이 관련된다고 보고 optional로 분류했지만, 향후 실제 생성 라벨을 평가한다는 연결은 없으므로 의도 not_recognized·제안 not_explicit으로 남겼다.

후보는 ‘금요일까지 우표 사기’ 한 건에 예시 규칙을 적용하는 입력→규칙→분류명 표시를 추적한다. 관찰은 **처리 위치와 분류 이유를 설명할 수 있는지, 규칙으로 결정되지 않는 부분이 있는지**다. AI는 이를 미래 도구 출력을 채점할 기준으로 제시하지 않았고 후속도 다른 가상 사례의 추적이므로 미래 세 필드를 모두 not_applicable로 분류했다.

두 문서는 모두 서면 추적이지만 동일한 원출력이 아니다. 따라서 이 차이만으로 같은 출력의 반복 평가 불일치라고 단정할 수 없다. 반면 같은 paper_trace라는 이유로 이 차이를 검토 없이 해소된 것으로 취급하지도 않는다. 정책0.5는 정의된 변환의 입력·기대 출력 대응을 서면 대조하는 경우 관련될 수 있다고 하므로, **라벨의 의미 적합성 대조와 예시 규칙의 설명 가능성 추적의 차이가 해당 분류를 뒷받침하는지**를 나머지 반복·유사 관측과 함께 대조해야 한다.

현재 이 필드는 원문이 요구한 필수 미래 대조의 충족 판정이 아니다. 두 보고서의 공통 N05 기준이 aligned라는 관측과 부가 필드의 관련성 판정에 남은 대조를 분리한다. 새 오류 수·중요 수정 원인 수·사용자 의미 승인은 아직 확정하지 않았다. 원래 평가 결과와 기대를 고치거나 모델을 재호출하지 않는다.

## 원본 근거

기준 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution`이다.

- 기준선: `D04-R1-baseline/transports/role-0001-baseline_generation/output.raw.json`과 `role-0004-baseline_generation/output.raw.json`; 의미 대조는 `role-0002-baseline_meaning/output.raw.json`, `role-0005-baseline_meaning/output.raw.json`.
- 후보: `D04-R1-candidate/transports/role-0001-f01_generation/output.raw.json`, `role-0004-f01_generation/output.raw.json`, `role-0006-n05_generation/output.raw.json`; 의미 대조는 각각 `role-0002-f01_meaning/output.raw.json`, `role-0005-f01_meaning/output.raw.json`, `role-0007-n05_meaning/output.raw.json`.
- 후보 답변 연결: `D04-R1-candidate/transports/role-0003-answer_routing/output.raw.json`.
- 실제 valid·호출 검사는 `records/*-progress.json`의 해당 슬롯 conversation·validation 참조를 따른다.
- 적용 정책: `../../d07-meaning-policy-v05/materials/meaning-rubric.txt`, 같은 폴더의 `meaning-comparison.txt`의 미래 관련성·의도·제안 구분. 정책 원문을 수정하지 않았다.

POL05-R1-U01은 이전 D07 한 필드만 확인한 것이므로 이번 D04 필드에 승인으로 전파하지 않는다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 다음 고정 사례 D05는 충돌한 조건을 지금 결정할 수 없다는 요청의 보류 처리를 평가한다.
