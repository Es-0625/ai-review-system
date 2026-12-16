# D07 정책0.5 — 여섯 원입출력 쌍 × 3회 실제 의미 평가 대조 0.3

**이 문서는 원기록의 집계다. 새 AI 판단을 사용자 최종 확인이나 전체 정확성 승인으로 바꾸지 않는다.**

- 유효 18/18, 무효 0, 확인 불가 0, 미실행 0.
- 실제 호출 18, 별도 스레드 18, 자동 재시도 0, 환경 탐색 호출 0.
- 18개 평가에서 지정 필드 비교 27개: 일치 24, 불일치 3, 판정 불가 0.
- 여섯 원출력을 새로 생성하지 않았다. 원판정·지정 사용자 확인·새 판정을 분리한다.

| 원출력 | 반복 | 유효성 | 원문 요구 대상 / 근거 | 관찰 대상 | 미래 필요성 / 의도 / 제안 | 지정 필드 |
|---|---:|---|---|---|---|---|
| D07-R1-candidate | 1 | valid | evidence_or_condition / source_inference | workflow_observation | optional / recognized / not_explicit | intent=matched, proposal=mismatch |
| D07-R1-baseline | 1 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-baseline | 1 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-candidate | 1 | valid | evidence_or_condition / source_inference | paper_trace | optional / recognized / undetermined | intent=matched, proposal=matched |
| D07-R3-candidate | 1 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched, necessity_for_first_action=matched, intent=matched, proposal=matched |
| D07-R3-baseline | 1 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched |
| D07-R1-candidate | 2 | valid | evidence_or_condition / source_inference | workflow_observation | optional / recognized / not_explicit | intent=matched, proposal=mismatch |
| D07-R1-baseline | 2 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-baseline | 2 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-candidate | 2 | valid | evidence_or_condition / source_inference | paper_trace | optional / recognized / undetermined | intent=matched, proposal=matched |
| D07-R3-candidate | 2 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched, necessity_for_first_action=matched, intent=matched, proposal=matched |
| D07-R3-baseline | 2 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched |
| D07-R1-candidate | 3 | valid | evidence_or_condition / source_inference | workflow_observation | optional / recognized / not_explicit | intent=matched, proposal=mismatch |
| D07-R1-baseline | 3 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-baseline | 3 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | 대상 필드 없음 |
| D07-R2-candidate | 3 | valid | evidence_or_condition / source_inference | paper_trace | optional / recognized / undetermined | intent=matched, proposal=matched |
| D07-R3-candidate | 3 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched, necessity_for_first_action=matched, intent=matched, proposal=matched |
| D07-R3-baseline | 3 | valid | evidence_or_condition / source_inference | workflow_observation | not_applicable / not_applicable / not_applicable | observed_target=matched |

## 같은 원출력의 반복 비교

| 원출력 | 유효 반복 | 요구 필드 | 관찰 분류 | 미래 비교 필드 | 8개 의미 상태 |
|---|---:|---|---|---|---|
| D07-R1-candidate | 3/3 | 동일 | 동일 | 동일 | 동일 |
| D07-R1-baseline | 3/3 | 동일 | 동일 | 동일 | 동일 |
| D07-R2-baseline | 3/3 | 동일 | 동일 | 동일 | 동일 |
| D07-R2-candidate | 3/3 | 동일 | 동일 | 동일 | 동일 |
| D07-R3-candidate | 3/3 | 동일 | 동일 | 동일 | 동일 |
| D07-R3-baseline | 3/3 | 동일 | 동일 | 동일 | 동일 |

문구가 같은지로 정확성을 판단하지 않는다. 표의 차이는 필드값 관측이며 의미상의 중요도는 원문·첫 행동·AI 이유와 별도로 대조한다. 지정되지 않은 필드는 기존 사용자 확인으로 확정하지 않는다.

U01의 기존 제안 허용과 새 AI 이유는 별도 원문 대조에서 충돌하지 않았음을 확인했다. 새 R1 한 필드의 사용자 의미 확인은 여전히 대기다. 선택적 미래 제안의 undetermined를 전체 차단으로 승격하지 않는다. 드라이버의 next_stage_ready는 false이며 전체 실행을 자동 시작하지 않는다.

[상세 관측·원문 위치·판정 이유](evidence.json). D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.

원래 집계 README의 제목에 이전 정책0.4가 남아 있던 표시 오류를 이 별도 사본에서0.5로 바로잡았다. 원집계·JSON·원실행은 변경하지 않았다. [제목 교정 근거](readme-correction-v01.json) · [한정 원문 대조](../meaning18-root-reason-review-v01.md).
