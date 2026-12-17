# M1 재개 안내9.4 — 관측 경로의 명세 누락3건 보완 중

**M1 미완료. D10 한 필드·D11 한 근거 연결의 확인과 A안 선택은 반영했다. 관측 경로 v01은 로컬47/47 통과 뒤 독립 명세 검토에서 FAIL이었고, 새 v02에서 세 누락을 보완 중이다. 새 실제 평가는 시작하지 않았다.**

[중간 기록](m1-completion-continuation-v10/observation-review-checkpoint-v01.md)을 먼저 읽는다. [이전9.3](START-HERE-v93.md)의 확인 범위와 종료 시험 보존 조건은 유효하며, 사용자에게 같은 확인을 다시 요청하지 않는다.

현재 구현 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v02/`다. 기존 v01은 원본으로 보존한다. [독립 명세 검토](m1-completion-continuation-v10/observation-spec-review-v01.md)의 세 지적은 중간 질문 원검사, 마지막 F01·보고서·종료 상태 연결, 내부 검증 의존 자료의 마지막 재검사 누락이다. v02의 `proof/red-001`은 기존 코드에 대한 정상3·결함 재현20의 기록이며 수정본 통과 증거가 아니다.

재개 시 v02의 실제 `result.json`, 새 proof와 소스 해시, 후속 명세·품질 검토를 확인한다. 없거나 작성 중이면 완료로 추측하지 않는다. 최종 검사를 시작한 뒤에는 소스를 바꾸지 않으며 변경이 필요하면 기존 증거를 보존하고 새 proof로 구분한다. 이전 스크립트나 이미 사용한 실행 폴더를 재실행하지 않는다.

이 모듈의 검토 뒤 scope 기대 사본, 공통 근거 지침, 실제 실행 경로와 보고기·소스·로컬 증거를 연결한다. 전체 순서와 [실제 평가 재개 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)은 중간 기록의 링크를 따른다. 로컬 검사 통과와 모델의 일관성·정확성은 별개다.

종료 시험 `wholeflow-baseline-contract-actual-v03`의156계획·유효21·무효1·미실행134·호출102는 그대로다. 새 시험에 옛 성공을 합치거나 중간 위치부터 재개하지 않는다. 공개 확인 커밋787a460은 세 확인·계획의 반영이며 이번 보완 구현의 공개 완료를 뜻하지 않는다.

과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false를 유지한다. 사용자 확인은 각각 원래 대상·필드·정책 선택에만 적용한다.
