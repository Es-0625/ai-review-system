# 저장 결과 감사 — 실제 1회

감사 원본 [post-run-audit-01.json](../../PUBLICATION.md#omitted-evidence)은 21,668개 검사, 실패0건이다. 실제 검색이나 서비스를 다시 실행하지 않았다. 이 통과는 저장된 수치·경로·주석 비교 계산의 검증이며, 질문과 원문을 모두 올바르게 이해했다는 판정이 아니다.

기존 핵심 판정 함수19개의 구문 트리를 유지한 감사 도구를 새 입력 열람 전 준비했다. 준비 시험61개와 기준828개를 통과했고, 실제 비교 후 코드·입력·원출력 고정 및 모든 작성자 쓰기 중단을 확인한 다음 --execute --released --attempt 1을 한 번 실행했다.

감사 전후 저장 파일 2,632개의 스냅샷이 같았다. 기존 원본24,402개·보호 코드77개·입력62개·원출력1,372개의 경로·크기·해시를 확인했다. 실제 요청432개/응답432개/검색216개, 질문72개, 문서36개를 재구성했다.

최종 시험은 [full-tests-04](../../PUBLICATION.md#omitted-evidence)의853/853이고 선택본은 [new-tests-final-04](../../PUBLICATION.md#omitted-evidence)의 바이트 복사다. 서비스 시험은 [regression-05](../../PUBLICATION.md#omitted-evidence)의61/61이다. 정확한 명세 검토 경로·SHA-256을 명시 참조하며 하위 폴더 탐색과 첫 QA의 명시/누락 reviewed_tasks 처리 규칙을 유지했다.

최종 감사 참조는 원보고서에 기록된 preparation_path와 preparation_sha256을 따라 준비본을 찾는다. 파일명을 특정 회차로 하드코딩하지 않는다. 최종 시험의 추가 의존성은 [전후 일치와 복사본](../../PUBLICATION.md#omitted-evidence)으로 연결했고, 기준828개 실행의 도구와 로그는 [기준 실행 출처](../../PUBLICATION.md#omitted-evidence)에 별도로 보존했다.

독립성의 범위: 서비스·검색·공식 점수/의미 집계 함수를 재호출하지 않고 별도 감사 구현으로 저장 자료를 재계산했다. 다만 근거 주석·질문 정답의 의미 진실과 에이전트의 기록 밖 열람까지 수학적으로 보증하지 않는다. 새 의미 오류·누락은 [사후 의미 검토](reports/post-evaluation-semantic-review.md)와 [최종 결과](README.md)에 별도로 기록했다.

- [감사 준비](../../PUBLICATION.md#omitted-evidence)
- [감사 도구 이관](../../PUBLICATION.md#omitted-evidence)
- [원래 판정과 실행 아티팩트 참조](../../PUBLICATION.md#omitted-evidence)
- [실제 감사 Markdown](reports/post-run-audit-01.md)
- [최종 전달 검증](../../PUBLICATION.md#omitted-evidence)
