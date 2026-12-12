# 계측 단계 재개 안내

**2026-12-12 Asia/Seoul · M1 미완료 · N05-P3 · 계측 결과 저장 완료.**

먼저 [결과·남은 작업](results-and-remaining-phase-v01.md)을 읽고 [다음 최소 범위](next-scope-and-resume-phase-v01.md)를 따른다. 같은 폴더의 이전 버전 문서는 복사해 보존한 당시 기록이며 최신 상태를 대신하지 않는다.

- 별도 적용본: 의미0.8·other0.5 원본에 진단용 관찰만 추가했다. 원본은 상위 폴더의2026-12-12-n05-id-v01이다.
- 완료: 관찰 검사17/17, 문법17/17, 고정10개1회 결과 수집, 산술·연결157/157, 선택 원본5844개 변경0.
- 실제 진단 결과: 통과3·실패0·시간 초과 취소7. 전체119파일 검사와 실제 모델·환경/전송은 이번에 실행하지 않았다.
- raw.tap/raw.spec.txt/raw.stderr.txt와 trace는 records/phase-v01/fixed-run-v01에 보존한다. 원본을 사후 고치거나 같은 고정 폴더로 재호출하지 않는다.
- 집계: [수치 요약](phase-evidence-summary-v01.json), [단계 대조](records/phase-v01/phase-comparison.md), [취소 후 생성 관찰](records/phase-v01/cancellation-observations.json).
- R3-B 미래 제안undetermined·비교 의도recognized·preparation_only, 동일성open·비차단·no_merge_no_delete 유지. DEC01–03 이외 승인 확대 없음. 사용자 최종 의미 판정not_run.

다음은 별도 복사본에서 이미 취소된 호출의 Worker 생성 차단과 대표 근거 재검사의 하위 비용 확인이다. 현재 계측 코드를 제품 수용본이나 전체 검사 통과 증명으로 사용하지 않는다. 새 구현에서 파일 지문이 바뀌면 과거 로컬 증명을 재사용하지 않는다.

GitHub에는 선별 코드·계획·결과만 공개한다. 원시 trace·중첩 사본·개인 경로·비공개 기대표는 로컬에 남긴다. [공개 소스 안내](PUBLIC-SOURCE-NOTES-phase-v01.md)를 함께 읽는다.
