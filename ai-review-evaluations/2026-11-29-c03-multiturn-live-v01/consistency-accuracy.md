# 실제 연속 대화 평가: 일관성과 정확성 대조

**진행 상태: 33개 일정 정리 완료 / 정상 경로 완료 33/33 / 사용자 최종 의미 판단 미실행**

2026-11-29 · Asia/Seoul. 수치는 [집계 JSON](analysis/aggregate-results.json)과 각 실행 원기록에서 가져왔다. AI 의미 대조는 잠정 판단이며 사용자 합격 판정이 아니다.

## 반복 일관성

동일한 최초 입력 3회의 scope, C01–C06, decision.status/reason_code, next_action.type을 비교한다. 후속 입력은 각 실제 이전 출력과 도착 답을 포함하므로 동일 입력이라고 주장하지 않는다. 세 관측 중 하나라도 없으면 해당 단계의 완전 일관성은 미검증이다. 같은 실패의 반복도 품질 합격을 뜻하지 않는다.

| 사례 | R1 / R2 / R3 경로 결과 | 최초 입력 3회 동일 | 모델 단계별 판단 | 전체 경로 |
|---|---|---|---|---|
| MT01 충분한 장면·내용 답 뒤 질문 종료 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT02 장면만 답하면 내용만 후속 확인 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3); E3: 일치 (3/3) | 일치 |
| MT03 완료 내용은 유지하고 장면만 반영 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT04 내용 조건 명시적 선택 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT05 첫 번째라는 답과 실제 선택지 연결 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT06 미채택 AI 제안을 실제 답으로 채택 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT07 직접 충돌의 선택·철회 반영 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT08 필수 정보에 답할 수 없을 때 보류 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E2: 일치 (3/3) | 일치 |
| MT09 일시 중단 뒤 명시적 재개 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E3: 일치 (3/3) | 일치 |
| MT10 취소 뒤 늦은 답에도 호출 금지 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3) | 일치 |
| MT11 새 답 없는 대기에서는 호출 금지 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 확인 | E1: 일치 (3/3); E3: 일치 (3/3) | 일치 |

## 모델 지점별 정확성 대조

자동 검사는 구조·참조·기록 관계를 검사한다. 고정 기대 필드는 범위·C03·C04·진행 상태 등을 비교한다. AI 원문 대조는 목표·조건 보존, 질문 의미, 근거·채택·철회, 답 연결 등을 확인한다. 세 관점은 별개다.

사후 재계산은 자동 항목 636개가 일치했으며 질문 주제 의미 조건 3개는 기존 AI 대조에 따로 연결했다. [검사 v02](../../PUBLICATION.md#omitted-evidence)와 [첫 검사 오류의 정정·보존 기록](../../PUBLICATION.md#omitted-evidence)을 함께 확인한다. 표의 ‘기대 불일치 없음’을 모든 자연어 의미의 자동 검증으로 해석하지 않는다.

| 지점 | 실제 판단: 범위 / C03 / C04 / 진행 / 다음 행동 | 자동 검사 | 기대 불일치 | AI 의미 대조 | 채택 | 원기록 |
|---|---|---|---|---|---|---|
| MT01-R1 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E2 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E2 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E2 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT03-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT04-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E1 | supported / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E1 | supported / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E1 | supported / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT05-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E1 | supported / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT06-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E1 | supported / undetermined / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E1 | supported / undetermined / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E1 | supported / undetermined / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT07-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R1 E2 | unclear / not_met / not_met / on_hold / hold | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R2 E2 | unclear / not_met / not_met / on_hold / hold | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT08-R3 E2 | unclear / not_met / not_met / on_hold / hold | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R1 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E1 | unclear / met / not_met / clarifying / ask_user | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E3 | supported / met / met / ready_for_review / handoff | passed | 없음 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |

## 호출 없는 제어 지점

| 지점 | 관측/상태 | 신규 모델 호출 / 전달 / revision 증가 | 기대 불일치 | 원기록 |
|---|---|---|---|---|
| MT09-R1 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E3 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E3 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E3 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E2 | True / provisionally_aligned | 0 / 0 / 0 | [] | [결과](../../PUBLICATION.md#omitted-evidence) |

## AI 대조의 위반·유보 항목

모든 원문과 실제 출력, M01–M08 대조표는 `execution/decisions/*.request.json` 및 대응 `*.response.json`에 보존돼 있다. 사용자 최종 상태는 모두 `not_run`으로 유지한다.

온라인 AI 대조에서 위반·유보로 기록한 항목은 없다. 자동 실패로 온라인 대조를 받지 못한 출력의 사후 검토가 있는지는 결과 보고서에서 별도로 확인해야 한다.

최종 판단 서명의 전체 값, 전송 사용량과 세부 오류는 집계 JSON에 있으며, 미관측 값을 0회 성공 또는 정확한 판단으로 채우지 않는다.
