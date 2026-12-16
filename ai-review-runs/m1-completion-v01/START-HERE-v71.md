# M1 재개 안내7.1 — POL05-R1-U01 확인 완료, 개발용 채택 검사 구현 중

**POL05-R1-U01 한 필드가 사용자 확인됐다. 기존 실험18/18유효·24/27·6/6안정과 불일치3개는 보존한다. 전체 M1은 미완료다.**

[한정 확인](policy05-r1-confirmation-v01/README.md)과 [이번 계속 계획](m1-completion-continuation-v06/plan.md)을 읽는다. 이전 [안내7.0](START-HERE-v70.md)의 한 필드 대기는 이 새 기록으로 해소됐지만 당시 문서는 수정하지 않았다. 새 확인은 정책0.5에서 D07-R1-candidate/ACT-0001의 proposal=not_explicit 한 필드뿐이다.

새 구현 작업자는 `/root/policy05_adoption_implement`이며 `ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01`만 소유한다. 원실험과 별도 사용자 판정을 연결하는 검사기·로컬 증명을 만드는 중이다. 다른 작업자는 같은 경로를 수정하지 않는다. 명세·품질 검토를 거친 뒤 조정 세션이 실제 개발용 채택을 생성한다. 아직 채택 파일은 없다.

이 채택은 원래 사전27/27 조건을 통과했다는 뜻이 아니다. 원래24일치·3불일치와 사후 확인으로 해소한3관측을 별도로 증명한다. 한 필드 이외 차이나 출처·정책 변경을 허용하지 않으며 raw summary와 next_stage_ready는 바꾸지 않는다. 모델 재실행은 이 단계에서0회다.

다음 [전체 연결 계획](m1-completion-continuation-v06/wholeflow-integration-plan-v01.md)의14개 제품 파일·prepare/execute·로컬 증명을 새 버전에 연결한다. 기존26종·156대화와 R02 네 입력 동등성을 유지한다. 전체 정책0.5 실행 폴더는 아직 없다.

직전 공개 검증 커밋은8e47a679a05c606764e29f25e40c840f9ef367e7이다. 이번 새 확인과 계속 작업은 아직 공개 전이며 이후 영수증으로 확인한다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false다.
