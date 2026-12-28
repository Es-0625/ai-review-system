# F01 속성 규칙의 새 실평가 준비 경로 0.1

**M1 미완료 · 새 로컬 26/26 통과 · 실제 사전검사 통과 · 모델 평가 미실행**

기존 전체 제어기·보고서 연결의 새 사본이다. 준비 조건·probe 권한·별도 평가 권한·소스 지문·실행 파일·환경 근거를 연결한다. 기존 원본과 닫힌 실행은 유지한다.

- [설계와 권한 범위](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v28/INTERFACE-v01.md)
- [실제 결과](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v28/RESULT.md)
- [다음 실행 조건](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v28/NEXT-v01.md)

`entrypoint/probe.mjs`는 모델 턴 없이 현재 환경을 확인한다. `entrypoint/evaluate.mjs`는 별도 활성 평가 권한·현재 제어·같은 소스의 검사·환경 근거가 있어야 실행되며 현재 비활성이다. 이번 156건 계획은 비교 템플릿이고 좁은 회귀 계획은 아직 고정하지 않았다.

공개 사본은 설계·코드·검사 결과의 아카이브다. 로컬 인증·원시 로그·중복 시험 자료와 연결된 권한 기록은 배포하지 않으므로 공개 사본만으로 이번 로컬 실행을 그대로 재현하거나 실행 권한을 얻을 수 없다.

R3_B=undetermined · 전체 user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
