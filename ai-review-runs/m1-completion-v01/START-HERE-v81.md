# M1 재개 안내8.1 — 전체 평가 중단 및 계약 연결 보완

**M1 미완료. 정책0.5 전체 실제 비교가 유효 17개·무효 1개·미실행 138개, 실제 호출 85회·자동 재시도 0회로 종료됐다. 현재 이 실험을 실행 중으로 표시하거나 다시 호출하지 않는다.**

[이전8.0](START-HERE-v80.md)은 실행 중 스냅샷으로 보존한다. 현재 기준은 [종료 결과](m1-completion-continuation-v06/wholeflow-terminal-summary-v01.md), [실패 원인](m1-completion-continuation-v06/wholeflow-terminal-failure-v01.md), [집계 재계산](m1-completion-continuation-v06/terminal-analysis-v01.json), [AC01–AC08](m1-remaining-acceptance-v15.md)이다.

native session 49342는 종료 코드 1을 실제 수집했다. D09-R1-baseline의 전송은 completed였고 세 관계 검사에서 invalid가 됐다. 그 의미 검사와 뒤 138개 호출은 실행하지 않았다. driver-summary의 unavailable은 전체 완료 검사 실패이며 슬롯 전송 unavailable은 0이다. 17/156은 이번 평가의 유효 대화 수이고 M1 전체 완료율이 아니다.

원실험은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`에 있다. 원입력·출력·검사·기대·실패·미실행 기록을 변경하지 않는다. `execute-policy05-wholeflow-v01.mjs`를 다시 실행하거나 기존 폴더를 이어 쓰지 않는다. 이전 상태 읽기 도구가 다음 계획 위치를 보여 주더라도 새 실행 지시로 해석하지 않는다.

현재 작업은 [연속 진행0.7 계획](m1-completion-continuation-v07/plan.md)이다. 별도 폴더에서 원오류의 로컬 재현, 기준선 생성 지침과 검사기의 관계 규칙 연결, 정상·오류 및 실행 adapter 검사, 별도 명세→품질 검토를 한다. 이 단계의 검사에는 실제 모델 호출을 사용하지 않는다. 이후 새 전체 연결·사전검사·고정 계획을 만든다. 기존 유효 17개를 새 조건의 성공 결과로 합치지 않는다.

사용자에게 보낸 [WHOLE05-D02-U01](m1-completion-continuation-v07/d02-scope-user-review-v01.md)은 첫 D02 후보의 scope=unclear 한 필드 확인이다. 아직 응답 전이며 원래 expected=supported와 불일치는 그대로 보존한다. 이 질문과 무관한 기준선 지침 보완을 계속할 수 있다. D04 관련성 대조, 새 D03 기준선·D07 후보의 선택적 미확정도 남는다.

작성 시점 검증된 공개 기록은 [201e1493](https://github.com/Es-0625/ai-review-system/commit/201e14939bb0d868e0724fddd1041119104bd9d0)으로 첫 14개 관측까지다. 종료 결과와 이 문서는 다음 공개 묶음에서 별도로 검증한다. 원시 전송·인증 로그·중복 실행 사본·개인 경로는 공개하지 않는다.

POL05-R1-U01의 한정 확인·U03 원기록·과거 24/27 및 불일치 3·D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
