# dev 근거 회수·범위 추출 — dev-04

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 42 |
| reference_stages | {'not_observed_or_excluded': 28, 'excluded_at_binding': 11, 'used_verified_business': 3} |
| state_tasks_with_gold_references | 25 |
| tasks_with_any_verified_gold_reference | 2 |
| tasks_with_all_gold_references_unused | 23 |
| tasks_with_all_gold_references_used | 1 |
| focus_status_counts | {'matched': 23, 'unresolved': 7, 'wrong_target': 4} |
| used_evidence_counts | {'correct_target': 5, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 4, 'mismatched': 0, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 1, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'matched': 4, 'not_applicable': 19, 'mismatched': 11} |
| scope_counts | {'matched': 2, 'mismatched': 1, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 2} |
| requirement_fit_counts | {'matched': 3, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 1, 'missing': 0, 'invalid': 0, 'not_applicable': 1} |
| requirement_summary_counts | {'matched': 3, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 381, 'missing': 0, 'invalid': 0, 'not_applicable': 24} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AP004 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AP009 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AP010 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AP013 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 1/2 |
| AP014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP016 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AP021 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AP022 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '대', 'part_label': '바깥쪽', 'expression': '바깥쪽 한 대'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AP023 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP024 | {'extent': 'part', 'quantity': 2, 'total': 6, 'unit': '개', 'part_label': '첫', 'expression': '여섯 개 중 첫 두 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AP025 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '아래쪽 칸', 'expression': '아래쪽 칸'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AP026 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AP027 | {'extent': 'whole', 'quantity': 2, 'total': 2, 'unit': '대', 'part_label': None, 'expression': '두 대 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AP029 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '단막극 대본', 'expression': '단막극 대본'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AP030 | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '개', 'part_label': None, 'expression': '3개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AP032 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AP033 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AP034 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AP043 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP044 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP047 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AP050 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP052 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '세트', 'part_label': None, 'expression': '열 세트 전부'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '세트', 'part_label': None, 'expression': '열 세트 전부'} | matched | 0/2 |
| AP055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AP057 | {'extent': 'part', 'quantity': 5, 'total': 12, 'unit': '부', 'part_label': '동요 대본', 'expression': '12부 가운데 동요 대본 5부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '12부 가운데 동요 대본 5부'} | mismatched | 0/2 |
| AP059 | {'extent': 'whole', 'quantity': 16, 'total': 16, 'unit': '곳', 'part_label': None, 'expression': '열여섯 곳 전부'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | mismatched | 0/1 |
| AP060 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AP063 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '개', 'part_label': None, 'expression': '여섯 개 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AP064 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP066 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AP067 | {'extent': 'part', 'quantity': 4, 'total': None, 'unit': '편', 'part_label': '짧은 낭독', 'expression': '짧은 낭독 네 편'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AP068 | {'extent': 'part', 'quantity': 3, 'total': 10, 'unit': '세트', 'part_label': '체인 실습용', 'expression': '열 세트 중 체인 실습용 세 세트'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '열 세트 중 체인 실습용 세 세트'} | mismatched | 0/2 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AP010/AO013/E021 | not_observed_or_excluded | [] | 모래종이 낭독 대본함에서 교정 전 원고를 외부로 가져가는 안은 같은 회의에서 반려됐다. |
| AP010/AO019/E029 | not_observed_or_excluded | [] | 회의에서는 교정 전 원고에 전화번호가 인쇄되어 있다는 이유로 모래종이 낭독 대본함의 교정 전 원고 반출 신청을 반려했다. |
| AP013/AO015/E023 | excluded_at_binding | ['different_or_unresolved_action'] | 모래종이 낭독 우체통 여름 공개분의 짧은 낭독 4편은 7월 17일에 음량 확인을 마쳤다. |
| AP013/AO015/E024 | used_verified_business | [] | 낭독 우체통 여름 공개 음원 전체의 음량 확인은 아직 끝나지 않았다. |
| AP014/AO001/E001 | not_observed_or_excluded | [] | 생활문화지원실은 등하교 시간에 북문 보행이 몰린다는 이유로 5월 7일 순회수리소의 북문 앞 운영을 불허했습니다. |
| AP022/AO033/E050 | not_observed_or_excluded | [] | 은결나루 우비회수함 두 대 중 안쪽 한 대는 9월 14일 기둥 옆에 설치했다. |
| AP022/AO033/E051 | not_observed_or_excluded | [] | 은결나루 우비 회수함 바깥쪽 한 대는 바닥 도장이 마르지 않아 9월 14일에는 설치하지 못했다. |
| AP023/AO019/E029 | not_observed_or_excluded | [] | 회의에서는 교정 전 원고에 전화번호가 인쇄되어 있다는 이유로 모래종이 낭독 대본함의 교정 전 원고 반출 신청을 반려했다. |
| AP024/AO003/E004 | not_observed_or_excluded | [] | 설치반은 오늘 순회수리소 안내판 여섯 개 중 첫 두 개를 광장 출입구 기둥에 달았다. |
| AP024/AO003/E005 | not_observed_or_excluded | [] | 순회수리소 안내판 여섯 개 전체 설치는 오늘 끝내지 못했다. |
| AP025/AO027/E041 | not_observed_or_excluded | [] | 은결나루 우비 빌림대 선반의 위쪽 칸 여덟 곳에 9월 9일 사이즈 표를 붙였다. |
| AP025/AO027/E042 | not_observed_or_excluded | [] | 우비 빌림대 선반의 아래쪽 칸에는 이날 사이즈 표를 붙이지 않았다. |
| AP026/AO005/E007 | not_observed_or_excluded | [] | 생활문화지원실은 6월 10일 솔개마루 순회수리소에 내준 광장 운영 허가를 취소했습니다. |
| AP026/AO011/E018 | not_observed_or_excluded | [] | 작은물결광장 기둥 보수가 시작되기 전인 6월 10일에 솔개마루 순회수리소의 광장 운영 허가가 취소됐습니다. |
| AP027/AO034/E052 | not_observed_or_excluded | [] | 시설 장부에는 은결나루 우비 회수함 두 대 전부의 대합실 출구 설치를 9월 16일에 마쳤다고 적혀 있다. |
| AP029/AO021/E032 | not_observed_or_excluded | [] | 모래종이 낭독대본함 보관용 원고 12부 가운데 동요 대본 5부에 7월 23일 라벨을 붙였다. |
| AP029/AO021/E033 | not_observed_or_excluded | [] | 낭독 대본함의 보관용 원고 중 단막극 대본의 라벨 부착은 오늘 하지 않았다. |
| AP032/AO013/E020 | not_observed_or_excluded | [] | 자료실 운영회의에서 7월 6일 모래종이 낭독 우체통의 여름 음원 공개에 동의했다. |
| AP032/AO020/E031 | not_observed_or_excluded | [] | 모래종이 낭독 우체통의 여름 음원 공개는 자료실 수화기에서 듣는 범위로 이미 허락을 받았다. |
| AP034/AO029/E045 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 지난달 은결나루 우비 회수함의 대합실 출구 배치는 관리소장이 허가했다. |
| AP034/AO032/E049 | excluded_at_binding | ['different_or_unresolved_target'] | 관리소장이 은결나루 우비 회수함의 대합실 출구 배치를 9월 10일자로 승인했다. |
| AP043/AO014/E022 | not_observed_or_excluded | [] | 관리자는 제출자에게 공개 범위를 새로 확인해야 한다며 모래종이 낭독 우체통 음원의 누리집 공개를 허락하지 않았다. |
| AP044/AO020/E030 | not_observed_or_excluded | [] | 자료실장은 연락처를 가린 모래종이 낭독 대본함의 교정본을 7월 9일 구름책방 교환장으로 반출하도록 결재했다. |
| AP047/AO005/E008 | used_verified_business | [] | 솔개마루 자전거 작업교실에는 5월 29일자로 아래층 공방 사용 허가를 내줬습니다. |
| AP047/AO008/E012 | used_verified_business | [] | 운영협의회에서 솔개마루 자전거 작업교실의 아래층 공방 사용을 5월 29일에 허가했다. |
| AP050/AO026/E040 | not_observed_or_excluded | [] | 나루관리소는 9월 24일 은결나루 우비 빌림대의 대합실 안내창구 옆 운영 허가를 철회했습니다. |
| AP052/AO009/E014 | excluded_at_binding | ['different_or_unresolved_target'] | 솔개마루 자전거 작업교실의 실습 공구 열 세트 중 체인 실습용 세 세트는 6월 2일 오전에 점검을 끝냈다. |
| AP052/AO009/E015 | not_observed_or_excluded | [] | 작업교실 실습 공구 열 세트 전체 점검은 오전 수업 전까지 마치지 못했다. |
| AP055/AO025/E039 | not_observed_or_excluded | [] | 은결나루 우비 회수함을 선착장 계단 아래에 두자는 안은 만조 때 발판까지 물이 차서 허가하지 않았다. |
| AP055/AO031/E047 | not_observed_or_excluded | [] | 9월 4일 회의에서 은결나루 우비 회수함의 선착장 계단 아래 배치에는 허가를 내주지 않았습니다. |
| AP057/AO021/E032 | excluded_at_binding | ['different_or_unresolved_action'] | 모래종이 낭독대본함 보관용 원고 12부 가운데 동요 대본 5부에 7월 23일 라벨을 붙였다. |
| AP057/AO021/E033 | not_observed_or_excluded | [] | 낭독 대본함의 보관용 원고 중 단막극 대본의 라벨 부착은 오늘 하지 않았다. |
| AP059/AO028/E043 | excluded_at_binding | ['different_or_unresolved_target'] | 은결나루 우비 빌림대 선반 열여섯 곳에 전부 사이즈 표를 붙이는 일을 9월 15일에 마쳤다는 작업확인서가 9월 19일 시설 창구에 접수됐다. |
| AP063/AO003/E004 | not_observed_or_excluded | [] | 설치반은 오늘 순회수리소 안내판 여섯 개 중 첫 두 개를 광장 출입구 기둥에 달았다. |
| AP063/AO003/E005 | not_observed_or_excluded | [] | 순회수리소 안내판 여섯 개 전체 설치는 오늘 끝내지 못했다. |
| AP064/AO011/E017 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 작업교실 야간 수업은 소음 기준을 먼저 확인하는 조건으로 검토 중이라 아직 허가 여부가 정해지지 않았습니다. |
| AP066/AO025/E038 | not_observed_or_excluded | [] | 나루관리소는 은결나루 우비 빌림대를 대합실 안내창구 옆에서 운영하도록 9월 4일 허용했다. |
| AP067/AO015/E023 | excluded_at_binding | ['different_or_unresolved_target'] | 모래종이 낭독 우체통 여름 공개분의 짧은 낭독 4편은 7월 17일에 음량 확인을 마쳤다. |
| AP067/AO015/E024 | excluded_at_binding | ['different_or_unresolved_target'] | 낭독 우체통 여름 공개 음원 전체의 음량 확인은 아직 끝나지 않았다. |
| AP067/AO024/E037 | excluded_at_binding | ['different_or_unresolved_target'] | 모래종이 낭독 우체통은 7월 17일 여름 공개분 중 짧은 낭독 4편의 음량 검사를 마쳤다. |
| AP068/AO009/E014 | excluded_at_binding | ['different_or_unresolved_target'] | 솔개마루 자전거 작업교실의 실습 공구 열 세트 중 체인 실습용 세 세트는 6월 2일 오전에 점검을 끝냈다. |
| AP068/AO009/E015 | not_observed_or_excluded | [] | 작업교실 실습 공구 열 세트 전체 점검은 오전 수업 전까지 마치지 못했다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AP013/AO015 | correct_target | matched | matched | matched | 낭독 우체통 여름 공개 음원 전체의 음량 확인은 아직 끝나지 않았다 |
| AP047/AO005 | correct_target | matched | not_applicable | matched | 솔개마루 자전거 작업교실에는 5월 29일자로 아래층 공방 사용 허가를 내줬습니다 |
| AP047/AO008 | correct_target | matched | not_applicable | matched | 운영협의회에서 솔개마루 자전거 작업교실의 아래층 공방 사용을 5월 29일에 허가했다 |
| AP053/AO034 | correct_target | matched | matched | not_applicable | 시설 장부에는 은결나루 우비 회수함 두 대 전부의 대합실 출구 설치를 9월 16일에 마쳤다고 적혀 있다 |
| AP058/AO015 | correct_target | unavailable | mismatched | unavailable | 모래종이 낭독 우체통 여름 공개분의 짧은 낭독 4편은 7월 17일에 음량 확인을 마쳤다 |

실제 반복 인용 그룹 0개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
