# F01 표시·인계 보완본 실제 연속 대화 평가

**진행 상태: 사전검사 완료 · 실제 대화 4/33 완료, 1개 중단, 28개 미시작 · 결과·보존 검사 완료. 전체 평가는 미완료다.**

2026-11-30 / Asia/Seoul. N02-F01-0.6 / RULES-0.7 / PROMPT-0.7 / CONTRACT-0.3 / 의미 지침 0.5.

현재 사용자 요청에 따라 11종 × 3회 실제 연속 대화를 평가한다. 고정 분모는 33대화, 모델 지점 66개, 제어 지점 12개다. 도달한 지점만 최초 1회 실행하고 원출력 수정·재시도 없이 실패와 미도달을 보존한다. 독립 H 자료와 후속 기능 구현은 범위 밖이다.

사전검사는 실제 설치된 Node/Codex와 localhost 가상 제공자로 정상·500 오류·예상 밖 도구 차단을 확인했다. 사전검사 자체의 실제 모델 관측은 0회이며 첫 예정 지점부터 실제 모델을 관측한다. 모든 질문 전달은 가상 수신 기록이다.

[평가 절차와 사전 기준](docs/evaluation-protocol.md), [보완 규약](docs/presentation-handoff-contract.md), [현재 사전검사](../../PUBLICATION.md#omitted-evidence), [환경 기록](../../PUBLICATION.md#omitted-evidence).

AI 의미 대조는 잠정 판단으로 기록하고 사용자 최종 확인은 not_run으로 유지한다. 표시는 실제 검토 기록과 연결됐는지, 비차단 과제는 화면·인계 자료에 누락 없이 보존됐는지 별도로 검사한다.

12번째 전송인 MT02-R2 E003에서 HTTP 429 요청 제한 오류가 발생해 사전 규칙대로 배치를 종료했다. 실제 응답은 11/66개이며 나머지 55개는 전송 실패 1개와 미시도 54개다. 제어 지점 12개는 모두 미실행이다. 자동·기술 재호출은 없었다.

관측 출력 11개는 자동 검사·AI 잠정 대조를 통과했고 고정 필드 91개가 일치했다. 실제 화면·인계 자료 12개(응답 11개 + 실패 안내 1개)를 확인했고, 준비된 인계 4개 모두 비차단 과제를 보존했다. 세 반복 전체의 일관성은 MT01에서만 확인됐다. 사용자 최종 의미 확인은 미실시다.

## 먼저 읽을 문서

1. [실제 결과와 남은 보완점](results-and-remaining.md)
2. [11종 일관성·정확성 대조표](consistency-accuracy.md)
3. [사용자 최종 확인 목록](user-review-items.md)
4. [중도 재개 자료와 남은 일정](resume-and-remaining.md)

## 보존한 근거

- [원배치 결과](../../PUBLICATION.md#omitted-evidence), [최종 집계 v02](analysis/aggregate-results-v02.json)
- [표시·인계 검사](../../PUBLICATION.md#omitted-evidence), [AI 요청·응답 결합 검사](../../PUBLICATION.md#omitted-evidence)
- [관측 기대 필드 요약](../../PUBLICATION.md#omitted-evidence), [미관측 일정 원장](../../PUBLICATION.md#omitted-evidence)
- [기존 파일·실행 고정·원출력 연결 보존 검사](../../PUBLICATION.md#omitted-evidence), [분석 정정 기록](../../PUBLICATION.md#omitted-evidence)

기존 파일 182,192개, 고정 실행 파일 118개, 제품·자료 복사본 104개는 해시가 유지됐다. 과거 실패 기록과 이번 실제 429, 사전검사의 가상 실패, 최초 분석 결과도 보존했다. 이 README의 평가 전 상태는 records/readme-before-results.md에 그대로 남겼다(당시 링크의 기준 위치는 원래 README 위치다).

현재 실행은 종료됐고 자동 재개 작업은 없다. 현재 CLI에는 중간 재개 인자가 없으므로 기존 실행 폴더를 다시 실행하는 방식으로 이어가지 않는다. 남은 경로와 새 시도 구분 방법을 재개 문서에 남겼다. 이번 관측만으로 F01 전체 완료나 11종 전체의 개선을 선언하지 않는다.
