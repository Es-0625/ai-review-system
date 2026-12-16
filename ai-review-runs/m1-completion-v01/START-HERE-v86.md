# M1 재개 안내8.6 — 기대 설명 불일치 보완 중

**M1 미완료. D02 한 필드 사용자 확인은 완료됐고, 첫 적용본 로컬40개 통과 후 명세 검토에서 설명문 불일치1건을 발견해 새 버전으로 보완 중이다. 실제 새 평가는 시작하지 않았다.**

[이전8.5](START-HERE-v85.md), [정확한 사용자 확인](whole05-d02-confirmation-v01/confirmation.json), [명세 검토](m1-completion-continuation-v08/d02-alignment-spec-review-v01.md), [계획 보완](m1-completion-continuation-v08/criteria-alignment-amendment-v02.md)을 따른다.

첫 적용본 `wholeflow-d02-expectation-alignment-v01`과 입력 계약v03, prepare/execute-baseline-contract-wholeflow-v02, 로컬40/40 및 이전 기대 실패2개를 보존한다. 명세 검토가 실행을 허용한 상태가 아니므로 이 진입점을 실제 호출하지 않는다.

진행 중인 보완 대상은 alignment-v02, input-contract-v04, entrypoint-v03, prepare/execute-baseline-contract-wholeflow-v03 및 새 actual-v03다. D02/P02의 최초 scope 기대와 두 복제 STATE 설명을 같은 unclear 기준으로 맞춘다. 원입력·답변·이후 턴·26종/156개 순서·runtime132개·사용자 확인 범위는 유지한다. 로컬 결과·명세 재검토·품질 검토·새 근거 고정이 모두 있어야 실제 준비와 환경·전송 검사를 한다.

원래 wholeflow-policy05-actual-v01은17유효·1무효·138미실행·85호출의 종료된 실패다. 이를 재개하거나 기존17개를 새 시험에 합치지 않는다. baseline-contract actual-v01/v02는 없고 한 번도 실제 준비하지 않았다. 새 actual-v03도 이 안내 작성 시 생성하지 않았다.

D02 확인 기록은 [a11c922e 공개 커밋](https://github.com/Es-0625/ai-review-system/commit/a11c922ecd0d017990da3f06aea19299bc33c69e)에15개 파일 원격/로컬 일치로 반영됐다. [공개 확인서](m1-completion-continuation-v08/d02-confirmation-publication-v01.md), 이번 명세 검토·계획 보완·이 안내는 그 뒤 작성한 로컬 기록이다.

WHOLE05-D02-U01은 과거 지정 D02 원출력 한 필드만 확인한 것이며 P02 및 새 출력·R3-B·M1에 확대하지 않는다. 모든 기존 한정 확인·옛 기대와 실패·D11 R3-B undetermined·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다. 목표는 기존 AC01–AC08이며 기준을 새로 늘리지 않는다.
