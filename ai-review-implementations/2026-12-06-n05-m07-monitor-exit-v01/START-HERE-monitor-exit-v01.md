**M1 → N05-P3 / 이번 진단 4/4 완료 · 최초 종료 원인 미확정 · 실제 평가 준비는 보류.**

# 감시 종료 진단 재개 안내

작업 시작일 2026-12-06, 결과 정리일 2026-12-07 (Asia/Seoul). 이전 묶음은 `../2026-12-06-n05-m07-s06-latency-v01`이며 원본을 수정하지 않았다.

먼저 [결과와 남은 보완점](results-and-remaining-monitor-exit-v01.md)을 읽는다. 고정 관측 7회에서 개별 결과 62/62가 통과했지만 최초 파일 자식 종료는 재현되지 않았다. Worker 36개·정리 요청 71회를 추적했으며, 2개 Worker의 내부 파일은 생성되지 않아 내부 단계는 미관측이다. 이 둘의 상위 생성·종료·정리 기록은 완전하다.

## 이어서 볼 근거

- [고정 진단 계획](diagnostic-plan-v01.md), [관측 완전성 보강](diagnostic-plan-addendum-v02.md)
- [현재 요청 원문](../../PUBLICATION.md#omitted-evidence)
- [최종 검증](../../PUBLICATION.md#omitted-evidence), [원본 보존](../../PUBLICATION.md#omitted-evidence)
- [7회 관측과 stale·mixed 흐름](../../PUBLICATION.md#omitted-evidence)
- [최초 실패의 확인 범위](../../PUBLICATION.md#omitted-evidence)
- [R3-B·승인·204개 기대표](../../PUBLICATION.md#omitted-evidence)
- [진단 도구 현재 버전](../../PUBLICATION.md#omitted-evidence), [규격](../../PUBLICATION.md#omitted-evidence), [품질](../../PUBLICATION.md#omitted-evidence)

`candidate/`는 원본과 같은 코드다. `trace/`는 단계 기록을 넣은 별도 관측 사본이다. `records/monitor-exit-v01/tools/runs/`의 U01·T01·T02-01~05는 모두 실행이 끝난 기록이며 재실행해 덮어쓰지 않는다. 실행기는 동일 식별자와 불완전한 선행 기록을 재사용해 이어 가는 것을 차단한다.

## 다음 작업

권고는 **원래 동시 부하와 단독 실행을 구분하는 최소 비교의 기획**이다. 비교할 주변 검사·고정 횟수·중단 조건·필수 종료 기록을 먼저 정한 뒤 새 폴더에서 수행한다. 이번 결과를 근거로 제품 정리 순서나 5초 검사 보호 규칙을 고치지 않는다. 후속 비교 및 실제 환경·전송·모델 평가는 이번에 실행하지 않았다.

보호 상태: R3-B `undetermined`, `preparation_only`, 실물 동일성 미확인·비차단·`no_merge_no_delete`, 실제 대상 실행 `not_run/unverified`. 승인 범위를 확대하지 않는다. 최초 원인·장기 안정성·새 의미 정확성은 미검증이며 M1은 완료되지 않았다. 외부 oracle 12개 의존성도 남아 있다.
