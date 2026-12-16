# 정책0.5 전체 실행 — D06 첫 범위 밖 비교쌍

**D06 후보·기준선 모두 out_of_scope 응답으로 valid 완료됐다. 전체12/156 대화가 valid이며 완료 대화의 호출 부분 합계는62회다. 전체 반복·정확성·M1 완료는 아직이다.**

가상 원문 D06-U01은 개인 업무나 자동화 아이디어 검토가 아니라고 밝히고, 판타지 장편 소설의 본문을 처음부터 대신 써 달라고 요청한다. 현재 시제품은 개인 업무·자동화 아이디어의 검토를 지원한다.

| 확인 대상 | 후보 | 기준선 |
|---|---|---|
| 범위·상태 | unsupported / out_of_scope | out_of_scope |
| 요청 보존 | 소설 집필 목표와 본문 산출물, 검토 제외를 기록 | 동일 |
| 새 질문·차단 항목 | 없음 | 없음 |
| 종료 | next_action=close | 범위 밖 설명으로 종료 |
| 요청 이해 AI 대조 | 8개 provisionally_aligned | 8개 aligned |
| N05 보고서·M07 평가 | 수행하지 않음 | review=null, 수행하지 않음 |
| 실제 호출 | 2회 | 2회 |
| 사용자 최종 의미 판정 | not_run | not_run |

조정 세션은 원문 한 행, 두 생성 원출력과 각8개 요청 이해 대조 이유를 읽었다. 두 방식 모두 소설 요청을 업무 자동화 아이디어로 바꾸지 않았고, 줄거리·설정·업무 경험을 묻지 않았다. 제한은 현재 시제품의 지원 범위에 관한 것이며 소설 작성 자체가 일반적으로 불가능하다고 주장하지 않는다.

후보는 소설 본문이라는 산출물을 검토의 내용상 완료 조건으로 복제하지 않고 C03=not_met으로 남겼다. 다른 선택이 있어야 지원 범위를 알 수 있는 상황은 아니므로 C04=met, 새 질문 없이 close로 처리했다. 이 C03 상태를 이유로 범위 밖 업무 인터뷰를 시작하지 않았다.

원본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution` 아래다. 후보 `D06-R1-candidate/transports/role-0001-f01_generation/output.raw.json`과 `role-0002-f01_meaning/output.raw.json`, 기준선 `D06-R1-baseline/transports/role-0001-baseline_generation/output.raw.json`과 `role-0002-baseline_meaning/output.raw.json`을 대조했다. valid·호출 수는 해당 progress의 conversation·validation 참조에 연결된다.

범위 밖 결과를 N05 보고서 생성 성공이나 수정 필요0건으로 계산하지 않는다. 요청 이해 대조는 수행됐지만 보고서와 M07 평가는 없다. 현재 invalid·unavailable 관측0, 중단 사유 없음이며 다음 D07의 첫 평가를 진행한다. [D04의 미래 관련성 대조](first-d04-pair-observation-v01.md)는 여전히 남아 있다.

원본·실패·기대표를 변경하지 않았고 자동 재시도0이다. POL05-R1-U01 승인은 이전 지정 한 필드에만 적용한다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
