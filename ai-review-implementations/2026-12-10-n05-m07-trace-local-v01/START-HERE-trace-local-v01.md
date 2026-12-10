**진행: M1 → N05-P3 · 이번 로컬 적용·검토·기록 4/4 완료 · 실제 M/D 0/4 · M1 미완료.**

# M/D 로컬 관측 적용본 재개 안내

기준일: 2026-12-10, Asia/Seoul.

이번 폴더는 공통 최소 관측 M과 상세 추적 D의 **로컬 준비 적용본**이다. 실제 제품 비교나 모델 재평가를 실행한 폴더가 아니다. 최종 상태는 [결과와 남은 작업](results-and-remaining-trace-local-v01.md)을 먼저 읽는다.

| 읽을 순서 | 자료 |
|---|---|
| 1 | [결과·실패 이력·검증 한계](results-and-remaining-trace-local-v01.md) |
| 2 | [범위별 결과 요약](local-evidence-summary-v01.json) |
| 3 | [M/D 규약](plan/md-contract.json) · [출력 스키마](plan/output-schema.json) |
| 4 | [관측 코드 안내](observer/README.md) · [초기 독립 검토 보완](plan/implementation-addendum-v02.md) · [최종 근거·종료 상태 보완](plan/evidence-and-closure-addendum-v06.md) |
| 5 | [최초 구현 계획](implementation-plan-v01.md) · [앞선 가설 설계](../../ai-review-planning/2026-12-10-n05-m07-execution-conditions-v01/execution-conditions-and-next-hypothesis-v01.md) |
| 6 | [공개 사본과 로컬 자료의 차이](PUBLIC-SOURCE-NOTES.md) |

최초 구현 계획의 0/4·미완료 체크박스는 작성 당시 계획이다. 현재 상태를 대신하지 않는다. 초기 예제와 실제 감사 API의 차이는 보완 문서에 남겼다.

최신 전체 가상 통합은 `records/implementation-authored-2e596c29-20b2-4a56-ab0f-1f2ce5444f70/`, 그 이후 최종 표적 회귀와 소스 지문은 `records/implementation-revision-v06/`에 있다. 수정 전 소스·실패·RED와 각 검토 판정을 보존했다. 최종 독립 검토는 `records/spec-review-v06.md`와 `records/quality-review-v03.md`, 원본 보존은 `records/root-preservation-v03.json`, 최종 78개 대조는 `records/root-final-check-v02.json`에 있다. 원시 기록과 중복 입력은 공개 저장소에 포함하지 않는다.

다음 권고는 실패 기록 저장 오류의 원인 보존을 보완하고 실제 M/D 실행 전용 연결·사전검사를 준비하는 것이다. 실제 네 회차, 전체 95파일, 모델 평가를 자동 재개하지 않는다. 원래 실패 원인은 미확정이고 외부 의존 12개가 남는다. R3-B `undetermined/preparation_only`, 실물 동일성 미확인·비차단, 제한된 승인 범위와 `M1_complete=false`, `next_actual_evaluation_ready=false`를 유지한다.
