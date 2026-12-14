# 보조 프로세스 적용본 재개 안내 0.1

**M1 미완료 · N05-P3 · 첫 구현·P1 완료 · P2/P3/P4 not_run.**

현재 결과는 [결과·남은 작업](results-and-remaining-aux-process-v01.md), 정의는 [적용 규약](implementation-contract-aux-process-v01.md), 집계는 [최종 요약 0.2](aux-process-evidence-v02.json)를 읽는다. [원래 최소 재현 계획](../../ai-review-planning/n05-aux-process-protocol-v01/minimal-reproduction-plan-v01.md)은 변경하지 않았다.

1. 최종 적용본은 `p1-run-06`의 소스와 일치한다. 정적 변형 36/36·보강 검사 20/20·최종 진입점 차단 2/2이며 실제 자식 재현·모델 호출은 0이다.
2. `records/aux-v01`에 실행별 입력·원시 사건·수집 결과·실패·소스 사본을 보존했다. `p1-run-01` 실패와 `p1-run-04/05/07/08` 차단을 성공으로 덮어쓰지 않는다. 중간 요약 0.1은 당시 결과다.
3. 현재 P1의 파일·지문 목록은 로컬 `records/aux-v01/static-request-v02.json`이다. 기존 실행 ID는 사용하지 않는다. 공개 사본만으로 이 실행을 재현할 수 있는 상태가 아님을 [공개 범위](PUBLIC-SOURCE-NOTES-aux-process-v01.md)에서 확인한다.
4. 다음 권고는 별도 버전에서 P2 실행기·R01–R08 자료·기대표·전체 의존 지문·실행 인자·소유 Job·진단 보호 정책을 연결하고 환경·실행 조건을 사전검사하는 것이다. 실제 8종은 그 준비와 고정 실행 조건을 갖춘 뒤 실행한다.
5. P3의 과거 71/71과 P4의 과거 93개(92통과·1취소)는 이번 결과가 아니다. 전체 증명·원래 50건의 해결·실제 의미·반복 일관성을 아직 통과로 처리하지 않는다.

항상 **R3-B `undetermined` · DEC01–DEC03만 승인 · 승인 확대 false · 사용자 최종 의미 확인 `not_run`**을 유지한다. 이번 작업의 권한을 실제 모델 평가나 전체 정식 실행의 승인으로 확대하지 않는다.
