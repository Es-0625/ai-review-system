# P2 실제 재현 준비 재개 안내 0.1

**M1 미완료 · N05-P3 · 8/8종 준비, 실제 실행 0/8.**

[결과·남은 작업](results-and-remaining-aux-p2-v01.md) → [실행 준비 규약](p2-execution-preparation-v01.md) → [집계](p2-preparation-evidence-v01.json)를 읽는다. 현재 코드의 지문은 [소스 목록](source-snapshot-aux-p2-v01.json)에 있다.

현재 고정본은 로컬 `p2-plan-v02.json`, 지문은 `b686e59b94205280e4eda08dcc62ebd321a9e58bed7eb0ae1a5466a155373f2d`다. `p2-plan-lock-v02.json`과 일치한다. v01과 그 결과는 이력이며 현재 코드의 실행 계획으로 사용하지 않는다.

- 최종 로컬 35/35, 진입점 4/4, 빈 Job·읽기 전용 파일·Node 기록기 확인을 마쳤다.
- 모의 순차 실행은 실제 실행이 아니다. 실제 결과 폴더 `records/p2-v01/process-run-01`은 아직 없다.
- 현재 `p2-authorization-v02.json`은 준비 범위만 반영해 approved false다. 모의 승인 파일은 실제 실행에 사용할 수 없고 진입점에서도 차단됐다.
- 다음 실제 실행을 진행할 때는 사용자 요청이 승인한 R01–R08 각 1회 범위를 **현재 계획 지문에 연결한 별도 실행 승인 자료**로 남긴다. 준비용 파일·가상 승인·이전 의미 승인을 재사용하지 않는다.
- 고정 계획·509파일·runtime·정책·환경을 다시 확인한 후 같은 계획의 `execution_argv_template`를 사용한다. 실행기는 출력 폴더 재사용과 자동 재시도를 허용하지 않는다. 실행 중단·실패와 not_run을 그대로 기록한다.
- P2 이후 P3·P4는 별도 단계다. 전체 검사·실제 모델 호출을 이번 준비의 연장으로 자동 실행하지 않는다.

**R3-B undetermined · DEC01–DEC03만 승인 · 사용자 최종 의미 확인 not_run · M1 미완료**를 유지한다. 공개 사본만으로 즉시 실행할 수 있는 패키지가 아님을 [공개 범위](PUBLIC-SOURCE-NOTES-aux-p2-v01.md)에서 확인한다.
