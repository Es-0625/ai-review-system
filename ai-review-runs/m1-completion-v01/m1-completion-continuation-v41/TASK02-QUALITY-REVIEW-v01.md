# Task 2 품질 검토 — 재사용 경로 보완 필요

독립 검토자 `/root/c41_f01_quality`는 **P1 1건**을 보고했다. 주 작업자도 같은 경로를 읽어 확인했다. 명세 검토 PASS와 기존 GREEN002 35/35는 그대로 보존하지만 Task 2 완료는 아직 선언하지 않는다.

새 `f01/session.mjs:39`의 진입 검사는 원 `verifyWiringSources`·`verifyLocalBundle`만 확인한다. 첫 정상 회차가 준비 상태로 채택된 뒤 새 적용본의 정책 파일이 변경되고 다음 입력이 유효한 `no_new_input`이면, 새 validator를 만들더라도 호출하지 않는 경로가 있다. 원 `vendor/f01/workflow.mjs:196–220`의 재사용 분기는 `:213`에서 원 `inspectReviewEvidence`만 사용한다. 새 정책·결합 검사 없이 이전 잠정 의미 판정과 인계 가능 상태가 재사용될 수 있다.

기존 `tests/f01-binding.test.mjs:188`의 캐시 검사는 같은 validator를 다시 호출하는 경우다. session이 validator를 건너뛰는 이 경로를 검증하지 않았다. 검토자는 테스트를 실행하거나 파일을 수정하지 않았으며, 이 finding은 정적 경로 대조 결과다.

보완 범위는 새 session 경계에서 현재 정책과 재사용할 정확한 의미 증거를 검사하는 것이다. 원 vendor·Task 1 보호 정책을 수정하지 않는다. 정상 첫 채택 뒤 정책 변경과 `no_new_input`을 조합한 회귀 검사, 정상 재사용·추가 호출 없음·현재 제어·실패 기록 보존을 함께 확인한다. 변경 전 GREEN002의 코드·로그를 보존하고 새 RED/GREEN 기록, 재명세 검토, 재품질 검토를 남긴다.

최초 응답·validator 캐시·원 schema·원응답 보존·합성 오류의 중간 채택 차단에서는 추가 확정 결함이 보고되지 않았다. 그러나 이를 전체 품질 PASS·자연어 의미 정확성·사용자 최종 확인·M1 완료로 확대하지 않는다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.
