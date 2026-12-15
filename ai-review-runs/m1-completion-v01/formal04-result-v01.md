# M1 정식 검사 04 결과 0.1

**M1 미완료. 이번 정식 실행 판정 `failed`, 전체 통과 증명 발급 `false`.**

후보 `67f417e9827434ca58d08af058a2c32de05f6db32685099a51aa366963538712`를 동결하고 정책 0.6의 파일 동시 실행 수 1로 한 번 수행했다. 앞선 정식 01–03의 실패와 8파일 분리 진단, 관련 7파일 국소 검사를 각각 보존했다. 같은 실패 실행의 결과를 성공으로 고치지 않았다.

| 구분 | 실제 결과 |
|---|---|
| 필수 10개 | 10/10 통과, 10개 관측 |
| 전체 파일 완료 | 136/136 |
| native 집계 | 전체 2055 · 통과 2054 · 실패 0 · 취소 1 · 건너뜀 0 · TODO 0 |
| 전체 기능 판정 | `not_completed` |
| 기록 무결성 | `passed` |
| 리소스 정리 | `settled` |
| 종료 후 후보·계획 확인 | `passed` |
| 이번 실제 모델 호출 | 0회 |

native 집계, 기록 무결성, 기능 판정, 전체 증명 발급을 구분한다. 미실행과 미관측 값을 0건 통과로 바꾸지 않는다. 자동 검사 통과가 모델 판단의 의미 정확성이나 사용자 승인을 뜻하지 않는다.

## 미통과 파일

| 파일 | 판정 | 통과/전체 | 실패/취소 |
|---|---|---:|---:|
| `m07-latency-finalization-boundaries.test.mjs` | failed | 2/3 | 0/1 |

## 이전 실패 8파일과의 대조

| 파일 | 이전 판정 | 이번 판정 | 시험 파일 바이트 유지 |
|---|---|---|---|
| `fixed-read-integration-v01.test.mjs` | `failed` | `passed` | true |
| `m07-latency-check-kinds.test.mjs` | `failed` | `passed` | true |
| `m07-latency-failure-priority.test.mjs` | `failed` | `passed` | true |
| `m07-latency-finalization-boundaries.test.mjs` | `failed` | `failed` | true |
| `m07-latency-finalization-write.test.mjs` | `failed` | `passed` | true |
| `m07-latency-finalization.test.mjs` | `failed` | `passed` | true |
| `m07-latency-integrity.test.mjs` | `failed` | `passed` | true |
| `m07-latency-storage.test.mjs` | `failed` | `passed` | false |

바이트 유지 여부는 해당 시험 파일만의 비교다. 전체 후보·정책·실행 조건이 같다는 뜻은 아니다. 정책 0.6과 시험 자료 보완 이후의 결과이며, 이전 실패를 소급 통과로 바꾸거나 병렬 실행 수만을 유일한 원인으로 확정하지 않는다.

[중간 시간 초과 관측](formal04-timeout-observation-v01.md)의 접두 바이트가 종료된 native 스트림에서도 유지되는지 확인했다. 이 관측을 기능 통과로 바꾸지 않았다.

실행기에 기록된 Node.js v24.18.0의 공식 문서는 실행 스레드가 막히면 test timeout에 의한 취소가 지연될 수 있다고 설명한다. 따라서 native timeout 값과 실제 경과 시간을 같은 보장으로 간주하지 않는다. 이 일반 동작만으로 이번 실행 내부의 지연 원인을 확정하지는 않는다. [해당 버전 Test runner 문서](https://nodejs.org/download/release/v24.18.0/docs/api/test.html)

같은 파일의 세 사례에 대해 이전 D04 진단과 이번 native 시간·상태를 JSON의 boundary_case_native_timings에 보존했다. 긴 시간 뒤 통과한 관측도 정책 한도를 자동으로 변경하거나 시간 초과 실패를 소급 통과시킬 근거로 사용하지 않는다.

## 다음 작업과 승인 경계

전체 증명이 발급되지 않았다. 현재 결과로 S08 실제 평가를 시작하지 않으며, 보존한 실패·미검증 원인을 확인한다.

F01 N01·N02·N03·B01의 대표 판단 4개만 사용자 확인 완료다. R3-B 명확한 미래 대조 제안은 undetermined, M07은 기존 DEC01–DEC03 범위를 유지한다. 일반 M07 연결, 최초 요청부터의 비교와 사례별 완료 기준은 [잔여 작업](m1-remaining-acceptance-v02.md)에 따른다. [검사 결과와 원본 지문](formal04-result-v01.json)을 보존했다.
