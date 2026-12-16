# M1 재개 안내7.7 — 고정 전체 평가4/156 유효, D03 진행

**M1 미완료. 실제 고정156개 비교가 계속되며, 이 문서 시점에 D01·D02의 첫 후보/기준선4개가 모두 valid다. D03-R1-candidate를 진행 중이다.**

[이전7.6](START-HERE-v76.md)·원본·실패를 보존한다. [C6 계획](m1-completion-continuation-v06/plan.md)과 [전체 연결 계획](m1-completion-continuation-v06/wholeflow-integration-plan-v01.md)의 범위를 유지한다. POL05-R1-U01은 정책0.5 한 proposal 필드 확인 완료이며 재질문하지 않는다. 과거24/27·불일치3·U03 미확정 원기록은 별도 보존했다.

**실행 중 native session ID는49342다.** 실제 실행 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다. 이미 prepare가 정상 종료0,환경·전송 사전검사가 passed이고 execute를 한 번 실행했다. 동일 명령을 다시 실행하거나 실제 폴더를 삭제하지 않는다. 조정 세션의 다른 실행 중 명령이나 활성 구현/검토 에이전트는 없다.

현재 상태를 읽는 명령은 다음과 같다. 이 명령은 생성·재시도·수정 없이 기존 기록만 읽는다.

```powershell
python -B -X utf8 "ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/poll-wholeflow-v01.py"
```

`execution/records/*-progress.json`과 `driver-summary.json`의 현재 내용을 우선한다. 이 안내 시점의 값은 completed_positions4,valid4,invalid0,unavailable0,stop_reason=null,terminal=null이다. 순서는 case마다 같은 arm부터 시작하지 않는다. 저장된 계획의 다음 위치를 읽으며 이름 정렬로 진행 대상을 추정하지 않는다.

[D01 첫 비교쌍](m1-completion-continuation-v06/first-d01-pair-observation-v01.md)은 후보4·기준선2회 호출로 완료됐다. [D02 첫 비교쌍](m1-completion-continuation-v06/first-d02-pair-observation-v01.md)은 후보16·기준선14회 호출이며 네 단계 질문 뒤 보고서로 전환했다. 후보 C03은 답변 전4턴 not_met,내용 기준 답변 뒤 met였다. 완료된4대화의 호출 합계36은 이후 진행 중 대화를 포함한 최종 총량이 아니다. 두 사례의 공통 N05 기준은 각각 모두 aligned,미래 비교3필드는 모두 not_applicable이며 원문·원출력·AI 이유를 조정 세션이 읽은 범위는 각 관측 문서에 명시했다. 새로운 사용자 의미 확인 질문은 현재 없다.

기존 로컬55/11/3/19·명세/품질·조정 세션 재확인은 통과했고 재실행하지 않는다. 실제 폴더 부재를 요구하는 준비 전 verify-readonly.py를 현재 상태에 다시 실행하지 않는다. F01 행의 읽기 전용 추출에서 status 대신 ai_result를 써야 하는 점을 확인한 [진단 기록](m1-completion-continuation-v06/reading-diagnostic-f01-row-v01.json)이 있다. 제품 실패나 모델 재시도가 아니다.

기존26종·두 방식·각3회·156순서를 끝까지 유지한다. 첫 무효/확인불가/자료변경/제어 차단이면 뒤 위치는 미실행으로 보존한다. record_only·자동재시도0·임의 시간 상한 없음이다. 진행 수는 실제 완료 수/156으로 표시하되 로컬 검사 수나 이 비율을 M1 전체 완료율로 바꾸지 않는다. source/role/원출력·전송 원시 기록을 사후 보정하지 않는다.

GitHub 최근 검증 커밋은 [90e7ae2e](https://github.com/Es-0625/ai-review-system/commit/90e7ae2e1644362b969c9c8d2f8c67148fb5ddc1)이고92개 공개 파일을 대조했다. 첫 D01/D02 관측·진단·이 재개 안내는 그 뒤 만든 로컬 문서다. 다음 실제 결과 보고와 함께 원시 로그·인증 정보·중복 사본·개인 경로를 제외한 승인된 범위로 공개한다.

전체 결과의 R01–R03·AC08 원인별 중요 수정 항목·필요한 의미 확인,개발 뒤 후보/기준 동결과 분리 자료,AC01–AC08 최종 대조는 아직이다. 평가 원출력의 의미가 명확하면 불필요한 사용자 재질문을 만들지 않는다. 실제 필요한 질문만 원문·원출력·이유·한정 범위로 묶는다. D11 R3-B undetermined,전체 user_final not_run,approval_expanded false,M1_complete false를 유지한다.
