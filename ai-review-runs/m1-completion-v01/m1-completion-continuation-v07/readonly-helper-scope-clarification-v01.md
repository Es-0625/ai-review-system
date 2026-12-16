# 읽기 전용 확인 도구의 변경 범위 명확화

별도 명세 검토에서 새 `wholeflow-baseline-contract-entrypoint-v01/verify-adoption-readonly.mjs`가 폴더 부재 대상 변경 외에 원실험의 종료 수치도 읽어 검사한다는 점을 확인했다. 검토 의뢰의 ‘부재 대상만 변경’이라는 표현은 실제 허용 범위를 지나치게 좁게 적은 것이므로 여기에서 명확히 한다.

상위 계획은 원실험의17유효·1무효·138미실행·85호출 및 미완료 상태를 보존하도록 정했다. 새 도구9–11행은 원래 `driver-summary.json`을 읽어 이 값과 `execution_completed=false`를 assert한다. 기록을 수정하거나 새 원실험 결과·의미 판정·권한을 만드는 코드가 아니다. 따라서 이 추가 읽기 전용 보존 검사는 기존 요구 안의 적절한 구현으로 유지한다.

새 도구는 원래 adoption boundary와 prerequisite를 같은 경로·내용으로 재사용하며, 새 actual 폴더가 없는지 확인한 뒤 실제 경계 검증을 호출한다. 원래 helper·실패 종료 기록은 보존한다. ‘폴더 경로만 달라진 도구’라고 축약하지 않고 **새 폴더 조건 + 원실험 종료 상태 보존 확인 + 변경 없는 채택 경계 재검증**으로 설명한다.

이는 조정 역할이 기존 구현 범위를 명확히 한 기록이다. 새 사용자 의미 승인·D02 판단·기대표 변경·실제 실행·M1 완료 승인이 아니다. 제품 코드·고정 시험 소스 변경이나 재실행도 요청하지 않았다. 전체 user_final not_run·approval_expanded false·M1_complete false·D11 R3-B undetermined를 유지한다.
