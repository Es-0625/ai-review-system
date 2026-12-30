# C40 복원 대상 결합과 준비 CLI 출력 보호

기존 RESULT/RESULT-v02, 첫 RED/GREEN와 후속 상위 실행기 검사 원로그·결과·소스 사본은 변경하지 않는다. 새 결과는 RESULT-v03, 새 검사는 별도 label에 저장한다.

1. `before.evaluation_control.record_ref`만 신뢰해 무관한 파일을 복원 대상으로 삼는 결함을 실제 임시 파일에서 재현한다. JS와 Python 모두 snapshot 안의 기존 preparation descriptor를 검증하고, 준비 좌표의 evaluation_control 및 run_id와 원 snapshot/대상을 결합한 뒤에만 복원 보호를 시작한다.
2. 이 최소 검증은 evaluation-options/readiness를 읽지 않는다. 이들 파일이 사라지거나 실패하는 기존 보호 경로는 유지한다. 준비 좌표가 없거나 핀·위치·run_id 결합이 실패하면 자식·실제 평가·모든 쓰기 0으로 거부한다. 활성 제어가 원 pause 바이트와 같아야 한다는 검사는 실행 전 검증에 넣지 않는다.
3. prepare CLI의 최종 결과 출력도 보호된 completion에 포함한다. 라이브러리 호출은 출력 없이 기존 성공 동작을 유지한다. CLI는 출력 완료를 기다리고, 동기 출력 오류와 Node Writable의 callback/error 이벤트 오류에도 원바이트를 복원한다. 출력 오류와 복원 오류를 함께 보존한다.
4. 원본 C40 구현의 RED와 수정 GREEN, 출력·경계 증거, 새 소스 사본을 남긴다. 실제 C39/Nv03/제어/모델/프로브/인증/Git에는 변경·실행하지 않는다.

실제 계약 확인: C39의 원 control snapshot에는 이미 preparation descriptor와 run_id가 있고 evaluation-options의 preparationRef와 일치한다. 새 승인·정책·레코드 계약을 만들지 않고 이 기존 결합을 사용한다.

R3_B=undetermined / user_final=not_run / approval_expanded=false / M1_complete=false.
