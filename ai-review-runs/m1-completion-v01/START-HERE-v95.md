# M1 재개 안내9.5 — 품질 검토의 추가 누락2건 보완 중

**M1 미완료. 관측 경로 v02는 고정81/81 검사와 기존3건의 명세 재검토를 통과했으나, 별도 코드 품질 검토에서 추가 보완2건이 발견됐다. 새 v03에서 수정 중이다. 새 실제 평가는 시작하지 않았다.**

[현재 중간 기록0.2](m1-completion-continuation-v10/observation-review-checkpoint-v02.md)를 먼저 읽는다. [이전9.4](START-HERE-v94.md)는 당시 상태로 보존한다. D10 한 필드·D11 한 근거 연결·A안 선택은 이미 반영했으며 같은 확인을 다시 요청하지 않는다.

[명세 재검토 PASS](m1-completion-continuation-v10/observation-spec-review-v02.md)는 기존 세 지적이 해결됐다는 기록이다. [품질 검토의 Important2건](m1-completion-continuation-v10/observation-quality-review-v01.md)은 필수 생성 호출이 누락·0회여도 허용되는 문제와, 여러 행의 비동기 보고 취합 중 앞 행의 근거 변경을 마지막에 놓치는 문제다. 이전 통과·판정·실패를 사후 수정하지 않는다.

현재 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/`다. 재개 시 실제 `result.json`·새 proof·소스 해시와 후속 명세·품질 재검토를 확인한다. 없거나 작성 중이면 미완료다. v01/v02의 이미 실행된 쓰기 스크립트·기존 proof 이름·닫힌 실제 시험을 재실행하지 않는다. 검사가 실행 중이면 소스를 변경하지 않는다.

모듈 검토 뒤에 scope 기대 사본, 공통 근거 지침, 새 실제 진입점·제어기·보고기·소스·로컬 증거·사전검사를 연결한다. [새 실제 평가 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)을 충족한 새 계획으로만 진행한다. 로컬 검사·코드 검토와 실제 모델 일관성·정확성, 사용자 최종 의미 확인은 별개다.

종료 시험 `wholeflow-baseline-contract-actual-v03`의156계획·유효21·무효1·미실행134·호출102는 그대로다. 공개 확인 커밋787a460은 세 확인·계획까지이며, 이후 공개 여부는 새 실제 게시 확인 기록으로 확인한다. 과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false를 유지한다.
