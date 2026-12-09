# 고정 원출력 비교 제어기 — 검증 대조표

**최종 전체 692/692 · 실제 평가 모델 호출 0회**

2026-12-03 · Asia/Seoul

| 검사 | 통과 / 전체 | 결과 |
|---|---:|---|
| [comparison-baseline](../../PUBLICATION.md#omitted-evidence) | 585 / 585 | 통과 |
| [comparison-plan-red](../../PUBLICATION.md#omitted-evidence) | 0 / 1 | 실패 보존 |
| [comparison-plan-green](../../PUBLICATION.md#omitted-evidence) | 14 / 14 | 통과 |
| [comparison-runner-red](../../PUBLICATION.md#omitted-evidence) | 0 / 1 | 실패 보존 |
| [report-red](../../PUBLICATION.md#omitted-evidence) | 0 / 66 | 실패 보존 |
| [comparison-cli-red](../../PUBLICATION.md#omitted-evidence) | 0 / 2 | 실패 보존 |
| [report-green](../../PUBLICATION.md#omitted-evidence) | 66 / 66 | 통과 |
| [comparison-integration-green](../../PUBLICATION.md#omitted-evidence) | 96 / 96 | 통과 |
| [comparison-boundary-red](../../PUBLICATION.md#omitted-evidence) | 14 / 15 | 실패 보존 |
| [comparison-binding-red](../../PUBLICATION.md#omitted-evidence) | 0 / 1 | 실패 보존 |
| [comparison-boundary-green](../../PUBLICATION.md#omitted-evidence) | 16 / 16 | 통과 |
| [comparison-review-red](../../PUBLICATION.md#omitted-evidence) | 0 / 4 | 실패 보존 |
| [comparison-review-green](../../PUBLICATION.md#omitted-evidence) | 4 / 4 | 통과 |
| [comparison-cache-result-red](../../PUBLICATION.md#omitted-evidence) | 4 / 6 | 실패 보존 |
| [comparison-cache-result-green](../../PUBLICATION.md#omitted-evidence) | 6 / 6 | 통과 |
| [comparison-full-v01](../../PUBLICATION.md#omitted-evidence) | 689 / 689 | 통과 |
| [comparison-known-terminal-red](../../PUBLICATION.md#omitted-evidence) | 8 / 9 | 실패 보존 |
| [comparison-known-terminal-green](../../PUBLICATION.md#omitted-evidence) | 9 / 9 | 통과 |
| [comparison-full-v02](../../PUBLICATION.md#omitted-evidence) | 692 / 692 | 통과 |

전체 19회 검사 중 실패 9회 원기록을 보존했다. 최초 모듈/내보내기 부재 실패와 이후 동작 결함 재현을 구분한다. 최종 전체 검사는 기존 585개에 신규 107개를 더한 결과다. 과거 또는 일부 검사 결과를 최종 전체 통과로 바꾸지 않았다.

| 확인 범위 | 근거 |
|---|---|
| 6개 원출력·36개 일정·버전/입력 고정 | [계획 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-plan.test.mjs) |
| 실제 구·신 평가기, 중단·재개·형식 실패 | [통합 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-runner.test.mjs) |
| 36/18/12/18 분모, 동일 오판과 일관성 구분 | [집계 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-report.test.mjs) |
| 실행 코드와 검사 코드 일치 | [코드 연결 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-binding.test.mjs) |
| 확인된 실패와 종료 불명 구분, 하위 근거·완료 결과 누락/변조 | [검토 회귀](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-review-boundaries.test.mjs) |
| 명령행 기본 실행 없음·실제 실행 조건 부재 차단 | [CLI 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/comparison-cli.test.mjs) |

[최초 규약 검토](../../PUBLICATION.md#omitted-evidence) · [보완 후 재검토](../../PUBLICATION.md#omitted-evidence) · [독립 코드 검토](../../PUBLICATION.md#omitted-evidence) · [코드 보완 후 재검토](../../PUBLICATION.md#omitted-evidence)

[독립 36슬롯 모의 실행 기록](../../PUBLICATION.md#omitted-evidence) · [모의 비교표](../../PUBLICATION.md#omitted-evidence) · [기계 집계](analysis/metrics.json)

실제 모델이 원문을 이해한 결과는 없다. 합성 응답으로 실제 평가기·제어기·검증·집계 경계를 확인했다. 사용자 의미 확인과 독립 신규 자료 검증은 미실시다.
