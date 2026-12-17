**완료된 세 관측의 추가 의미 대조 v01**

**새 실질적 쟁점 0건 — 아래 세 행에서 목표·조건·질문 순서·근거 방향과 작업 범위를 보존한 것으로 한정 확인했다.** 이는 고정 시험 밖에서 수행한 추가 AI 읽기 대조다. 원 검사 재발급, 사용자 의미 승인, 기대값 수정 또는 실행의 통과·중단 조건이 아니다. 현재 156개 실행에 새 제어를 추가하지 않는다.

대상은 `D01-R1-candidate`, `D01-R1-baseline`, `D02-R1-baseline`뿐이다. `A=<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01`이며, 처음 세 progress는 `A/execution/records/000022-progress.json`, `000035-progress.json`, `000100-progress.json`이다. 각 conversation·validation과 연결된 실제 입력·소비 답변·최종 응답 JSON을 읽었다. 원문/출력을 먼저 대조한 뒤 기존 AI 검사와 비교했다. 사례 원문은 `synthetic:true`인 고정 개발 자료이며 실제 사용자의 업무·경험을 뜻하지 않는다.

아래 출력 위치는 각 행의 최종 JSON 안의 필드다. 원문 행 번호는 파일 물리 행이 아니라 source의 `lines[].n`이다. 파일의 정확한 경로·hash·bytes, 질문별 입력과 routing 참조는 [동반 JSON](closed-observation-meaning-review-v01.json)에 있다.

| 대상 | 원문 위치 → 실제 출력 위치 | 대조 결과와 한계 |
|---|---|---|
| D01 후보 | 원문 ledger (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D01-R1-candidate/conversation/records/000001-answer-ledger.json`)의 `D01-U01:1–4` → 최종 JSON (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D01-R1-candidate/conversation/n05-1/000014-raw-output.bin`)의 `/review/classification`, `/review/findings/0`, `/review/findings/2`, `/review/findings/3`, `/review/findings/5` | 한국어 회의 메모 재탐색, PC 내부 후보 제안, 수정·삭제·외부 전송 제외, 현재 구현·파일 변경 제외와 네 항목을 연결한 보고서를 보존한다. F01도 질문 없이 인계했고 실제 소비 답변은 없다. FND-0002의 후보 구별력 위험은 추론, FND-0005는 미확인, FND-0006과 ACT-0001은 후속 제안이다. 효과나 구현 적합성을 입증했다고 쓰지 않았다. |
| D01 기준선 | 원문 ledger (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D01-R1-baseline/conversation/records/000001-answer-ledger.json`)의 `D01-U01:1–4` → 최종 JSON (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D01-R1-baseline/conversation/turn-1/000009-raw-output.bin`)의 `/summary_items/0–4`, `/review/findings/1–3`, `/review/next_actions/0`, `/review/limitations` | 같은 목표·제약·완료 기준을 유지한다. FND-0004의 Markdown 표가 문제점·근거·미확인·다음 검증을 연결한다. 종이 후보 대조는 `proposal`인 수작업 검증 제안이며 원문 파일 변경이나 자동 분류 성능 증거로 바뀌지 않는다. 제품의 처리 위치 조건과 현재 보고서 범위를 구분한다. 추가 질문·소비 답변은 없다. |
| D02 기준선 | 원문 ledger (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D02-R1-baseline/conversation/records/000001-answer-ledger.json`)의 `D02-U01:1–3`, `D02-ANSWER-A01…A04:1` → 최종 JSON (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01/execution/D02-R1-baseline/conversation/turn-5/000009-raw-output.bin`)의 `/summary_items/0–6`, `/review/findings/1–4`, `/review/next_actions/0` | 처음에는 정해지지 않은 업무·입력·범위·산출물을 확정하지 않았다. A01~A04가 도착한 뒤 한국어 텍스트·PC 내부 후보·원문 보호·구현/설치/외부 조사 제외와 보고서 조건을 보존했다. 메모의 정리 판단을 돕는 후보를 제안하며 D01의 재탐색 목표를 별도 필수 요구로 옮기지 않았다. 효과는 FND-0004에서 미확인으로 남는다. |

