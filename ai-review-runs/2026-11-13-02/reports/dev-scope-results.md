# dev 근거 회수·범위 추출 — dev-06

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 97 |
| reference_stages | {'excluded_at_binding': 47, 'not_observed_or_excluded': 43, 'used_verified_business': 7} |
| state_tasks_with_gold_references | 42 |
| tasks_with_any_verified_gold_reference | 5 |
| tasks_with_all_gold_references_unused | 37 |
| tasks_with_all_gold_references_used | 2 |
| focus_status_counts | {'unresolved': 23, 'matched': 24, 'wrong_target': 1} |
| used_evidence_counts | {'correct_target': 7, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 7, 'mismatched': 0, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 16, 'matched': 21, 'mismatched': 11} |
| scope_counts | {'matched': 6, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 1} |
| requirement_fit_counts | {'matched': 3, 'mismatched': 4, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 1, 'mismatched': 4, 'conflicting_reference': 0, 'unavailable': 571, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AB001 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB002 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB003 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '종', 'part_label': None, 'expression': '열두 종 전체'} | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '종', 'part_label': None, 'expression': '열두 종 전체'} | matched | 0/3 |
| AB004 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '묶음', 'part_label': '젖은씨 구역', 'expression': '젖은씨 구역 세 묶음'} | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '묶음', 'part_label': '젖은씨 구역', 'expression': '젖은씨 구역 세 묶음'} | matched | 2/3 |
| AB005 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '종', 'part_label': None, 'expression': '열두 종 전부'} | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '종', 'part_label': None, 'expression': '열두 종 전부'} | matched | 1/3 |
| AB006 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB010 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '권', 'part_label': '보존상자 쪽', 'expression': '보존상자 쪽 세 권'} | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '권', 'part_label': '보존상자 쪽', 'expression': '보존상자 쪽 세 권'} | matched | 0/7 |
| AB012 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '묶음', 'part_label': None, 'expression': '아홉 묶음 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AB013 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB014 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB015 | {'extent': 'part', 'quantity': 4, 'total': None, 'unit': '꼭지', 'part_label': '관측오차', 'expression': '관측오차 네 꼭지'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB016 | {'extent': 'whole', 'quantity': 18, 'total': 18, 'unit': '장', 'part_label': None, 'expression': '원판 열여덟 장 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB017 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB018 | {'extent': 'whole', 'quantity': 18, 'total': 18, 'unit': '장', 'part_label': None, 'expression': '원판 18장 전체'} | {'extent': 'whole', 'quantity': 18, 'total': 18, 'unit': '장', 'part_label': None, 'expression': '18장 전체'} | matched | 1/1 |
| AB022 | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '매', 'part_label': None, 'expression': '카드 세 매'} | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '매', 'part_label': None, 'expression': '세 매'} | matched | 0/3 |
| AB024 | {'extent': 'part', 'quantity': 7, 'total': None, 'unit': '장', 'part_label': '중심부', 'expression': '중심부 일곱 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AB025 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB026 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AB027 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '면', 'part_label': None, 'expression': '도엽 열두 면 전체'} | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '면', 'part_label': None, 'expression': '열두 면 전체는 5월 18일에 다'} | matched | 0/3 |
| AB028 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '폭', 'part_label': '바깥쪽 맨 끝', 'expression': '바깥쪽 맨 끝 한 폭'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB029 | {'extent': 'part', 'quantity': 5, 'total': None, 'unit': '면', 'part_label': '수심 기호', 'expression': '수심 기호 다섯 면'} | {'extent': 'unspecified', 'quantity': 5, 'total': None, 'unit': '면', 'part_label': None, 'expression': '다섯 면'} | mismatched | 0/3 |
| AB030 | {'extent': 'whole', 'quantity': 15, 'total': 15, 'unit': '면', 'part_label': None, 'expression': '도엽 열다섯 면 모두'} | {'extent': 'whole', 'quantity': 15, 'total': 15, 'unit': '면', 'part_label': None, 'expression': '열다섯 면 모두'} | matched | 0/3 |
| AB034 | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '면', 'part_label': None, 'expression': '도엽 두 면'} | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '면', 'part_label': None, 'expression': '두 면'} | matched | 0/3 |
| AB036 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '폭', 'part_label': None, 'expression': '원판 여덟 폭 전부'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '폭', 'part_label': None, 'expression': '여덟 폭 전부'} | matched | 0/0 |
| AB037 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB038 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB039 | {'extent': 'part', 'quantity': 12, 'total': None, 'unit': '점', 'part_label': '하류', 'expression': '하류 열두 점'} | {'extent': 'part', 'quantity': 12, 'total': None, 'unit': '점', 'part_label': '하류', 'expression': '하류 열두 점'} | matched | 0/3 |
| AB040 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '구간', 'part_label': None, 'expression': '채취 아홉 구간 전체'} | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '구간', 'part_label': None, 'expression': '아홉 구간 전체'} | matched | 0/3 |
| AB041 | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '점', 'part_label': None, 'expression': '표본 스무 점 모두'} | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '점', 'part_label': None, 'expression': '스무 점 모두'} | matched | 2/3 |
| AB042 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AB046 | {'extent': 'part', 'quantity': 8, 'total': 10, 'unit': '칸', 'part_label': '젖은 표본', 'expression': '젖은 표본 열 칸 중 여덟 칸'} | {'extent': 'part', 'quantity': 8, 'total': 10, 'unit': '칸', 'part_label': '젖은 표본', 'expression': '젖은 표본 열 칸 중 여덟 칸'} | matched | 0/3 |
| AB048 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '구간', 'part_label': '가운데 단', 'expression': '가운데 단 두 구간'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AB049 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AB050 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB051 | {'extent': 'whole', 'quantity': 13, 'total': 13, 'unit': '개', 'part_label': None, 'expression': '단위 기호 열세 개 전체'} | {'extent': 'whole', 'quantity': 13, 'total': 13, 'unit': '개', 'part_label': None, 'expression': '열세 개 전체'} | matched | 0/3 |
| AB052 | {'extent': 'part', 'quantity': 15, 'total': None, 'unit': '줄', 'part_label': '뒤쪽', 'expression': '뒤쪽 열다섯 줄'} | {'extent': 'part', 'quantity': 15, 'total': None, 'unit': '줄', 'part_label': '뒤쪽', 'expression': '뒤쪽 열다섯 줄'} | matched | 0/3 |
| AB053 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB054 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '항목', 'part_label': '아래 여백', 'expression': '아래 여백 세 항목'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB058 | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '항목', 'part_label': None, 'expression': '주석 두 항목'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB060 | {'extent': 'part', 'quantity': 15, 'total': None, 'unit': '줄', 'part_label': '뒤쪽', 'expression': '뒤쪽 열다섯 줄'} | {'extent': 'part', 'quantity': 15, 'total': None, 'unit': '줄', 'part_label': '뒤쪽', 'expression': '뒤쪽 열다섯 줄'} | matched | 0/0 |
| AB061 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AB062 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AB063 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '단계', 'part_label': '중기', 'expression': '중기 세 단계'} | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '단계', 'part_label': '중기', 'expression': '중기 세 단계'} | matched | 0/3 |
| AB064 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '판', 'part_label': None, 'expression': '설명판 열두 판 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AB065 | {'extent': 'whole', 'quantity': 17, 'total': 17, 'unit': '종', 'part_label': None, 'expression': '날개 도감의 전체 17종'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AB066 | {'extent': 'part', 'quantity': 11, 'total': None, 'unit': '종', 'part_label': '여름형', 'expression': '여름형 열한 종'} | {'extent': 'part', 'quantity': 11, 'total': None, 'unit': '종', 'part_label': '여름형', 'expression': '여름형 열한 종은 전체'} | matched | 0/3 |
| AB070 | {'extent': 'part', 'quantity': 4, 'total': 10, 'unit': '단계', 'part_label': '초기', 'expression': '관찰 열 단계 중 초기 네 단계'} | {'extent': 'part', 'quantity': 4, 'total': 10, 'unit': '단계', 'part_label': '초기', 'expression': '열 단계 중 초기 네 단계'} | matched | 0/3 |
| AB072 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '판', 'part_label': '실모양형 뒤쪽', 'expression': '실모양형 뒤쪽 두 판'} | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '판', 'part_label': '실모양형 뒤쪽', 'expression': '실모양형 뒤쪽 두 판'} | matched | 0/0 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AB001/AA005/HE021 | excluded_at_binding | ['different_or_unresolved_target'] | 여울봉투의 기관 채택 여부는 다음 회의에 올릴 예정이며 승인 결과는 아직 확인할 수 없다. |
| AB002/AA003/HE011 | excluded_at_binding | ['different_or_unresolved_target'] | 여울목록 편성안은 2026년 1월 11일 반려되어 이 시점의 사업 승인은 없다. |
| AB003/AA001/HE002 | not_observed_or_excluded | [] | 대조 대상 열두 종 전체의 작업은 1월 12일까지 끝나지 않았다. |
| AB003/AA001/HE003 | excluded_at_binding | ['different_or_unresolved_target'] | 그중 앞줄 네 종은 표찰 대조를 모두 마쳤다. |
| AB003/AA001/HE004 | not_observed_or_excluded | [] | 뒷줄 8종은 글자가 번져 아직 대조하지 못했다. |
| AB004/AA006/HE027 | used_verified_business | [] | 봉투 9묶음 모두의 표기 대조는 2월 9일 완료했다. |
| AB004/AA006/HE028 | used_verified_business | [] | 그 가운데 젖은씨 구역 3묶음은 2월 7일 대조를 마친 부분이다. |
| AB004/AA006/HE029 | not_observed_or_excluded | [] | 마른씨 구역 2묶음은 1월 16일 이미 대조가 끝나 이번에는 번호만 확인했다. |
| AB005/AA002/HE006 | used_verified_business | [] | 2026년 2월 2일 여울표찰의 12종 전부에 대한 대조가 끝났다. |
| AB005/AA002/HE007 | not_observed_or_excluded | [] | 추가로 읽어 낸 뒷줄 8종의 표찰 대조도 이날 마무리했다. |
| AB005/AA002/HE008 | excluded_at_binding | ['different_or_unresolved_target'] | 앞줄 네 종은 1월 12일에 이미 대조를 마친 부분으로 재계상하지 않았다. |
| AB006/AA004/HE016 | excluded_at_binding | ['different_or_unresolved_target'] | 보완한 여울목록 편성안은 2026년 2월 4일 다시 심의되어 승인됐다. |
| AB010/AA003/HE012 | not_observed_or_excluded | [] | 목록 10권 전체의 대조는 아직 마무리되지 않았다. |
| AB010/AA003/HE013 | excluded_at_binding | ['different_or_unresolved_target'] | 보존상자 쪽 3권은 종명과 입고번호를 대조해 정리를 끝냈다. |
| AB010/AA003/HE014 | not_observed_or_excluded | [] | 열람상자 쪽 7권은 종명 대조를 하지 못한 채 남아 있다. |
| AB010/AA004/HE017 | excluded_at_binding | ['different_or_unresolved_target'] | 2월 7일 확인한 목록 10권 전체는 아직 완료 상태가 아니다. |
| AB010/AA004/HE018 | excluded_at_binding | ['different_or_unresolved_target'] | 10권 중 8권의 대조는 끝났으며 여기에 보존상자 쪽 3권도 포함된다. |
| AB010/AA004/HE019 | not_observed_or_excluded | [] | 열람상자 맨 아래 2권은 물얼룩 때문에 종명을 아직 맞추지 못했다. |
| AB010/AA004/HE181 | excluded_at_binding | ['different_or_unresolved_target'] | 10권 중 8권의 대조는 끝났으며 여기에 보존상자 쪽 3권도 포함된다. |
| AB013/AA007/HE035 | not_observed_or_excluded | [] | 미루연구실 고리성운 사진 설명의 구성안은 3월 4일 반려됐다는 소식이 별도 안건에서 나왔다. |
| AB014/AA011/HE055 | not_observed_or_excluded | [] | 협의 자료의 미루연구실 고리성운 사진 설명은 3월 4일 구성안이 반려된 다른 과제다. |
| AB015/AA009/HE042 | not_observed_or_excluded | [] | 3월 13일 현재 설명 14꼭지 전체는 아직 완성하지 못했다. |
| AB015/AA009/HE043 | not_observed_or_excluded | [] | 14꼭지 가운데 도입 5꼭지는 초고와 교정을 모두 마쳤다. |
| AB015/AA009/HE044 | not_observed_or_excluded | [] | 관측오차 4꼭지는 다음 주에 완성할 제안만 있어 현재 완성 여부를 확인할 수 없다. |
| AB016/AA008/HE037 | not_observed_or_excluded | [] | 2026년 4월 4일 당초 원판 18장 전부의 분류를 마쳤다. |
| AB016/AA008/HE038 | not_observed_or_excluded | [] | 바깥띠 11장의 분류는 4월 3일 끝났고 다음 날 합본했다. |
| AB016/AA008/HE039 | not_observed_or_excluded | [] | 개인 일지에는 사진 2장을 분류했다고도 적혀 있으나 어느 묶음인지는 밝히지 않았다. |
| AB017/AA010/HE046 | excluded_at_binding | ['different_or_unresolved_target'] | 다시 낸 고리설명 구성안은 2026년 4월 1일 승인됐다. |
| AB018/AA012/HE060 | used_verified_business | [] | 다온자료원 고리성운 사진 분류의 별첨에는 4월 4일 원판 18장 전부의 분류를 마쳤다고 적혀 있다. |
| AB022/AA012/HE057 | excluded_at_binding | ['different_or_unresolved_target'] | 전체 16매에 대한 색인 작성은 인계 시점에도 완료되지 않았다. |
| AB022/AA012/HE058 | excluded_at_binding | ['different_or_unresolved_target'] | 남쪽 관측분 10매 중 7매는 위치 색인 작성을 끝냈다. |
| AB022/AA012/HE059 | not_observed_or_excluded | [] | 인계 쪽지에 적힌 카드 3매는 완성 예정이라는 말만 있어 실제 작성 상태를 알 수 없다. |
| AB025/AA015/HE071 | excluded_at_binding | ['different_or_unresolved_target'] | 바람 축척대조 계획은 2026년 4월 17일 자료 부족으로 승인받지 못했다. |
| AB026/AA013/HE061 | not_observed_or_excluded | [] | 바람 지명대조 실시계획은 2026년 4월 15일 결재가 났다. |
| AB026/AA014/HE069 | excluded_at_binding | ['different_or_unresolved_target'] | 이 작업은 4월 15일 결재된 실시계획의 승인 범위 안에서 진행됐다. |
| AB027/AA018/HE087 | excluded_at_binding | ['different_or_unresolved_target'] | 5월 18일 도엽 12면 전부의 범례 대조를 끝냈다. |
| AB027/AA018/HE088 | excluded_at_binding | ['different_or_unresolved_target'] | 수심 기호 5면의 대조는 5월 16일 마쳤다. |
| AB027/AA018/HE089 | excluded_at_binding | ['different_or_unresolved_target'] | 별지에는 도엽 3면의 대조를 끝냈다는 문장도 있지만 어느 기호를 다룬 면인지는 적지 않았다. |
| AB028/AA016/HE077 | not_observed_or_excluded | [] | 원판 8폭을 전부 대조하는 일은 5월 16일에도 미완료였다. |
| AB028/AA016/HE078 | not_observed_or_excluded | [] | 8폭 중 7폭의 축척 대조는 마쳤다. |
| AB028/AA016/HE079 | not_observed_or_excluded | [] | 바깥쪽 맨 끝 1폭은 축척 눈금의 기준점을 찾지 못해 대조가 끝나지 않았다. |
| AB029/AA018/HE087 | excluded_at_binding | ['different_or_unresolved_target'] | 5월 18일 도엽 12면 전부의 범례 대조를 끝냈다. |
| AB029/AA018/HE088 | excluded_at_binding | ['different_or_unresolved_target'] | 수심 기호 5면의 대조는 5월 16일 마쳤다. |
| AB029/AA018/HE089 | excluded_at_binding | ['different_or_unresolved_target'] | 별지에는 도엽 3면의 대조를 끝냈다는 문장도 있지만 어느 기호를 다룬 면인지는 적지 않았다. |
| AB030/AA014/HE066 | not_observed_or_excluded | [] | 2026년 5월 14일 도엽 15면 모두의 지명 대조를 마무리했다. |
| AB030/AA014/HE067 | excluded_at_binding | ['different_or_unresolved_action'] | 서쪽 포구 9면은 5월 12일 지명 대조를 끝낸 뒤 합본을 기다렸다. |
| AB030/AA014/HE068 | excluded_at_binding | ['different_or_unresolved_action'] | 보조 일지에는 도엽 2면의 지명 대조를 마쳤다는 기록도 있으나 해당 구역은 적혀 있지 않다. |
| AB034/AA014/HE066 | not_observed_or_excluded | [] | 2026년 5월 14일 도엽 15면 모두의 지명 대조를 마무리했다. |
| AB034/AA014/HE067 | excluded_at_binding | ['different_or_unresolved_target'] | 서쪽 포구 9면은 5월 12일 지명 대조를 끝낸 뒤 합본을 기다렸다. |
| AB034/AA014/HE068 | excluded_at_binding | ['different_or_unresolved_target'] | 보조 일지에는 도엽 2면의 지명 대조를 마쳤다는 기록도 있으나 해당 구역은 적혀 있지 않다. |
| AB037/AA024/HE116 | excluded_at_binding | ['different_or_unresolved_target'] | 7월 4일 층위 목록 채택 심의의 결론은 아직 오지 않아 승인 여부를 알 수 없었다. |
| AB038/AA022/HE106 | excluded_at_binding | ['different_or_unresolved_target'] | 수정한 색상 목록 편성안은 2026년 7월 1일 승인됐다. |
| AB039/AA019/HE092 | excluded_at_binding | ['different_or_unresolved_target'] | 표본 20점 전체의 입도 목록 작성은 끝나지 않았지만, 상류 8점의 작성은 마쳤다. |
| AB039/AA019/HE093 | excluded_at_binding | ['different_or_unresolved_target'] | 표본 20점 전체의 입도 목록 작성은 끝나지 않았지만, 상류 8점의 작성은 마쳤다. |
| AB039/AA019/HE094 | not_observed_or_excluded | [] | 하류 12점은 알갱이 구분이 어려워 목록 작성을 아직 마치지 못했다. |
| AB040/AA024/HE117 | not_observed_or_excluded | [] | 채취 9구간 전체의 목록 작성은 인수 시점에도 마무리되지 않았다. |
| AB040/AA024/HE118 | excluded_at_binding | ['different_or_unresolved_target'] | 가운데 단 2구간은 원기록을 찾아 목록 작성을 끝냈다. |
| AB040/AA024/HE119 | excluded_at_binding | ['different_or_unresolved_target'] | 별지에 쓴 구간 4개의 목록은 완료 예정이라고만 되어 있어 실제 작성 결과가 확인되지 않았다. |
| AB041/AA020/HE096 | used_verified_business | [] | 2026년 7월 3일 표본 20점 모두의 입도 목록 작성을 끝냈다. |
| AB041/AA020/HE097 | used_verified_business | [] | 하류 12점의 목록 작성은 7월 2일 완료한 뒤 원표와 묶었다. |
| AB041/AA020/HE098 | excluded_at_binding | ['different_or_unresolved_target'] | 상류 8점은 6월 11일 목록 작성을 끝낸 부분으로 이번 수량에 중복해 더하지 않았다. |
| AB042/AA021/HE101 | used_verified_business | [] | 돌샘 색상목록 편성안은 2026년 6월 5일 승인받지 못했다. |
| AB046/AA022/HE107 | not_observed_or_excluded | [] | 대장 16칸을 모두 작성하는 작업은 7월 5일에도 끝나지 않았다. |
| AB046/AA022/HE108 | excluded_at_binding | ['different_or_unresolved_target'] | 젖은 표본 10칸 중 8칸은 색상 대조까지 마쳤다. |
| AB046/AA022/HE109 | excluded_at_binding | ['different_or_unresolved_target'] | 젖은 표본의 오른쪽 2칸은 색상 기입이 아직 미완료다. |
| AB049/AA025/HE121 | excluded_at_binding | ['different_or_unresolved_target'] | 새벽 수식판독 계획은 2026년 8월 3일 운영위원에게 승인받았다. |
| AB049/AA026/HE129 | excluded_at_binding | ['different_or_unresolved_target'] | 이 일은 8월 3일 승인받은 수식 판독 계획의 범위에서 수행했다. |
| AB050/AA030/HE146 | excluded_at_binding | ['different_or_unresolved_target'] | 주석 판독의 기관 채택안은 2026년 9월 3일 부결되어 승인되지 않았다. |
| AB051/AA028/HE137 | excluded_at_binding | ['different_or_unresolved_target'] | 9월 6일 현재 기호 13개 전체의 판독은 여전히 미완료다. |
| AB051/AA028/HE138 | excluded_at_binding | ['different_or_unresolved_target'] | 13개 중 11개는 단위 판독을 마쳤다. |
| AB051/AA028/HE139 | not_observed_or_excluded | [] | 무게 기호 중 겹침 표시 2개는 뜻이 갈려 판독을 아직 마치지 못했다. |
| AB052/AA026/HE126 | excluded_at_binding | ['different_or_unresolved_target'] | 2026년 9월 4일 수식 24줄 전부의 판독을 마쳤다. |
| AB052/AA026/HE127 | not_observed_or_excluded | [] | 뒤쪽 15줄은 9월 3일 판독을 끝내고 다음 날 결과와 대조했다. |
| AB052/AA026/HE128 | excluded_at_binding | ['different_or_unresolved_target'] | 개인 메모에는 수식 4줄의 판독을 끝냈다는 기록도 있으나 앞뒤 위치는 적히지 않았다. |
| AB053/AA028/HE136 | excluded_at_binding | ['query_target_unresolved'] | 단위 판독 보완계획은 2026년 9월 1일 승인을 받았다. |
| AB054/AA030/HE147 | not_observed_or_excluded | [] | 9월 9일 주석 11항목 모두의 판독을 마쳤다. |
| AB054/AA030/HE148 | not_observed_or_excluded | [] | 아래 여백 3항목의 판독은 9월 7일 끝났다. |
| AB054/AA030/HE149 | not_observed_or_excluded | [] | 곁메모에는 주석 2항목을 판독했다는 기록도 있으나 어느 여백인지 명시하지 않았다. |
| AB058/AA030/HE147 | not_observed_or_excluded | [] | 9월 9일 주석 11항목 모두의 판독을 마쳤다. |
| AB058/AA030/HE148 | not_observed_or_excluded | [] | 아래 여백 3항목의 판독은 9월 7일 끝났다. |
| AB058/AA030/HE149 | not_observed_or_excluded | [] | 곁메모에는 주석 2항목을 판독했다는 기록도 있으나 어느 여백인지 명시하지 않았다. |
| AB061/AA034/HE166 | excluded_at_binding | ['different_or_unresolved_target'] | 더듬이도감 보완 제작안은 2026년 11월 2일 승인됐다. |
| AB062/AA031/HE151 | excluded_at_binding | ['different_or_unresolved_target'] | 날개도감 제작계획은 2026년 10월 2일 운영회의에서 승인됐다. |
| AB062/AA032/HE159 | excluded_at_binding | ['different_or_unresolved_target'] | 날개도감은 10월 2일 승인된 제작계획의 범위에 따라 완성한 자료다. |
| AB063/AA036/HE177 | not_observed_or_excluded | [] | 관찰 10단계 전체의 도감 제작은 인수 시점에도 끝나지 않았다. |
| AB063/AA036/HE178 | not_observed_or_excluded | [] | 중기 3단계의 도감 제작은 설명을 보완하여 마무리했다. |
| AB063/AA036/HE179 | not_observed_or_excluded | [] | 낱장에 적힌 도감 3단계는 완성 예정이라고만 되어 있어 실제 제작 결과를 알 수 없다. |
| AB064/AA034/HE167 | not_observed_or_excluded | [] | 설명판 12판 전부의 제작은 11월 6일 현재 완료되지 않았다. |
| AB064/AA034/HE168 | not_observed_or_excluded | [] | 12판 중 10판의 제작은 마쳤다. |
| AB064/AA034/HE169 | not_observed_or_excluded | [] | 실모양형 뒤쪽 2판은 사진 방향이 달라 제작이 아직 끝나지 않았다. |
| AB065/AA036/HE180 | not_observed_or_excluded | [] | 배경 자료인 다온자료원 무늬나비 날개 도감은 11월 4일 전체 17종의 제작을 마친 것으로 적혀 있다. |
| AB066/AA032/HE156 | excluded_at_binding | ['different_or_unresolved_target'] | 2026년 11월 4일 대상 17종 전부의 날개 도감 제작을 마쳤다. |
| AB066/AA032/HE157 | not_observed_or_excluded | [] | 여름형 11종의 도감 제작은 11월 3일 마무리했다. |
| AB066/AA032/HE158 | not_observed_or_excluded | [] | 낱장 기록에는 도감 3종을 제작했다는 말도 있으나 어느 계절형인지 적혀 있지 않다. |
| AB070/AA035/HE172 | not_observed_or_excluded | [] | 관찰 10단계 전체의 도감 제작은 끝나지 않았다. |
| AB070/AA035/HE173 | excluded_at_binding | ['different_or_unresolved_target'] | 초기 4단계는 사진과 설명을 묶어 제작을 마쳤다. |
| AB070/AA035/HE174 | excluded_at_binding | ['different_or_unresolved_target'] | 중기 3단계는 제작 완료 예정이라는 메모만 있어 실제 완성 여부를 알 수 없다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AB004/AA006 | correct_target | matched | matched | matched | 봉투 9묶음 모두의 표기 대조는 2월 9일 완료했다 |
| AB004/AA006 | correct_target | matched | matched | matched | 그 가운데 젖은씨 구역 3묶음은 2월 7일 대조를 마친 부분이다 |
| AB005/AA002 | correct_target | matched | matched | mismatched | 2026년 2월 2일 여울표찰의 12종 전부에 대한 대조가 끝났다 |
| AB018/AA012 | correct_target | matched | matched | mismatched | 다온자료원 고리성운 사진 분류의 별첨에는 4월 4일 원판 18장 전부의 분류를 마쳤다고 적혀 있다 |
| AB041/AA020 | correct_target | matched | matched | mismatched | 2026년 7월 3일 표본 20점 모두의 입도 목록 작성을 끝냈다 |
| AB041/AA020 | correct_target | matched | matched | matched | 하류 12점의 목록 작성은 7월 2일 완료한 뒤 |
| AB042/AA021 | correct_target | matched | not_applicable | mismatched | 돌샘 색상목록 편성안은 2026년 6월 5일 승인받지 못했다 |

실제 반복 인용 그룹 0개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
