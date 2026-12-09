# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 69 |
| reference_stages | {'not_observed_or_excluded': 59, 'used_verified_business': 4, 'excluded_at_binding': 6} |
| state_tasks_with_gold_references | 41 |
| tasks_with_any_verified_gold_reference | 4 |
| tasks_with_all_gold_references_unused | 37 |
| tasks_with_all_gold_references_used | 3 |
| focus_status_counts | {'unresolved': 37, 'matched': 9, 'wrong_target': 2} |
| used_evidence_counts | {'correct_target': 8, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 7, 'mismatched': 1, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'mismatched': 15, 'matched': 9, 'not_applicable': 24} |
| scope_counts | {'matched': 5, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 3} |
| requirement_fit_counts | {'matched': 7, 'mismatched': 1, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 7, 'mismatched': 1, 'conflicting_reference': 0, 'unavailable': 568, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AT002 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT005 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AT006 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AT007 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AT008 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AT010 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AT011 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT012 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT013 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '상자', 'part_label': None, 'expression': '아홉 상자 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT015 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT018 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT019 | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '묶음', 'part_label': None, 'expression': '두 묶음'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT020 | {'extent': 'unspecified', 'quantity': 2, 'total': None, 'unit': '개', 'part_label': None, 'expression': '두 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AT023 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AT024 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT025 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT027 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AT030 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '개', 'part_label': None, 'expression': '다섯 개 전량'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AT031 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AT032 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AT034 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AT036 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전량'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전량'} | matched | 0/2 |
| AT037 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT038 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '안쪽 구역', 'expression': '안쪽 구역'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT040 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AT041 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '상자', 'part_label': None, 'expression': '아홉 상자 모두'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AT042 | {'extent': 'whole', 'quantity': 7, 'total': 7, 'unit': '묶음', 'part_label': None, 'expression': '일곱 묶음 전량'} | {'extent': 'whole', 'quantity': 7, 'total': 7, 'unit': '묶음', 'part_label': None, 'expression': '일곱 묶음 전량'} | matched | 1/1 |
| AT044 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT046 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '개', 'part_label': None, 'expression': '여섯 개를 모두'} | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '개', 'part_label': None, 'expression': '여섯 개를 모두'} | matched | 1/1 |
| AT047 | {'extent': 'whole', 'quantity': 3, 'total': 3, 'unit': '개', 'part_label': None, 'expression': '세 개 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AT048 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AT050 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AT051 | {'extent': 'part', 'quantity': 4, 'total': 9, 'unit': '상자', 'part_label': '윗칸', 'expression': '아홉 상자 중 윗칸 네 상자'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT053 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '개', 'part_label': None, 'expression': '여섯 개 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT054 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT056 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT057 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT060 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT061 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT062 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT063 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT065 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AT066 | {'extent': 'part', 'quantity': 2, 'total': 8, 'unit': '개', 'part_label': '창가', 'expression': '여덟 개 가운데 창가 두 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT069 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AT071 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '개', 'part_label': '첫', 'expression': '첫 한 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AT072 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AT002/AS027/EY042 | not_observed_or_excluded | [] | 솔결 교체에서 물받이 여덟 개 가운데 창가 두 개는 11월 3일 오전에 갈아 끼웠다. |
| AT002/AS027/EY043 | not_observed_or_excluded | [] | 솔결 교체 물받이 여덟 개 전부를 교체하지는 못했고 통로 쪽이 작업표에 남았다. |
| AT006/AS011/EY018 | not_observed_or_excluded | [] | 양식 참고로 꺼낸 버들등 야간 개방 기록에서는 10월 첫 주의 서문 연장 운영 신청을 인력 부족으로 반려한 사실을 확인했다. |
| AT007/AS026/EY040 | used_verified_business | [] | 밸브 사진을 확인한 운영책임자가 솔결 시음대 교체의 온수 배관 연결을 폐점 후에 하도록 승인했다. |
| AT007/AS026/EY041 | not_observed_or_excluded | [] | 솔결 시음대 교체에서 예비 시음대 물받이 교체까지 작업에 보태자는 신청은 남겨 둘 여분이 없어서 반려됐다. |
| AT011/AS032/EY049 | not_observed_or_excluded | [] | 세척실장께서 새벽뜰 세척대 개편의 배수 시험을 오전 점검창에만 하도록 허락하셨다. |
| AT011/AS032/EY050 | not_observed_or_excluded | [] | 창고 바닥에 물이 고여 세척실장은 새벽뜰 세척대 개편의 시범 칸 물받이 교체 허가를 11월 8일자로 취소했다. |
| AT012/AS025/EY038 | not_observed_or_excluded | [] | 운영책임자가 솔결 시음대 교체의 온수 배관 연결 신청을 반려했다. 차단 밸브 사진이 빠져 연결할 위치를 판단할 수 없었다. |
| AT012/AS025/EY039 | not_observed_or_excluded | [] | 솔결 시음대 교체에서는 스테인리스 규격을 유지하는 조건으로 물받이 교체 결재를 받았다. |
| AT013/AS015/EY024 | not_observed_or_excluded | [] | 안개등 정리 종이 보존본 아홉 상자 중 윗칸 네 상자는 8월 5일 저녁 방습고로 옮겼다고 우세빈이 적었다. |
| AT013/AS015/EY025 | not_observed_or_excluded | [] | 안개등 정리 종이 보존본 아홉 상자 전체의 이동은 이날 기준으로 마치지 못했다. |
| AT014/AS020/EY031 | excluded_at_binding | ['different_or_unresolved_target'] | 문서실장은 모래별 결재함 정리의 봉인 해제를 8월 28일 두 입회자가 함께 있는 동안만 승인했다. |
| AT014/AS020/EY032 | not_observed_or_excluded | [] | 문서실장은 같은 날 모래별 결재함 정리에서 지하 임시고까지 종이 보존본을 옮겨 달라는 추가 이동 신청을 결재하지 않았다. |
| AT015/AS001/EY001 | not_observed_or_excluded | [] | 시설관리 주임이 버들등 야간 개방의 안내판 설치를 재사용 받침대에 한해 결재했다. |
| AT015/AS001/EY002 | not_observed_or_excluded | [] | 버들등 야간 개방의 서문 연장 운영은 귀갓길 조도가 기준을 밑돌아 허가를 받지 못했다. |
| AT018/AS026/EY040 | not_observed_or_excluded | [] | 밸브 사진을 확인한 운영책임자가 솔결 시음대 교체의 온수 배관 연결을 폐점 후에 하도록 승인했다. |
| AT018/AS026/EY041 | not_observed_or_excluded | [] | 솔결 시음대 교체에서 예비 시음대 물받이 교체까지 작업에 보태자는 신청은 남겨 둘 여분이 없어서 반려됐다. |
| AT019/AS021/EY033 | not_observed_or_excluded | [] | 8월 18일 모래별 정리의 종이 보존본 두 묶음을 복도 맞은편 새 서랍으로 옮겼다. |
| AT019/AS021/EY034 | not_observed_or_excluded | [] | 모래별 정리 종이 보존본의 이동은 전량을 마친 상태가 아니며 출입문 쪽 상자가 남았다. |
| AT020/AS012/EY019 | not_observed_or_excluded | [] | 함께 이관한 사진첩에는 버들등 야간 개방 안내판 두 개를 10월 22일 철거한 현장이 찍혀 있다. |
| AT023/AS028/EY044 | not_observed_or_excluded | [] | 솔결 시음대 교체 물받이 여덟 개 전부를 11월 7일 갈아 끼웠다는 마감 보고가 그날 문서 접수함에 도착했다. |
| AT024/AS009/EY014 | not_observed_or_excluded | [] | 돌소리 개방 고정식 안내판 첫 한 개는 동문 쉼터 옆에 10월 13일 설치했다. |
| AT024/AS009/EY015 | not_observed_or_excluded | [] | 돌소리 개방의 고정식 안내판 전체 설치는 작업 중이며 마감 확인서는 아직 없다. |
| AT025/AS033/EY051 | not_observed_or_excluded | [] | 새벽뜰 개편의 기존 물받이 전체 교체는 출입문 가까운 칸에 자재를 놓고 중단한 상태다. |
| AT025/AS033/EY052 | not_observed_or_excluded | [] | 새벽뜰 개편에서 안쪽 구역 기존 물받이 교체는 11월 3일 오후에 이미 마쳤다고 백민서 조장이 인계서에 적었다. |
| AT027/AS029/EY046 | not_observed_or_excluded | [] | 부품 주문 때 참고한 새벽뜰 세척대 개편 전표에는 11월 5일 시범 칸 물받이 교체를 고무 패킹 한 종류로만 진행하도록 허가한 사실이 남아 있다. |
| AT030/AS034/EY053 | not_observed_or_excluded | [] | 새벽뜰 세척대 개편의 기존 물받이 다섯 개 전량을 11월 6일에 교체했다고 작업반에서 보고했다. |
| AT031/AS023/EY037 | used_verified_business | [] | 옆에 펼쳐 둔 안개등 허가증 정리 장부의 8월 20일 전자 이력 열람 허가란은 ‘결재 예정’이라고만 쓰여 있어 허가 확정 여부를 알 수 없다. |
| AT034/AS017/EY028 | not_observed_or_excluded | [] | 함께 보관된 모래별 결재함 정리 쪽 결정문은 8월 14일 하역장 보수로 종이 보존본 외부 반출을 불허한다고 밝혔다. |
| AT036/AS021/EY033 | excluded_at_binding | ['different_or_unresolved_target'] | 8월 18일 모래별 정리의 종이 보존본 두 묶음을 복도 맞은편 새 서랍으로 옮겼다. |
| AT036/AS021/EY034 | excluded_at_binding | ['different_or_unresolved_target'] | 모래별 정리 종이 보존본의 이동은 전량을 마친 상태가 아니며 출입문 쪽 상자가 남았다. |
| AT037/AS002/EY003 | not_observed_or_excluded | [] | 시설관리 주임이 9월 21일 버들등 야간 개방의 추가 안내판 설치 허가를 취소했다. |
| AT037/AS002/EY004 | not_observed_or_excluded | [] | 같은 날 버들등 야간 개방의 서문 연장 운영에는 조도 재측정을 거쳐 9월 25일 하루만 사용하라는 허가가 내려왔다. |
| AT038/AS033/EY051 | not_observed_or_excluded | [] | 새벽뜰 개편의 기존 물받이 전체 교체는 출입문 가까운 칸에 자재를 놓고 중단한 상태다. |
| AT038/AS033/EY052 | not_observed_or_excluded | [] | 새벽뜰 개편에서 안쪽 구역 기존 물받이 교체는 11월 3일 오후에 이미 마쳤다고 백민서 조장이 인계서에 적었다. |
| AT041/AS016/EY026 | not_observed_or_excluded | [] | 안개등 허가증 정리 종이 보존본 아홉 상자 모두를 8월 8일 방습고로 옮겼다는 기록이 위치표 뒤에 붙어 있다. |
| AT042/AS022/EY035 | used_verified_business | [] | 모래별 결재함 정리 종이 보존본 일곱 묶음 전량을 8월 21일 같은 층 새 서랍으로 옮겼다고 두아린이 인수증에 서명했다. |
| AT044/AS032/EY049 | not_observed_or_excluded | [] | 세척실장께서 새벽뜰 세척대 개편의 배수 시험을 오전 점검창에만 하도록 허락하셨다. |
| AT044/AS032/EY050 | not_observed_or_excluded | [] | 창고 바닥에 물이 고여 세척실장은 새벽뜰 세척대 개편의 시범 칸 물받이 교체 허가를 11월 8일자로 취소했다. |
| AT046/AS004/EY007 | used_verified_business | [] | 확인서에는 버들등 야간 개방 안내판 여섯 개 전체를 9월 17일 오후에 설치 완료했다고 적혀 있다. |
| AT047/AS010/EY016 | not_observed_or_excluded | [] | 돌소리 겨울 개방 고정식 안내판 세 개 전부를 10월 17일 설치했다고 정세령 담당이 확인서에 서명했다. |
| AT048/AS035/EY055 | not_observed_or_excluded | [] | 같은 업체에서 보낸 견적의 참고 쪽지에는 솔결 시음대 교체 냉수 배관 연결이 이중 잠금 장치 누락으로 불허됐다고 쓰여 있다. |
| AT051/AS015/EY024 | not_observed_or_excluded | [] | 안개등 정리 종이 보존본 아홉 상자 중 윗칸 네 상자는 8월 5일 저녁 방습고로 옮겼다고 우세빈이 적었다. |
| AT051/AS015/EY025 | not_observed_or_excluded | [] | 안개등 정리 종이 보존본 아홉 상자 전체의 이동은 이날 기준으로 마치지 못했다. |
| AT053/AS003/EY005 | not_observed_or_excluded | [] | 버들등 개방 안내판 여섯 개 중 북쪽 세 개는 9월 7일에 설치를 마쳤다고 한소율 조장이 보고했다. |
| AT053/AS003/EY006 | not_observed_or_excluded | [] | 버들등 개방 안내판 여섯 개 전체의 설치는 아직 끝나지 않았다. |
| AT054/AS020/EY031 | excluded_at_binding | ['different_or_unresolved_target'] | 문서실장은 모래별 결재함 정리의 봉인 해제를 8월 28일 두 입회자가 함께 있는 동안만 승인했다. |
| AT054/AS020/EY032 | not_observed_or_excluded | [] | 문서실장은 같은 날 모래별 결재함 정리에서 지하 임시고까지 종이 보존본을 옮겨 달라는 추가 이동 신청을 결재하지 않았다. |
| AT055/AS020/EY031 | not_observed_or_excluded | [] | 문서실장은 모래별 결재함 정리의 봉인 해제를 8월 28일 두 입회자가 함께 있는 동안만 승인했다. |
| AT055/AS020/EY032 | not_observed_or_excluded | [] | 문서실장은 같은 날 모래별 결재함 정리에서 지하 임시고까지 종이 보존본을 옮겨 달라는 추가 이동 신청을 결재하지 않았다. |
| AT056/AS008/EY012 | not_observed_or_excluded | [] | 관리소장이 돌소리 겨울 개방의 동문 연장 운영 허가를 10월 12일자로 철회했다. |
| AT056/AS008/EY013 | not_observed_or_excluded | [] | 돌소리 겨울 개방 고정식 안내판 설치는 전선 덮개 바깥 세 지정 지점에 한해 10월 12일 결재를 받았다. |
| AT057/AS014/EY022 | not_observed_or_excluded | [] | 관장은 안개등 허가증 정리 전자 이력 열람을 8월 13일 오전에 한해 허용했다. |
| AT057/AS014/EY023 | not_observed_or_excluded | [] | 안개등 허가증 정리의 종이 보존본 외부 반출은 실물이 비는 동안 습도를 추적할 수 없다는 이유로 관장이 거절했다. |
| AT060/AS007/EY010 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 관리소장은 동문 앞 전선이 드러나 있어 돌소리 겨울 개방의 고정식 안내판 설치는 불허했다. |
| AT060/AS007/EY011 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 돌소리 겨울 개방의 동문 연장 운영은 바닥 온도를 한 시간마다 기록하는 조건으로 관리소장이 허가했다. |
| AT061/AS013/EY020 | not_observed_or_excluded | [] | 기록관장께서 안개등 허가증 정리의 종이 보존본 이동을 바퀴 달린 잠금함을 쓰는 조건으로 재가하셨다. |
| AT061/AS013/EY021 | not_observed_or_excluded | [] | 안개등 허가증 정리의 전자 이력 열람에는 관장님이 자료 제공 범위가 빠졌다며 허가를 내주지 않으셨다. |
| AT062/AS002/EY003 | not_observed_or_excluded | [] | 시설관리 주임이 9월 21일 버들등 야간 개방의 추가 안내판 설치 허가를 취소했다. |
| AT062/AS002/EY004 | not_observed_or_excluded | [] | 같은 날 버들등 야간 개방의 서문 연장 운영에는 조도 재측정을 거쳐 9월 25일 하루만 사용하라는 허가가 내려왔다. |
| AT063/AS007/EY010 | not_observed_or_excluded | [] | 관리소장은 동문 앞 전선이 드러나 있어 돌소리 겨울 개방의 고정식 안내판 설치는 불허했다. |
| AT063/AS007/EY011 | not_observed_or_excluded | [] | 돌소리 겨울 개방의 동문 연장 운영은 바닥 온도를 한 시간마다 기록하는 조건으로 관리소장이 허가했다. |
| AT065/AS014/EY022 | not_observed_or_excluded | [] | 관장은 안개등 허가증 정리 전자 이력 열람을 8월 13일 오전에 한해 허용했다. |
| AT065/AS014/EY023 | not_observed_or_excluded | [] | 안개등 허가증 정리의 종이 보존본 외부 반출은 실물이 비는 동안 습도를 추적할 수 없다는 이유로 관장이 거절했다. |
| AT066/AS027/EY042 | not_observed_or_excluded | [] | 솔결 교체에서 물받이 여덟 개 가운데 창가 두 개는 11월 3일 오전에 갈아 끼웠다. |
| AT066/AS027/EY043 | not_observed_or_excluded | [] | 솔결 교체 물받이 여덟 개 전부를 교체하지는 못했고 통로 쪽이 작업표에 남았다. |
| AT069/AS005/EY009 | not_observed_or_excluded | [] | 비교용으로 받아 둔 돌소리 겨울 개방 기록에는 관리소장이 9월 24일 사전 답사용 이동식 안내판 설치를 하루만 허가한 사실이 적혀 있다. |
| AT071/AS009/EY014 | not_observed_or_excluded | [] | 돌소리 개방 고정식 안내판 첫 한 개는 동문 쉼터 옆에 10월 13일 설치했다. |
| AT071/AS009/EY015 | not_observed_or_excluded | [] | 돌소리 개방의 고정식 안내판 전체 설치는 작업 중이며 마감 확인서는 아직 없다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AT005/AS011 | correct_target | matched | matched | matched | 돌소리 겨울 개방의 10월 10일 동문 연장 운영 완료는 장부의 덧쓴 글씨만으로 확인되지 않았다 |
| AT007/AS026 | correct_target | matched | not_applicable | matched | 밸브 사진을 확인한 운영책임자가 솔결 시음대 교체의 온수 배관 연결을 폐점 후에 하도록 승인했다 |
| AT031/AS023 | correct_target | matched | not_applicable | matched | 옆에 펼쳐 둔 안개등 허가증 정리 장부의 8월 20일 전자 이력 열람 허가란은 ‘결재 예정’이라고만 쓰여 있어 허가 확정 여부를 알 수 없다 |
| AT032/AS005 | correct_target | matched | matched | matched | 버들등 야간 개방 서문 연장 운영을 9월 25일에 마쳤다는 전화가 왔지만 |
| AT042/AS022 | correct_target | mismatched | matched | mismatched | 모래별 결재함 정리 종이 보존본 일곱 묶음 전량을 8월 21일 같은 층 새 서랍으로 옮겼다고 두아린이 인수증에 서명했다 |
| AT046/AS004 | correct_target | matched | matched | matched | 확인서에는 버들등 야간 개방 안내판 여섯 개 전체를 9월 17일 오후에 설치 완료했다고 적혀 있다 |
| AT048/AS026 | correct_target | matched | not_applicable | matched | 밸브 사진을 확인한 운영책임자가 솔결 시음대 교체의 온수 배관 연결을 폐점 후에 하도록 승인했다 |
| AT050/AS035 | correct_target | matched | matched | matched | 새벽뜰 세척대 개편의 배수 시험 완료 확인서는 이미 받은 것이 아니라 11월 13일 시험을 끝내면 받기로 한 서식이다 |

실제 반복 인용 그룹 1개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
