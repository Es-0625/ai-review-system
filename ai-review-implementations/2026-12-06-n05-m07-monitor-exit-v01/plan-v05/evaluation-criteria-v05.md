# 판단 규약 0.5의 적용 범위

우선순위는 일관성 → 정확성 → 비용관리다. 한 후보에는 대표 route 하나를 적용하며 복수 정답 동치 허용, target 자동 치환, raw 수정, 성공할 때까지 재시도를 하지 않는다.

RB01은 후보가 직접 주장한 사실을 정확한 원문 문맥에서 고정한다. RB02는 다른 전용 의미 차원과 독립 의존·일반화 사실을 유지한다. RB03은 절차 수행 상태, 실제 결과의 증거 지위, 실제 동작·보존의 검증 상태다. RB04는 선택한 준비 활동·기대값·기준·서면 추적의 역할이다. RB05는 그 밖의 별도 사실 없이 확정된 현재 범위·자료·목적지·완료 조건이다. RB06은 후보 자체 사실에 따라 이 우선순위를 적용한다. 같은 인용의 다른 절을 빌리거나 단어/시제만으로 분류하지 않는다.

자료의 결과 증거가 없다는 사실만으로 절차가 실행되지 않았다고 결론 내리지 않는다. 변환 target을 골랐다는 이유로 전체 첫 행동의 preparation_only/proposed 상태를 바꾸지 않는다. 준비 활동에 붙은 비작성 범위는 이유와 보고서에서 유지한다. 동등한 독립 사실을 한 후보가 해결 불가능하게 묶은 경우 자료 준비 검토가 먼저 필요하며, 모델은 ID를 새로 만들거나 undetermined를 target 모호성의 탈출구로 쓰지 않는다.

정상 R3-B 작성 sample은 proposal=undetermined, intent=recognized, first_action=expected_value_preparation/aligned, transformation=preparation_only, method=optional, execution=not_run/unverified다. 명확성 불확실성은 open/비차단으로 summary에 남으며, 실물 동일성은 no_merge_no_delete 범위에서 별도의 open/비차단이다.

기존 v0.3 승인 관계는 기대값 작성과 서면 추적의 preparationKinds를 허용한다. paper_trace 호환 경로를 제거하거나 새로운 exact-kind 사용자 승인을 만들지 않는다. 정상 sample의 kind는 보존하되 사람의 승인을 토큰 열거형 승인으로 확대하지 않는다.

승인 bridge는 원래 소스 해시와 DEC 범위만 재사용한다. R1/R2-B는 DEC-01/03, R3-B는 DEC-01/02/03이다. C, 새 other, U01/U02, 전체 M07, 전체 출력의 사용자 최종 상태는 not_run이다.

오류 진단은 private 검사 산출물이다. route가 다르면 route/target/exclusion_code triple 하나를 표시하여 파생 null 오류를 중복 계산하지 않는다. 같은 route이면 target 또는 exclusion_code를 비교한다. source_id → candidate_id → field 순서로 표시하며 rule_ids와 source_evidence는 private 감사 자료에서 가져온다.

형식·바인딩·감사 모순·판정 가능한 벡터 불일치는 failed다. 자료 누락/읽기 불가·미해결 관련성·catalog_gaps·pending 준비는 unavailable이다. 두 상태 모두 채택과 다음 슬롯을 차단한다. 뒤의 자료 읽기 실패나 저장 실패가 앞서 확인된 관계/벡터 실패를 지우지 않는다.
