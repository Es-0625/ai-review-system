# T02 근거 재검사 내부 계측

**M1 미완료 · N05-P3 · 실제 모델 호출0 · 계측1회.**

포함 시간은 중첩되므로 합산하지 않는다. 관찰 자식 제외 시간의 합은 전체 근거 읽기 시간에서 루트 미계측 잔여를 뺀 값과 대조했다.

| 단계 | 호출 수 | 포함 누계(초) | 관찰 자식 제외(초) | 최대(초) |
|---|---:|---:|---:|---:|
| artifact.path_check | 53867 | 17.827 | 17.827 | 0.003 |
| json.strict_parse | 28405 | 12.089 | 12.089 | 0.015 |
| artifact.read_bytes | 53867 | 8.655 | 8.655 | 0.004 |
| artifact.sha256 | 98750 | 1.560 | 1.560 | 0.002 |
| assets.load | 1296 | 28.886 | 0.629 | 0.065 |
| schema.shape | 2574 | 0.487 | 0.487 | 0.002 |
| artifact.read_path | 53867 | 27.751 | 0.206 | 0.005 |
| plan.controller_load | 36 | 23.215 | 0.171 | 0.836 |
| assessment.relationships | 72 | 6.020 | 0.169 | 0.105 |
| artifact.read | 41751 | 22.006 | 0.146 | 0.005 |
| source.catalog | 504 | 14.797 | 0.135 | 0.075 |
| source.request | 36 | 31.231 | 0.087 | 1.087 |
| policy.coverage | 36 | 6.343 | 0.036 | 0.199 |
| batch.legacy | 7 | 42.273 | 0.029 | 7.215 |
| subject.load | 324 | 8.396 | 0.023 | 0.034 |
| finalization.inspect | 5 | 0.034 | 0.020 | 0.008 |
| wire.validate | 36 | 0.275 | 0.020 | 0.010 |
| assessment.evaluate | 36 | 10.340 | 0.011 | 0.322 |
| slot.evidence | 36 | 41.926 | 0.006 | 1.368 |
| wire.accounting | 36 | 0.062 | 0.003 | 0.003 |

근거 읽기 7회, 내부 포함 누계 42.310초. 검사 판정: 통과0·실패0·취소1.

- Inclusive timings nest; exclusive removes observed synchronous child durations only, not all overhead.
- These are elapsed wall times, not CPU or physical disk I/O time. Path checks include unseparated realpath/stat and runtime overhead.
- Only completed synchronous readBatch calls are aggregated. Each retains fresh original checks; no cache or count reduction is implemented.
- Only functions using shared artifacts helpers are counted as path/read/hash; direct filesystem use elsewhere remains in its parent.
- One instrumented T02 run cannot estimate a performance improvement or recurrence rate.
- Timer delivery can lag a nominal deadline while synchronous code runs; already-aborted admission differs from an overdue undelivered timer.
- The selected legacy controller-v05/meaning0.5 path tests shared controller mechanics; it is not an actual meaning0.8 evaluation.
