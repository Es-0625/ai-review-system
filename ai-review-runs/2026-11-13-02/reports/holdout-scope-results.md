# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 73 |
| reference_stages | {'not_observed_or_excluded': 22, 'excluded_at_binding': 35, 'used_verified_business': 16} |
| state_tasks_with_gold_references | 43 |
| tasks_with_any_verified_gold_reference | 11 |
| tasks_with_all_gold_references_unused | 32 |
| tasks_with_all_gold_references_used | 7 |
| focus_status_counts | {'wrong_target': 9, 'unresolved': 28, 'matched': 13, 'ambiguous': 1} |
| used_evidence_counts | {'correct_target': 37, 'wrong_target': 3, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 21, 'mismatched': 4, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 15, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 19, 'mismatched': 16, 'matched': 16} |
| scope_counts | {'matched': 15, 'mismatched': 12, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 13} |
| requirement_fit_counts | {'matched': 22, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 15, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 22, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 587, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AD001 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD002 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AD003 | {'extent': 'unspecified', 'quantity': 6, 'total': None, 'unit': '쪽', 'part_label': None, 'expression': '여섯 쪽'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD004 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | matched | 2/2 |
| AD005 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | matched | 0/1 |
| AD006 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | matched | 0/1 |
| AD010 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '묶음', 'part_label': None, 'expression': '열 묶음 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/4 |
| AD011 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AD013 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AD014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/3 |
| AD015 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '대', 'part_label': None, 'expression': '열두 대 전체'} | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '대', 'part_label': None, 'expression': '열두 대 전체'} | matched | 0/2 |
| AD016 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD018 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD019 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AD022 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 0/1 |
| AD023 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 0/0 |
| AD025 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD026 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/4 |
| AD027 | {'extent': 'part', 'quantity': 4, 'total': None, 'unit': '석', 'part_label': '입구 쪽', 'expression': '입구 쪽 네 석'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD028 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '면', 'part_label': None, 'expression': '여섯 면 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/4 |
| AD029 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '면', 'part_label': None, 'expression': '여섯 면 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD030 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '면', 'part_label': None, 'expression': '여섯 면 전체'} | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '면', 'part_label': None, 'expression': '여섯 면 전체'} | matched | 0/1 |
| AD034 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |
| AD035 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AD037 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD038 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 3/3 |
| AD039 | {'extent': 'part', 'quantity': 3, 'total': 8, 'unit': '회선', 'part_label': '북쪽', 'expression': '여덟 회선 중 북쪽 세 회선'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 1/2 |
| AD040 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '회선', 'part_label': None, 'expression': '여덟 회선 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 2/2 |
| AD041 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD042 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD043 | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '대', 'part_label': None, 'expression': '두 대'} | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '대', 'part_label': None, 'expression': '두 대'} | matched | 1/1 |
| AD046 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '산책로 입구분', 'expression': '산책로 입구분'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD047 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AD049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD050 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |
| AD051 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '쌀가루 메뉴군', 'expression': '쌀가루 메뉴군'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 1/2 |
| AD052 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 1/1 |
| AD054 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '종', 'part_label': None, 'expression': '열 종 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '종', 'part_label': None, 'expression': '열 종 전체'} | matched | 1/1 |
| AD055 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AD058 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '종', 'part_label': None, 'expression': '열 종 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '종', 'part_label': None, 'expression': '열 종 전체'} | matched | 0/2 |
| AD059 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AD060 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '쌀가루 메뉴군', 'expression': '쌀가루 메뉴군'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AD061 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AD062 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AD063 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '칸', 'part_label': '저녁용', 'expression': '저녁용 세 칸'} | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '칸', 'part_label': None, 'expression': '세 칸'} | mismatched | 0/3 |
| AD064 | {'extent': 'part', 'quantity': 3, 'total': 9, 'unit': '칸', 'part_label': '오전용', 'expression': '아홉 칸 중 오전용 세 칸'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AD066 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '칸', 'part_label': None, 'expression': '아홉 칸 전체'} | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '칸', 'part_label': None, 'expression': '아홉 칸 전체'} | matched | 1/1 |
| AD067 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AD070 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AD071 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AD072 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '칸', 'part_label': '저녁용', 'expression': '저녁용 세 칸'} | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '칸', 'part_label': None, 'expression': '세 칸'} | mismatched | 0/0 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AD001/AC003/EV0009 | not_observed_or_excluded | [] | 최종 결재는 9월 9일자로 승인됐다. |
| AD002/AC001/EV0001 | excluded_at_binding | ['different_or_unresolved_target'] | 해봄기록연구소 구술녹음 이관은 이번 회의에서 승인되지 않았다. |
| AD002/AC002/EV0005 | excluded_at_binding | ['different_or_unresolved_target'] | 구술녹음 이관의 수정안도 아직 승인받지 못했다. |
| AD003/AC003/EV0011 | excluded_at_binding | ['different_or_unresolved_target'] | 스캔대장 여섯 쪽의 정비를 마쳤다는 담당자 보고가 접수됐다. |
| AD004/AC005/EV0017 | used_verified_business | [] | 구술녹음 열 묶음 전체의 이관을 완료했다. |
| AD004/AC006/EV0021 | used_verified_business | [] | 구술녹음 열 묶음 전체의 이관이 끝났다고 인수 담당자가 보고했다. |
| AD005/AC002/EV0006 | excluded_at_binding | ['different_or_unresolved_target'] | 구술녹음 열 묶음 전체의 이관을 9월 18일에 완료할 예정이다. |
| AD006/AC006/EV0021 | excluded_at_binding | ['different_or_unresolved_target'] | 구술녹음 열 묶음 전체의 이관이 끝났다고 인수 담당자가 보고했다. |
| AD010/AC001/EV0002 | not_observed_or_excluded | [] | 구술녹음 열 묶음 전체의 이관은 아직 완료되지 않았다. |
| AD010/AC003/EV0010 | not_observed_or_excluded | [] | 열 묶음 전체의 이관은 이날 기준으로 완료되지 않았다. |
| AD010/AC004/EV0014 | not_observed_or_excluded | [] | 구술녹음 열 묶음 중 첫 네 묶음의 이관을 마쳤다. |
| AD010/AC004/EV0015 | not_observed_or_excluded | [] | 구술녹음 열 묶음 전체의 이관은 끝나지 않았다. |
| AD013/AC011/EV0044 | excluded_at_binding | ['different_or_unresolved_target'] | 충전구 표지 부착의 추가안은 승인받지 못했다. |
| AD013/AC012/EV0048 | excluded_at_binding | ['different_or_unresolved_target', 'different_or_unresolved_target'] | 충전구 표지 부착 추가안의 승인은 보류돼 미승인 상태다. |
| AD014/AC009/EV0033 | excluded_at_binding | ['different_or_unresolved_target'] | 해당 장착안의 결재는 8월 10일 승인됐다. |
| AD014/AC010/EV0037 | used_verified_business | [] | 저온차량 감지기 장착은 승인된 실행안에 따른다. |
| AD014/AC011/EV0042 | used_verified_business | [] | 저온차량 감지기 장착의 실행안은 승인된 상태다. |
| AD015/AC010/EV0038 | excluded_at_binding | ['different_or_unresolved_target'] | 감지기 열두 대 중 오전반 다섯 대의 장착을 완료했다. |
| AD015/AC010/EV0039 | not_observed_or_excluded | [] | 감지기 열두 대 전체의 장착은 아직 끝나지 않았다. |
| AD016/AC012/EV0047 | not_observed_or_excluded | [] | 충전구 표지 전체의 부착은 아직 완료되지 않았다. |
| AD018/AC009/EV0033 | excluded_at_binding | ['different_or_unresolved_target'] | 해당 장착안의 결재는 8월 10일 승인됐다. |
| AD019/AC009/EV0035 | not_observed_or_excluded | [] | 운행일지 네 권의 전환이 끝났다는 운영 담당자의 보고가 있다. |
| AD022/AC011/EV0043 | excluded_at_binding | ['different_or_unresolved_target'] | 운행일지 전체의 전환은 완료되지 않았다. |
| AD025/AC015/EV0057 | not_observed_or_excluded | [] | 설치안의 최종 결재가 7월 8일 승인됐다. |
| AD026/AC014/EV0055 | excluded_at_binding | ['different_or_unresolved_target'] | 대기석 재배치는 정식 승인을 받지 못했다. |
| AD026/AC015/EV0060 | excluded_at_binding | ['different_or_unresolved_target'] | 대기석 재배치는 여전히 미승인 상태다. |
| AD026/AC017/EV0068 | excluded_at_binding | ['different_or_unresolved_target'] | 대기석 재배치의 정식 승인은 아직 나지 않았다. |
| AD026/AC018/EV0071 | excluded_at_binding | ['different_or_unresolved_target'] | 대기석 재배치는 이 기록 시점에도 승인되지 않았다. |
| AD027/AC016/EV0064 | excluded_at_binding | ['different_or_unresolved_target'] | 대기석의 입구 쪽 네 석 재배치는 끝났다. |
| AD028/AC013/EV0050 | not_observed_or_excluded | [] | 촉각안내판 여섯 면 전체의 설치는 완료되지 않았다. |
| AD028/AC015/EV0058 | not_observed_or_excluded | [] | 여섯 면 전체의 설치는 이 날짜까지 끝나지 않았다. |
| AD028/AC016/EV0062 | not_observed_or_excluded | [] | 촉각안내판 여섯 면 중 동쪽 두 면의 설치를 마쳤다. |
| AD028/AC016/EV0063 | not_observed_or_excluded | [] | 촉각안내판 여섯 면 전체의 설치는 완료되지 않았다. |
| AD029/AC014/EV0054 | not_observed_or_excluded | [] | 촉각안내판 여섯 면 전체의 설치를 7월 16일 마칠 예정이다. |
| AD030/AC018/EV0069 | excluded_at_binding | ['different_or_unresolved_target'] | 촉각안내판 여섯 면 전체의 설치가 끝났다고 시설 담당자가 보고했다. |
| AD034/AC015/EV0057 | excluded_at_binding | ['different_or_unresolved_target'] | 설치안의 최종 결재가 7월 8일 승인됐다. |
| AD034/AC016/EV0061 | excluded_at_binding | ['different_or_unresolved_target'] | 촉각안내판 설치는 정식 승인을 받은 업무다. |
| AD034/AC017/EV0066 | excluded_at_binding | ['different_or_unresolved_target'] | 촉각안내판 설치 최종안은 승인된 상태다. |
| AD037/AC020/EV0077 | excluded_at_binding | ['different_or_unresolved_target'] | 관측신호 회선 전환의 승인 여부는 문서에서 확인되지 않는다. |
| AD038/AC020/EV0079 | used_verified_business | [] | 탐방로 센서 회수는 현장관리회의가 승인했다. |
| AD038/AC023/EV0092 | used_verified_business | [] | 탐방로 센서 회수는 정식 승인을 받은 업무다. |
| AD038/AC024/EV0096 | used_verified_business | [] | 탐방로 센서 회수의 실행안은 승인된 상태다. |
| AD039/AC022/EV0086 | used_verified_business | [] | 관측신호 여덟 회선 중 북쪽 세 회선의 전환을 마쳤다. |
| AD039/AC022/EV0087 | excluded_at_binding | ['different_or_unresolved_target'] | 관측신호 여덟 회선 전체의 전환은 완료되지 않았다. |
| AD040/AC023/EV0089 | used_verified_business | [] | 관측신호 여덟 회선 전체의 전환을 완료했다. |
| AD040/AC024/EV0093 | used_verified_business | [] | 관측신호 여덟 회선 전체의 전환이 끝났다고 관측실 담당자가 보고했다. |
| AD041/AC021/EV0081 | excluded_at_binding | ['different_or_unresolved_target'] | 회선 전환안의 결재는 6월 9일 승인됐다. |
| AD042/AC024/EV0095 | not_observed_or_excluded | [] | 탐방로 센서 전체의 회수는 완료되지 않았다. |
| AD043/AC021/EV0083 | used_verified_business | [] | 수위계 두 대의 보정을 완료했다는 계측 담당자의 보고가 있다. |
| AD046/AC022/EV0088 | excluded_at_binding | ['different_or_unresolved_target'] | 탐방로 센서의 산책로 입구분 회수는 끝났다. |
| AD049/AC026/EV0101 | excluded_at_binding | ['different_or_unresolved_action'] | 알레르기 표기 개정안의 승인 여부는 회신에 명시되지 않았다. |
| AD050/AC027/EV0105 | excluded_at_binding | ['different_or_unresolved_target'] | 표기 개정안은 5월 11일자로 승인됐다. |
| AD050/AC028/EV0109 | excluded_at_binding | ['different_or_unresolved_target'] | 알레르기 표기 개정은 정식 승인을 받은 업무다. |
| AD050/AC029/EV0114 | excluded_at_binding | ['different_or_unresolved_target'] | 알레르기 표기 개정 최종안은 승인된 상태다. |
| AD051/AC028/EV0110 | used_verified_business | [] | 알레르기 표기의 쌀가루 메뉴군 개정을 마쳤다. |
| AD051/AC028/EV0111 | not_observed_or_excluded | [] | 알레르기 표기 열 종 전체의 개정은 끝나지 않았다. |
| AD052/AC030/EV0119 | used_verified_business | [] | 조리교육 자료 전체의 배포는 완료되지 않았다. |
| AD054/AC030/EV0117 | used_verified_business | [] | 알레르기 표기 열 종 전체의 개정이 끝났다고 현장 담당자가 보고했다. |
| AD055/AC027/EV0107 | not_observed_or_excluded | [] | 식판 회수함 세 칸의 재배치를 마쳤다는 시설 담당자의 보고가 있다. |
| AD058/AC029/EV0113 | excluded_at_binding | ['different_or_unresolved_target'] | 알레르기 표기 열 종 전체의 개정을 완료했다. |
| AD058/AC030/EV0117 | excluded_at_binding | ['different_or_unresolved_target'] | 알레르기 표기 열 종 전체의 개정이 끝났다고 현장 담당자가 보고했다. |
| AD061/AC032/EV0127 | excluded_at_binding | ['different_or_unresolved_target'] | 대여물품 목록 정비는 운영 책임자가 승인했다. |
| AD062/AC031/EV0121 | used_verified_business | [] | 예약함 전환안은 이번 협의에서 승인되지 않았다. |
| AD062/AC032/EV0125 | excluded_at_binding | ['different_or_unresolved_target'] | 예약함 전환 보완안은 아직 승인받지 못했다. |
| AD063/AC034/EV0134 | excluded_at_binding | ['different_or_unresolved_target'] | 예약함 아홉 칸 중 오전용 세 칸의 전환을 마쳤다. |
| AD063/AC034/EV0135 | not_observed_or_excluded | [] | 예약함 아홉 칸 전체의 전환은 끝나지 않았다. |
| AD063/AC034/EV0136 | excluded_at_binding | ['different_or_unresolved_target'] | 예약함 저녁용 세 칸의 전환은 완료했을 것으로 추정한다. |
| AD064/AC034/EV0134 | not_observed_or_excluded | [] | 예약함 아홉 칸 중 오전용 세 칸의 전환을 마쳤다. |
| AD064/AC034/EV0135 | not_observed_or_excluded | [] | 예약함 아홉 칸 전체의 전환은 끝나지 않았다. |
| AD064/AC034/EV0136 | not_observed_or_excluded | [] | 예약함 저녁용 세 칸의 전환은 완료했을 것으로 추정한다. |
| AD066/AC036/EV0142 | used_verified_business | [] | 예약함 아홉 칸 전체의 전환이 끝났다고 접수 담당자가 보고했다. |
| AD067/AC033/EV0131 | excluded_at_binding | ['different_or_unresolved_target'] | 무대조명 두 회로의 점검을 마쳤다는 시설 담당자의 보고가 있다. |
| AD070/AC036/EV0144 | not_observed_or_excluded | [] | 대여물품 목록 전체의 정비는 완료되지 않았다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AD004/AC001 | correct_target | matched | matched | matched | 구술녹음 열 묶음 전체의 이관은 아직 완료되지 않았다 |
| AD004/AC002 | correct_target | matched | matched | matched | 구술녹음 열 묶음 전체의 이관을 9월 18일에 완료할 예정이다 |
| AD004/AC004 | correct_target | matched | matched | matched | 구술녹음 열 묶음 중 첫 네 묶음의 이관을 마쳤다 |
| AD004/AC005 | correct_target | matched | matched | matched | 구술녹음 열 묶음 전체의 이관을 완료했다 |
| AD004/AC006 | correct_target | mismatched | matched | mismatched | 구술녹음 열 묶음 전체의 이관이 끝났다고 인수 담당자가 보고했다 |
| AD014/AC007 | correct_target | matched | not_applicable | matched | 저온차량 감지기 장착은 비용 근거가 부족해 승인되지 않았다 |
| AD014/AC008 | correct_target | matched | not_applicable | matched | 저온차량 감지기 장착의 승인 여부는 회신만으로 판단하기 어렵다 |
| AD014/AC010 | correct_target | matched | not_applicable | matched | 저온차량 감지기 장착은 승인된 실행안에 따른다 |
| AD014/AC011 | correct_target | matched | not_applicable | matched | 저온차량 감지기 장착의 실행안은 승인된 상태다 |
| AD037/AC020 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 센서 회수는 현장관리회의가 승인했다 |
| AD037/AC023 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 센서 회수는 정식 승인을 받은 업무다 |
| AD037/AC024 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 센서 회수의 실행안은 승인된 상태다 |
| AD038/AC020 | correct_target | matched | not_applicable | matched | 탐방로 센서 회수는 현장관리회의가 승인했다 |
| AD038/AC023 | correct_target | matched | not_applicable | matched | 탐방로 센서 회수는 정식 승인을 받은 업무다 |
| AD038/AC024 | correct_target | matched | not_applicable | matched | 탐방로 센서 회수의 실행안은 승인된 상태다 |
| AD039/AC022 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 중 북쪽 세 회선의 전환을 마쳤다 |
| AD040/AC019 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 전체의 전환은 완료되지 않았다 |
| AD040/AC022 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 중 북쪽 세 회선의 전환을 마쳤다 |
| AD040/AC022 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 전체의 전환은 완료되지 않았다 |
| AD040/AC023 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 전체의 전환을 완료했다 |
| AD040/AC024 | correct_target | unavailable | mismatched | unavailable | 관측신호 여덟 회선 전체의 전환이 끝났다고 관측실 담당자가 보고했다 |
| AD043/AC019 | correct_target | matched | matched | matched | 수위계 두 대의 보정을 마쳤다 |
| AD043/AC021 | correct_target | mismatched | matched | matched | 수위계 두 대의 보정을 완료했다는 계측 담당자의 보고가 있다 |
| AD050/AC025 | correct_target | matched | not_applicable | matched | 알레르기 표기 개정안은 이번 검토에서 승인되지 않았다 |
| AD050/AC026 | correct_target | matched | not_applicable | matched | 알레르기 표기 개정안의 승인 여부는 회신에 명시되지 않았다 |
| AD051/AC028 | correct_target | unavailable | mismatched | unavailable | 알레르기 표기의 쌀가루 메뉴군 개정을 마쳤다 |
| AD052/AC028 | correct_target | unavailable | mismatched | unavailable | 조리교육 자료의 야간반분 배포를 완료했다 |
| AD052/AC030 | correct_target | matched | matched | matched | 조리교육 자료 전체의 배포는 완료되지 않았다 |
| AD054/AC025 | correct_target | matched | matched | matched | 알레르기 표기 열 종 전체의 개정은 완료되지 않았다 |
| AD054/AC028 | correct_target | unavailable | mismatched | unavailable | 알레르기 표기의 쌀가루 메뉴군 개정을 마쳤다 |
| AD054/AC029 | correct_target | matched | matched | matched | 알레르기 표기 열 종 전체의 개정을 완료했다 |
| AD054/AC030 | correct_target | mismatched | matched | mismatched | 알레르기 표기 열 종 전체의 개정이 끝났다고 현장 담당자가 보고했다 |
| AD060/AC028 | correct_target | unavailable | mismatched | unavailable | 알레르기 표기의 쌀가루 메뉴군 개정을 마쳤다 |
| AD062/AC031 | correct_target | matched | not_applicable | matched | 예약함 전환안은 이번 협의에서 승인되지 않았다 |
| AD066/AC031 | correct_target | matched | matched | matched | 예약함 아홉 칸 전체의 전환은 완료되지 않았다 |
| AD066/AC032 | correct_target | matched | matched | matched | 예약함 아홉 칸 전체의 전환을 4월 17일 완료할 예정이다 |
| AD066/AC034 | correct_target | unavailable | mismatched | unavailable | 예약함 아홉 칸 중 오전용 세 칸의 전환을 마쳤다 |
| AD066/AC034 | correct_target | unavailable | mismatched | unavailable | 예약함 저녁용 세 칸의 전환은 완료했을 것으로 추정한다 |
| AD066/AC035 | correct_target | matched | matched | matched | 예약함 아홉 칸 전체의 전환을 완료했다 |
| AD066/AC036 | correct_target | mismatched | matched | mismatched | 예약함 아홉 칸 전체의 전환이 끝났다고 접수 담당자가 보고했다 |

실제 반복 인용 그룹 5개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
