# M1 재개 안내8.8 — 새 D01·D02 첫 비교쌍 유효

**M1 미완료. 새 전체 평가에서 첫4개 대화가 유효 완료됐고 D03 후보가 시작됐다. 전체156개 실행 명령은 아직 종료하지 않았다.**

[첫 두 비교쌍 결과](m1-completion-continuation-v08/first-two-pairs-result-v01.md), [D02 근거](m1-completion-continuation-v08/d02-first-pair-evidence-v01.json), [남은 완료 기준1.8](m1-remaining-acceptance-v18.md)을 읽는다. 이전 [안내8.7](START-HERE-v87.md)와 모든 실패·원출력을 보존한다.

현재 실행 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03`이다. 원기록 `execution/records/000177-progress.json`은 D02 후보까지4개 완료를 기록하며, 그4개의 모델 호출 합계는36이다. 진행 중 호출은 제외한 관측값이다. 이 파일 이후 기록이 더 있으면 최신 상태를 먼저 읽는다.

native command session63497은 이미 시작한 실행이다. execute·prepare·freeze를 다시 호출하지 않는다. 읽기 전용 `m1-completion-continuation-v08/read-actual-progress-v01.py` 또는 실제 폴더의 progress·driver-summary.json을 읽고, `m1-completion-continuation-v08/fixed156-v01/execute/exit.json`으로 종료를 확인한다. 세션이 살아 있으면 출력을 수집하며 기존 명령을 기다린다. 폴더 존재나 세션 ID만으로 완료로 간주하지 않는다.

실행이 끝나면 종료 코드·최종 행156개·실제 호출·중단 이후 not_run·1,074개 고정 파일 보존을 대조한다. 별도 `analyze-terminal-v01.py`는 종료 기록이 생긴 후에만 실행할 읽기 전용 집계 코드이며, 이 안내 작성 시에는 구문만 확인했고 실행하지 않았다. 실행 중인 기준·프롬프트·입력·순서를 수정하지 않는다.

관측한 D02 후보는 최초 unclear에서 업무 선택 후 supported로 바뀌었고, 네 번째 답변 뒤에만 ready_for_review가 됐다. 새 출력의 사용자 확인은 not_run이다. WHOLE05-D02-U01은 과거 지정 원출력 한 필드에만 적용된다. 기존 P02 입력 동등성도 새 출력 승인이 아니다.

GitHub의 마지막 확인 커밋은146737ebf8764a12e5dc78f12e673730eb1e7c54이며, 새 기대 정렬·검토·실행 연결까지 공개했다. 이 안내와 첫 두 비교쌍의 후속 공개는 별도 게시 확인 기록으로 검증한다. 원시 전송·인증·시험 로그와 개인 경로는 공개하지 않는다.

record_only·자동 재시도0·임의 전체 시간 제한 없음·첫 무효/확인 불가/제어/보존 실패 뒤 not_run을 유지한다. 원실험17유효·1무효·138미실행·85호출을 새 실행에 이어 붙이지 않는다. R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
