# 재개 안내 — 의미 0.6·other 정책 0.3 지연 제어 연결

**M1 → N05-P3 · 이번 요청 4/4 처리. 검사 실행 안정성 1건 미확정, 전체 목표는 진행 중.**

1. [결과와 남은 작업](results-and-remaining-s06-latency-v01.md)을 먼저 읽는다.
2. [최종 검증](../../PUBLICATION.md#omitted-evidence)의 코드 해시·전체 검사·보존·승인 상태와 독립 검토를 확인한다.
3. 실행 경로는 [새 controller](../2026-12-06-n05-m07-s06-latency-v01/candidate/controller-s06-latency-v01/runner.mjs)와 [고정 계획](../2026-12-06-n05-m07-s06-latency-v01/controller-plan-s06-latency-v01/plan.json)이다. 이전 경로·원출력·실패 기록을 덮어쓰지 않는다.
4. 다음 작업은 먼저 기존 monitor 검사 파일의 비정상 종료 원인과 실행 안정성을 확인하는 것이다. 첫 전체 실행의 실패 원인은 여전히 미확정이다. 그 이후 실제 평가 경로의 환경·전송 사전검사 연결을 준비한다. 현재 live/probe는 차단되어 있고 이번 사용자 요청은 실제 평가 승인이 아니다. R3-B와 승인 범위를 유지한다.

현재 코드: `1200741cf7ab8c0b42a8a3e039d84c51ce3feca795d8b561f9cc144787dfb5b5`. 마지막 전체 진단 1504/1504 통과. 첫 전체 실행의 비정상 종료 원인은 미확정이며 검사 실행 안정성은 미입증이다. 실제 모델·genuine probe 0회. 원본·외부 oracle 경로가 필요하므로 이 폴더만 옮긴 뒤 독립 재현을 가정하지 않는다.

재개 시 아래 명령으로 저장된 실행 이력을 먼저 읽는다. 검사·모델을 새로 실행하지 않는다. 새 전체 실행은 비정상 종료를 관측할 목적과 항목을 정한 뒤 별도 기록으로 진행한다.

```powershell
node records/s06-latency-v01/summarize-tests.mjs
```
