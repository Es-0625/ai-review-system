# dev 근거 회수·범위 추출 — dev-02

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 34 |
| reference_stages | {'used_verified_business': 26, 'excluded_at_binding': 8} |
| state_tasks_with_gold_references | 25 |
| tasks_with_any_verified_gold_reference | 23 |
| tasks_with_all_gold_references_unused | 2 |
| tasks_with_all_gold_references_used | 18 |
| focus_status_counts | {'matched': 15, 'unresolved': 20} |
| used_evidence_counts | {'correct_target': 63, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 1, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 40, 'mismatched': 6, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 18, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 15, 'mismatched': 11, 'matched': 9} |
| scope_counts | {'matched': 20, 'mismatched': 17, 'conflicting_reference': 0, 'unavailable': 1, 'missing': 0, 'invalid': 0, 'not_applicable': 26} |
| requirement_fit_counts | {'matched': 43, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 18, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 39, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 378, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AF001 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF002 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF003 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '곡', 'part_label': None, 'expression': '여덟 곡 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 1/2 |
| AF004 | {'extent': 'part', 'quantity': 4, 'total': 12, 'unit': '개', 'part_label': '동관', 'expression': '상자 열두 개 중 동관 네 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '열두 개 중 동관 네 개'} | mismatched | 1/2 |
| AF011 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AF013 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AF014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF015 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 1/1 |
| AF016 | {'extent': 'whole', 'quantity': 18, 'total': 18, 'unit': '대', 'part_label': None, 'expression': '센서 열여덟 대 전체'} | {'extent': 'whole', 'quantity': 18, 'total': 18, 'unit': '대', 'part_label': None, 'expression': '열여덟 대 전체'} | matched | 1/1 |
| AF023 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AF024 | {'extent': 'whole', 'quantity': 24, 'total': 24, 'unit': '장', 'part_label': None, 'expression': '2판 카드 스물네 장 전체'} | {'extent': 'whole', 'quantity': 24, 'total': 24, 'unit': '장', 'part_label': None, 'expression': '스물네 장 전체'} | matched | 0/0 |
| AF025 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF026 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF027 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '개', 'part_label': None, 'expression': '조명 열 개 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '개', 'part_label': None, 'expression': '열 개 전체'} | matched | 1/1 |
| AF028 | {'extent': 'whole', 'quantity': 22, 'total': 22, 'unit': '건', 'part_label': None, 'expression': '스물두 건 전체'} | {'extent': 'whole', 'quantity': 22, 'total': 22, 'unit': '건', 'part_label': None, 'expression': '스물두 건 전체'} | matched | 1/1 |
| AF035 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AF037 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF038 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF039 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '곳', 'part_label': None, 'expression': '지점 아홉 곳 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 1/2 |
| AF040 | {'extent': 'part', 'quantity': 3, 'total': 9, 'unit': '곳', 'part_label': '외항', 'expression': '지점 아홉 곳 중 외항 세 곳'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 1/2 |
| AF047 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AF048 | {'extent': 'part', 'quantity': 4, 'total': None, 'unit': '개', 'part_label': '추가', 'expression': '추가 네 개'} | {'extent': 'unspecified', 'quantity': 4, 'total': None, 'unit': '개', 'part_label': None, 'expression': '네 개'} | mismatched | 0/0 |
| AF049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF050 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF051 | {'extent': 'whole', 'quantity': 4, 'total': 4, 'unit': '곳', 'part_label': None, 'expression': '네 곳 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 2/2 |
| AF052 | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '곳', 'part_label': None, 'expression': '스무 곳 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 2/2 |
| AF058 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '곳', 'part_label': '동쪽', 'expression': '동쪽 두 곳'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AF059 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AF060 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '세트', 'part_label': '추가', 'expression': '추가 두 세트'} | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '세트', 'part_label': None, 'expression': '두 세트'} | mismatched | 0/0 |
| AF061 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF062 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AF063 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '2판 전체'} | {'extent': 'whole', 'quantity': 2, 'total': 2, 'unit': '판', 'part_label': None, 'expression': '2판 전체'} | mismatched | 1/2 |
| AF064 | {'extent': 'part', 'quantity': 8, 'total': 24, 'unit': '장', 'part_label': '알레르기 구역', 'expression': '카드 스물네 장 중 알레르기 구역 여덟 장'} | {'extent': 'part', 'quantity': 8, 'total': 24, 'unit': '장', 'part_label': '알레르기 구역', 'expression': '스물네 장 중 알레르기 구역 여덟 장'} | matched | 2/2 |
| AF071 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AF072 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '2판 전체'} | {'extent': 'whole', 'quantity': 2, 'total': 2, 'unit': '판', 'part_label': None, 'expression': '2판 전체'} | mismatched | 0/0 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AF001/AE001/EV14-001 | used_verified_business | [] | 심의실은 달빛 이관 1판을 승인하지 않았다. 포장재 견적서에 습도 차단 항목이 빠졌기 때문이다. |
| AF002/AE002/EV14-003 | used_verified_business | [] | 기록관리심의회는 달빛 이관 2판을 승인했다. 효력 발생일은 2월 13일이다. |
| AF003/AE005/EV14-011 | excluded_at_binding | ['different_or_unresolved_target', 'different_or_unresolved_target'] | 바람 복원을 마쳤다는 구두 전언은 있었지만 발신 부서와 검사본이 확인되지 않아 완료 보고로 채택하지 않았다. |
| AF003/AE005/EV14-012 | used_verified_business | [] | 실무 확인 시점에 바람 복원 여덟 곡 전체의 복원은 끝나지 않았고, 두 곡의 청취 검사가 남아 있었다. |
| AF004/AE003/EV14-006 | used_verified_business | [] | 자료운영반은 달빛 이관 상자 열두 개 중 동관 네 개를 옮겼다고 보고했다. |
| AF004/AE003/EV14-007 | excluded_at_binding | ['different_or_unresolved_target'] | 달빛 이관 상자 열두 개 전체의 이관은 아직 끝나지 않았다. |
| AF013/AE011/EV14-029 | excluded_at_binding | ['different_or_unresolved_target', 'different_or_unresolved_target'] | 노을 종자 목록 정비의 개정판 2판은 추가 인쇄비가 확정되지 않아 승인을 받지 못했다. |
| AF014/AE007/EV14-016 | used_verified_business | [] | 시설조정회는 새벽 교체 1판에 승인을 내주지 않았다. 남온실 배선 경로를 보완하라는 결정이다. |
| AF015/AE009/EV14-024 | used_verified_business | [] | 숲길 보수를 끝냈다는 보고는 접수되지 않았고, 이 일지 작성자는 표지판의 현장 상태를 확인하지 못했다. |
| AF016/AE011/EV14-028 | used_verified_business | [] | 새벽 교체 센서 열여덟 대 전체의 교체를 완료했다는 온실관리반의 보고서가 5월 3일에 접수되었다. |
| AF025/AE016/EV14-042 | used_verified_business | [] | 회계심사반은 푸른상자 정산 1판의 승인을 거절했다. 수선비 영수증의 물품 구분이 빠져 있었다. |
| AF026/AE017/EV14-045 | used_verified_business | [] | 회계심사반은 증빙을 보완한 푸른상자 정산 2판을 승인했다. |
| AF027/AE013/EV14-034 | used_verified_business | [] | 작은무대 보강 조명 열 개 전체의 보강을 마쳤다는 보고는 현장 작업 후에 받을 계획이다. |
| AF028/AE017/EV14-046 | used_verified_business | [] | 다만 푸른상자 정산 스물두 건 전체의 정산은 아직 끝나지 않았고 최종 대조표의 확인이 남아 있다. |
| AF037/AE020/EV14-053 | used_verified_business | [] | 해양운영회의는 비상 통로와 분리된 별항 점검 2판을 승인했다. |
| AF038/AE024/EV14-063 | used_verified_business | [] | 모래 도색 변경판 2판은 8월 2일 항로조정회의의 승인을 받았다. |
| AF039/AE022/EV14-058 | excluded_at_binding | ['different_or_unresolved_target'] | 별항 점검 지점 아홉 곳 전체의 점검을 마쳤다는 말은 전달됐으나 보고 주체와 원문을 확인하지 못했다. |
| AF039/AE022/EV14-059 | used_verified_business | [] | 별항 점검의 정식 완료 보고가 접수됐다는 접수란 문구는 사실이 아니어서 지웠으며, 완료 여부는 확인 보류로 남겼다. |
| AF040/AE021/EV14-055 | used_verified_business | [] | 해상관측반은 별항 점검 지점 아홉 곳 중 외항 세 곳의 점검을 마쳤다고 보고했다. |
| AF040/AE021/EV14-056 | excluded_at_binding | ['different_or_unresolved_target'] | 별항 점검 지점 아홉 곳 전체의 점검은 아직 끝나지 않았다. |
| AF049/AE025/EV14-068 | used_verified_business | [] | 별도 시설인 둥지 반납함 설치, 약칭 둥지함 설치는 고정 방식이 정해지지 않아 승인받지 못했다. |
| AF050/AE030/EV14-082 | used_verified_business | [] | 느티 수리교실 교구 제작의 확대판 2판 제안은 재료 시험표가 없어 승인되지 않았다. |
| AF051/AE028/EV14-075 | used_verified_business | [] | 둥지함 설치 네 곳 전체를 마쳤다는 보고를 받았다는 문장은 출처가 없어 안내문에서 삭제했다. |
| AF051/AE028/EV14-076 | used_verified_business | [] | 현장 확인 결과 둥지함 설치 네 곳 전체의 설치는 끝나지 않았고 반납함은 아직 창고에 있었다. |
| AF052/AE027/EV14-073 | used_verified_business | [] | 고요 배치 스무 곳 전체의 배치를 완료했다는 마을물품반의 보고가 마을공유실에 도착했다. |
| AF052/AE029/EV14-080 | used_verified_business | [] | 참고 접수표에는 고요 배치 스무 곳 전체의 배치를 마쳤다는 보고가 수령된 것으로 기록되어 있다. |
| AF058/AE029/EV14-078 | excluded_at_binding | ['different_or_unresolved_target'] | 동네시설반은 둥지함 설치의 동쪽 두 곳을 설치했다고 보고했다. |
| AF058/AE029/EV14-079 | excluded_at_binding | ['different_or_unresolved_target'] | 둥지함 설치 네 곳 전체의 설치는 아직 끝나지 않았다. |
| AF061/AE035/EV14-096 | used_verified_business | [] | 들녘 식단 카드 개정 3판 제안은 그림 교체 근거가 없어 승인되지 않았다. |
| AF062/AE031/EV14-084 | used_verified_business | [] | 편집운영회의는 들녘 개정 1판에 승인을 주지 않았다. 재료 분류표의 출처 표시를 보완하도록 했다. |
| AF063/AE036/EV14-098 | used_verified_business | [] | 보관지원반은 다솜 라벨 2판의 시범 보관함 세 개 라벨을 정비했다고 보고했다. |
| AF063/AE036/EV14-099 | excluded_at_binding | ['different_or_unresolved_action', 'different_or_unresolved_action'] | 다솜 라벨 2판 전체를 마쳤다는 보고의 접수 여부는 확인되지 않아 완료 여부도 미확인으로 남겼다. |
| AF064/AE033/EV14-090 | used_verified_business | [] | 카드편집반은 들녘 개정 카드 스물네 장 중 알레르기 구역 여덟 장의 개정을 마쳤다고 보고했다. |
| AF064/AE033/EV14-091 | used_verified_business | [] | 들녘 개정 카드 스물네 장 전체의 개정은 아직 끝나지 않았다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AF001/AE001 | correct_target | matched | not_applicable | matched | 심의실은 달빛 이관 1판을 승인하지 않았다 |
| AF001/AE002 | correct_target | matched | not_applicable | matched | 기록관리심의회는 달빛 이관 2판을 승인했다 |
| AF002/AE001 | correct_target | matched | not_applicable | matched | 심의실은 달빛 이관 1판을 승인하지 않았다 |
| AF002/AE002 | correct_target | matched | not_applicable | matched | 기록관리심의회는 달빛 이관 2판을 승인했다 |
| AF003/AE005 | correct_target | unavailable | mismatched | unavailable | 실무 확인 시점에 바람 복원 여덟 곡 전체의 복원은 끝나지 않았고 |
| AF003/AE006 | correct_target | unavailable | mismatched | unavailable | 보존기술실은 바람 복원 여덟 곡 전체의 복원을 마쳤다고 보고했고, 음향지원실이 그 보고서를 수령했다 |
| AF004/AE003 | correct_target | unavailable | mismatched | unavailable | 자료운영반은 달빛 이관 상자 열두 개 중 동관 네 개를 옮겼다고 보고했다 |
| AF014/AE007 | correct_target | matched | not_applicable | matched | 시설조정회는 새벽 교체 1판에 승인을 내주지 않았다 |
| AF015/AE009 | correct_target | matched | matched | matched | 숲길 보수를 끝냈다는 보고는 접수되지 않았고 |
| AF015/AE010 | correct_target | unavailable | mismatched | unavailable | 숲길 보수 표지판 일곱 곳 전체의 보수를 마쳤다는 현장반 보고가 경관관리실로 들어왔다 |
| AF015/AE012 | correct_target | unavailable | mismatched | unavailable | 비교 자료에는 숲길 보수 표지판 일곱 곳 전체의 보수를 마쳤다는 경관관리실 접수 기록이 있다 |
| AF016/AE011 | correct_target | matched | matched | matched | 새벽 교체 센서 열여덟 대 전체의 교체를 완료했다는 온실관리반의 보고서가 5월 3일에 접수되었다 |
| AF024/AE007 | correct_target | mismatched | matched | matched | 종자관리팀은 노을 목록의 초판 카드 스무 장 전체를 정비했다고 보고했다 |
| AF024/AE010 | correct_target | matched | matched | matched | 참고용 납품대장에는 노을 목록 초판 카드 스무 장 전체의 정비가 끝났다고 남아 있다 |
| AF024/AE012 | correct_target | matched | matched | matched | 노을 목록 2판 카드 스물네 장 전체의 정비 완료 보고는 5월 말에 낼 예정이며 |
| AF025/AE013 | correct_target | matched | not_applicable | matched | 함께 올라온 푸른상자 의상 대여 정산, 약칭 푸른상자 정산은 반납 확인서가 없어 승인되지 않았다 |
| AF025/AE015 | correct_target | matched | not_applicable | matched | 푸른상자 정산을 승인했다고 가정한 회계 예시문은 교육용이며 |
| AF025/AE015 | correct_target | matched | not_applicable | matched | 푸른상자 정산을 승인했다고 가정한 회계 예시문은 교육용이며 실제 승인 기록으로 사용하지 않는다 |
| AF025/AE016 | correct_target | matched | not_applicable | matched | 회계심사반은 푸른상자 정산 1판의 승인을 거절했다 |
| AF025/AE017 | correct_target | matched | not_applicable | matched | 회계심사반은 증빙을 보완한 푸른상자 정산 2판을 승인했다 |
| AF026/AE013 | correct_target | matched | not_applicable | matched | 함께 올라온 푸른상자 의상 대여 정산, 약칭 푸른상자 정산은 반납 확인서가 없어 승인되지 않았다 |
| AF026/AE015 | correct_target | matched | not_applicable | matched | 푸른상자 정산을 승인했다고 가정한 회계 예시문은 교육용이며 |
| AF026/AE015 | correct_target | matched | not_applicable | matched | 푸른상자 정산을 승인했다고 가정한 회계 예시문은 교육용이며 실제 승인 기록으로 사용하지 않는다 |
| AF026/AE016 | correct_target | matched | not_applicable | matched | 회계심사반은 푸른상자 정산 1판의 승인을 거절했다 |
| AF026/AE017 | correct_target | matched | not_applicable | matched | 회계심사반은 증빙을 보완한 푸른상자 정산 2판을 승인했다 |
| AF027/AE013 | correct_target | matched | matched | matched | 작은무대 보강 조명 열 개 전체의 보강을 마쳤다는 보고는 현장 작업 후에 받을 계획이다 |
| AF027/AE014 | correct_target | mismatched | matched | matched | 무대기술반은 작은무대 보강 조명 열 개 중 앞줄 네 개의 보강을 마쳤다고 기술지원실에 보고했다 |
| AF027/AE014 | correct_target | matched | matched | matched | 작은무대 보강 조명 열 개 전체의 보강은 끝나지 않았으며 |
| AF027/AE015 | correct_target | mismatched | matched | matched | 작은무대 보강 조명 열 개 전체의 보강을 끝냈다는 무대기술반의 완료 보고가 접수되었다 |
| AF027/AE017 | correct_target | mismatched | matched | matched | 참고란에는 작은무대 보강 조명 열 개 전체의 보강을 마쳤다는 기술지원실의 접수 사실이 적혀 있다 |
| AF028/AE016 | correct_target | matched | matched | matched | 푸른상자 정산 스물두 건 전체의 정산은 아직 끝나지 않았다 |
| AF028/AE017 | correct_target | matched | matched | matched | 다만 푸른상자 정산 스물두 건 전체의 정산은 아직 끝나지 않았고 |
| AF028/AE018 | correct_target | mismatched | matched | mismatched | 정산지원반은 푸른상자 정산 스물두 건 전체의 정산을 마쳤다고 회계지원실에 보고했다 |
| AF037/AE019 | correct_target | matched | not_applicable | matched | 해양운영회의는 별항 점검을 승인하지 않았다 |
| AF037/AE020 | correct_target | matched | not_applicable | matched | 해양운영회의는 비상 통로와 분리된 별항 점검 2판을 승인했다 |
| AF038/AE021 | correct_target | mismatched | not_applicable | mismatched | 승인부 사본에는 모래 부표 도색의 초판 도색안이 6월 25일 승인됐다고 적혀 있다 |
| AF038/AE024 | correct_target | matched | not_applicable | matched | 모래 도색 변경판 2판은 8월 2일 항로조정회의의 승인을 받았다 |
| AF039/AE020 | unannotated | unavailable | unavailable | unavailable | 별항 수질 측정망 점검의 수정안은 승선 장소를 흰돌 선착장 동편으로 옮겼다 |
| AF039/AE022 | correct_target | matched | matched | matched | 별항 점검의 정식 완료 보고가 접수됐다는 접수란 문구는 사실이 아니어서 지웠으며, 완료 여부는 확인 보류로 남겼다 |
| AF040/AE021 | correct_target | unavailable | mismatched | unavailable | 해상관측반은 별항 점검 지점 아홉 곳 중 외항 세 곳의 점검을 마쳤다고 보고했다 |
| AF049/AE025 | correct_target | matched | not_applicable | matched | 별도 시설인 둥지 반납함 설치, 약칭 둥지함 설치는 고정 방식이 정해지지 않아 승인받지 못했다 |
| AF050/AE026 | correct_target | matched | not_applicable | matched | 느티 수리교실 교구 제작, 약칭 느티 제작의 재료안은 교육협의회의 승인을 받았다 |
| AF050/AE030 | correct_target | matched | not_applicable | matched | 느티 수리교실 교구 제작의 확대판 2판 제안은 재료 시험표가 없어 승인되지 않았다 |
| AF051/AE028 | correct_target | unavailable | mismatched | unavailable | 둥지함 설치 네 곳 전체를 마쳤다는 보고를 받았다는 문장은 출처가 없어 안내문에서 삭제했다 |
| AF051/AE028 | correct_target | unavailable | mismatched | unavailable | 현장 확인 결과 둥지함 설치 네 곳 전체의 설치는 끝나지 않았고 |
| AF051/AE029 | correct_target | unavailable | mismatched | unavailable | 둥지함 설치 네 곳 전체의 설치는 아직 끝나지 않았다 |
| AF051/AE030 | correct_target | unavailable | mismatched | unavailable | 동네시설반은 둥지함 설치 네 곳 전체의 설치를 마쳤다고 마을공유실에 보고했다 |
| AF052/AE025 | correct_target | unavailable | mismatched | unavailable | 고요 배치 스무 곳 전체의 배치를 마쳤다는 보고는 8월 하순에 받을 계획이다 |
| AF052/AE026 | correct_target | unavailable | mismatched | unavailable | 마을물품반은 고요 배치 스무 곳 중 중앙광장 다섯 곳의 배치를 마쳤다고 보고했다 |
| AF052/AE026 | correct_target | unavailable | mismatched | unavailable | 고요 배치 스무 곳 전체의 배치는 아직 완료되지 않았다 |
| AF052/AE027 | correct_target | unavailable | mismatched | unavailable | 고요 배치 스무 곳 전체의 배치를 완료했다는 마을물품반의 보고가 마을공유실에 도착했다 |
| AF052/AE029 | correct_target | unavailable | mismatched | unavailable | 참고 접수표에는 고요 배치 스무 곳 전체의 배치를 마쳤다는 보고가 수령된 것으로 기록되어 있다 |
| AF061/AE035 | correct_target | matched | not_applicable | matched | 들녘 식단 카드 개정 3판 제안은 그림 교체 근거가 없어 승인되지 않았다 |
| AF062/AE031 | correct_target | matched | not_applicable | matched | 편집운영회의는 들녘 개정 1판에 승인을 주지 않았다 |
| AF062/AE032 | correct_target | matched | not_applicable | matched | 편집운영회의는 출처 표시를 보완한 들녘 개정 2판을 승인했다 |
| AF062/AE035 | correct_target | matched | not_applicable | matched | 들녘 식단 카드 개정 3판 제안은 그림 교체 근거가 없어 승인되지 않았다 |
| AF063/AE031 | correct_target | matched | matched | matched | 보관지원실은 다솜 보관함 라벨 정비, 약칭 다솜 라벨의 보관함 열한 개 전체 라벨을 정비했다고 보고했다 |
| AF063/AE036 | correct_target | unavailable | mismatched | unavailable | 보관지원반은 다솜 라벨 2판의 시범 보관함 세 개 라벨을 정비했다고 보고했다 |
| AF064/AE032 | correct_target | matched | matched | matched | 들녘 개정 카드 스물네 장 전체의 개정을 끝냈다는 보고는 교정 작업 뒤인 9월 25일에 낼 예정이다 |
| AF064/AE033 | correct_target | matched | matched | matched | 카드편집반은 들녘 개정 카드 스물네 장 중 알레르기 구역 여덟 장의 개정을 마쳤다고 보고했다 |
| AF064/AE033 | correct_target | matched | matched | matched | 들녘 개정 카드 스물네 장 전체의 개정은 아직 끝나지 않았다 |
| AF064/AE034 | correct_target | matched | matched | matched | 들녘 개정 2판 카드 스물네 장 전체의 개정을 마쳤다는 카드편집반의 완료 보고가 접수되었다 |
| AF072/AE031 | correct_target | matched | matched | mismatched | 보관지원실은 다솜 보관함 라벨 정비, 약칭 다솜 라벨의 보관함 열한 개 전체 라벨을 정비했다고 보고했다 |
| AF072/AE036 | correct_target | unavailable | mismatched | unavailable | 보관지원반은 다솜 라벨 2판의 시범 보관함 세 개 라벨을 정비했다고 보고했다 |

실제 반복 인용 그룹 10개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
