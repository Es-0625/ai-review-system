# M1 재개 안내8.3 — 새 전체 연결 검토 완료, D02 확인 대기

**M1 미완료. 기준선 계약26개와 전체 연결89개 로컬 검사 및 별도 명세·품질 검토를 마쳤다. 새 실제 준비·환경·모델 평가를 시작하지 않았으며, 다음 평가 기준을 정하기 위한 D02 한 필드 확인이 대기 중이다.**

[이전8.2](START-HERE-v82.md), [새 전체 연결 결과](m1-completion-continuation-v07/baseline-wholeflow-local-result-v01.md), [AC01–AC08](m1-remaining-acceptance-v16.md)을 먼저 읽는다. [명세 검토](m1-completion-continuation-v07/baseline-wholeflow-spec-review-v01.md)와 [품질 검토](m1-completion-continuation-v07/baseline-wholeflow-quality-review-v01.md)는 모두 통과했다.

원래 `wholeflow-policy05-actual-v01`은17유효·1무효·138미실행·85호출·자동 재시도0·실제 native exit1로 종료된 기록이다. 다시 실행하거나 이어 쓰지 않는다. 원입출력·기대·검사·실패·보고서를 변경하지 않는다. 예전 ‘진행 중’ 안내는 당시 스냅샷이다.

새 구현의 기준 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-integration-v01`이다. result/handoff, runtime132/test149의 정확한 연결,55+3+9+22개 고정 검사, 원본65,826개 지정 경로 보존과 별도 검토 근거가 있다. 예전 확인 도구의 부재 조건 실패1건과 새 읽기 전용 도구의 통과도 별도로 남겼다. 시험89개 실패나 새 모델 전송 실패로 혼동하지 않는다.

새 `prepare-baseline-contract-wholeflow-v01.mjs`와 `execute-baseline-contract-wholeflow-v01.mjs`는 작성·로컬 검사만 했다. 실제 호출하지 않았고 `wholeflow-baseline-contract-actual-v01`은 없다. 이 안내를 읽었다는 이유만으로 실행 명령을 자동 재호출하지 않는다. 새로 답변된 의미 확인, 입력·기대·소스 동결과 환경·전송 사전검사를 먼저 반영한다.

대기 질문은 [WHOLE05-D02-U01](m1-completion-continuation-v07/d02-scope-user-review-v01.md)이다. “개인 업무 자동화 아이디어를 검토받고 싶어. 업무부터 정해야 한다”는 원문에서 구체적 업무·행위가 미정이므로 실제 scope=unclear는 적절하다는 권고이며, 이 원출력의 한 필드만 확인받는다. 원래 expected=supported와 불일치는 보존한다. 응답에 따라 새 기대 정렬인지 분류 규칙 재검토인지 결정한다. 이전 POL05-R1-U01의 확인을 이 항목에 복사하지 않는다.

응답 뒤에는 확인 범위를 별도로 기록하고 필요한 새 기준/입력 연결을 검증한 다음, 새 고정156개 실행의 준비·환경·전송 검사로 이어간다. 실제 시험은 새 조건에서1회, 첫 무효·확인 불가·제어·보존 실패 뒤 미실행, 재시도0·record_only다. 이후 전체 R01–R03/중요 수정 원인·필요한 의미 확인·분리 자료·AC 최종 판정을 한다. 상세 순서는 결과 문서를 따른다.

작성 시점 공개 검증은 [8fd72474](https://github.com/Es-0625/ai-review-system/commit/8fd72474467c4d24635e243dff2dbbf42835696e)의 기준선 계약 보완까지다. [그 공개 확인서](m1-completion-continuation-v07/baseline-contract-publication-v01.md)를 보존한다. 새 전체 연결 묶음은 별도 게시·바이트 검증 후 확인서를 남긴다. 원시 전송·인증/시험 로그·중복 생성 사본·개인 경로는 공개하지 않는다.

POL05-R1-U01은 지정된 과거 proposal 한 필드의 정책0.5 not_explicit 확인이다. U03·과거24/27/불일치3·D11 R3-B undetermined·D04 관련성 대조·새 D03 기준선/D07 후보의 선택적 미확정·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다.
