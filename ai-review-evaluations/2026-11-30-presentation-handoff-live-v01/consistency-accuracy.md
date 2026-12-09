# 실제 평가의 일관성·정확성 대조

**진행 상태: 33개 예정 대화 중 4개 완료 · 1개 전송 중단 · 28개 미시작. 전체 검증 미완료.**

2026-11-30 · Asia/Seoul. [집계 v02](analysis/aggregate-results-v02.json), [관측 범위·실패 경계 검사](../../PUBLICATION.md#omitted-evidence), [전체 원결과](../../PUBLICATION.md#omitted-evidence)를 기준으로 한다.

## 세 반복의 판단·경로 일관성

판단값은 scope, C01–C06, decision 상태·이유 코드, next_action을 뜻한다. 세 반복을 모두 관측한 경우에만 완전 일관성을 판정한다. 모두 실행되지 않은 세 경로가 같아 보이는 것을 일치로 세지 않는다. 후속 입력은 각 실제 이전 출력에 의존하므로 동일 입력 비교라고 부르지 않는다.

| 사례 | R1 / R2 / R3 | 최초 입력 관측 | 모델 단계별 일관성 | 전체 경로 |
|---|---|---|---|---|
| MT01 충분한 장면·내용 답 뒤 질문 종료 | provisionally_aligned / provisionally_aligned / provisionally_aligned | 3/3 동일 | E1 일치 (3/3); E2 일치 (3/3) | 일치 |
| MT02 장면만 답하면 내용만 후속 확인 | provisionally_aligned / incomplete / not_run | 2/3 관측 — 전체 미검증 | E1 관측 부족 (2/3); E2 관측 부족 (2/3); E3 관측 부족 (1/3) | 관측 부족 |
| MT03 완료 내용은 유지하고 장면만 반영 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT04 내용 조건 명시적 선택 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT05 첫 번째라는 답과 실제 선택지 연결 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT06 미채택 AI 제안을 실제 답으로 채택 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT07 직접 충돌의 선택·철회 반영 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT08 필수 정보에 답할 수 없을 때 보류 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E2 관측 부족 (0/3) | 관측 부족 |
| MT09 일시 중단 뒤 명시적 재개 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E3 관측 부족 (0/3) | 관측 부족 |
| MT10 취소 뒤 늦은 답에도 호출 금지 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3) | 관측 부족 |
| MT11 새 답 없는 대기에서는 호출 금지 | not_run / not_run / not_run | 0/3 관측 — 전체 미검증 | E1 관측 부족 (0/3); E3 관측 부족 (0/3) | 관측 부족 |

완전 관측은 MT01의 2개 모델 단계·1개 전체 경로이며 모두 일치했다. 나머지 20개 모델 단계·10개 경로는 세 반복 전체를 판정할 수 없다. MT02의 관측된 초기·중간 판단은 두 반복에서 같지만 3회 일치로 집계하지 않는다.

## 실제 출력과 기대·AI 대조

관측된 출력 11개 자동 검사 passed, 고정 필드 대조 91/91 일치, 온라인 AI 대조 11개 잠정 적합이다. 이는 전체 66개 모델 지점의 정확도 또는 사용자 합격률이 아니다. 질문 주제 2건은 자동 필드 비교가 아닌 AI 의미 대조로 남겼다.

| 지점 | 범위 / C03 / C04 / 판단 / 다음 행동 | 출력 자동 검사 | 기대 필드 | AI 대조 | 채택 | 원기록 |
|---|---|---|---|---|---|---|
| MT01-R1 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R1 E2 | supported / met / met / ready_for_review / handoff | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R2 E2 | supported / met / met / ready_for_review / handoff | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT01-R3 E2 | supported / met / met / ready_for_review / handoff | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E2 | supported / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R1 E3 | supported / met / met / ready_for_review / handoff | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E1 | unclear / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E2 | supported / not_met / not_met / clarifying / ask_user | passed | 일치 | provisionally_aligned | True | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R2 E3 | 출력 없음 | not_run | 미검사 — 전송 실패 | not_run | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT02-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT02-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT02-R3 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT03-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT04-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT05-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT06-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT07-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R1 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R2 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT08-R3 E2 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R1 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R2 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT09-R3 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT10-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT10-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT10-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R1 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R1 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R2 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R2 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R3 E1 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |
| MT11-R3 E3 | 출력 없음 | not_run | 미실행 | not_run | False | transport_failure |

## 호출 없는 제어 지점

일시정지·취소·새 답 없음에 관한 예정 제어 지점 12개는 모두 미도달이다. 전송 실패 시 차단을 이 12개 제어 시나리오의 통과로 대체하지 않는다.

| 지점 | 관측 | 결과 |
|---|---|---|
| MT09-R1 E2 | False | not_run — transport_failure |
| MT09-R2 E2 | False | not_run — transport_failure |
| MT09-R3 E2 | False | not_run — transport_failure |
| MT10-R1 E2 | False | not_run — transport_failure |
| MT10-R1 E3 | False | not_run — transport_failure |
| MT10-R2 E2 | False | not_run — transport_failure |
| MT10-R2 E3 | False | not_run — transport_failure |
| MT10-R3 E2 | False | not_run — transport_failure |
| MT10-R3 E3 | False | not_run — transport_failure |
| MT11-R1 E2 | False | not_run — transport_failure |
| MT11-R2 E2 | False | not_run — transport_failure |
| MT11-R3 E2 | False | not_run — transport_failure |

## 표시·인계와 의미 판정의 분리

| 항목 | 관측·결과 |
|---|---|
| 저장된 화면·인계 자료 | 정상 출력 11개 + 전송 실패 안내 1개, 12/12 검사 통과 |
| 비차단 과제 포함 인계 | 준비된 4개 모두 open 비차단 N003의 전체 내용·영향·방법·Ref 보존 |
| 검토 기록 결합 | 의미 11개 + 답 연결 7개 = 18개, 실제 입력·출력 해시 및 형식 일치 |
| 사용자 최종 확인 | 검토 144행 모두 not_run |
| 출력이 없는 실패 지점 | 현재 AI/사용자 확인 미실시, 이전 유효 요약 표시, 인계 payload 비움 |

AI 위반·유보로 기록한 관측 출력은 없다. 실제 모델의 자동 failed 또는 AI violation/unavailable 경로는 이번 관측에 포함되지 않는다. 전송 실패에서 새 출력 자체가 없는 상태와 AI 검토 기록이 unavailable인 상태는 다르다.

## 이전 평가와의 비교

이전 2026-11-29 평가의 11종 최초 입력·고정 답 원장·기대 단계와 이번 자료는 모두 동일함을 확인했다. 프롬프트·규칙·코어는 보완본으로 달라졌다. 이전에는 33/33 대화와 66/66 출력이 있었지만 이번은 중도 종료돼 전체 개선율·일관성 향상을 비교할 수 없다. 특히 이전 보완 근거인 MT05는 이번에 미실행이다.

현재 관측한 범위에서는 AI 대조 상태가 표시되고, 등록한 비차단 과제가 화면·인계에 연결됐다. 자연어에서 과제를 빠뜨리거나 잘못 분류하지 않았는지는 별도 AI 잠정 대조이며 사용자 최종 확인을 남긴다.
