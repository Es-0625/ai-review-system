# M1 재개 안내9.6 — 조건부 계획 자료의 보존 검사 보완 중

**M1 미완료. 관측 경로 v03의 로컬117/117은 통과했으나 독립 명세 검토에서 조건부 계획 근거 누락1건이 발견됐다. 새 v04에서 최소 수정과 회귀 검사를 진행한다. 실제 새 평가는 시작하지 않았다.**

[현재 중간 기록0.3](m1-completion-continuation-v10/observation-review-checkpoint-v03.md)과 [명세 검토0.3](m1-completion-continuation-v10/observation-spec-review-v03.md)을 읽는다. [이전9.5](START-HERE-v95.md)는 당시 상태로 보존한다.

현재 수정 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v04/`다. 재개할 때 실제 `result.json`, 실패를 포함한 고정 proof, 소스 해시와 후속 명세·품질 검토를 확인한다. 결과가 없거나 작성 중이면 완료가 아니다. 실행 중인 검사 소스를 변경하지 않으며 기존 쓰기 스크립트·proof 이름을 재사용하지 않는다.

표현 동등성 확인·사용자 원문도 실제 계획 검사가 읽은 근거이므로 마지막 보고서 보존 검사에 포함한다. 원 검사와 차단 동작은 유지한다. 이후 scope 기대 사본, 공통 근거 지침, 새 실제 실행 경로·계획·로컬 증거·사전검사는 [새 평가 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)에 따라 연결한다.

종료한 실제 시험은 재개하거나 성공 결과를 새 시험에 합치지 않는다. D10/D11 의미 확인과 A안 선택은 이미 기록했으며 같은 확인을 다시 요청하지 않는다. 과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false를 유지한다. 현재 공개 확인은787a460이며 새 게시 완료 여부는 후속 실제 게시 확인 기록으로 판단한다.
