# 새 관측 시험 시작과 첫 완료 기록

**M1 미완료. 새 고정156개 비교의 verify·prepare와 환경·전송 사전검사를 통과했고 실제 평가를 진행 중이다.** [첫 완료 시점 스냅샷](observation-actual-start-checkpoint-v01.json)은 첫 D01 후보 한 건의 관측 valid·품질 provisionally_aligned를 기록한다. 이후 진행 상황이나 최종 결과로 오인하지 않는다. 사용자 최종 의미 확인은 별도다.

[고정 계획](observation-fixed156-plan-v01.md)과 [검토 결과](observation-entrypoint-local-result-v01.md)를 사용한다. 원본·실패·한정 승인과 R3-B 미확정을 유지한다. 실제 시험 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01`, 명령·stdout/stderr/exit 기록은 `observation-fixed156-v01`이다. 공개된 검토 코드·계획은 [6a6b97b](https://github.com/Es-0625/ai-review-system/commit/6a6b97bda6d9cecfb889b331909644aff01d5e54)에 있다. 이 시작 메모는 그 커밋 뒤에 작성했다.

재개 시에는 먼저 `driver-summary.json`과 capture의 `execute/exit.json` 존재 및 실제 진행 기록을 읽어 실행 중·종료·관측 불가를 구분한다. `monitor-observation-fixed156-v01.mjs`는 읽기 전용 진행 스냅샷이며 완료 증명은 아니다. 실행 중인 프로세스를 중복으로 띄우거나 prepare/execute를 같은 폴더에서 다시 실행하지 않는다. 실행이 사라졌지만 종료 증거가 없으면 성공으로 추정하지 않고 원시 기록을 보존한다. 실패 후 성공할 때까지 재호출하거나 CLOSED 시험을 연결하지 않는다.

평가가 끝나면 실제 원문·질문/답변·변경 조건·최종 출력·검사·보고서를 연결하고 R01 반복·R02 동등 표현·R03 조건 변화·후보/기준선 품질을 분리해 대조한다. 기존 제어18항목과 오류 경계는 원 버전·범위에 한정한 근거로 현재 연결을 검토하며 전부 새 모델로 재현할 요구로 바꾸지 않는다. 개발 비교 뒤 후보·기준을 고정한 분리 새 자료, 필요한 한정 의미 확인과 AC01–AC08 최종 판단이 남는다.

비용 record_only, 자동 재시도0, 전체 실행 임의 시간 제한 없음. 관측 완료와 품질 통과를 구분한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
