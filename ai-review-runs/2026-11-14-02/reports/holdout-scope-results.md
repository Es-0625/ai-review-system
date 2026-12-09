# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 74 |
| reference_stages | {'used_verified_business': 20, 'excluded_at_binding': 41, 'not_observed_or_excluded': 13} |
| state_tasks_with_gold_references | 36 |
| tasks_with_any_verified_gold_reference | 13 |
| tasks_with_all_gold_references_unused | 23 |
| tasks_with_all_gold_references_used | 10 |
| focus_status_counts | {'unresolved': 42, 'matched': 4, 'wrong_target': 2} |
| used_evidence_counts | {'correct_target': 56, 'wrong_target': 37, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 38, 'mismatched': 10, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 45, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 22, 'matched': 14, 'mismatched': 12} |
| scope_counts | {'matched': 14, 'mismatched': 8, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 71} |
| requirement_fit_counts | {'matched': 28, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 45, 'missing': 0, 'invalid': 0, 'not_applicable': 17} |
| requirement_summary_counts | {'matched': 25, 'mismatched': 2, 'conflicting_reference': 0, 'unavailable': 465, 'missing': 0, 'invalid': 0, 'not_applicable': 84} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AH001 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AH003 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | matched | 0/2 |
| AH004 | {'extent': 'whole', 'quantity': 14, 'total': 14, 'unit': '개', 'part_label': None, 'expression': '렌즈 덮개 열네 개 전체'} | {'extent': 'whole', 'quantity': 14, 'total': 14, 'unit': '개', 'part_label': None, 'expression': '열네 개 전체'} | matched | 0/2 |
| AH005 | {'extent': 'whole', 'quantity': 3, 'total': 3, 'unit': '대', 'part_label': None, 'expression': '풍향계 3대 전체'} | {'extent': 'whole', 'quantity': 3, 'total': 3, 'unit': '대', 'part_label': None, 'expression': '3대 전체'} | matched | 0/2 |
| AH006 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AH007 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '장', 'part_label': None, 'expression': '원료표지 열 장 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '장', 'part_label': None, 'expression': '열 장 전체'} | matched | 1/2 |
| AH009 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AH010 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '줄', 'part_label': None, 'expression': '선반 여덟 줄 전체'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '줄', 'part_label': None, 'expression': '여덟 줄 전체'} | matched | 0/5 |
| AH011 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | matched | 0/2 |
| AH012 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AH014 | {'extent': 'whole', 'quantity': 16, 'total': 16, 'unit': '개', 'part_label': None, 'expression': '먹이통 열여섯 개 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AH018 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AH019 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '가닥', 'part_label': None, 'expression': '산소관 열 가닥 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 2/2 |
| AH022 | {'extent': 'part', 'quantity': 3, 'total': 10, 'unit': '장', 'part_label': '출입구', 'expression': '원료표지 열 장 중 출입구 세 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '열 장 중 출입구 세 장'} | mismatched | 0/3 |
| AH023 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AH025 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AH027 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AH028 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AH029 | {'extent': 'part', 'quantity': 2, 'total': 5, 'unit': '구역', 'part_label': '동측', 'expression': '난간 다섯 구역 중 동측 두 구역'} | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '두 구역', 'expression': '두 구역'} | mismatched | 1/3 |
| AH031 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AH034 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AH037 | {'extent': 'whole', 'quantity': 4, 'total': 4, 'unit': '개', 'part_label': None, 'expression': '차량 서가 네 개 전체'} | {'extent': 'whole', 'quantity': 4, 'total': 4, 'unit': '개', 'part_label': None, 'expression': '네 개 전체'} | matched | 2/2 |
| AH039 | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '개', 'part_label': None, 'expression': '필름 상자 20개 전체'} | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '개', 'part_label': None, 'expression': '20개 전체'} | matched | 0/2 |
| AH040 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '장', 'part_label': None, 'expression': '원료표지 열 장 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AH042 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AH043 | {'extent': 'whole', 'quantity': 11, 'total': 11, 'unit': '장', 'part_label': None, 'expression': '촉각판 열한 장 전체'} | {'extent': 'whole', 'quantity': 11, 'total': 11, 'unit': '장', 'part_label': None, 'expression': '열한 장 전체'} | matched | 0/2 |
| AH045 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AH047 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AH051 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AH052 | {'extent': 'part', 'quantity': 7, 'total': 20, 'unit': '개', 'part_label': '흑백편', 'expression': '필름 상자 스무 개 중 흑백편 일곱 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '스무 개 중 흑백편 일곱 개'} | mismatched | 0/2 |
| AH054 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | matched | 0/2 |
| AH055 | {'extent': 'part', 'quantity': 2, 'total': 5, 'unit': '구역', 'part_label': '동측', 'expression': '난간 다섯 구역 중 동측 두 구역'} | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '두 구역', 'expression': '두 구역'} | mismatched | 0/3 |
| AH056 | {'extent': 'whole', 'quantity': 7, 'total': 7, 'unit': '조', 'part_label': None, 'expression': '묘판 선반 일곱 조 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 0/2 |
| AH057 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AH059 | {'extent': 'part', 'quantity': 4, 'total': 9, 'unit': '폭', 'part_label': '창가', 'expression': '방염커튼 아홉 폭 중 창가 네 폭'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '아홉 폭 중 창가 네 폭'} | mismatched | 0/2 |
| AH061 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AH065 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AH066 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AH067 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '폭', 'part_label': None, 'expression': '방염커튼 9폭 전체'} | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '폭', 'part_label': None, 'expression': '9폭 전체'} | matched | 0/2 |
| AH070 | {'extent': 'part', 'quantity': 2, 'total': 8, 'unit': '줄', 'part_label': '입구', 'expression': '선반 8줄 중 입구 2줄'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '8줄 중 입구 2줄'} | mismatched | 0/3 |
| AH071 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '편', 'part_label': None, 'expression': '안내 음성 여덟 편 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 0/2 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AH001/AG029/ER116 | used_verified_business | [] | 상담의 배경인 자운 보행연습장 바닥 촉각판 교체는 9월 10일 시행 승인을 받았다. |
| AH001/AG033/ER130 | used_verified_business | [] | 자운 보행연습장 바닥 촉각판 교체는 수정 도면을 바탕으로 9월 10일 시행 승인을 받았다. |
| AH003/AG005/ER017 | excluded_at_binding | ['different_or_unresolved_target'] | 가람섬 야간선착장 난간 도색은 난간 다섯 구역 전체의 도색을 5월 20일 마쳤다고 이튿날 보고할 예정이다. |
| AH003/AG005/ER018 | excluded_at_binding | ['different_or_unresolved_target'] | 가람섬 야간선착장 난간 도색을 전부 마쳤다고 이미 보고했다는 소문은 5월 18일 현재 확인되지 않았다. |
| AH004/AG026/ER101 | excluded_at_binding | ['different_or_unresolved_target'] | 제작 담당자는 푸른별 덮개 제작의 렌즈 덮개 열네 개 중 대형 네 개 제작을 9월 7일 마쳤다고 9월 8일 보고했다. |
| AH004/AG026/ER102 | not_observed_or_excluded | [] | 푸른별 천문교육관 렌즈 덮개 제작의 렌즈 덮개 열네 개 전체는 9월 8일 아직 제작을 끝내지 못했다. |
| AH005/AG028/ER109 | excluded_at_binding | ['different_or_unresolved_target'] | 백운 바람관측소 풍향계 보정의 풍향계 세 대 전체를 9월 13일 보정 완료했다는 보고가 9월 14일 실제 접수됐다. |
| AH005/AG030/ER119 | excluded_at_binding | ['different_or_unresolved_target'] | 백운 바람관측소 풍향계 보정은 풍향계 세 대 전체의 보정을 마쳤다는 보고를 9월 14일 실제로 받았다. |
| AH006/AG001/ER001 | used_verified_business | [] | 운영회의는 5월 2일 해솔 조개박물관 안내 음성 개편의 시행을 승인했다. |
| AH006/AG007/ER028 | used_verified_business | [] | 협의록 뒤의 해솔 조개박물관 안내 음성 개편은 별도 기관에서 5월 2일 시행을 승인한 사례다. |
| AH007/AG011/ER041 | not_observed_or_excluded | [] | 새벽 제분소 원료표지 교체에서 원료표지 열 장 전체의 교체를 5월 20일 마쳤다면 다음 날 보고서를 내자는 의견이 나왔다. |
| AH007/AG011/ER042 | used_verified_business | [] | 새벽 제분소 원료표지 교체를 전부 끝냈다는 보고가 있었다는 전언은 5월 18일까지 확인된 적이 없다. |
| AH010/AG018/ER072 | not_observed_or_excluded | [] | 별도 비교 업무인 돌담 치즈숙성실 선반 재배치는 선반 여덟 줄 전체의 재배치를 7월 21일까지 마치지 못했다. |
| AH010/AG022/ER086 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 선반 재배치에서 선반 여덟 줄 중 입구 두 줄은 7월 14일 재배치를 마쳤다. |
| AH010/AG022/ER087 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 치즈숙성실 선반 재배치의 선반 여덟 줄 전체는 7월 14일 아직 재배치 완료 상태가 아니었다. |
| AH010/AG024/ER093 | not_observed_or_excluded | [] | 돌담 치즈숙성실 선반 재배치의 선반 여덟 줄 전체는 7월 21일까지 재배치를 마치지 못했다고 숙성실 담당자가 보고했다. |
| AH010/AG024/ER094 | excluded_at_binding | ['different_or_unresolved_target'] | 별도의 작업 쪽지에는 돌담 치즈숙성실 선반 재배치에서 선반 두 줄의 재배치를 7월 20일 마쳤다고 적었다. |
| AH011/AG029/ER113 | excluded_at_binding | ['different_or_unresolved_target'] | 유리정원 곤충관 먹이통 교체에서 먹이통 열여섯 개 전체를 9월 20일 교체 완료했다는 보고를 다음 날 받을 예정이라고만 안내했다. |
| AH011/AG029/ER114 | excluded_at_binding | ['different_or_unresolved_target'] | 유리정원 곤충관 먹이통 교체를 전부 마쳤다는 보고가 벌써 왔다는 말은 9월 18일 현재 확인되지 않은 전언이다. |
| AH012/AG035/ER137 | not_observed_or_excluded | [] | 소리재 라디오자료실 배선 정리는 배선 다섯 묶음 전체의 정리를 9월 20일 마쳤다고 다음 날 보고할 예정이라는 설명이다. |
| AH012/AG035/ER138 | not_observed_or_excluded | [] | 소리재 라디오자료실 배선 정리를 전부 마쳤다는 보고가 이미 접수됐다는 설명은 담당자가 부인했으며, 9월 18일 현재 전체 완료 여부는 미확인이다. |
| AH014/AG030/ER117 | not_observed_or_excluded | [] | 곤충관 현장 책임자는 유리정원 곤충관 먹이통 교체의 먹이통 열여섯 개 전체를 9월 21일까지 교체 완료하지 못했다고 보고했다. |
| AH014/AG030/ER118 | not_observed_or_excluded | [] | 별지에는 유리정원 곤충관 먹이통 교체에서 먹이통 여섯 개의 교체를 9월 20일 마쳤다고 담당자가 보고한 사실이 적혀 있다. |
| AH014/AG036/ER144 | not_observed_or_excluded | [] | 별개 업무인 유리정원 곤충관 먹이통 교체는 먹이통 열여섯 개 전체의 교체를 9월 21일까지 마치지 못했다. |
| AH018/AG007/ER027 | used_verified_business | [] | 새벽 제분소 원료표지 교체의 승인 여부를 정하는 회의는 5월 5일 열릴 예정이다. |
| AH019/AG015/ER060 | used_verified_business | [] | 참고 보고의 동백 수산종묘장 산소관 세척은 산소관 열 가닥 전체의 세척을 7월 11일 마쳤다. |
| AH019/AG021/ER081 | used_verified_business | [] | 동백 수산종묘장 산소관 세척의 산소관 열 가닥 전체를 7월 11일 세척 완료했다고 바다작업지원실이 7월 12일 보고했다. |
| AH022/AG004/ER016 | excluded_at_binding | ['different_or_unresolved_target'] | 참고 사진의 새벽 제분소 원료표지 교체는 원료표지 열 장 중 출입구 세 장의 교체를 5월 14일 마쳤다. |
| AH022/AG010/ER038 | excluded_at_binding | ['different_or_unresolved_target'] | 제분소 표지 교체에서는 원료표지 열 장 중 출입구 세 장의 교체를 5월 14일 마쳤다. |
| AH022/AG010/ER039 | excluded_at_binding | ['different_or_unresolved_target'] | 새벽 제분소 원료표지 교체의 원료표지 열 장 전체에 대한 교체는 5월 14일 아직 미완료다. |
| AH025/AG013/ER052 | used_verified_business | [] | 다른 방문지인 동백 수산종묘장 산소관 세척에는 7월 2일 시행 승인이 내려졌다. |
| AH025/AG019/ER073 | excluded_at_binding | ['different_or_unresolved_target'] | 동백 수산종묘장 산소관 세척의 시행안은 7월 2일 운영자의 승인을 받았다. |
| AH027/AG015/ER059 | excluded_at_binding | ['different_or_unresolved_target'] | 별숲 악기창고 조율표 정비의 시행을 창고 운영자가 7월 11일 승인했다. |
| AH028/AG033/ER131 | used_verified_business | [] | 소리재 라디오자료실 배선 정리는 9월 11일 자료실 운영자가 시행을 승인했다. |
| AH029/AG004/ER014 | excluded_at_binding | ['different_or_unresolved_target'] | 가람 난간 도색의 난간 다섯 구역 중 동측 두 구역은 5월 14일 도색을 마쳤다. |
| AH029/AG004/ER015 | excluded_at_binding | ['different_or_unresolved_target'] | 가람섬 야간선착장 난간 도색의 난간 다섯 구역 전체는 같은 5월 14일에 도색이 끝나지 않았다. |
| AH029/AG010/ER040 | used_verified_business | [] | 동행 기록의 가람섬 야간선착장 난간 도색은 난간 다섯 구역 중 동측 두 구역의 도색을 5월 14일 마쳤다. |
| AH034/AG014/ER056 | used_verified_business | [] | 배경 메모의 파란마루 버섯농장 차광막 보강은 7월 7일까지 시행 승인이 없었다. |
| AH034/AG019/ER074 | used_verified_business | [] | 파란마루 버섯농장 차광막 보강은 바람길 자료가 부족해 7월 3일 시행 승인이 나지 않았다. |
| AH037/AG016/ER061 | used_verified_business | [] | 누리마루 도서차량 서가 고정에서 차량 서가 네 개 전체의 고정을 7월 13일 마쳤다는 완료보고가 도서관에 7월 14일 접수됐다. |
| AH037/AG018/ER071 | used_verified_business | [] | 누리마루 도서차량 서가 고정은 차량 서가 네 개 전체의 고정을 마쳤다는 보고가 7월 14일 실제로 들어왔다. |
| AH039/AG027/ER108 | excluded_at_binding | ['different_or_unresolved_target'] | 비교 기록의 초롱 기록공방 필름 상자 재포장은 필름 상자 스무 개 전체의 재포장을 9월 11일 마쳤다. |
| AH039/AG033/ER129 | excluded_at_binding | ['different_or_unresolved_target'] | 초롱 기록공방 필름 상자 재포장의 필름 상자 스무 개 전체를 9월 11일 재포장 완료했다고 보존실의 강모래가 9월 12일 보고했다. |
| AH040/AG006/ER024 | not_observed_or_excluded | [] | 다른 시설인 새벽 제분소 원료표지 교체도 원료표지 열 장 전체의 교체를 5월 21일까지 마치지 못했다. |
| AH040/AG012/ER045 | not_observed_or_excluded | [] | 새벽 제분소 원료표지 교체의 원료표지 열 장 전체는 5월 21일에도 교체를 마치지 못한 상태라고 현장 담당자가 보고했다. |
| AH040/AG012/ER046 | not_observed_or_excluded | [] | 첨부된 손글씨에는 새벽 제분소 원료표지 교체에서 원료표지 세 장을 5월 20일 교체 완료했다고 적혀 있다. |
| AH042/AG002/ER008 | excluded_at_binding | ['different_or_unresolved_target'] | 별도 참고인 온실길 화훼장 묘판 선반 설치는 5월 7일에도 시행 승인이 나지 않은 상태였다. |
| AH043/AG034/ER133 | excluded_at_binding | ['different_or_unresolved_target'] | 자운 보행연습장 바닥 촉각판 교체에서 촉각판 열한 장 전체의 교체를 9월 13일 마쳤다는 완료보고가 9월 14일 접수되었다. |
| AH043/AG036/ER143 | excluded_at_binding | ['different_or_unresolved_target'] | 자운 보행연습장 바닥 촉각판 교체는 촉각판 열한 장 전체를 교체 완료했다는 보고가 9월 14일 실제 접수된 업무다. |
| AH045/AG025/ER099 | used_verified_business | [] | 유리정원 곤충관 먹이통 교체는 9월 5일 승인 여부를 검토할 대상으로만 정해졌다. |
| AH047/AG017/ER067 | excluded_at_binding | ['different_or_unresolved_target'] | 누리마루 도서차량 서가 고정 완료보고가 7월 7일 도착했다는 주장은 접수자가 부인했으며 당시 고정 완료 여부는 모른다고 밝혔다. |
| AH052/AG032/ER125 | excluded_at_binding | ['different_or_unresolved_target'] | 보존 담당자는 9월 8일 초롱 상자 재포장의 필름 상자 스무 개 중 흑백편 일곱 개 재포장을 전날 마쳤다고 보고했다. |
| AH052/AG032/ER126 | not_observed_or_excluded | [] | 초롱 기록공방 필름 상자 재포장의 필름 상자 스무 개 전체는 9월 8일 아직 재포장을 마치지 못했다. |
| AH054/AG023/ER089 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 치즈숙성실 선반 재배치는 선반 여덟 줄 전체를 7월 20일 재배치 완료한 것으로 보고하겠다는 향후 계획만 있다. |
| AH054/AG023/ER090 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 치즈숙성실 선반 재배치를 전부 마쳤다고 관리자가 보고했다는 전언은 7월 18일 현재 사실로 확인되지 않았다. |
| AH055/AG004/ER014 | excluded_at_binding | ['different_or_unresolved_target'] | 가람 난간 도색의 난간 다섯 구역 중 동측 두 구역은 5월 14일 도색을 마쳤다. |
| AH055/AG004/ER015 | excluded_at_binding | ['different_or_unresolved_target'] | 가람섬 야간선착장 난간 도색의 난간 다섯 구역 전체는 같은 5월 14일에 도색이 끝나지 않았다. |
| AH055/AG010/ER040 | excluded_at_binding | ['different_or_unresolved_target'] | 동행 기록의 가람섬 야간선착장 난간 도색은 난간 다섯 구역 중 동측 두 구역의 도색을 5월 14일 마쳤다. |
| AH056/AG010/ER037 | excluded_at_binding | ['different_or_unresolved_target'] | 묘판 선반 일곱 조 전체의 설치를 5월 13일 마쳤다는 온실길 화훼장 묘판 선반 설치 완료보고를 관리실이 5월 14일 접수했다. |
| AH056/AG012/ER047 | excluded_at_binding | ['different_or_unresolved_target'] | 온실길 화훼장 묘판 선반 설치는 묘판 선반 일곱 조 전체를 설치 완료했다는 사실 보고가 5월 14일 접수되어 있다. |
| AH057/AG003/ER010 | used_verified_business | [] | 월포 어시장 얼음상자 보급은 운송안 변경 후 5월 10일 시행 승인을 받았다. |
| AH057/AG011/ER044 | used_verified_business | [] | 함께 실은 참고에서는 월포 어시장 얼음상자 보급의 시행 승인이 5월 10일 있었다고 적었다. |
| AH059/AG014/ER053 | excluded_at_binding | ['different_or_unresolved_target'] | 재봉 담당 오나리는 은방울 커튼 제작의 방염커튼 아홉 폭 중 창가 네 폭 제작을 7월 7일 마쳤다고 7월 8일 보고했다. |
| AH059/AG014/ER054 | excluded_at_binding | ['different_or_unresolved_target'] | 은방울 재봉실 방염커튼 제작의 방염커튼 아홉 폭 전체는 7월 8일 아직 제작이 끝나지 않았다. |
| AH061/AG015/ER058 | used_verified_business | [] | 누리마루 도서차량 서가 고정은 새 중량표를 바탕으로 7월 10일 시행 승인을 받았다. |
| AH061/AG023/ER092 | used_verified_business | [] | 비교 일정의 누리마루 도서차량 서가 고정은 7월 10일 시행 승인을 받았다. |
| AH065/AG032/ER128 | excluded_at_binding | ['query_target_unresolved'] | 배경 기록의 백운 바람관측소 풍향계 보정은 9월 7일까지 시행 승인이 나지 않았다. |
| AH067/AG015/ER057 | excluded_at_binding | ['different_or_unresolved_target'] | 은방울 재봉실 방염커튼 제작에서 방염커튼 아홉 폭 전체를 7월 11일 제작 완료했다고 공방 방문을 맡은 전우림이 7월 12일 보고했다. |
| AH067/AG021/ER084 | excluded_at_binding | ['different_or_unresolved_target'] | 구술 자료 뒤의 은방울 재봉실 방염커튼 제작은 방염커튼 아홉 폭 전체의 제작을 7월 11일 마쳤다. |
| AH070/AG016/ER064 | excluded_at_binding | ['different_or_unresolved_target'] | 함께 온 돌담 치즈숙성실 선반 재배치 메모에는 선반 여덟 줄 중 입구 두 줄의 재배치를 7월 14일 마쳤다고 적혀 있다. |
| AH070/AG022/ER086 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 선반 재배치에서 선반 여덟 줄 중 입구 두 줄은 7월 14일 재배치를 마쳤다. |
| AH070/AG022/ER087 | excluded_at_binding | ['different_or_unresolved_target'] | 돌담 치즈숙성실 선반 재배치의 선반 여덟 줄 전체는 7월 14일 아직 재배치 완료 상태가 아니었다. |
| AH071/AG003/ER009 | excluded_at_binding | ['different_or_unresolved_target'] | 해솔 조개박물관 안내 음성 개편에서 안내 음성 여덟 편 전체의 개편을 5월 11일 마쳤다고 서한결이 5월 12일 보고했다. |
| AH071/AG009/ER036 | excluded_at_binding | ['different_or_unresolved_target'] | 참고할 해솔 조개박물관 안내 음성 개편은 안내 음성 여덟 편 전체의 개편을 5월 11일 마쳤다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AH001/AG026 | correct_target | matched | not_applicable | matched | 비교 메모의 자운 보행연습장 바닥 촉각판 교체는 9월 7일에도 시행 승인을 받지 못했다 |
| AH001/AG029 | correct_target | matched | not_applicable | matched | 상담의 배경인 자운 보행연습장 바닥 촉각판 교체는 9월 10일 시행 승인을 받았다 |
| AH001/AG031 | correct_target | matched | not_applicable | matched | 자운 보행연습장 바닥 촉각판 교체는 높이 자료가 없어 9월 3일 시행 승인을 받지 못했다 |
| AH001/AG033 | correct_target | matched | not_applicable | matched | 자운 보행연습장 바닥 촉각판 교체는 수정 도면을 바탕으로 9월 10일 시행 승인을 받았다 |
| AH004/AG027 | correct_target | mismatched | matched | matched | 푸른별 천문교육관 렌즈 덮개 제작에서 렌즈 덮개 열네 개 전체를 9월 11일 제작 완료했다고 고하린이 9월 12일 보고했다 |
| AH004/AG033 | correct_target | matched | matched | matched | 참고한 푸른별 천문교육관 렌즈 덮개 제작은 렌즈 덮개 열네 개 전체의 제작을 9월 11일 마쳤다 |
| AH006/AG001 | correct_target | matched | not_applicable | matched | 운영회의는 5월 2일 해솔 조개박물관 안내 음성 개편의 시행을 승인했다 |
| AH006/AG001 | wrong_target | unavailable | not_applicable | unavailable | 참고란의 다래 공방 가마 온도계 교정은 별도 운영자가 5월 2일 시행을 승인한 업무다 |
| AH006/AG002 | wrong_target | unavailable | not_applicable | unavailable | 별도 참고인 온실길 화훼장 묘판 선반 설치는 5월 7일에도 시행 승인이 나지 않은 상태였다 |
| AH006/AG003 | wrong_target | unavailable | not_applicable | unavailable | 월포 어시장 얼음상자 보급은 운송안 변경 후 5월 10일 시행 승인을 받았다 |
| AH006/AG003 | wrong_target | unavailable | not_applicable | unavailable | 가람섬 야간선착장 난간 도색의 시행은 5월 11일 선착장 운영회의가 승인했다 |
| AH006/AG005 | wrong_target | unavailable | not_applicable | unavailable | 배경 사례인 온실길 화훼장 묘판 선반 설치는 5월 10일 시행 승인을 받았다 |
| AH006/AG007 | wrong_target | unavailable | not_applicable | unavailable | 다래 공방 가마 온도계 교정은 5월 2일 공방 운영자의 시행 승인을 받았다 |
| AH006/AG007 | wrong_target | unavailable | not_applicable | unavailable | 온실길 화훼장 묘판 선반 설치는 통로 폭 협의가 남아 5월 3일 시행 승인을 받지 못했다 |
| AH006/AG007 | correct_target | matched | not_applicable | matched | 협의록 뒤의 해솔 조개박물관 안내 음성 개편은 별도 기관에서 5월 2일 시행을 승인한 사례다 |
| AH006/AG009 | wrong_target | unavailable | not_applicable | unavailable | 온실길 화훼장 묘판 선반 설치에 대한 시행 승인은 5월 10일 이루어졌다 |
| AH006/AG011 | wrong_target | unavailable | not_applicable | unavailable | 함께 실은 참고에서는 월포 어시장 얼음상자 보급의 시행 승인이 5월 10일 있었다고 적었다 |
| AH007/AG004 | correct_target | unavailable | mismatched | unavailable | 참고 사진의 새벽 제분소 원료표지 교체는 원료표지 열 장 중 출입구 세 장의 교체를 5월 14일 마쳤다 |
| AH007/AG010 | correct_target | unavailable | mismatched | unavailable | 제분소 표지 교체에서는 원료표지 열 장 중 출입구 세 장의 교체를 5월 14일 마쳤다 |
| AH007/AG010 | correct_target | matched | matched | matched | 새벽 제분소 원료표지 교체의 원료표지 열 장 전체에 대한 교체는 5월 14일 아직 미완료다 |
| AH007/AG011 | correct_target | matched | matched | matched | 새벽 제분소 원료표지 교체를 전부 끝냈다는 보고가 있었다는 전언은 5월 18일까지 확인된 적이 없다 |
| AH007/AG012 | correct_target | matched | matched | matched | 첨부된 손글씨에는 새벽 제분소 원료표지 교체에서 원료표지 세 장을 5월 20일 교체 완료했다고 적혀 있다 |
| AH013/AG027 | correct_target | mismatched | matched | not_applicable | 푸른별 천문교육관 렌즈 덮개 제작에서 렌즈 덮개 열네 개 전체를 9월 11일 제작 완료했다고 고하린이 9월 12일 보고했다 |
| AH013/AG033 | correct_target | matched | matched | not_applicable | 참고한 푸른별 천문교육관 렌즈 덮개 제작은 렌즈 덮개 열네 개 전체의 제작을 9월 11일 마쳤다 |
| AH016/AG013 | correct_target | matched | not_applicable | not_applicable | 누리마루 도서차량 서가 고정은 차량 중량 자료가 없어 7월 3일 승인을 받지 못했다 |
| AH016/AG015 | correct_target | matched | not_applicable | not_applicable | 누리마루 도서차량 서가 고정은 새 중량표를 바탕으로 7월 10일 시행 승인을 받았다 |
| AH016/AG020 | correct_target | matched | not_applicable | not_applicable | 비교 대상인 누리마루 도서차량 서가 고정은 7월 7일에도 시행 승인을 받지 못했다 |
| AH016/AG023 | correct_target | matched | not_applicable | not_applicable | 비교 일정의 누리마루 도서차량 서가 고정은 7월 10일 시행 승인을 받았다 |
| AH018/AG007 | correct_target | matched | not_applicable | matched | 새벽 제분소 원료표지 교체의 승인 여부를 정하는 회의는 5월 5일 열릴 예정이다 |
| AH018/AG009 | correct_target | matched | not_applicable | matched | 새벽 제분소 원료표지 교체는 5월 11일 운영자가 시행을 승인했다 |
| AH019/AG015 | correct_target | unavailable | mismatched | unavailable | 참고 보고의 동백 수산종묘장 산소관 세척은 산소관 열 가닥 전체의 세척을 7월 11일 마쳤다 |
| AH019/AG020 | correct_target | unavailable | mismatched | unavailable | 동백 수산종묘장 산소관 세척의 산소관 열 가닥 전체는 7월 8일 기준 세척이 끝나지 않았다 |
| AH019/AG021 | correct_target | unavailable | mismatched | unavailable | 동백 수산종묘장 산소관 세척의 산소관 열 가닥 전체를 7월 11일 세척 완료했다고 바다작업지원실이 7월 12일 보고했다 |
| AH025/AG013 | wrong_target | unavailable | not_applicable | unavailable | 은방울 재봉실 방염커튼 제작의 시행은 7월 2일 재봉실 운영회의에서 승인되었다 |
| AH025/AG013 | correct_target | mismatched | not_applicable | mismatched | 다른 방문지인 동백 수산종묘장 산소관 세척에는 7월 2일 시행 승인이 내려졌다 |
| AH025/AG014 | wrong_target | unavailable | not_applicable | unavailable | 배경 메모의 파란마루 버섯농장 차광막 보강은 7월 7일까지 시행 승인이 없었다 |
| AH025/AG015 | wrong_target | unavailable | not_applicable | unavailable | 누리마루 도서차량 서가 고정은 새 중량표를 바탕으로 7월 10일 시행 승인을 받았다 |
| AH025/AG017 | wrong_target | unavailable | not_applicable | unavailable | 일정 비교에 사용한 파란마루 버섯농장 차광막 보강은 7월 10일 시행을 승인받았다 |
| AH025/AG019 | wrong_target | unavailable | not_applicable | unavailable | 파란마루 버섯농장 차광막 보강은 바람길 자료가 부족해 7월 3일 시행 승인이 나지 않았다 |
| AH025/AG019 | wrong_target | unavailable | not_applicable | unavailable | 방문 참고란의 은방울 재봉실 방염커튼 제작은 7월 2일 별도 운영회의가 시행을 승인했다 |
| AH025/AG020 | wrong_target | unavailable | not_applicable | unavailable | 비교 대상인 누리마루 도서차량 서가 고정은 7월 7일에도 시행 승인을 받지 못했다 |
| AH025/AG021 | wrong_target | unavailable | not_applicable | unavailable | 파란마루 버섯농장 차광막 보강에는 7월 10일 시행 승인이 내려졌다 |
| AH025/AG021 | wrong_target | unavailable | not_applicable | unavailable | 돌담 치즈숙성실 선반 재배치는 7월 11일 숙성실 운영자의 시행 승인을 받았다 |
| AH025/AG023 | wrong_target | unavailable | not_applicable | unavailable | 비교 일정의 누리마루 도서차량 서가 고정은 7월 10일 시행 승인을 받았다 |
| AH027/AG013 | wrong_target | unavailable | not_applicable | unavailable | 은방울 재봉실 방염커튼 제작의 시행은 7월 2일 재봉실 운영회의에서 승인되었다 |
| AH027/AG013 | wrong_target | unavailable | not_applicable | unavailable | 다른 방문지인 동백 수산종묘장 산소관 세척에는 7월 2일 시행 승인이 내려졌다 |
| AH027/AG014 | wrong_target | unavailable | not_applicable | unavailable | 배경 메모의 파란마루 버섯농장 차광막 보강은 7월 7일까지 시행 승인이 없었다 |
| AH027/AG015 | wrong_target | unavailable | not_applicable | unavailable | 누리마루 도서차량 서가 고정은 새 중량표를 바탕으로 7월 10일 시행 승인을 받았다 |
| AH027/AG017 | wrong_target | unavailable | not_applicable | unavailable | 일정 비교에 사용한 파란마루 버섯농장 차광막 보강은 7월 10일 시행을 승인받았다 |
| AH027/AG019 | wrong_target | unavailable | not_applicable | unavailable | 파란마루 버섯농장 차광막 보강은 바람길 자료가 부족해 7월 3일 시행 승인이 나지 않았다 |
| AH027/AG019 | wrong_target | unavailable | not_applicable | unavailable | 방문 참고란의 은방울 재봉실 방염커튼 제작은 7월 2일 별도 운영회의가 시행을 승인했다 |
| AH027/AG020 | wrong_target | unavailable | not_applicable | unavailable | 비교 대상인 누리마루 도서차량 서가 고정은 7월 7일에도 시행 승인을 받지 못했다 |
| AH027/AG021 | wrong_target | unavailable | not_applicable | unavailable | 파란마루 버섯농장 차광막 보강에는 7월 10일 시행 승인이 내려졌다 |
| AH027/AG021 | wrong_target | unavailable | not_applicable | unavailable | 돌담 치즈숙성실 선반 재배치는 7월 11일 숙성실 운영자의 시행 승인을 받았다 |
| AH027/AG023 | wrong_target | unavailable | not_applicable | unavailable | 비교 일정의 누리마루 도서차량 서가 고정은 7월 10일 시행 승인을 받았다 |
| AH028/AG025 | wrong_target | unavailable | not_applicable | unavailable | 푸른별 천문교육관 렌즈 덮개 제작은 9월 2일 교육관 운영회의의 시행 승인을 받았다 |
| AH028/AG025 | wrong_target | unavailable | not_applicable | unavailable | 방문 배경에 적힌 초롱 기록공방 필름 상자 재포장은 9월 2일 별도 운영자가 시행을 승인했다 |
| AH028/AG027 | wrong_target | unavailable | not_applicable | unavailable | 9월 10일 시행 승인을 받았다 |
| AH028/AG031 | wrong_target | unavailable | not_applicable | unavailable | 초롱 기록공방 필름 상자 재포장의 시행은 9월 2일 공방 운영자가 승인했다 |
| AH028/AG031 | wrong_target | unavailable | not_applicable | unavailable | 참고로 실은 푸른별 천문교육관 렌즈 덮개 제작은 9월 2일 별도 운영회의에서 시행을 승인했다 |
| AH028/AG032 | wrong_target | unavailable | not_applicable | unavailable | 배경 기록의 백운 바람관측소 풍향계 보정은 9월 7일까지 시행 승인이 나지 않았다 |
| AH028/AG033 | correct_target | matched | not_applicable | matched | 소리재 라디오자료실 배선 정리는 9월 11일 자료실 운영자가 시행을 승인했다 |
| AH028/AG035 | wrong_target | unavailable | not_applicable | unavailable | 배경 사례인 백운 바람관측소 풍향계 보정에는 9월 10일 시행 승인이 있었다 |
| AH029/AG010 | correct_target | unavailable | mismatched | unavailable | 동행 기록의 가람섬 야간선착장 난간 도색은 난간 다섯 구역 중 동측 두 구역의 도색을 5월 14일 마쳤다 |
| AH033/AG026 | correct_target | matched | not_applicable | not_applicable | 비교 메모의 자운 보행연습장 바닥 촉각판 교체는 9월 7일에도 시행 승인을 받지 못했다 |
| AH033/AG029 | correct_target | matched | not_applicable | not_applicable | 상담의 배경인 자운 보행연습장 바닥 촉각판 교체는 9월 10일 시행 승인을 받았다 |
| AH033/AG031 | correct_target | matched | not_applicable | not_applicable | 자운 보행연습장 바닥 촉각판 교체는 높이 자료가 없어 9월 3일 시행 승인을 받지 못했다 |
| AH033/AG033 | correct_target | matched | not_applicable | not_applicable | 자운 보행연습장 바닥 촉각판 교체는 수정 도면을 바탕으로 9월 10일 시행 승인을 받았다 |
| AH034/AG014 | correct_target | mismatched | not_applicable | matched | 배경 메모의 파란마루 버섯농장 차광막 보강은 7월 7일까지 시행 승인이 없었다 |
| AH034/AG017 | correct_target | matched | not_applicable | matched | 일정 비교에 사용한 파란마루 버섯농장 차광막 보강은 7월 10일 시행을 승인받았다 |
| AH034/AG019 | correct_target | mismatched | not_applicable | matched | 파란마루 버섯농장 차광막 보강은 바람길 자료가 부족해 7월 3일 시행 승인이 나지 않았다 |
| AH037/AG014 | correct_target | matched | matched | matched | 누리마루 도서차량 서가 고정의 차량 서가 네 개 전체를 고정 완료했다고 7월 12일 보고할 수 있을지 담당자가 물었다 |
| AH037/AG016 | correct_target | mismatched | matched | mismatched | 누리마루 도서차량 서가 고정에서 차량 서가 네 개 전체의 고정을 7월 13일 마쳤다는 완료보고가 도서관에 7월 14일 접수됐다 |
| AH037/AG018 | correct_target | mismatched | matched | mismatched | 누리마루 도서차량 서가 고정은 차량 서가 네 개 전체의 고정을 마쳤다는 보고가 7월 14일 실제로 들어왔다 |
| AH045/AG025 | correct_target | matched | not_applicable | matched | 유리정원 곤충관 먹이통 교체는 9월 5일 승인 여부를 검토할 대상으로만 정해졌다 |
| AH045/AG027 | correct_target | matched | not_applicable | matched | 유리정원 곤충관 먹이통 교체의 시행은 9월 11일 곤충관 운영자가 승인했다 |
| AH050/AG002 | correct_target | mismatched | not_applicable | not_applicable | 별도 참고인 온실길 화훼장 묘판 선반 설치는 5월 7일에도 시행 승인이 나지 않은 상태였다 |
| AH050/AG005 | correct_target | matched | not_applicable | not_applicable | 배경 사례인 온실길 화훼장 묘판 선반 설치는 5월 10일 시행 승인을 받았다 |
| AH050/AG007 | correct_target | matched | not_applicable | not_applicable | 온실길 화훼장 묘판 선반 설치는 통로 폭 협의가 남아 5월 3일 시행 승인을 받지 못했다 |
| AH053/AG029 | correct_target | matched | matched | not_applicable | 유리정원 곤충관 먹이통 교체를 전부 마쳤다는 보고가 벌써 왔다는 말은 9월 18일 현재 확인되지 않은 전언이다 |
| AH057/AG001 | correct_target | matched | not_applicable | matched | 월포 어시장 얼음상자 보급은 5월 3일 현재 운송 동선 문제로 승인을 받지 못했다 |
| AH057/AG003 | correct_target | matched | not_applicable | matched | 월포 어시장 얼음상자 보급은 운송안 변경 후 5월 10일 시행 승인을 받았다 |
| AH057/AG008 | correct_target | matched | not_applicable | matched | 배경 업무인 월포 어시장 얼음상자 보급은 5월 7일 기준으로도 승인을 받지 못했다 |
| AH057/AG011 | correct_target | mismatched | not_applicable | matched | 함께 실은 참고에서는 월포 어시장 얼음상자 보급의 시행 승인이 5월 10일 있었다고 적었다 |
| AH061/AG013 | correct_target | matched | not_applicable | matched | 누리마루 도서차량 서가 고정은 차량 중량 자료가 없어 7월 3일 승인을 받지 못했다 |
| AH061/AG015 | correct_target | matched | not_applicable | matched | 누리마루 도서차량 서가 고정은 새 중량표를 바탕으로 7월 10일 시행 승인을 받았다 |
| AH061/AG020 | correct_target | matched | not_applicable | matched | 비교 대상인 누리마루 도서차량 서가 고정은 7월 7일에도 시행 승인을 받지 못했다 |
| AH061/AG023 | correct_target | matched | not_applicable | matched | 비교 일정의 누리마루 도서차량 서가 고정은 7월 10일 시행 승인을 받았다 |
| AH069/AG014 | correct_target | matched | matched | not_applicable | 은방울 재봉실 방염커튼 제작의 방염커튼 아홉 폭 전체는 7월 8일 아직 제작이 끝나지 않았다 |
| AH069/AG015 | correct_target | mismatched | matched | not_applicable | 은방울 재봉실 방염커튼 제작에서 방염커튼 아홉 폭 전체를 7월 11일 제작 완료했다고 공방 방문을 맡은 전우림이 7월 12일 보고했다 |
| AH069/AG021 | correct_target | matched | matched | not_applicable | 구술 자료 뒤의 은방울 재봉실 방염커튼 제작은 방염커튼 아홉 폭 전체의 제작을 7월 11일 마쳤다 |
| AH072/AG003 | correct_target | unavailable | mismatched | unavailable | 해솔 조개박물관 안내 음성 개편에서 안내 음성 여덟 편 전체의 개편을 5월 11일 마쳤다고 서한결이 5월 12일 보고했다 |
| AH072/AG009 | correct_target | unavailable | mismatched | unavailable | 참고할 해솔 조개박물관 안내 음성 개편은 안내 음성 여덟 편 전체의 개편을 5월 11일 마쳤다 |

실제 반복 인용 그룹 23개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
