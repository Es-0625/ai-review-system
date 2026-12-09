# M07 적용 로컬 검증 대조표

**최종 전체 585/585 · 실패 0 · 실제 평가 모델 호출 0**

2026-12-03 · Asia/Seoul

## 검사 이력

| 검사 기록 | 통과 / 전체 | 결과 |
|---|---:|---|
| [m07-baseline-full](../../PUBLICATION.md#omitted-evidence) | 430 / 430 | 통과 |
| [m07-integration-red](../../PUBLICATION.md#omitted-evidence) | 0 / 2 | 실패 보존 |
| [m07-core-red](../../PUBLICATION.md#omitted-evidence) | 4 / 122 | 실패 보존 |
| [m07-core-red-complete](../../PUBLICATION.md#omitted-evidence) | 4 / 125 | 실패 보존 |
| [m07-core-green](../../PUBLICATION.md#omitted-evidence) | 179 / 179 | 통과 |
| [m07-integration-green](../../PUBLICATION.md#omitted-evidence) | 54 / 54 | 통과 |
| [m07-source-map-red](../../PUBLICATION.md#omitted-evidence) | 125 / 126 | 실패 보존 |
| [m07-core-final](../../PUBLICATION.md#omitted-evidence) | 180 / 180 | 통과 |
| [m07-expanded-targeted](../../PUBLICATION.md#omitted-evidence) | 25 / 25 | 통과 |
| [m07-full-v01](../../PUBLICATION.md#omitted-evidence) | 581 / 581 | 통과 |
| [m07-review-red](../../PUBLICATION.md#omitted-evidence) | 13 / 16 | 실패 보존 |
| [m07-review-green](../../PUBLICATION.md#omitted-evidence) | 16 / 16 | 통과 |
| [m07-final-full](../../PUBLICATION.md#omitted-evidence) | 583 / 583 | 통과 |
| [m07-cache-red](../../PUBLICATION.md#omitted-evidence) | 8 / 9 | 실패 보존 |
| [m07-cache-green](../../PUBLICATION.md#omitted-evidence) | 28 / 28 | 통과 |
| [m07-final-full-v02](../../PUBLICATION.md#omitted-evidence) | 585 / 585 | 통과 |

총 16회 검사 실행 중 실패 6회의 JSON·출력을 모두 보존했다. 실패 검사를 통과 기록으로 덮어쓰지 않았다. 최종 통과는 최신 코드 해시 c5585e0ac8f22b83acc0ee0325718d29e62b8696f7dac60e25171a57d736bbea에 연결된다. 이전 581·583 통과는 각 당시 코드의 결과이며 최종 결과로 재사용하지 않았다.

기준 검사 430개에 신규 155개를 더해 최종 585개다. 기존 430개의 검사 의도를 제거하지 않았으며 의미 평가 모의 응답·행위자·기록만 새 0.2 형식으로 이행했다. 기존 형식 자체를 읽는 과거 스키마 검사는 유지했다.

## 설계 경계 연결

| 설계 항목 | 적용 검사 | 확인 범위 |
|---|---|---|
| B01–B08 | [M07 핵심 검사](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/m07-assessment.test.mjs) | 기대값·서면 추적·미래 제안 구분, 첫 행동 내부 관찰 근거, 후속 행동·finding의 대체 금지 |
| B09–B13 | 핵심 검사 + [수신 통합](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/m07-integration.test.mjs) | 집계 모순·누락·인용·근거 지위·원문/기대 충돌 유보 |
| B14–B18 | 핵심 검사 | 수작업·근거 확보·수정·보류·재확인 정상 경계 |
| B19–B24 | 수신 통합 + [기존 의미 연결](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/semantic.test.mjs) + [집계 연결](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/evaluation-report-contract.test.mjs) | 파일 누락·구버전·미실행 주장·상세 모순·재확인 위조·변조·사용자 확인 분리 |
| 기존 D11 6개 | [원자료 회귀](../2026-12-06-n05-m07-s06-latency-v01/candidate/test/m07-d11-regression.test.mjs) | 18개 파일 원본 일치, 원 판정+가상 상세의 모순 2개, 일관된 가상 조합 6개 |
| 기존 제어·공개 직전 검사 | 전체 검사 안의 기존 제어·경계·워크플로 검사 | 시험용/사용자 제어 합성, 취소 우선, 뒤늦은 자료 누락·변조 차단 |

24개 설계 행과 6개 원출력은 검사 명세의 분류다. 이를 30개의 실제 모델 평가 또는 30개의 독립 정확성 증거라고 부르지 않는다. core 126개, 새 D11 13개, 새 규약 정합성 3개, 새 수신 통합 12개, 집계 변조 회귀 1개가 신규 155개다.

## 독립 스키마·코드 검토

- [PowerShell Test-Json 결과](../../PUBLICATION.md#omitted-evidence): 12/12. 별도 엔진으로 과거 형식, 새 AI/사용자 형식, 필수 상세·인용·추가 키·버전을 검사했다. JSON 형식 검사이며 의미 정확성 증명이 아니다.
- [규약 검토](../../PUBLICATION.md#omitted-evidence)에서 발견한 2개 오류는 [후속 확인](../../PUBLICATION.md#omitted-evidence)에서 해소했다. 잘못된 UTF-8 응답 분류와 근거 누락 후 과거 통과 표시였다.
- [코드 검토](../../PUBLICATION.md#omitted-evidence)의 저장된 근거 재검사 경로 오류도 [후속 확인](../../PUBLICATION.md#omitted-evidence)에서 해소했다. 누락은 unavailable, 변조는 failed로 현재 집계에 반영한다.
- 로컬 모의 전송·파일시스템 검사를 사용했다. 실제 평가·독립 신규 자료·사용자 최종 판정은 수행하지 않았다.

[전체 결과](results-and-remaining.md) · [기계 판독 집계](analysis/metrics.json)
