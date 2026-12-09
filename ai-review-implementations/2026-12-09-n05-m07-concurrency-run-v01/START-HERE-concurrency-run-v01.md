**M1 → N05-P3 · 고정 비교 4/4 완료 · 172/172 통과 · 1차 목표 미완료.**

# 고정 실제 비교 결과와 이어가기

기준일: 2026-12-09, Asia/Seoul.

이 폴더는 이전 로컬 검증 완료본을 보존한 새 실행 사본이다. 사용자가 “권고대로 실행”으로 승인한 범위는 실제 비교 경로 연결·사전검사와 고정 A1→B1→B2→A2 비교다.

1. [결과와 남은 작업](results-and-remaining-concurrency-run-v01.md)에서 네 회차의 통과·관측 유효성과 해석 한계를 확인한다.
2. [완료 대조표](execution-connection-result-v01.md), [완료 색인](../../PUBLICATION.md#omitted-evidence), [독립 결과 재대조](../../PUBLICATION.md#omitted-evidence)를 읽는다.
3. 필요할 때 [실행 원본](../../PUBLICATION.md#omitted-evidence), [실행 허용 기록](../../PUBLICATION.md#omitted-evidence), [원본 해시 목록](../../PUBLICATION.md#omitted-evidence), [새 입력 명세](../../PUBLICATION.md#omitted-evidence), [실행 후 보존 대조](../../PUBLICATION.md#omitted-evidence)를 확인한다.

입력 준비·연결·로컬 검증·독립 사양/품질 검토·사전검사·고정 ABBA 실행·결과 재대조를 완료했다. 순차 두 회차는 주변 파일 겹침 0개, 동시 두 회차는 관심 구간 각각을 주변 파일 3개가 완전히 포함했다. 고유 검사 43개 × 4회 = 172/172 통과이며 파일 16개·상위 프로세스 4개가 모두 정상 종료했다.

일회 예약은 이미 소비됐고 실행은 종료됐다. `actual-cli.mjs run`이나 래퍼의 `run`을 다시 호출하지 않는다. 새 폴더나 실행 ID로 같은 비교를 반복하지 않는다. 검토 당시 [실행 연결 계획](execution-connection-plan-v01.md)의 미체크 표시는 당시 바이트 보존본이며 최신 진행 상태는 완료 대조표를 따른다.

다음 권고는 최초 95파일 실패와 이번 4파일 성공의 실행 조건·관측 공백을 비교해 다음 가설 하나와 고정 관측 범위를 정하는 기획이다. 이번 네 번의 미재현으로 최초 오류의 원인이 해결됐다고 판정하지 않는다. 실제 모델 재평가와 전체 95파일 실행은 하지 않았다.

R3-B 미확정·`preparation_only`, 제한된 승인 범위, 실물 동일성 미확인·비차단, 외부 정답표 12개 의존을 유지한다. 이 비교는 실제 모델 의미 평가나 1차 목표 전체 완료를 뜻하지 않는다.
