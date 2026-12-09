# N03 실제 평가 실행 0.1

2026-11-27 · Asia/Seoul · **이번 요청 5/5 단계 완료 — 실행·대조표·기록·보존 검사 완료**

준비한 가상 자료 10종을 각각 3회, 총 30개 독립 대화로 실행했다. 실제 원응답은 44개이며 실패·판단 불가로 도달하지 못한 후속 16개 시점은 미실행으로 보존했다. 후보 품질의 통과를 선언하지 않는다. **사용자 최종 의미 판단은 전부 `not_run`이다.**

| 기록 | 실제 결과 |
|---|---|
| 대화 상태 | failed 11 / incomplete 19 / passed 0 / not_run 0 |
| incomplete의 구성 | 사용자 확인 대기 18, AI 의미 판단 불가 1 |
| 원응답 자동 검사 | passed 35 / failed 9 — 실패는 모두 V05 변경 이력 규칙 |
| 원응답별 AI 의미 초안 | 잠정 적합 41 / 위반 2 / 판단 불가 1 |
| 의미 대조 행 | 44개 관측 × M01–M08 = 352행 |
| 일관성 비교 | 22묶음 중 전 단계 관측 16, 부분 관측 6; 판단 차이 발견 5 |
| 예정 원응답을 모두 관측한 대화 | 22/30 — 품질 통과 수와 다름 |
| 복구 재호출·기술 재시도 | 0 / 0 |

## 결과를 읽는 순서

1. [결과와 남은 보완점](docs/results-and-next.md): 실제 수치, 확인한 동작, 실패와 다음 과제.
2. [일관성 대조표](docs/consistency-comparison.md): 반복·동등 표현·조건 변경의 22개 비교 묶음.
3. [정확성 대조표](docs/accuracy-comparison.md): 352개 AI 대조 행과 실제 원문·출력·검사 링크.
4. [판정 해석 메모](docs/interpretation-notes.md), [사용자 최종 확인 안내](docs/user-review-guide.md): C01·C02·지원 범위와 평가자 판단 차이의 확인 방법.
5. [최종 보존·집계 검사](../../PUBLICATION.md#omitted-evidence): 원본·고정 파일·실제 기록과 문서의 연결 검사. 의미 정확성 합격 판정과는 별도다.
6. [결과 문서 사실 검토](docs/results-review.md): 집계·단위·판정 경계와 감사 보완을 대조한 기록.

## 고정 대상과 기록 위치

후보 `N02-F01-0.2`, 프롬프트 `F01-PROMPT-0.3.1`, 입출력 규약 `F01-CONTRACT-0.3`, 자료 `N03-EVAL-0.1`, 새 실행 제어기 `N03-CONTROLLER-0.1`이다. 모델은 `gpt-6.2-astra / xhigh / default`를 요청하고 각 전송의 실제 응답 설정을 보존했다. 우선순위는 일관성 → 정확성 → 비용관리다.

- [이전 준비본](../2026-11-27-n03-prep-v01/README.md)과 `basis/`의 71개 복사 파일은 준비 당시 원본이다. 내부 `not_run`은 그 시점의 기록이며 소급 갱신하지 않았다.
- [실제 실행 요약](../../PUBLICATION.md#omitted-evidence)은 30개 대화 종료 당시의 기록이다. 그 안의 `comparison_status=not_run`은 후속 대조표 작성 전 상태로 보존한다. 이후 비교는 [별도 일관성 기록](../../PUBLICATION.md#omitted-evidence)을 따른다.
- [정확성 집계 JSON](../../PUBLICATION.md#omitted-evidence), [실행 전 고정 지문](../../PUBLICATION.md#omitted-evidence), [원본 보존 목록](../../PUBLICATION.md#omitted-evidence)을 보존했다.
- `execution/slots/<slot>/transport-Tnnn/`에 실제 모델 입력·원출력·전송 기록, `events/`에 검사·채택·질문 전달·답변 연결을 보존했다. `execution/decisions/`에는 AI 검토 요청·응답이 있다.
- [작업 계획과 완료 범위](implementation-plan.md), [실행 제어기 연결 규약](docs/controller-interface.md), [집계 규칙](docs/result-reporting-rules.md)을 함께 남겼다.

재개할 때는 이 README와 결과 문서를 먼저 읽는다. 기존 `execution/`에서 제어기를 다시 실행하지 않는다. 이번 원출력·실패·AI 초안은 그대로 두고, 사용자 확인이나 후속 규약 수정·재시험은 별도 새 기록/버전으로 진행한다.
