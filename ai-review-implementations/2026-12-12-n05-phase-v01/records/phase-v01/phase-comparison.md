# 고정 10개 단계 계측 대조표

**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul · 실제 모델 호출0 · 전체 검사 통과 증명 아님.**

| 항목 | 제한(초) | 이전 직렬 | 이번 판정 | TAP 경과(초) | 준비/사본(초) | 근거 재검사 횟수/누계(초) | 취소→정리 끝(초) | Worker 생성/종료 |
|---|---:|---|---|---:|---:|---:|---:|---:|
| T01 | 20 | cancelled_timeout | cancelled_timeout | 20.021 | 16.023 | 0 / 0 | 0.007 | 1 / 1 |
| T02 | 45 | cancelled_timeout | cancelled_timeout | 63.547 | 0.413 | 7 / 43.106 | 0.032 | 2 / 2 |
| T03 | 60 | cancelled_timeout | cancelled_timeout | 60.027 | 0.369 | 6 / 29.278 | 0.015 | 3 / 3 |
| T04 | 60 | cancelled_timeout | cancelled_timeout | 60.830 | 0.756 | 6 / 29.257 | 0.049 | 3 / 3 |
| T05 | 45 | cancelled_timeout | cancelled_timeout | 46.577 | 0.765 | 4 / 21.733 | 0.180 | 3 / 3 |
| T06 | 45 | passed | passed | 36.776 | 0.370 | 3 / 15.066 | — | 2 / 2 |
| T07 | 45 | cancelled_timeout | cancelled_timeout | 48.173 | 0.908 | 4 / 21.361 | 0.006 | 3 / 3 |
| T08 | 45 | cancelled_timeout | cancelled_timeout | 51.651 | 0.812 | 5 / 27.011 | 0.021 | 2 / 2 |
| T09 | 20 | passed | passed | 1.484 | 0.372 | 0 / 0 | — | 1 / 1 |
| T10 | 20 | passed | passed | 2.270 | 0.501 | 0 / 0 | — | 1 / 1 |

준비/사본은 T01의 fixture.isolated_total 또는 나머지 fixture.create이며 중첩된 구간을 다시 합산하지 않는다. 근거 재검사 누계는 주 스레드 evidence.read_batch의 완료 구간만 집계한다. TAP 경과와 함수 경과는 서로 다른 관찰 범위다.

## 항목별 상세

### T01

- 이름: latency real worker preserves periodic full false and fresh required full true
- 원래 파일: candidate/test/m07-latency-check-kinds.test.mjs
- 주 스레드 기록: complete; Worker 기록 1개 중 부분 기록 1개.
- 취소 신호: 20.013초; 관찰 시작+제한 시간 대비 지연 추정 0.013초.
- 미종료 구간 3개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 1 | 0 | 0.006 | 0.000 | 0.006 |
| code.snapshot | 23 | 0 | 5.480 | 5.480 | 3.630 |
| current.inspect | 15 | 0 | 1.825 | 0.049 | 0.170 |
| environment.inspect | 1 | 0 | 0.881 | 0.881 | 0.881 |
| fixture.copy_directories | 1 | 0 | 0.663 | 0.663 | 0.663 |
| fixture.copy_seeds | 1 | 0 | 0.005 | 0.005 | 0.005 |
| fixture.create | 1 | 0 | 4.423 | 0.017 | 4.423 |
| fixture.import | 6 | 0 | 0.440 | 0.440 | 0.276 |
| fixture.isolated_total | 1 | 0 | 16.023 | 0.049 | 16.023 |
| fixture.synthetic_probe | 1 | 0 | 10.605 | 6.298 | 10.605 |
| permission.inspect | 15 | 0 | 0.073 | 0.073 | 0.014 |
| plan.load | 2 | 0 | 1.600 | 1.600 | 0.823 |
| plan.verify | 15 | 0 | 0.354 | 0.354 | 0.028 |
| proof.inspect | 15 | 0 | 0.118 | 0.118 | 0.030 |
| test.body | 1 | 0 | 20.019 | 0.001 | 20.019 |
| test.cleanup | 1 | 0 | 0.005 | 0.005 | 0.005 |
| worker.construct | 1 | 0 | 0.003 | 0.003 | 0.003 |
| worker.lifetime | 1 | 0 | 3.991 | 3.991 | 3.991 |
| worker.terminate | 2 | 0 | 0.010 | 0.010 | 0.006 |

### T02

