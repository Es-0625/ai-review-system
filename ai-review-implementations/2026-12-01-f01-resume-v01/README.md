# F01 전송 중단 평가 재개 보완 0.1

**진행 상태: 구현·로컬 검사 326/326·독립 명세/품질 검토 완료 · 실제 평가 누적 출력 39/66, 전송 실패로 미완료.**

2026-12-01 · Asia/Seoul. 기존 N02-F01-0.6과 2026-11-30 실제 평가를 보존한 별도 적용본이다. F01 질문·판정 프롬프트와 평가 자료는 유지하고 실행 복원부만 N02-F01-0.7로 보완한다.

## 이번 목표

완료된 출력 11개를 다시 호출하지 않고, 출력 없이 전송 실패한 MT02-R2 E003부터 남은 모델 55개·제어 12개를 연결한다. 최초 실패, 원사용 turn ID, 실패 차단 상태는 보존한다. 새 시도가 실패하면 자동으로 다시 호출하지 않는다.

## 확인된 근거

- 기존 로컬 회귀: `records/local-tests/resume-baseline` 286/286 통과. 원기록의 날짜 표기 맥락은 [별도 설명](../../PUBLICATION.md#omitted-evidence)에 남겼다.
- 기존 보호 파일: `records/originals-before.json` 182,931개 지문 저장. 작업 후 최종 보존 검사는 별도로 수행한다.
- 실제 원실행 자료 읽기 검사: [original-continuation-initial.result.json](../../PUBLICATION.md#omitted-evidence) passed. 실제 채택·검토·전달·실패 입력·답 연결을 검사했으며 모델을 호출하지 않았다.
- 최초 실패 검사와 후속 검사 원본은 `records/local-tests` 아래 고유 실행 이름으로 보존한다. 로컬 가상 응답의 통과를 실제 모델 정확성으로 기록하지 않는다.
- 확정본 전체 검사: `resume-full-v03` 326/326 통과. [로컬 결과와 보완 이력](docs/implementation-local-results.md), [명세 재검토](../../PUBLICATION.md#omitted-evidence), [품질 재검토](../../PUBLICATION.md#omitted-evidence).

## 설계·실행 문서

- [복원 설계](docs/resume-design.md)
- [구현·검증 작업 목록](docs/resume-implementation-plan.md)
- [실제 실행·집계 규칙](docs/continuation-evaluation-protocol.md)

로컬 검사와 명세·코드 검토를 마친 뒤 현재 환경·전송 사전검사를 통과하고, 승인된 남은 일정을 별도 평가 폴더에서 한 번 실행했다. 이전 정상 출력 11개를 상속하고 새 출력 28개를 확보했다. 형식 실패 1개와 새 전송 실패 1개를 보존하고 모델 지점 27개·제어 지점 12개는 미관측으로 남겼다. 사용자 최종 의미 확인, 독립 자료 검증, M1 전체 흐름 연결은 각각 별도 상태다.

실제 결과: [평가 결과와 남은 작업](../../ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01/results-and-remaining.md) · [다음 재개 조건](../../ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01/resume-and-remaining.md). 준비 당시 README는 [원본 복사](../../PUBLICATION.md#omitted-evidence)에 보존했다. 고정된 docs/implementation-local-results.md 등은 로컬 검사 종료 시점의 스냅샷으로 유지한다.

복사된 기존 `docs/results-and-next.md` 등은 과거 적용본의 결과이며 이번 결과를 뜻하지 않는다.
