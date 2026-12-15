# 전체 실패 파일 분리 진단 결과 0.1

**M1 미완료. 실패 파일 8개 중 8개 통과. 진단은 정식 전체 통과 증명이 아니다. 실제 모델 호출 0회.**

정식 03이 종료되고 원본 보존을 확인한 뒤, 실패 파일 전부를 같은 후보 `222b1dd2b68498006facd88fa2416dda7503d37a57438b6e4b82b89e6b8654ee`로 각각 한 번 실행했다. 파일 동시 실행 수만 4에서 1로 구분했고 소스·기능 단언·native 시간값·T01 단계 경계를 유지했다. 실행 시점·함께 실행한 파일과 순서가 달라져 병렬 실행만의 원인을 확정한 실험으로 표현하지 않는다.

| 파일 | 전체 실행 통과/실패/취소 | 단독 진단 통과/실패/취소 | 진단 | 기록 무결성 |
|---|---:|---:|---|---|
| `fixed-read-integration-v01.test.mjs` | 0/14/0 | 14/0/0 | `passed` | `passed` |
| `m07-latency-check-kinds.test.mjs` | 1/1/0 | 2/0/0 | `passed` | `passed` |
| `m07-latency-failure-priority.test.mjs` | 1/0/1 | 2/0/0 | `passed` | `passed` |
| `m07-latency-finalization-boundaries.test.mjs` | 0/0/3 | 3/0/0 | `passed` | `passed` |
| `m07-latency-finalization-write.test.mjs` | 7/0/1 | 8/0/0 | `passed` | `passed` |
| `m07-latency-finalization.test.mjs` | 2/0/3 | 5/0/0 | `passed` | `passed` |
| `m07-latency-integrity.test.mjs` | 0/0/7 | 7/0/0 | `passed` | `passed` |
| `m07-latency-storage.test.mjs` | 2/1/2 | 5/0/0 | `passed` | `passed` |

계획 8개, 통과 8개, 실패 0개, 확인 불가 0개, 미실행 0개다. 원본 후보 지문 유지: `true`.

분리 조건에서는 기존 행동 단언을 모두 충족했다. 다음은 명시된 새 정책의 전체 직렬 실행과, 별도로 준비한 시험 리소스 소유권·가상 바이트 경계 보완을 적용하고 필요한 국소 검사를 하는 것이다. 그 뒤 새로 동결한 전체 검사가 통과해야 실제 S08 평가로 갈 수 있다. 아직 이 진단으로 수정 효과나 전체 통과를 주장하지 않는다.

원래 전체 실행의 실패·취소·기록 미검증은 그대로 유지한다. [사건 연결 경계 대조](failure-boundary-audit-v01.md)는 준비 훅 때문에 본문이 시작되지 않은 경우와 T01 단계 실패를 구분하며, 원래 판정을 바꾸지 않는다.

F01 사용자 확인은 N01·N02·N03·B01의 대표 판단 4개에 한정한다. R3-B의 명확한 미래 대조 제안은 undetermined이며 기존 M07 DEC01–DEC03 범위를 확대하지 않는다. 남은 M1 범위는 [AC01–AC08 연결표](m1-remaining-acceptance-v02.md)를 따른다.

[수치·지문 JSON](isolated-diagnostic-result-v01.json)에 원본과 각 진단 결과를 연결했다. 원시 실행 로그는 로컬에 보존한다.