- 이름: latency SPEC02 syntactically valid receipt byte mismatch cannot authorize a later independent read
- 원래 파일: candidate/test/m07-latency-failure-priority.test.mjs
- 주 스레드 기록: complete; Worker 기록 1개 중 부분 기록 1개.
- 취소 신호: 63.514초; 관찰 시작+제한 시간 대비 지연 추정 18.514초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 1 | 0 | 0.001 | 0.001 | 0.001 |
| code.snapshot | 1 | 0 | 0.043 | 0.043 | 0.043 |
| evidence.read_batch | 7 | 0 | 43.106 | 43.106 | 7.296 |
| fixture.create | 1 | 0 | 0.413 | 0.010 | 0.413 |
| monitor.dispose | 2 | 0 | 0.012 | 0.002 | 0.007 |
| monitor.gate | 49 | 0 | 5.375 | 5.375 | 0.437 |
| monitor.track | 6 | 0 | 1.345 | 0.094 | 0.258 |
| plan.load | 1 | 0 | 0.360 | 0.360 | 0.360 |
| runner.batch | 2 | 0 | 27.103 | 0.200 | 26.891 |
| test.body | 1 | 0 | 63.545 | 0.056 | 63.545 |
| test.cleanup | 1 | 0 | 0.031 | 0.031 | 0.031 |
| worker.construct | 2 | 0 | 0.005 | 0.005 | 0.003 |
| worker.lifetime | 2 | 0 | 26.897 | 26.897 | 26.882 |
| worker.terminate | 2 | 0 | 0.010 | 0.010 | 0.005 |

### T03

- 이름: latency SPEC02 exact receipt after EIO confirms once with diagnostic storage available
- 원래 파일: candidate/test/m07-latency-finalization-write.test.mjs
- 주 스레드 기록: complete; Worker 기록 3개 중 부분 기록 3개.
- 취소 신호: 60.011초; 관찰 시작+제한 시간 대비 지연 추정 0.011초.
- 미종료 구간 3개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 2 | 0 | 0.003 | 0.003 | 0.002 |
| code.snapshot | 1 | 0 | 0.046 | 0.046 | 0.046 |
| evidence.read_batch | 6 | 0 | 29.278 | 29.278 | 7.438 |
| fixture.create | 1 | 0 | 0.369 | 0.012 | 0.369 |
| monitor.dispose | 3 | 0 | 0.014 | 0.002 | 0.007 |
| monitor.gate | 72 | 0 | 9.984 | 9.984 | 1.040 |
| monitor.track | 8 | 0 | 1.896 | 0.128 | 0.286 |
| plan.load | 1 | 0 | 0.312 | 0.312 | 0.312 |
| runner.batch | 3 | 0 | 52.182 | 0.318 | 27.224 |
| test.body | 1 | 0 | 60.026 | 0.037 | 60.026 |
| test.cleanup | 1 | 0 | 0.014 | 0.014 | 0.014 |
| worker.construct | 3 | 0 | 0.005 | 0.005 | 0.003 |
| worker.lifetime | 3 | 0 | 51.856 | 51.856 | 27.216 |
| worker.terminate | 3 | 0 | 0.012 | 0.012 | 0.006 |

### T04

- 이름: latency SPEC02 exact receipt after EIO confirms once with diagnostic storage unavailable
- 원래 파일: candidate/test/m07-latency-finalization-write.test.mjs
- 주 스레드 기록: complete; Worker 기록 3개 중 부분 기록 3개.
- 취소 신호: 60.781초; 관찰 시작+제한 시간 대비 지연 추정 0.781초.
- 미종료 구간 3개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 2 | 0 | 0.003 | 0.003 | 0.001 |
| code.snapshot | 1 | 0 | 0.092 | 0.092 | 0.092 |
| evidence.read_batch | 6 | 0 | 29.257 | 29.257 | 7.385 |
| fixture.create | 1 | 0 | 0.756 | 0.013 | 0.756 |
| monitor.dispose | 3 | 0 | 0.012 | 0.001 | 0.004 |
| monitor.gate | 67 | 0 | 10.383 | 10.383 | 1.081 |
| monitor.track | 7 | 0 | 1.732 | 0.103 | 0.294 |
| plan.load | 1 | 0 | 0.650 | 0.650 | 0.650 |
| runner.batch | 3 | 0 | 52.776 | 0.301 | 30.126 |
| test.body | 1 | 0 | 60.829 | 0.008 | 60.829 |
| test.cleanup | 1 | 0 | 0.048 | 0.048 | 0.048 |
| worker.construct | 3 | 0 | 0.004 | 0.004 | 0.001 |
| worker.lifetime | 3 | 0 | 52.471 | 52.471 | 30.110 |
| worker.terminate | 3 | 0 | 0.011 | 0.011 | 0.004 |

### T05

