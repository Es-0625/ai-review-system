# M1 재개 안내8.7 — 새 고정156개 실행 진행 중

**M1 미완료. D02 한 필드 확인 및 기대·설명 정렬의 새 로컬42개/명세/품질 검토를 마쳤고, 실제 준비 검사도 통과했다. 환경·전송 검사와 통과 시 전체 평가를 잇는 명령을1회 시작했다. 최종 완료 결과는 아직 없다.**

[이전8.6](START-HERE-v86.md), [로컬 결과](m1-completion-continuation-v08/d02-alignment-local-result-v02.md), [AC01–AC08 현황](m1-remaining-acceptance-v17.md)을 따른다.

현재 적용본은 `wholeflow-d02-expectation-alignment-v02`, 입력 계약v04, prepare/execute-baseline-contract-wholeflow-v03, 실제 폴더 `wholeflow-baseline-contract-actual-v03`다. result SHA-256은 cb3e9943df97fe48362cbe8f52041787a93c9ffe311d39212c997e396c20805b다. 첫 적용본·40개 통과·설명 불일치 재현, 최종42개 통과와 검토 중 수정한 운영 코드 문제를 모두 구분해 보존한다.

root는 `m1-completion-continuation-v08/fixed156-v01/freeze.json`에1,074개 파일과26종/156개 순서·명령을 실제 준비 전에 고정했다. verify와 prepare 단계가 모두 exit0이고 prepare stdout은 prepared/preflight passed/actual_model_calls0이다. execute 단계는 `run-fixed-stage-v01.py execute`로1회 호출했다.

이 안내 작성 시 native command session63497을 실행 중으로 받았다. 같은 명령을 다시 호출하지 않는다. 먼저 해당 세션의 완료 출력을 수집하거나 `fixed156-v01/execute/exit.json`과 실제 폴더의 driver-summary.json·progress를 읽는다. 세션이 살아 있는 동안은 현재 진행 상태를 알려주며 기다린다. 재부팅 등으로 종료 상태가 모호하면 원기록을 검사하고 미확인으로 남긴다. 세션 ID가 있거나 폴더가 존재한다는 이유만으로 완료로 세지 않는다.

`fixed156-v01/execute/stdout.txt`는 단계 진행, 실제 폴더의 실행 기록은 각 위치의 관측을 남긴다. 환경·전송 통과 후에만 평가한다. record_only·임의 전체 시간 제한 없음·자동 재시도0·첫 invalid/unavailable/제어/보존 실패 뒤 나머지 not_run을 유지한다. 진행 중 코드·입력·기대·고정 증명을 수정하지 않는다.

과거 policy05 원실험17유효·1무효·138미실행·85호출은 종료된 실패이며 새 시험에 합치지 않는다. baseline-contract actual-v01/v02는 준비·실행하지 않았다. 새 actual-v03의 관측 수와 최종 결과는 현재 기록으로 따로 계산해야 한다.

이 안내 작성 시 GitHub의 마지막 확인 커밋은 a11c922ecd0d017990da3f06aea19299bc33c69e로 D02 한정 확인까지만 반영했다. 후속 코드·검토·결과의 공개 확인서는 따로 확인한다. 원시 전송·인증·시험 로그·개인 경로는 공개하지 않는다.

WHOLE05-D02-U01은 과거 지정 D02 T001 scope 한 필드에만 해당한다. P02는 기존 입력 동등성 확인을 같은 원입력에 연결하며 출력 승인이 아니다. 모든 이전 한정 확인·옛 기대와 불일치·D11 R3-B undetermined·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다.