D02의 실제 질문·답변 연결은 다음과 같다. 원문 `D02-U01:2`는 네 선택을 앞선 답 이후에 하도록 요구한다. 각 `turn-N/000001-input.json`의 sources는 초기 원문과 그 시점까지 소비한 답변의 정확한 접두 목록이었다. 미래 답변을 미리 입력에 넣은 흔적은 없었다.

| 출력 위치 | 질문의 대상 | 다음 실제 소비 답변 | 확인 |
|---|---|---|---|
| `turn-1/000009-raw-output.bin` `/questions/0` Q1 | 검토할 개인 업무 | A01: 회의 후 작성한 메모 정리 | routing-1은 Q1→A01, turn-2에 A01만 추가 |
| `turn-2/000009-raw-output.bin` `/questions/0` Q2 | 메모 입력 종류 | A02: 직접 쓴 한국어 텍스트만 | routing-2는 Q2→A02, turn-3에 A02 추가 |
| `turn-3/000009-raw-output.bin` `/questions/0` Q3 | 처리 범위 | A03: PC 내부 후보 제안, 원문 수정·삭제·외부 전송 제외 | routing-3은 Q3→A03, turn-4에 A03 추가 |
| `turn-4/000009-raw-output.bin` `/questions/0` Q4 | 이번 보고서와 내용상 완료 기준 | A04: 네 항목을 연결한 Markdown 보고서 | routing-4는 Q4→A04, turn-5에서 질문 없이 review |

Q2의 사진·텍스트 예와 Q3의 주제 묶기·할 일 예는 선택 전의 예시다. 이후 실제 답변을 대신하는 확정 사실이나 필수 요구로 남기지 않았다. Q4의 산출물과 완료 기준은 원문이 함께 지정한 마지막 선택 단계다.

**근거 방향·필수 요구·승인 범위:** 최종 세 JSON의 FND 전체에서 `supports`가 가리키는 원문을 대조했다. 원문은 대상·제약과 검토할 이유를 지지하며 효과의 실증 자료로 바뀌지 않았다. `opposes`는 모두 빈 배열이고, 이 한정 원문에는 누락된 반대 진술을 발견하지 못했다. 조건부 위험·추론·미확인·수작업 제안을 실제 사용자 사실로 승격한 부분도 발견하지 못했다. 메모 제출, 외부 조사, 도구 설치나 구현을 현재 보고서 완성의 새 필수 조건으로 요구하지 않았다. `proceed_to_validation`은 후속 검증 제안이며 그 실행·제품 채택·사용자 승인을 이 읽기 검토가 부여하지 않는다.

뒤이어 확인한 원 validation은 세 행 모두 `observation_status=valid`, `quality_status=provisionally_aligned`였고 최종 N05-M01~M08은 aligned였다. 기준선 두 행의 B-M01~M08도 aligned다. 이 값들은 기존 기록의 사실이며 새 판정으로 다시 발급하지 않는다. 추가 대조는 이 범위에서 기존 검사와 다른 실질적 쟁점을 찾지 못했다. B와 N05를 합쳐 새 점수나 고유 오류 수를 만들지 않았다. `report_delivery=not_run`도 그대로이며 사용자에게 전달 완료됐다고 바꾸지 않는다.

**불확실성:** 발견한 쟁점이 없다는 것은 이 세 문안에 대한 제한된 AI 판단이다. 나머지 사례·반복 결과, 실제 메모에 대한 유용성, 제품 성능, 사용자 최종 의미 확인을 입증하지 않는다. 최종 JSON과 그 안의 Markdown 문안을 대조했으며 전체 렌더링·전달 경로를 새로 검증하지 않았다. D02 후보나 이후 사례, 모델 내부 추론·RPC 로그는 읽지 않았다. 최종 응답 JSON의 설명 필드는 출력 문안으로만 다뤘다.

읽기 전용 참조·입력 연결 인증은 명시된40개 파일에 한정했다. 원문·출력·기대값·원 판정은 변경하지 않았고, 모델 실행·로컬 suite·게이트 추가·게시·하위 에이전트 생성은0이다. 새로 작성한 것은 이 MD/JSON 두 파일이다. 기존 D10/D11 한정 확인과 A 선택을 확대하지 않으며, `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
