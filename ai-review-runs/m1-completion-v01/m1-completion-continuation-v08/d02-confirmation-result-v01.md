# D02 범위 판단 한 필드 — 확인 결과와 적용 범위

**WHOLE05-D02-U01은 사용자 확인 완료다. 기존 D02 최초 후보의 scope=unclear 한 필드가 적절하다는 확인이며 M1은 아직 미완료다.**

| 구분 | 현재 처리 |
|---|---|
| 확인한 원출력 | wholeflow-policy05-actual-v01 / D02-R1-candidate / T001 / `/scope/status` |
| 확인 값 | unclear |
| 사용자 답변 | “이 원출력의 scope=unclear 한 필드만 확인 (권고)” |
| 근거 | 업무를 아직 정하지 않은 원문과 구체적 대상·행위를 모르면 unclear로 두는 F01-RULES-0.7 |
| 원출력 SHA-256 | a4bde2e211b41abbd2525903ecd2eb0462b223bd3c4c799dd420e67911fe227e |
| 과거 판정 | 기대 supported·실제 unclear의 불일치 그대로 보존. 원실험을 통과로 재판정하지 않음 |
| 확인하지 않은 범위 | 다른 필드·다른 턴·P02 및 새 출력·전체 보고서·D11 R3-B·M1 |

[정확한 확인 기록](../whole05-d02-confirmation-v01/confirmation.json)과 [지정11개 파일 보존 검사](../whole05-d02-confirmation-v01/preservation.json)를 남겼다. 원실험의17유효·1무효·138미실행·85호출은 변하지 않았다. 확인 기록 작성 중 모델 호출은0이다. 과거 [확인 대기 문서](../m1-completion-continuation-v07/d02-scope-user-review-v01.md)는 당시 상태로 남긴다.

다음 시험의 기대값 정렬은 [새 계획](plan.md)에서 별도로 진행한다. D02 및 같은 조건의 P02의 최초 검사 기대를 현행 일반 규칙과 맞추되, 원입력·답변·후속 턴 기대·일정을 바꾸지 않는다. P02는 기존 입력 표현의 동등성 확인을 잇는 것이며 새 모델 출력의 의미를 승인하는 것이 아니다.

다음 실제 실행이 통과했다는 뜻은 아니다. 로컬 검사·별도 검토·실행 전 동결·환경 및 전송 검사 뒤 새156개 평가를 진행한다. 기존17개를 새 반복에 합치지 않는다. R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다.
