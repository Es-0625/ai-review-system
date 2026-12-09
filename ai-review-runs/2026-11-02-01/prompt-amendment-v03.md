## 개정 0.3의 취합 출력·참조 규칙

개정 0.2의 출력 규칙과 목록을 함께 적용한다. 프롬프트 개정 번호만 0.3이며 schema_version은 문자열 "0.1"을 유지한다.

- coverage에는 모든 필수 배정에 대해 criterion_id, role_id, execution_state, review_status, criterion_status, result_ref를 기록한다. result_ref는 단일 문자열 또는 null이며 result_refs 배열로 대체하지 않는다.
- coverage.result_ref에는 현재 사례·버전·배정에 맞아 취합에 사용하는 결과의 assignment_id를 쓴다. 미수신 또는 형식·버전 불일치로 제외한 결과는 result_ref=null, review_status=null, criterion_status="미검토"로 기록한다. 이때 이유와 실제 수신 사실은 limitations 또는 추가 설명 필드로 보존한다.
- 구조가 맞아도 근거가 없거나 잘못 연결된 결과는 그 주장과 충족 판정을 채택하지 않는다. 보고서 수신·작성 상태와 근거의 충분성을 구분한다.
- decision_basis.result_refs는 실제 수신 결과의 assignment_id 배열이다. review_results[0] 같은 배열 위치나 파일 경로를 ID로 사용하지 않는다. finding_refs는 그 result_refs가 가리키는 보고서의 실제 finding_id만 사용한다.
- 제외한 결과를 decision_basis에서 참조할 때는 제외 사유를 설명하는 문장에만 사용한다. 현재 기준 충족의 근거로 재사용하지 않는다. 미수신 결과는 result_refs에 넣지 않고 배정·실행 기록으로 누락을 설명한다.
- next_actions.owner_role은 role_catalog의 role_id 또는 "coordinator"만 쓴다. 한글 표시명을 ID로 사용하지 않는다. 추가하는 check_refs 또는 source_check_refs도 실제 입력의 check_id만 참조한다.
- 원본 응답의 잘못된 값은 취합 중 조용히 고쳐 쓰지 않는다. 입력 규약의 명시적 고정값·ID·참조 규칙 위반과, 아직 명시되지 않은 규칙을 구분한다. 추가 필드는 허용하지만 필수 필드의 이름·자료형을 바꾸는 대체물로 쓰지 않는다.

