# M1 재개 안내9.0 — D09 중단 지점 통과, 전체 실행 계속

**M1 미완료. 관측 당시 D01–D09 첫 반복의 후보·기준선18개가 모두 유효했고 D10 기준선이 시작됐다. 이18개 호출 합계86은 전체 실행의 최종 사용량이 아니다.**

[첫9종 결과](m1-completion-continuation-v08/first-nine-cases-v01.md), [근거](m1-completion-continuation-v08/d07-d09-first-pairs-evidence-v01.json), [AC01–AC08 상태1.9](m1-remaining-acceptance-v19.md)를 읽는다. [이전 안내8.9](START-HERE-v89.md)와 원본·실패·한정 승인 기록을 보존한다.

현재 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03`이다. native command session63497이 이미 시작한 평가를 수행한다. prepare·execute·freeze 및 이미 완료한 일회성 관측 스크립트를 다시 실행하지 않는다. 최신 상태는 `m1-completion-continuation-v08/read-actual-progress-v02.py`로 읽는다. 새 관측 스크립트의 실행은 모델 재평가가 아니다.

이번 D09 기준선은 이전 B04·B05·B06 구조 오류 없이 valid로 완료됐다. 과거85호출의 실패 시험은 그대로 종료 상태다. 현재18개와 이전17개 성공을 합치지 않는다. D04의 관련성 판정 차이, D09의 proceed_to_validation 대 needs_evidence 차이는 원문·실제 첫 행동·반복 결과와 함께 대조할 과제로 남는다. AI가 모두 aligned로 판정했다는 이유만으로 의미 문제까지 해결됐다고 표시하지 않는다.

명령 종료 전에는 전체 성공을 판단하지 않는다. 실제 `driver-summary.json`과 `fixed156-v01/execute/exit.json`이 생기면 종료 코드·156개 위치·호출 수·첫 중단 이후 not_run·고정1,074개 파일 보존을 대조한다. 별도 `analyze-terminal-v01.py`는 구문 검사만 했으며 아직 실행하지 않았다. 종료 뒤 한 번만 사용하고, 보고서가 없으면 실제 실패를 별도로 진단한다.

GitHub 마지막 확인 커밋은12ec3afeb31605f59f56a82b1369004faca6402d이다. [공개 확인](m1-completion-continuation-v08/prefix12-publication-v01.md)에14개 파일 대조를 남겼다. 그 커밋은 첫12개 관측까지이며 이 안내와 첫18개 관측은 아직 포함하지 않는다. 이후 공개 확인 기록을 별도로 남긴다.

record_only·자동 재시도0·임의 전체 시간 제한 없음·첫 invalid/unavailable/현재 제어/보존 실패 뒤 not_run을 유지한다. WHOLE05-D02-U01은 과거 지정 D02 원출력의 scope 한 필드에만 적용한다. R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