- 이름: latency SPEC03 known receipt failure stays failed for cached and predecessor gates even with storage errors
- 원래 파일: candidate/test/m07-latency-finalization-write.test.mjs
- 주 스레드 기록: complete; Worker 기록 2개 중 부분 기록 2개.
- 취소 신호: 46.396초; 관찰 시작+제한 시간 대비 지연 추정 1.396초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 1 | 0 | 0.000 | 0.000 | 0.000 |
| code.snapshot | 1 | 0 | 0.085 | 0.085 | 0.085 |
| evidence.read_batch | 4 | 0 | 21.733 | 21.733 | 7.316 |
| fixture.create | 1 | 0 | 0.765 | 0.014 | 0.765 |
| monitor.dispose | 3 | 0 | 0.019 | 0.001 | 0.009 |
| monitor.gate | 51 | 0 | 7.746 | 7.746 | 1.090 |
| monitor.track | 6 | 0 | 1.488 | 0.108 | 0.280 |
| plan.load | 1 | 0 | 0.666 | 0.666 | 0.666 |
| runner.batch | 3 | 0 | 38.483 | 0.309 | 29.779 |
| test.body | 1 | 0 | 46.574 | 0.011 | 46.574 |
| test.cleanup | 1 | 0 | 0.180 | 0.180 | 0.180 |
| worker.construct | 3 | 0 | 0.004 | 0.004 | 0.002 |
| worker.lifetime | 3 | 0 | 38.168 | 38.168 | 29.764 |
| worker.terminate | 3 | 0 | 0.018 | 0.018 | 0.008 |

### T06

- 이름: latency SPEC01 final receipt failure cannot adopt earlier completion or report
- 원래 파일: candidate/test/m07-latency-finalization.test.mjs
- 주 스레드 기록: complete; Worker 기록 2개 중 부분 기록 2개.
- 취소 신호: —초; 관찰 시작+제한 시간 대비 지연 추정 —초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 1 | 0 | 0.000 | 0.000 | 0.000 |
| code.snapshot | 1 | 0 | 0.041 | 0.041 | 0.041 |
| evidence.read_batch | 3 | 0 | 15.066 | 15.066 | 7.852 |
| fixture.create | 1 | 0 | 0.370 | 0.011 | 0.370 |
| monitor.dispose | 2 | 0 | 0.024 | 0.002 | 0.018 |
| monitor.gate | 50 | 0 | 6.526 | 6.526 | 1.015 |
| monitor.track | 6 | 0 | 1.335 | 0.093 | 0.262 |
| plan.load | 1 | 0 | 0.318 | 0.318 | 0.318 |
| runner.batch | 2 | 0 | 36.359 | 0.154 | 27.775 |
| test.body | 1 | 0 | 36.767 | 0.038 | 36.767 |
| test.cleanup | 1 | 0 | 0.004 | 0.004 | 0.004 |
| worker.construct | 2 | 0 | 0.005 | 0.005 | 0.003 |
| worker.lifetime | 2 | 0 | 36.199 | 36.199 | 27.766 |
| worker.terminate | 2 | 0 | 0.023 | 0.023 | 0.018 |

### T07

- 이름: latency SPEC01 older successful receipt cannot cover failed cached finalization
- 원래 파일: candidate/test/m07-latency-finalization.test.mjs
- 주 스레드 기록: complete; Worker 기록 3개 중 부분 기록 3개.
- 취소 신호: 48.166초; 관찰 시작+제한 시간 대비 지연 추정 3.166초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 2 | 0 | 0.001 | 0.001 | 0.001 |
| code.snapshot | 1 | 0 | 0.081 | 0.081 | 0.081 |
| evidence.read_batch | 4 | 0 | 21.361 | 21.361 | 7.309 |
| fixture.create | 1 | 0 | 0.908 | 0.014 | 0.908 |
| monitor.dispose | 3 | 0 | 0.015 | 0.001 | 0.008 |
| monitor.gate | 54 | 0 | 9.459 | 9.459 | 1.308 |
| monitor.track | 6 | 0 | 1.634 | 0.136 | 0.403 |
| plan.load | 1 | 0 | 0.813 | 0.813 | 0.813 |
| runner.batch | 3 | 0 | 47.257 | 0.316 | 29.816 |
| test.body | 1 | 0 | 48.169 | 0.005 | 48.169 |
| test.cleanup | 1 | 0 | 0.005 | 0.005 | 0.005 |
| worker.construct | 3 | 0 | 0.004 | 0.004 | 0.001 |
| worker.lifetime | 3 | 0 | 46.936 | 46.936 | 29.802 |
| worker.terminate | 3 | 0 | 0.014 | 0.014 | 0.008 |

### T08

