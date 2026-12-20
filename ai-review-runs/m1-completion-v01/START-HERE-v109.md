# M1 재개 안내 10.9 — 새 실패 제어기의 실제 진입점 연결

**이번 연결·로컬 검사 완료: 64/64 통과. 실제 모델·환경 probe 0회. M1은 통합 검증 단계이며 미완료다.**

[이번 결과](m1-completion-continuation-v12/RESULT.md) → [새 경로·입출력·검사 방법](../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-independent-entrypoint-v01/API.md) → [기계 판독 근거](m1-completion-continuation-v12/local-result-v01.json)를 읽는다.

새 준비기/실행기는 `prepare-independent-wholeflow-v01.mjs`, `execute-independent-wholeflow-v01.mjs`다. 새 실패 제어기·보고서·Worker를 함께 사용하고, 환경 사전검사와 최종 보고서 검사도 같은 정책에 연결했다. 고정156 입력·순서·기대값·의미 기준을 유지한다.

실제 실행 대상은 아직 없는 `wholeflow-independent-actual-v01`이다. 로컬 연결 요청은 실제 실행 승인으로 사용하지 않았으며 승인 예시는 false다. 다음 작업은 실제 평가가 요청된 범위의 승인 기록을 결합하고 새 경로의 환경/전송 사전검사를 하는 것이다. 통과한 뒤에만 새156개 시험을 진행한다. 닫힌 actual-v01이나 과거 진입점을 다시 실행하지 않는다.

기존2,151개 파일 변경0, 이전 검사 기록21개 참조 대조 통과. 초기 연결 누락 재현과 첫 새 검사40/54 실패도 보존했다. 기존 제어기42개는 원 근거 재사용이며 이번64개와 합산한 새 실행이 아니다.

[이전 안내10.8](START-HERE-v108.md)의 실제 유효3·관측 불가1·미실행152는 그대로다. 배경 실제 평가가 진행 중이지 않다. 용량 회복 여부는 미확인이다. [남은 완료 기준](m1-remaining-acceptance-v24.md)의 의미·일관성·분리 자료 검증과 최종 판정도 남아 있다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리 우선순위 유지.
