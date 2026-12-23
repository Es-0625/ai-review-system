# 저장된 중간 실패의 보충 설명

진단 근거 상태: verified_recorded_cause
기록된 1차 사유: F01_INTERMEDIATE_MEANING_VIOLATION

- M03: N001은 대상 미선택이 현재 상태 판단이 아니라 다음 검토를 막는다고 정확히 구분했다. 반면 N002는 스스로 ‘후속 검토’의 내용 문제라고 설명하면서 이번 산출물인 상태 판단과 그 완료 조건을 막는 항목으로 연결했다.
- M05: C03의 not_met는 빈 완료 조건과 맞지만, 그 이유와 N002는 이번 상태 판단에 무엇이 부족한지가 아니라 대상 선정 뒤의 검토 기준을 가리킨다. 대상 미선택에 따른 C04=not_met, 새 정보가 생길 때까지의 보류, 별도 비차단 과제가 없는 C05의 빈 연결은 원문과 맞는다.

보호 동작: validation_failed; 출력 채택·인계 차단

원 관측 상태: invalid
원 품질 상태: not_run
원 관측 오류:
- ERR_ASSERTION: Expected values to be strictly equal:
+ actual - expected

+ 'control_notice'
- 'model_output'


새 실행 권한: 없음
사용자 최종 확인: 미실행(이 도구는 의미 확인을 수행하지 않음)
원출력·원판정·중단 상태 유지. 같은 대화 재개·실패 재시도·차단 출력 사용 권한 없음.
R3-B 미확정. M1 미완료. 새 모델 호출 0회.
