# M1 재개 안내9.1 — 첫20개 유효, D10 한 필드 확인 대기

**관측 당시 고정156개 중 첫20개가 valid였으며 완료 위치 호출90회, D11 후보 진행 중이었다. M1은 미완료다.**

[이전 안내9.0](START-HERE-v90.md)의 실행·종료 절차와 [AC 상태1.9](m1-remaining-acceptance-v19.md)를 유지한다. 최신 실제 상태는 `m1-completion-continuation-v08/read-actual-progress-v02.py`로 읽는다. native command session63497이 이미 실행 중이므로 prepare·execute·freeze와 일회성 관측 스크립트를 다시 실행하지 않는다.

추가된 핵심은 [D10 scope 대조](m1-completion-continuation-v08/d10-scope-watch-v01.md)다. 새 후보 출력의 unclear가 고정 기대 supported와 다르다. 원문과 실제 전달 규칙에는 맞는다는 권고를 **WBC03-D10-SCOPE-U01**로 사용자에게 전달했으며, 이 문서 작성 당시 답변 대기다. [대기 목록](m1-completion-continuation-v08/pending-meaning-reviews-v01.md)을 읽고 이후 답변이 있으면 별도 한정 확인 기록을 찾아 이어간다. D02의 과거 한 필드 승인을 대신 적용하지 않는다. 답변 대기 중에도 독립적인 고정 평가를 계속하며 실행 중 기대값은 바꾸지 않는다.

D10의 양쪽 대화는 추가 질문 없이 on_hold였고 검토할 업무를 정하면 재개하도록 했다. 보고서가 없는 정상 보류를 보고서 오류나 수정 필요0인 보고서로 집계하지 않는다. 후보의 scope 불일치는 valid라는 실행 상태와 별도로 남아 있다. D04 관련성과 D09 진행 판단 차이도 아직 원문·반복 대조 과제다.

GitHub 최신 확인 커밋은89df0d9d2f3f2b76e807e122f30deac448540099이다. [공개 확인](m1-completion-continuation-v08/prefix18-publication-v01.md)에13개 파일 대조를 남겼다. 공개한 결과는 첫18개 관측까지다. 이 안내·D10 자료·사용자 확인 요청·대기 목록은 이 커밋 이후 만든 로컬 기록이므로 해당 커밋에 포함됐다고 표시하지 않는다.

종료 후 `fixed156-v01/execute/exit.json`·실제 driver summary·최종156개와 호출 수·첫 중단 후 not_run·고정1,074개 파일 보존을 대조한다. `analyze-terminal-v01.py`는 아직 실행하지 않았다. record_only·자동 재시도0·임의 전체 시간 제한 없음과 원본·실패 보존을 유지한다. 과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
