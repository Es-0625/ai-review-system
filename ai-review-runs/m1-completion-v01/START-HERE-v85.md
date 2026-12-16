# M1 재개 안내8.5 — D02 확인 완료, 다음 검사 기준 정렬

**M1 미완료. WHOLE05-D02-U01의 지정 원출력 scope=unclear 한 필드를 사용자가 확인했다. 같은 확인을 다시 묻지 않는다.**

[이전8.4](START-HERE-v84.md)의 D02 대기는 해소됐다. [확인 결과](m1-completion-continuation-v08/d02-confirmation-result-v01.md), [정확한 기록](whole05-d02-confirmation-v01/confirmation.json), [다음 작업 계획](m1-completion-continuation-v08/plan.md)을 따른다.

이번 확인은 old wholeflow-policy05-actual-v01 D02-R1-candidate 최초 T001 `/scope/status` 한 필드다. 기대 supported·실제 unclear 불일치와17유효·1무효·138미실행·85호출의 실패 원실험은 보존한다. 다른 출력·P02·R3-B·M1 승인으로 확대하지 않는다.

새 검사 기준과 최소 실행 연결의 구현·검토를 진행 중이다. 준비 대상은 wholeflow-input-contract-v03 및 prepare/execute-baseline-contract-wholeflow-v02, 새 실제 실행 대상은 wholeflow-baseline-contract-actual-v02다. 이 안내 작성 시 구현 완료·로컬 통과·새 실제 준비/실행을 주장하지 않는다. 구현 결과가 없으면 해당 파일의 존재만으로 다음 실제 실행을 시작하지 않는다.

원래 baseline-contract 실제 실행v01은 한 번도 준비하지 않았다. old policy05 실제 실행은 종료된 실패다. 어느 쪽의 예전 명령을 임의로 재호출하지 않는다. 새 계획·증명·명세/품질 검토를 확인한 뒤 해당 새 진입점을 사용한다. 자동 재시도0, record_only, 첫 실패 뒤 not_run을 유지한다.

현재 public main은 aa8bb608b57bc2bd25240e7a532457279a6d9611이다. 이 안내와 새 확인 기록은 아직 공개 전 로컬 기록이다. 공개 후 확인서를 별도로 남긴다.

과거 모든 한정 확인, U03, POL05-R1-U01, D11 R3-B undetermined, D04 관련성 대조 및 새 출력의 별도 미확정, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 최종 기준은 [AC01–AC08](m1-remaining-acceptance-v16.md)과 [판정 방법](m1-final-adjudication-checklist-v01.md)이다.
