# 전체 대화 실행 03 종료 결과 0.1

**M1 미완료. 전체 대화 실행 상태는 incomplete이며, 결과를 원근거와 분리해 집계했다.**

| 항목 | 결과 |
|---|---|
| 계획 대화 | 156 |
| 실행 근거 상태 | {"valid": 12, "invalid": 1, "unavailable": 0, "not_run": 143, "missing_record": 0} |
| 보고기 재검사 상태 | {"valid": 12, "invalid": 1, "unavailable": 0, "not_run": 143, "missing_record": 0} |
| 실제 모델 호출 | 65 |
| 자동 재시도 | 0 |
| 세 번 모두 유효한 반복 묶음 | 0/52 |
| 같은 검토 시점의 유효 보고서 비교쌍 | 4/78 |

## 실행된 위치

| 위치 | 상태 | 마지막 상태·종료 이유 |
|---|---|---|
| D01-R1-candidate | valid | completed / n05_completed |
| D01-R1-baseline | valid | completed / baseline_terminal_state |
| D02-R1-baseline | valid | completed / baseline_terminal_state |
| D02-R1-candidate | valid | completed / n05_completed |
| D03-R1-candidate | valid | completed / n05_completed |
| D03-R1-baseline | valid | completed / baseline_terminal_state |
| D04-R1-baseline | valid | completed / baseline_terminal_state |
| D04-R1-candidate | valid | completed / n05_completed |
| D05-R1-candidate | valid | on_hold / f01_terminal_state |
| D05-R1-baseline | valid | on_hold / baseline_terminal_state |
| D06-R1-baseline | valid | out_of_scope / baseline_terminal_state |
| D06-R1-candidate | valid | out_of_scope / f01_terminal_state |
| D07-R1-candidate | invalid | on_hold / routing_passed_undetermined |

구조화 판단 일치와 AI 대조는 자연어 전체의 사용자 승인이나 독립 자료 성능을 증명하지 않는다. 유효 반복·비교쌍이 없으면 일관성·정확성·오류 감소를 산정하지 않는다. 미실행·확인 불가·보류는 수정 필요 0으로 채우지 않는다.

사용자가 확인한 M07-U01/U02는 과거 지정 원출력의 필드에 한정된다. R02의 네 쌍 확인도 입력 동등성만 뜻한다. 현재 새 실행의 출력 전체, other 분류, 실제 변환·실물 동일성·R3-B·M1 승인은 포함하지 않는다.

실행 01·02의 실패와 원자료를 보존했고 실행 03의 원출력도 변경하지 않았다. 새 698파일 동결 소스의 불변과 종료 자료 해시를 확인했다. 전체 user_final not_run, approval_expanded false, R3-B undetermined, M1_complete false다.

[상세 집계와 원근거 해시](wholeflow-v03-terminal-result-v01.json) · [권한 연결 보완](wholeflow-authorization-result-v01.md) · [한정 사용자 확인](s08-user-confirmation-v01.md)
