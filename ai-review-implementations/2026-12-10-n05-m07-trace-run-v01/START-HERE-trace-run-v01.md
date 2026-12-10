**M1 → N05-P3 · 이번 실제 진단 4/4 유효 완료 · 172/172 통과 · M1 미완료.**

# 실제 M/D 비교 이후의 시작점

기준일: 2026-12-10, Asia/Seoul. [결과와 남은 작업](results-and-remaining-trace-run-v01.md)을 먼저 읽는다. 최소 기록 M → 상세 기록 D → D → M의 네 회차는 모두 끝났고 일회 예약은 사용됐다. 같은 사본의 `run`을 다시 호출하거나 예약을 지우지 않는다.

- [구조화 수치](actual-run-evidence-summary-v01.json): 43개 이름 × 4회 = 172/172, 공통·상세·노출·보존 구분.
- [실행 계획](plan/actual-md-run-v01.md): 승인 범위, 조건부 진행, 실패·미실행 보존.
- `records/actual-md-session-v01/result.json`: 최종 실행 원본. 회차별 원시 출력과 최초/종료 감사는 같은 폴더의 `cells/`에 있다.
- `records/approved-actual-md-local-validation.json`, `records/approved-actual-md-specification.json`, `records/approved-actual-md-quality.json`: 실제 실행에 적용한 검증·검토 근거.
- `records/root-source-preservation-after-run-v01.json`: 직전 원본 20,269파일 보존 대조.

최초 중간 종료는 이번에 재현되지 않았고 원인은 미확정이다. 로컬 검사·실제 진단 통과를 모델 의미 정확성이나 M1 완료로 해석하지 않는다. R3-B `undetermined`/`preparation_only`, 실물 동일성 미확인·비차단, 제한된 사용자 승인, `M1_complete=false`, `next_actual_evaluation_ready=false`를 유지한다.

다음 작업은 최신 N05 실제 모델 평가 기록에서 남은 의미·일관성 항목, 사용자 확인 범위, 필요한 재개 조건을 추려 M1 AC01–AC08과 연결하는 것이다. 이번 기록은 추가 모델 평가의 새 승인이나 실행 가능 판정을 대신하지 않는다. 외부 정답표 12개와 독립 재현 한계도 남는다.

원본과 실패 기록은 이 폴더와 이전 버전에 유지한다. 공개본은 [공개 소스 안내](PUBLIC-SOURCE-NOTES.md)의 제외·경로 치환 정책을 따르는 아카이브다.
