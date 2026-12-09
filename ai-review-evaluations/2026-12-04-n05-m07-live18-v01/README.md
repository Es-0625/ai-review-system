# M07 0.3 실제 평가 — 실패 포함 결과

**1차 목표 M1 → N05-P3 · 실제 평가 6/18 · 유효 5·실패 1·미실행 12 · 반복 일관성 미측정**

2026-12-05 · Asia/Seoul. 폴더의 2026-12-04는 승인된 계획 식별자다. 기록 정리는 완료했으며 18회 평가의 수행·통과는 완료되지 않았다.

EP01의 D11-R1-B가 preparation_only 대신 proposed를 출력해 검사에 실패했다. 첫 행동 적절·미래 제안 없음·실물 동일성 미확인/비차단이라는 핵심 설명은 유지됐다. 정상 보고서 발행을 차단하고, 계획대로 EP02·EP03은 시작하지 않았다. R3-B 미확정은 이번 1회에서 유지됐다.

읽는 순서:

1. [실행 결과·남은 보완점](review-report.md)
2. [원문과 실제 응답의 의미 대조](semantic-comparison.md)
3. [사용자 의미 확인 2묶음](user-review-list.md)
4. [검증·보존 결과](verification.md)
5. [재개 안내](resume.md)

기계 판독 자료: analysis/summary.json, analysis/execution-rows.json, analysis/approval-applications.json, analysis/semantic-review.json, records/batch-index-final.json.

최초 로컬 검사는 누락된 준비 기록 때문에 849/850이었으며, 그 기록을 원본 그대로 추가한 뒤 관련 3/3·전체 850/850이 통과했다. 실제 환경 사전검사는 10/10, 모델 평가 6회, 새 출력 생성·모델 재시도 0회다. 실패와 원본은 모두 보존했다.

다음 권고: 별도 버전에서 preparation_only/proposed 정의와 필드별 오류 표시, 사본 준비 목록을 보완하고 로컬 검사까지 수행한다. 현재 실패 원본을 바꾸거나 뒤 12회를 재개해 기존 실험을 통과로 만들지 않는다. 새 사용자 의미 최종 승인은 아직 발급되지 않았다.
