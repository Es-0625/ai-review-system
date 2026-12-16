# M1 재개 안내7.2 — 한정 판정의 개발용 채택 완료, 전체 연결 구현 중

**정책0.5의 한 필드 사후 확인을 별도 개발용 채택으로 연결·재검증했다. 원실험24/27·불일치3은 그대로다. M1은 미완료이며 전체156대화는 아직 준비·실행하지 않았다.**

최신 [채택 결과](m1-completion-continuation-v06/adoption-result-v01.md), [계속 계획](m1-completion-continuation-v06/plan.md), [전체 연결 계획](m1-completion-continuation-v06/wholeflow-integration-plan-v01.md)을 읽는다. [이전7.1](START-HERE-v71.md)의 검사 구현 대기는 해소됐다.

새 검사기 `d07-policy05-adjudicated-adoption-v01`의 고정27코드검사·명세·품질 검토가 모두 통과했고, 실제 채택은 `m1-completion-continuation-v06/meaning18-adjudicated-adoption-v01.json`이다. SHA-256은1e33ac92d256b8e3b93905bccdebf9cbe5c27d9deca2445fda70332e5154d2fc다. 같은 위치의3개 불일치를 정책0.5 한 필드 확인으로 해소한 사후 판정이며 original_trial_passed=false다. 원실행은 중복 실행하지 않는다.

현재 구현 작업자는 `/root/policy05_wholeflow_implement`다. `wholeflow-*-proposal`의 계획된 새 버전14제품 파일, `wholeflow-policy-integration-local-v05`, 새 boundary/coupling/entrypoint 증명, `wholeflow-policy05-local-proof-v01`, `wholeflow-policy05-source-freeze-v01`, `prepare-policy05-wholeflow-v01.mjs`, `execute-policy05-wholeflow-v01.mjs`만 새로 만든다. 기존 정책·드라이버·채택 검사·원판정·실패는 바꾸지 않는다. root는 C6 보고·공개 자료를 관리하며 같은 구현 경로를 수정하지 않는다.

작업자의 범위는 구현·로컬검사까지다. 실제 `wholeflow-policy05-actual-v01`은 아직 만들지 않는다. 완료 뒤 별도 명세 검토→품질 검토→조정 세션 증거 확인을 거친다. 통과하면 조정 세션이 새 실행 폴더를 준비하고 환경·전송 사전검사 뒤 기존26종×두 방식×3회=156대화를1회 실행한다. 첫 무효·확인불가·근거 변경·제어 차단은 나머지를 미실행으로 남긴다. 자동재시도0·record_only다.

입력26종·156순서·기존R02동등성4쌍과 original formal09 근거는 읽기 전용 재대조에서 통과했다. 원 formal검사를 재실행하거나 새 전체 연결의 증명으로 대신한 것은 아니다.

직전 공개 검증 커밋은a592851ba31786a73fb0466fb7896933caf347c0이며 한 필드 확인·계획까지 포함한다. 새 채택 코드·검사·결과의 추가 공개는 `records/publication-receipt-policy05-adoption-v01.json`으로 판단한다. 이 안내 작성 시점에는 추가 공개 전이다.

D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false. 이번 의미 확인은 다른 필드·원출력·전체 보고서·M1 승인으로 확대하지 않는다.
