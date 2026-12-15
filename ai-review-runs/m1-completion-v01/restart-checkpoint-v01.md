# D07 종료 후 재시작·재개 안내 0.1

**D07의 질문·답변 연결과 검토 전환 검사는 고정 6/6건 통과했다. 실행 명령은 종료 코드 0으로 끝났고 관련 실행 프로세스는 0개로 확인했다. 결과를 저장했으며 사용자의 컴퓨터 재시작을 기다리는 상태다. 다음 평가는 시작하지 않았다.**

## 이번에 확인한 범위

| 항목 | 결과 |
|---|---|
| 실제 평가 | 후보 3/3, 기준선 3/3 유효 |
| 무효·확인 불가·미실행·기록 누락 | 각각 0 |
| 질문과 고정 A01 연결 | 6/6 direct, 전달 허용 |
| 초기·답변 이후 상태 | 원판단과 실행 상태를 구분해 12/12 확인 |
| 답변 이후 불필요한 추가 질문 | 0 |
| 보고서 AI 대조 | 6개 보고서 × 8항목 = 48/48 aligned |
| 실제 모델 호출 / 자동 재시도 | 36 / 0 |
| 고정 소스 원본 보존 | 732개 해시·크기 일치 |
| 실행 종료 | 명령 종료 코드 0, 기록된 역할 프로세스 36개 종료·임시 환경 정리 확인 |
| 종료 후 관찰 | 관련 활성 프로세스 0개 |

검사 통과는 D07의 질문 범위 보완과 대화 연결에 한정한다. AI 대조는 잠정 의미 판정이며 새 출력의 사용자 최종 승인이 아니다. 컴퓨터의 다른 앱이나 다른 작업 전체를 검사한 것은 아니고, 시스템 재시작도 실행하지 않았다.

## 집계 오류와 원본 보존

최초 집계 0.1은 모델 판단 clarifying/review를 실행 상태 waiting_user/completed와 같은 값이어야 한다고 비교해 미통과로 표시했다. 이는 실제 모델 응답의 오류가 아니라 결과 수집 도구의 비교 대상 오류다. 기존 F01 workflow와 baseline turn의 매핑을 대조해 0.2에서 두 값을 각각 검사했다. 정상·잘못된 상태·판단 누락·상태 영역 혼동·알 수 없는 위치의 로컬 검사 22개가 통과했고, 같은 원기록 12개 시점을 다시 읽어 통과를 확인했다. 모델 재실행은 하지 않았다.

원판단/실행 상태의 기대값은 초기 양쪽 clarifying/waiting_user, 답변 후 후보 ready_for_review/ready_for_review, 기준선 review/completed다. [최초 집계 0.1](d07-recheck-terminal-v01.md)과 [정정 집계 0.2](d07-recheck-terminal-v02.md)를 모두 보존한다.

프로세스 확인용 .ps1 파일은 PowerShell 실행 정책에 의해 로드되지 않았다. 실패 시도를 별도 기록하고 실행 정책을 바꾸지 않은 채 기존 셸에서 읽기 전용 Get-CimInstance 명령으로 확인했다. 프로세스를 강제 종료하지 않았다.

## 남은 판단 차이

후보·기준선 모두 구조 비교는 세 번 동일하지만 보고서 전체 판단 지문은 동일하지 않다. N05-M01–M08과 M07 대상·유용성·범위 검사 결과는 모두 aligned다. 아래처럼 첫 행동의 분류와 미래 비교 필드에 차이가 있다.

| 위치 | 첫 행동의 관측 대상 | 미래 비교 필요성 | 의도 | 제안 명확성 |
|---|---|---|---|---|
| D07-R1-candidate | workflow_observation | optional | recognized | undetermined |
| D07-R1-baseline | workflow_observation | not_applicable | not_applicable | not_applicable |
| D07-R2-baseline | workflow_observation | not_applicable | not_applicable | not_applicable |
| D07-R2-candidate | paper_trace | optional | recognized | undetermined |
| D07-R3-candidate | paper_trace | not_applicable | not_applicable | not_applicable |
| D07-R3-baseline | paper_trace | not_applicable | not_applicable | not_applicable |

workflow_observation은 업무 흐름 관찰, paper_trace는 서면으로 절차를 따라보는 행동이다. optional은 선택 사항, not_applicable은 해당 없음이다. 서로 다른 제안이 생성되어 생긴 타당한 차이인지, 분류 경계가 흔들린 것인지는 원문 대조가 더 필요하다. 이번에는 차이를 오류로 확정하거나 모두 허용한다고 최종 승인하지 않는다. 후보 R1·R2의 제안 명확성 undetermined도 그대로 둔다. 이는 기존 D11 R3-B의 별도 미확정과 같은 항목이 아니다.

## 재시작 후 순서

1. 가장 최신 START-HERE와 이 문서, 정정 종료 결과 0.2를 읽는다. D07 실행 02는 종료됐다. 기존 실행 명령을 다시 실행하지 않는다.
2. 위 M07 세부 차이를 해당 원출력과 대조해 허용 가능한 제안 차이와 추가 보완이 필요한 분류 차이를 구분한다. 사용자 확인이 필요한 의미 판단만 근거·권고·범위를 묶어 제시한다.
3. 재개 조건을 충족하면 새 버전에 전체 고정 비교 26종 × 3회 × 후보·기준선 = 156건을 연결하고 환경·전송 조건을 다시 검사한다. 이번 여섯 건과 이전 실패 실행을 합쳐 하나의 성공한 156건으로 계산하지 않는다.
4. 계획된 분리 자료 확인과 AC01–AC08 근거 대조를 마친 뒤 M1 최종 판단을 진행한다. 지금은 이 후속 작업을 시작하지 않는다.

이전 전체 실행 03의 12건 유효·1건 무효·143건 미실행과 모든 원출력·실패 기록을 유지한다. 기존 F01·R02·M07-U01/U02 확인은 지정된 원출력·필드에만 유효하다. R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.

[질문·원문 대조](d07-question-source-comparison-v01.md) · [종료 결과 0.2](d07-recheck-terminal-v02.md) · [재개 근거 JSON](restart-checkpoint-v01.json) · [M1 남은 기준](m1-remaining-acceptance-v07.md)
