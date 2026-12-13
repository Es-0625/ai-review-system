# 재개 안내 — 보조 프로세스 규약 0.1

**M1 미완료 · N05-P3 · 계획 작성 완료 · 제품 적용·제품 검사·모델 실행0회.**

[작성 결과](planning-result-and-next-v01.md), [규약](aux-process-protocol-v01.md), [재현 계획](minimal-reproduction-plan-v01.md), [사례 명세](reproduction-cases-v01.json), [문서 검사](plan-check-v01.json)를 먼저 읽는다. 이 폴더는 계획이며 실행 가능한 새 제품 적용본이 아니다.

다음은 `n05-observer-connection-v01/candidate`를 별도 폴더로 보존 복사하고, 부모 기록기·두 appserver 연결·수집 검증·검사 측 기대표를 구현하는 작업이다. 자료 검사16종/36변형과 실행 준비 차단까지만 첫 구현 범위로 진행한다. 실제 자식 프로세스8종·기존 경계3파일·관련 경로5파일의 실행은 후속 범위다.

선정 기준 소스는 [지문](source-snapshot-v01.json)에 있다. 실행 전에 적용본·새 파일·기대표·입력·인자·환경 지문을 별도로 고정해야 한다. `execution_ready=false`, `execution_argv=null`을 임의로 채우지 않는다. 필수 검사 파일이 없으면 즉시 차단하고 전체 자동 탐색으로 대체하지 않는다.

이전 원본·실패·분석과 이번 계획을 덮어쓰지 않는다. R3-B 미확정·DEC01–DEC03 제한 승인·사용자 최종 의미 확인not_run·M1 미완료를 유지한다. 보조 역할을 일반 Node·검사 호스트·Worker·실제 모델 경로로 확대하지 않는다. 공식 전체 실행과 의미/반복 일관성 검증은 아직 남아 있다.
