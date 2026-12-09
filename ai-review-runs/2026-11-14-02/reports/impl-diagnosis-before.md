# 변경 전 근거 회수·보고 진단

이전 저장 설명과 현재 dev의 질문/근거 함수만 대조했다. 새 holdout 열람·검색/점수 비교 실행은 0회다.

25질문의 기존 분할: 같은 업무 근거 사용 6, 미검증 인용만 사용 1(AF028), 근거 없음 18. 34참조는 업무 연결 확인 사용 7, 연결 단계 제외 17, 관찰·제외 양쪽 없음 10이다. 범위까지 확인한 엄격 회수 4/34와 혼합하지 않는다.

| 질문 | 기존 정답 참조 | 진단 |
| --- | --- | --- |
| AF001 | EV14-001:excluded_at_binding | 자료 위치 검토 메모가 질문 대상에 남음 |
| AF002 | EV14-003:excluded_at_binding | 승인된 뒤의 이름을 못 읽고 이번에를 대상으로 선택 |
| AF003 | EV14-011:excluded_at_binding; EV14-012:not_observed_or_excluded | 자료 위치·미지원 곡 수량이 대상에 남음; 끝나지 부정 술어 미관찰 |
| AF004 | EV14-006:not_observed_or_excluded; EV14-007:not_observed_or_excluded | 옮겼다고와 끝나지 상태 술어 미지원; 동관 부분 범위 미해결 |
| AF013 | EV14-029:excluded_at_binding | 자료 위치가 질문 대상에 남음; 승인 앞 동작 뒤 판본 수식도 별도 연결 한계 |
| AF014 | EV14-016:excluded_at_binding | 승인을 받지 못한 뒤의 실제 대상을 읽지 못함 |
| AF015 | EV14-024:excluded_at_binding | 현장일지 시점에는 자료 위치가 대상에 남음 |
| AF016 | EV14-028:excluded_at_binding | 동일 교체 동작 반복 시 앞의 이름 새벽을 버림; 날짜가 있는 조직 보고서 접수도 미지원 |
| AF025 | EV14-042:excluded_at_binding | 회신에서는 자료 위치가 대상에 남음; 거절했다는 승인 부정 미지원 |
| AF026 | EV14-045:used_verified_business | 정답 승인 근거 정상 사용; 비정답 AE016 거절했다 별도 상태 오판 |
| AF027 | EV14-034:excluded_at_binding | 결정서 자료 위치가 대상에 남음; 계획 보고 원문은 uncertain 유지 필요 |
| AF028 | EV14-046:not_observed_or_excluded | 끝나지 부정 술어 미지원으로 승인 양보절 선택; 재심 대상/승인 정의문 오회수 |
| AF037 | EV14-053:used_verified_business | 정답 승인 근거 정상 사용; 동점 순위/배경 점수는 범위 밖 |
| AF038 | EV14-063:excluded_at_binding | 승인된 뒤 대상을 읽지 못하고 별도로를 이름으로 선택 |
| AF039 | EV14-058:excluded_at_binding; EV14-059:excluded_at_binding | 확인 요청서만 보면 위치가 대상에 남음; 반복 점검은 앞 이름 손실 |
| AF040 | EV14-055:excluded_at_binding; EV14-056:not_observed_or_excluded | 반복 점검은 앞 이름 손실; 곳 수량·외항 부분 범위 미지원; 끝나지 미관찰 |
| AF049 | EV14-068:excluded_at_binding | 실행안에 함께 적힌 자료 설명이 대상에 남음 |
| AF050 | EV14-082:excluded_at_binding | 승인되지 않은 뒤의 실제 대상을 읽지 못함 |
| AF051 | EV14-075:used_verified_business; EV14-076:not_observed_or_excluded | uncertain 보고 인용 사용; 끝나지 부정 술어는 미관찰; 곳 범위 미지원 |
| AF052 | EV14-073:used_verified_business; EV14-080:used_verified_business | 보고 인용 사용하나 조직·도착/수령 기록 형식은 uncertain; 곳 범위 미지원 |
| AF058 | EV14-078:not_observed_or_excluded; EV14-079:not_observed_or_excluded | 붙여 쓴 이름/약칭 연결 한계; 설치했다고와 끝나지 술어 미관찰; 곳 범위 미지원 |
| AF061 | EV14-096:used_verified_business | 정답 승인 부정 근거 정상 사용 |
| AF062 | EV14-084:excluded_at_binding | 승인되지 않은 뒤의 대상을 못 읽고 이번에를 선택; 주지 않았다 부정도 미지원 |
| AF063 | EV14-098:not_observed_or_excluded; EV14-099:excluded_at_binding | 인수 메모 자료 위치; 정비했다고 술어 미지원; 이차 전언의 동작 생략; 판본/수량 혼동 |
| AF064 | EV14-090:used_verified_business; EV14-091:not_observed_or_excluded | 부분 보고 done 정상 사용; 전체 끝나지 술어 미관찰; 비정답 AE034 조직 완료보고 접수 오판 |

실제 보고 상태 오판 두 건은 AF024/AE010(끝났다고 남아 있다)과 AF064/AE034(조직의 완료 보고 접수)다. AF026/AE016의 승인을 거절했다는 별도의 승인 부정 오판이다. 세 후보 모두 해당 질문의 정답 문서는 아니며 인용 상태와 질문 조건 충족을 구분한다.

보완 설계: 자료 위치와 관형 상태 뒤 대상, 반복 동작의 명시 이름, 명시 과거 수행/끝나지 부정, 닫힌 명사 조합의 조직 보고자 및 전체 유한 보고/접수 구문을 각각 재현한다. 일반 자유 인명·임의 수식, 범위 계산·단위 확대, 판본·시점·점수·무정답 기능은 확대하지 않는다.

독립 주석·검사기는 수정하지 않는다. 현재 상태/범위/fit와 원문 인용·연결 정보는 계속 분리한다. 개별 과거 수행은 전체 완료로 승격하지 않는다. [원문·변경 전 함수 출력·해시](../../../PUBLICATION.md#omitted-evidence).