- 이름: latency SPEC01 unlock before receipt is incomplete and exact finalized receipts allow normal recheck
- 원래 파일: candidate/test/m07-latency-finalization.test.mjs
- 주 스레드 기록: complete; Worker 기록 2개 중 부분 기록 2개.
- 취소 신호: 51.630초; 관찰 시작+제한 시간 대비 지연 추정 6.630초.
- 미종료 구간 3개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| cleanup.resource | 1 | 0 | 0.000 | 0.000 | 0.000 |
| code.snapshot | 1 | 0 | 0.093 | 0.093 | 0.093 |
| evidence.read_batch | 5 | 0 | 27.011 | 27.011 | 6.876 |
| fixture.create | 1 | 0 | 0.812 | 0.012 | 0.812 |
| monitor.dispose | 2 | 0 | 0.013 | 0.001 | 0.010 |
| monitor.gate | 51 | 0 | 7.607 | 7.607 | 0.973 |
| monitor.track | 6 | 0 | 1.447 | 0.095 | 0.266 |
| plan.load | 1 | 0 | 0.706 | 0.706 | 0.706 |
| runner.batch | 2 | 0 | 43.952 | 0.135 | 36.085 |
| test.body | 1 | 0 | 51.647 | 0.008 | 51.647 |
| test.cleanup | 1 | 0 | 0.020 | 0.020 | 0.020 |
| worker.construct | 2 | 0 | 0.003 | 0.003 | 0.002 |
| worker.lifetime | 2 | 0 | 43.813 | 43.813 | 36.071 |
| worker.terminate | 2 | 0 | 0.013 | 0.013 | 0.009 |

### T09

- 이름: latency QUALITY01 real provider and N05 retain raw usage and accounting for known_zero_then_cancel
- 원래 파일: candidate/test/m07-latency-track.test.mjs
- 주 스레드 기록: complete; Worker 기록 1개 중 부분 기록 1개.
- 취소 신호: —초; 관찰 시작+제한 시간 대비 지연 추정 —초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| code.snapshot | 1 | 0 | 0.042 | 0.042 | 0.042 |
| fixture.create | 1 | 0 | 0.372 | 0.009 | 0.372 |
| monitor.dispose | 1 | 0 | 0.003 | 0.000 | 0.003 |
| monitor.gate | 3 | 0 | 0.430 | 0.430 | 0.382 |
| monitor.track | 1 | 0 | 0.165 | 0.117 | 0.165 |
| plan.load | 1 | 0 | 0.321 | 0.321 | 0.321 |
| test.body | 1 | 0 | 1.483 | 0.001 | 1.483 |
| worker.construct | 1 | 0 | 0.002 | 0.002 | 0.002 |
| worker.lifetime | 1 | 0 | 1.107 | 1.107 | 1.107 |
| worker.terminate | 1 | 0 | 0.003 | 0.003 | 0.003 |

### T10

- 이름: latency QUALITY01 real provider and N05 retain raw usage and accounting for unknown_count_then_cancel
- 원래 파일: candidate/test/m07-latency-track.test.mjs
- 주 스레드 기록: complete; Worker 기록 1개 중 부분 기록 1개.
- 취소 신호: —초; 관찰 시작+제한 시간 대비 지연 추정 —초.
- 미종료 구간 0개는 시간/판정으로 보충하지 않았다.

| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |
|---|---:|---:|---:|---:|---:|
| code.snapshot | 1 | 0 | 0.047 | 0.047 | 0.047 |
| fixture.create | 1 | 0 | 0.501 | 0.011 | 0.501 |
| monitor.dispose | 1 | 0 | 0.004 | 0.000 | 0.004 |
| monitor.gate | 3 | 0 | 0.883 | 0.883 | 0.756 |
| monitor.track | 1 | 0 | 0.298 | 0.171 | 0.298 |
| plan.load | 1 | 0 | 0.443 | 0.443 | 0.443 |
| test.body | 1 | 0 | 2.270 | 0.000 | 2.270 |
| worker.construct | 1 | 0 | 0.001 | 0.001 | 0.001 |
| worker.lifetime | 1 | 0 | 1.767 | 1.767 | 1.767 |
| worker.terminate | 1 | 0 | 0.004 | 0.004 | 0.004 |

## 해석 한계

- One fixed diagnostic execution; no retry or causal estimate.
- A returned or fulfilled span is not a passed test.
- Inclusive nested durations are not additive wall time.
- Exclusive observed duration removes only recorded direct-child interval unions; remainder includes uninstrumented work or waits, not CPU time.
- No cross-thread timestamp subtraction. Worker stage totals cannot be added to main wall time.
- Missing end events remain censored. Missing Worker process-exit/footer does not prove a leak if the parent observed worker.exit.
- Nominal deadline uses test.enter plus configured timeout, not the unobserved internal node:test start.
- Observation overhead is not quantified.

자동 검사는 기록 형식과 산술, 고정 결과 연결을 확인했다. 의미 정확성의 사용자 최종 승인은 수행하지 않았다.
