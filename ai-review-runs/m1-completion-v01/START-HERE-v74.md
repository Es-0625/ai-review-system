# M1 재개 안내7.4 — 정책0.5 연결 명세 통과, 품질 검토 진행

**M1 미완료. 새 연결본의55/11/3/19 로컬 검사와 조정 세션 재확인·독립 명세 검토는 통과했고, 독립 품질 검토가 진행 중이다. 실제156개 준비·환경·모델 실행은 아직 하지 않았다.**

[이전7.3](START-HERE-v73.md)과 원본·실패를 보존한다. 계속할 목적·범위는 [C6 계획](m1-completion-continuation-v06/plan.md), 승인된 연결 범위는 [전체 연결 계획](m1-completion-continuation-v06/wholeflow-integration-plan-v01.md)이다.

POL05-R1-U01의 한 필드 확인은 이미 기록·검증했다. 반복해서 묻지 않는다. 과거24/27·U03 미확정과 새 정책0.5 한 필드 확인·개발용 사후 채택은 별도다. 실제 채택은 C6의 `meaning18-adjudicated-adoption-v01.json`, SHA-256 `1e33ac92d256b8e3b93905bccdebf9cbe5c27d9deca2445fda70332e5154d2fc`다.

구현자 `/root/policy05_wholeflow_implement`는 DONE이고 명세 검토자 `/root/policy05_wholeflow_spec`는 PASS다. 현재 `/root/policy05_wholeflow_quality`가 새 품질 검토를 수행 중이다. 새로운 구현이나 통과 검사를 중복 실행하지 않는다. [로컬 결과](m1-completion-continuation-v06/wholeflow-local-result-v01.md)와 [명세 검토](m1-completion-continuation-v06/wholeflow-spec-review-v01.md)를 읽는다. 보존 재확인은64,336개 파일/1,303,961,960바이트 변경0이며 조정 세션의 실행 중 명령은 없다.

인계는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy-integration-local-v05/handoff.json`이다. SHA-256 `56f2f0a9a68868e9e03f47f2b769ff2e722d2bd3f712b04486693befaae39578`,32,892바이트. 실행 소스 목록은 `wholeflow-policy05-source-freeze-v01/manifest.json`, SHA-256 `52589f8406e1aae47f39d217e16d3de42f22363662d8cc105afc883eb2b69644`이다.

품질 검토가 통과하면 새 `prepare-policy05-wholeflow-v01.mjs`에 실제 루트 채택 절대 경로를 전달해 한 번 준비하고, 정상 완료한 뒤 `execute-policy05-wholeflow-v01.mjs`를 한 번 실행한다. 실제 폴더는 `wholeflow-policy05-actual-v01`이며 이 안내 시점에는 없다. 환경·전송 사전검사 뒤 고정26종×두 방식×3회=156대화를 수행한다. record_only·자동재시도0, 첫 무효/확인불가/자료변경/제어차단 뒤 미실행 보존, 임의 시간 상한 없음은 유지한다. 명령이 진행 중이면 session 종료를 먼저 확인한 뒤 종속 작업을 수행한다.

GitHub의 최근 검증된 커밋은 `177cf349408161192d699ebecca2c9f75dddf370`이다. 채택 검사·개발용 사후 채택까지 공개했고, 이번 전체 연결 구현과 새 검토 문서는 아직 공개 전이다. 공개 사본에서 원시 로그·인증 정보·중복 실행 사본·개인 경로를 제외한다.

현재 열린 사용자 의미 질문은 없다. 실제 새 결과에서 필요한 범위만 요청한다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. AC01–AC08 상태는 [1.3](m1-remaining-acceptance-v13.md)을 이어간다.
