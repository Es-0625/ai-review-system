# M1 재개 안내 — D13 한정 확인과 실패 설명 보완

**M1 미완료. 실제 평가 25/156건 종료 상태는 그대로다. 이번 실제 모델 호출 0회.**

[이번 결과](m1-completion-continuation-v18/RESULT.md) → [최신 보완안 0.2](m1-completion-continuation-v18/BOUNDARY-v02.md) → [한정 확인](m1-completion-continuation-v18/USER-CONFIRMATION-v01.md) → [검증 요약](m1-completion-continuation-v18/verification-summary-v01.json)을 읽는다.

D13의 보류·질문 없음과 N002·C03의 단계별 연결 보완에 대한 사용자 확인을 정확한 원출력에 연결했다. C03 값이나 원 판정을 바꾸지 않았다. R3-B·다른 출력·M1 전체 승인은 아니다.

저장된 실패를 읽는 진단 v02의 로컬 검사 22/22개가 통과했다. M03·M05의 1차 사유, validation_failed 보호 동작, 기존 종류 비교 오류를 구분하며 원 invalid·중단을 유지한다. 최초 18/20 결과와 실패 소스는 보존했다.

현재·후속 조건 연결을 비우는 수기 예시는 기존 F01의 `affects` 비어 있음 금지에 걸렸다. 이 실패도 보존했다. 프롬프트 추가 지침은 비활성이고 실제 제어기에 연결하지 않았다. 최신 문서는 단계 식별 필드를 포함하는 새 규약의 적용 범위와 검사 기준을 정리한 설계다.

다음은 규약 확장의 적용 지점을 확인하고 스키마·검증기·프롬프트·인계를 함께 보완하는 로컬 단계다. 실제 재평가는 이후 별도 고정 계획이 필요하다. 닫힌 실행은 재시도하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
