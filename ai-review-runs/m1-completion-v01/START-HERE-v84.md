# M1 재개 안내8.4 — 공개 검증 완료, D02 한 필드부터

**M1 미완료. 기준선 계약26개와 새 전체 연결89개 로컬 검사, 각각의 별도 명세·품질 검토 및 GitHub 반영을 완료했다. 실제 새 평가는 미실시이고, 다음 평가 기준 확정을 위해 D02 한 필드 확인을 기다린다.**

[이전8.3](START-HERE-v83.md), [전체 연결 결과와 재개 순서](m1-completion-continuation-v07/baseline-wholeflow-local-result-v01.md), [AC01–AC08](m1-remaining-acceptance-v16.md)을 따른다. 코드·보고서는 [aa8bb608 공개 커밋](https://github.com/Es-0625/ai-review-system/commit/aa8bb608b57bc2bd25240e7a532457279a6d9611)에 있고,91개 파일의 원격/로컬 일치와 clean 상태를 확인했다. [공개 확인서](m1-completion-continuation-v07/baseline-wholeflow-publication-v01.md)는 커밋 뒤 생성한 로컬 운영 기록이다. 이 안내도 같은 로컬 인계용이며 공개 커밋에 포함됐다고 표시하지 않는다.

먼저 [WHOLE05-D02-U01 대조표](m1-completion-continuation-v07/d02-scope-user-review-v01.md)의 응답 여부를 확인한다. 현재는 대기다. 구체적 업무·행위가 미정인 원문에서 실제 scope=unclear가 적절하다는 권고이며 이 원출력의 한 필드만 해당한다. 응답 전 새 의미 승인을 만들거나 원래 expected=supported·불일치를 바꾸지 않는다. 기존 POL05-R1-U01의 확인을 다시 묻거나 이 항목에 전파하지 않는다.

응답 뒤 확인 범위를 새 기록으로 남기고 기대표 정렬 또는 분류 규칙 재검토의 필요한 범위를 정한다. 원문·원출력·옛 기대·실패는 보존한다. 이후 새 고정 계획의 입력·기대·소스 연결과 필요한 로컬 검사를 검증하고, 환경·전송 사전검사를 통과하면 새 조건의156개 실제 평가를1회 진행한다. 기존17개를 새 반복으로 이어 붙이지 않는다. 자동 재시도0·record_only·첫 실패 뒤 not_run을 유지한다.

이전 `wholeflow-policy05-actual-v01`은17유효·1무효·138미실행·85호출·exit1로 종료됐다. 원래 명령을 다시 호출하지 않는다. 새 `wholeflow-baseline-contract-actual-v01`은 없고 prepare/execute도 실제 호출하지 않았다. 검토·시험을 수행한 구현 역할은 종료됐으며 실행 중인 실제 평가가 남아 있는 상태가 아니다.

최종 구현 근거는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-integration-v01/result.json`이다. result SHA-256은9215859eac67cf40c95c996ad22e4872c729909b8d7d471faea8bc1b32799ae7, source manifest는ee9c90fbe87b7b0782296e36bd506468ac8ff4d7b3e062265c7e54591783cc4e다. 로컬89개 통과·옛 읽기 도구 실패1건·새 도구 통과를 구분한다. 모델의 실제 오류 재발·정확성은 아직 확인하지 않았다.

POL05-R1-U01은 과거 지정 proposal 한 필드의 정책0.5 not_explicit 확인으로 기록했다. U03·과거24/27/불일치3·D11 R3-B undetermined·D04 관련성 대조·새 D03 기준선/D07 후보의 선택적 미확정·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다.
