# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 36 |
| reference_stages | {'not_observed_or_excluded': 35, 'excluded_at_binding': 1} |
| state_tasks_with_gold_references | 25 |
| tasks_with_any_verified_gold_reference | 0 |
| tasks_with_all_gold_references_unused | 25 |
| tasks_with_all_gold_references_used | 0 |
| focus_status_counts | {'unresolved': 19, 'matched': 15, 'wrong_target': 1} |
| used_evidence_counts | {'correct_target': 2, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 2, 'mismatched': 0, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'mismatched': 12, 'not_applicable': 18, 'matched': 5} |
| scope_counts | {'matched': 0, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 2} |
| requirement_fit_counts | {'matched': 1, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 1} |
| requirement_summary_counts | {'matched': 1, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 407, 'missing': 0, 'invalid': 0, 'not_applicable': 12} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AR004 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '빠짐없이'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AR009 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AR010 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '칸', 'part_label': None, 'expression': '열 칸 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AR011 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AR012 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR015 | {'extent': 'whole', 'quantity': 4, 'total': 4, 'unit': '곳', 'part_label': None, 'expression': '쉼터 네 곳에 모두'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AR016 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR018 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR023 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AR024 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '건', 'part_label': None, 'expression': '열두 건 빠짐없이 다'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AR025 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AR028 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AR029 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AR031 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AR033 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '장', 'part_label': '연결 통로 쪽', 'expression': '연결 통로 쪽 남은 두 장'} | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '장', 'part_label': '남은', 'expression': '남은 두 장'} | mismatched | 0/2 |
| AR035 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR038 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '오른쪽 열', 'expression': '오른쪽 열'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AR039 | {'extent': 'part', 'quantity': 3, 'total': 7, 'unit': '개', 'part_label': '대기실 쪽 첫', 'expression': '수거통 일곱 개 중 대기실 쪽 첫 세 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AR040 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AR043 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR044 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '언덕 구간', 'expression': '언덕 구간'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AR047 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AR049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR050 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '항구 편', 'expression': '항구 편'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AR051 | {'extent': 'part', 'quantity': 6, 'total': None, 'unit': '칸', 'part_label': '위쪽', 'expression': '위쪽 여섯 칸'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AR052 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AR053 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '장', 'part_label': None, 'expression': '여덟 장을 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AR055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR056 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR057 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AR059 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AR061 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AR067 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AR071 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AR004/AQ017/EX022 | not_observed_or_excluded | [] | 물빛 공방 공유가마 예약판 교체 작업에서 교체용 걸쇠 레일을 전부 설치했습니다. |
| AR010/AQ029/EX039 | not_observed_or_excluded | [] | 대여함 열 칸 전체의 물받이 시험은 아직 마치지 못했습니다. |
| AR011/AQ025/EX034 | not_observed_or_excluded | [] | 해온 우산수선소 회수대 교체의 수거통 분류표는 아직 전부 붙이지 못했다고 전달받았습니다. |
| AR011/AQ032/EX042 | not_observed_or_excluded | [] | 해온 우산수선소 회수대 교체 작업에서 수거통 일곱 개 중 대기실 쪽 첫 세 개에 분류표를 붙였습니다. |
| AR011/AQ032/EX043 | not_observed_or_excluded | [] | 수거통 일곱 개 전체의 분류표 부착은 아직 끝나지 않았습니다. |
| AR012/AQ015/EX019 | not_observed_or_excluded | [] | 공방 대표는 물빛 공방 공유가마 예약판 교체의 시행을 승인하셨습니다. |
| AR015/AQ019/EX026 | not_observed_or_excluded | [] | 소란재 골목소리 산책 지도의 인쇄본을 쉼터 네 곳 전부에 비치했다는 운영팀 보고가 도착했습니다. |
| AR016/AQ023/EX030 | not_observed_or_excluded | [] | 협의회는 소란재 골목소리 산책 지도의 골목 음원 야간 공개에 승인서를 내주지 않았습니다. |
| AR018/AQ028/EX037 | not_observed_or_excluded | [] | 너울들 씨앗도서함 대여함 보수의 방습받침 부착에는 결재가 났습니다. |
| AR023/AQ026/EX036 | not_observed_or_excluded | [] | 해온 우산수선소 회수대 교체의 뒷문 옆 임시 회수대 설치는 전날 승인됐습니다. |
| AR023/AQ033/EX044 | not_observed_or_excluded | [] | 관리인은 8월 7일 해온 우산수선소 회수대 교체의 뒷문 옆 임시 회수대 설치를 허가해 주셨습니다. |
| AR024/AQ010/EX014 | not_observed_or_excluded | [] | 산숨 생활사관 구술기록 정리의 내부 열람용 목록은 열두 건 전체를 작성했습니다. |
| AR028/AQ018/EX025 | not_observed_or_excluded | [] | 소란재 골목소리 산책 지도의 시청 앞 시연은 이미 허락받은 건이어서 |
| AR028/AQ020/EX027 | not_observed_or_excluded | [] | 4월 6일 시청 행사 담당이 소란재 골목소리 산책 지도의 시청 앞 시연을 허가했습니다. |
| AR033/AQ002/EX003 | not_observed_or_excluded | [] | 촉각 안내판 여덟 장 중 현관 쪽 여섯 장의 검수를 마쳤습니다. |
| AR033/AQ002/EX004 | not_observed_or_excluded | [] | 연결 통로 쪽 남은 두 장은 아직 검수하지 않았습니다. |
| AR035/AQ018/EX024 | not_observed_or_excluded | [] | 물빛 공방 공유가마 예약판 교체의 주말 야간 회차 신설은 대표가 불허했습니다. |
| AR038/AQ014/EX017 | not_observed_or_excluded | [] | 물빛 공방 공유가마 예약판 교체에서는 4월 20일에 표찰 스무 개 중 왼쪽 열의 다섯 개를 옮겼습니다. |
| AR038/AQ014/EX018 | not_observed_or_excluded | [] | 오른쪽 열의 표찰 이전은 끝나지 않았습니다. |
| AR039/AQ032/EX042 | not_observed_or_excluded | [] | 해온 우산수선소 회수대 교체 작업에서 수거통 일곱 개 중 대기실 쪽 첫 세 개에 분류표를 붙였습니다. |
| AR039/AQ032/EX043 | not_observed_or_excluded | [] | 수거통 일곱 개 전체의 분류표 부착은 아직 끝나지 않았습니다. |
| AR043/AQ026/EX035 | not_observed_or_excluded | [] | 너울들 씨앗도서함 대여함 보수 기간에 대여 창구를 창고로 옮기는 안은 허가하지 않기로 했습니다. |
| AR044/AQ024/EX031 | not_observed_or_excluded | [] | 소란재 골목소리 산책 지도는 4월 25일 안내 지점 아홉 곳 중 다리 구간 세 곳의 설명을 녹음했습니다. |
| AR044/AQ024/EX032 | not_observed_or_excluded | [] | 언덕 구간의 설명 녹음은 아직 끝내지 못했습니다. |
| AR049/AQ035/EX047 | not_observed_or_excluded | [] | 해온 우산수선소 회수대 교체의 앞길 바닥 고정 설치 허가는 관리조합이 내주지 않았습니다. |
| AR050/AQ009/EX012 | not_observed_or_excluded | [] | 산숨 생활사관 구술기록 정리에서 열두 건 중 장터 편 네 건의 자막 검수가 2월 20일에 끝났습니다. |
| AR050/AQ009/EX013 | not_observed_or_excluded | [] | 항구 편의 자막 검수는 아직 마치지 못했습니다. |
| AR051/AQ030/EX040 | not_observed_or_excluded | [] | 너울들 씨앗도서함 대여함 보수에서 위쪽 여섯 칸의 문고리는 8월 16일에 손봤습니다. |
| AR051/AQ030/EX041 | not_observed_or_excluded | [] | 아래쪽 세 칸의 문고리에는 아직 손대지 못했습니다. |
| AR052/AQ001/EX001 | not_observed_or_excluded | [] | 도서관장은 2월 9일 모랫결 낭독도서관 촉각 안내판의 제작을 승인하셨습니다. |
| AR052/AQ008/EX011 | excluded_at_binding | ['different_or_unresolved_action'] | 모랫결 낭독도서관 촉각 안내판의 제작은 2월 9일에 승인된 건입니다. |
| AR053/AQ003/EX005 | not_observed_or_excluded | [] | 현장 반장은 모랫결 낭독도서관 촉각 안내판 여덟 장 모두를 벽에 붙였다고 보고했습니다. |
| AR055/AQ016/EX020 | not_observed_or_excluded | [] | 물빛 공방 공유가마 예약판 교체의 시각 알림 연동은 운영위원회에서 심의 안건으로만 올려 둔 상태입니다. |
| AR056/AQ004/EX006 | not_observed_or_excluded | [] | 모랫결 낭독도서관 촉각 안내판의 야간 조명 점등 허가는 2월 28일부로 취소됐습니다. |
| AR057/AQ007/EX009 | not_observed_or_excluded | [] | 관장은 2월 10일 산숨 생활사관 구술기록 정리의 녹취 외부 반출을 허락하지 않으셨습니다. |
| AR071/AQ008/EX010 | not_observed_or_excluded | [] | 산숨 생활사관 구술기록 정리의 유족 확인용 인쇄에는 관장이 결재를 내주셨습니다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AR009/AQ026 | correct_target | matched | not_applicable | matched | 해온 우산수선소 회수대 교체의 뒷문 옆 임시 회수대 설치는 전날 승인됐습니다 |
| AR066/AQ008 | correct_target | matched | not_applicable | not_applicable | 시설팀에서 회람한 모랫결 낭독도서관 촉각 안내판의 제작은 2월 9일에 승인된 건입니다 |

실제 반복 인용 그룹 0개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
