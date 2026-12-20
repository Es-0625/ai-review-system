# M1 재개 안내 11.0 — 새 경로 실제 평가 진행 중

**이 기록 시점에 새 실제 평가가 진행 중이며 초기1/156건을 관측했다. 종료 결과가 아니다. M1 미완료다.**

[초기 실행 확인](m1-completion-continuation-v13/RUNNING-v01.md) · [시험 계획](m1-completion-continuation-v13/PLAN.md) · [초기 관측 JSON](m1-completion-continuation-v13/running-checkpoint-v01.json)

`wholeflow-independent-actual-v01`을 새로 준비했고 환경·전송 사전검사 통과 후 고정156 순서를 실제 평가하고 있다. 첫 D01 R1 후보는 valid·AI 잠정 적합, 호출4회였다. 사용자 의미 승인이나 전체 품질 통과는 아니다. 최신 진행 상태는 다음 읽기 전용 명령으로 확인한다.

```powershell
node ai-review-runs/m1-completion-v01/m1-completion-continuation-v13/monitor-independent-fixed156-v01.mjs
```

이미 생성한 실행 폴더에서 prepare/execute를 다시 호출하지 않는다. 실행이 중간 종료됐다면 그 흔적을 보존하고 원인을 먼저 확인한다. 같은 실패 역할 재시도, 과거 시험 이어 붙이기, 자동 모델 변경은 하지 않는다. 원본2,502개와 실패 근거는 고정 목록으로 보존한다.

[이전 연결 안내](START-HERE-v109.md)의64/64는 로컬 검사 결과다. 이번에는 별도 사용자 요청에 따라 실제 실행을 시작했다. R3-B 미확정, user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다. 실제 최종 결과와 남은 AC 기준은 종료 후 따로 정리한다.
