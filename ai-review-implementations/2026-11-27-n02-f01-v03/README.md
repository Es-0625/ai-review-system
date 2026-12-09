# F01 핵심 보완 0.3 — 작업 기록

2026-11-27 · Asia/Seoul. 후보 `N02-F01-0.3` / 프롬프트 `F01-PROMPT-0.4` / 행동 규칙 `F01-RULES-0.4` / 입출력 `F01-CONTRACT-0.3`.

이번 요청은 사용자 검토가 필요할 때 확인할 항목을 목록으로 제공하면서 남은 핵심 보완을 계속하는 것이다. 일관성 → 정확성 → 비용관리 순서와 사용자 최종 의미 확인 원칙을 유지한다.

**이번 보완·시험·기록 5/5 완료. 실제 개발 시험 12/12, 자동 검사 12/12, 사전 기대 필드 대조 12/12 통과.** 수리·기술 재시도, 미실행, 실제 채택·사용자 질문 전달·후속 실행은 모두 0이다. AI 의미 대조 18단위 중 16은 잠정 적합, 2는 같은 출력의 C03 판단 유보다. 사용자 최종 의미 상태와 F01 전체 품질 판정은 미완료다. [실행 집계](../../PUBLICATION.md#omitted-evidence).

같은 입력인 B04에서 C03은 **not_met / met / not_met**로 갈렸다. C01/C02=met, C04=not_met, scope=unclear, 질문 계속은 3회 모두 같았으므로 성급한 완료는 없었다. 그러나 C03의 의미 경계와 전체 판단의 일관성이 해결됐다고 볼 수는 없다. [현재 먼저 확인할 U05](docs/review-queue.md).

- [보완 계획과 완료 조건](implementation-plan.md)
- [실제 결과와 남은 보완점](docs/results-and-next.md), [출력·의미 대조표](docs/development-comparison.md)
- [관측 원인과 수정 경계](docs/root-causes.md)
- [프롬프트](../../PUBLICATION.md#omitted-evidence), [공통 정의](../../PUBLICATION.md#omitted-evidence), [검사 범위](candidate/docs/core-rules-v04.md)
- [개발 재시험 계획](docs/development-replay-plan.md), [AI 의미 대조 기준](docs/semantic-review-rules.md)
- [사용자 검토 목록](docs/review-queue.md)
- [명세 검토](docs/spec-review.md)
- [품질 재검토 승인](docs/quality-review-v02.md)
- [재개 위치와 다음 작업](docs/resume-and-next.md)
- [최종 보존·집계 검사](../../PUBLICATION.md#omitted-evidence)

기존 102개 + 핵심 보완 37개 + 재시험 도구 6개 = 145개 검사를 통과했다. 이 수치는 프로그램 검사이며 실제 모델의 의미 정확도 점수가 아니다. [가장 최근 통합 검사](../../PUBLICATION.md#omitted-evidence), [처음 재현한 실패](../../PUBLICATION.md#omitted-evidence), [재시험 도구의 최초 실패](../../PUBLICATION.md#omitted-evidence)를 보존했다.

문서 링크를 고치면서 Windows 줄바꿈 변환이 고정 프롬프트와 공통 정의의 바이트 일치 검사를 깨뜨린 일도 기록했다. 규칙·검사를 느슨하게 하지 않고 프롬프트 줄바꿈을 복원했다. [원인 확인](../../PUBLICATION.md#omitted-evidence). 실제 호출 전 발생했으며 원출력 사후 수정은 아니다.

품질 검토에서는 파일 저장 오류 뒤 병렬 작업이 새 호출을 계속할 수 있는 문제를 발견했다. [첫 검토](docs/quality-review.md)와 [5개 합성 호출까지 계속된 재현](../../PUBLICATION.md#omitted-evidence)을 보존했다. 작업 전체의 오류 처리와 작업 종료 대기를 보완하고, [실패 재현 검사](../../PUBLICATION.md#omitted-evidence)에서 [정상 차단 검사](../../PUBLICATION.md#omitted-evidence)로 바뀐 것을 확인했다. 이미 시작된 호출은 정리하고 이후 새 호출을 차단하며, 저장 가능한 원바이트·실패·최종 집계를 별도로 남긴다. 저장 장치 자체가 완전히 실패하면 모든 기록의 영속 보존을 보장할 수 없으므로 CLI의 미저장 요약과 실패 상태를 별도로 드러낸다.

[이전 N03 원본](../../ai-review-evaluations/2026-11-27-n03-run-v01/README.md)은 보존한다. 과거 실패 11대화, 미완료 19대화, 사용자 최종 의미 not_run 결과는 이번 수정으로 바뀌지 않는다. 이번 개발 자료는 알려진 문제를 대상으로 하므로 새 독립 평가나 전체 연결 검증을 대체하지 않는다.
