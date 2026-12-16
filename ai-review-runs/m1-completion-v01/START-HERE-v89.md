# M1 재개 안내8.9 — 첫12개 유효, 전체 실행 계속

**M1 미완료. 관측 당시 D01–D06 첫 후보·기준선12개가 유효 완료됐고 D07 후보가 시작됐다. 이12개 호출 합계는62이며 전체 실행의 최종 사용량은 아니다.**

[첫6종 관측](m1-completion-continuation-v08/first-six-cases-v01.md), [근거 JSON](m1-completion-continuation-v08/prefix12-evidence-v01.json), [D04 판정 차이](m1-completion-continuation-v08/d04-relatedness-watch-v01.md)를 읽는다. 이전 [안내8.8](START-HERE-v88.md)와 실패·승인·원출력 기록을 보존한다.

현재 실제 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03`이다. native command session63497이 이미 시작한 전체 평가를 수행한다. prepare·execute·freeze를 다시 실행하지 않는다. 최신 상태는 `m1-completion-continuation-v08/read-actual-progress-v02.py`로 읽는다. 이 새 읽기 도구는 유효·무효·미실행의 수를 분리하며, 평가 런타임이나 기존 도구 원본은 바꾸지 않았다.

실행 중에는 같은 세션의 출력을 수집한다. 실제 `driver-summary.json`과 `fixed156-v01/execute/exit.json`이 생긴 뒤 종료 코드·최종156개·호출·첫 중단 이후 not_run·고정1,074개 파일 보존을 대조한다. 별도 `analyze-terminal-v01.py`는 이 종료 뒤 사용할 집계 코드이며 아직 실행하지 않았다. 로컬 관측 도구의 실행과 실제 모델 평가를 혼동하지 않는다.

D04의 미래 비교 세 필드는 두 비교군에서 다르지만 실제 첫 행동도 다르다. 현행 정책은 정의된 입력–기대 출력 대응의 서면 검토도 관련될 수 있다고 한다. 따라서 이 차이는 현재 오류 확정이나 사용자 확인 요청으로 처리하지 않았다. 각 원출력과 반복 결과를 함께 검토하고, 필요할 때만 정확한 확인 범위로 사용자 목록을 준비한다. 원판정이나 현재 기대값은 고치지 않는다.

GitHub의 마지막 확인 커밋은e12857a745e9c28bbac446fe3056e2f8a8c5de60으로, D01·D02 첫 비교쌍 관측과 안내8.8까지 공개했다. [공개 확인](m1-completion-continuation-v08/first-two-pairs-publication-v01.md)에21개 파일의 내용 대조를 기록했다. 이 안내와 첫12개 관측·D04 추가 대조는 아직 로컬 기록이며 해당 커밋에 포함됐다고 표시하지 않는다.

record_only·자동 재시도0·임의 전체 시간 제한 없음·첫 invalid/unavailable/현재 제어/보존 실패 뒤 not_run을 유지한다. 원실험의 성공 위치를 새 실행에 합치지 않는다. WHOLE05-D02-U01은 과거 지정 원출력의 scope 한 필드에만 적용되며 새 D02/P02나 전체 출력 승인이 아니다. R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
