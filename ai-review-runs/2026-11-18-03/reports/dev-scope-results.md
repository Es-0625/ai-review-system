# dev 근거 회수·범위 추출 — dev-04

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 56 |
| reference_stages | {'used_verified_business': 12, 'excluded_at_binding': 9, 'not_observed_or_excluded': 35} |
| state_tasks_with_gold_references | 30 |
| tasks_with_any_verified_gold_reference | 9 |
| tasks_with_all_gold_references_unused | 21 |
| tasks_with_all_gold_references_used | 9 |
| focus_status_counts | {'matched': 8, 'unresolved': 33, 'wrong_target': 1} |
| used_evidence_counts | {'correct_target': 40, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 36, 'mismatched': 0, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 4, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 21, 'matched': 8, 'mismatched': 13} |
| scope_counts | {'matched': 2, 'mismatched': 4, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 34} |
| requirement_fit_counts | {'matched': 31, 'mismatched': 5, 'conflicting_reference': 0, 'unavailable': 3, 'missing': 0, 'invalid': 1, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 31, 'mismatched': 5, 'conflicting_reference': 0, 'unavailable': 468, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AN002 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AN003 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |
| AN005 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN006 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AN007 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AN009 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AN011 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '장', 'part_label': None, 'expression': '다섯 장 전부'} | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '장', 'part_label': None, 'expression': '다섯 장 전부'} | matched | 0/0 |
| AN014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN015 | {'extent': 'whole', 'quantity': 11, 'total': 11, 'unit': '칸', 'part_label': None, 'expression': '열한 칸 전부'} | {'extent': 'whole', 'quantity': 11, 'total': 11, 'unit': '칸', 'part_label': None, 'expression': '열한 칸 전부'} | matched | 0/0 |
| AN016 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '장', 'part_label': '물양장 쪽', 'expression': '물양장 쪽 두 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AN018 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '칸', 'part_label': '계단 쪽', 'expression': '계단 쪽 두 칸'} | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '칸', 'part_label': '계단 쪽', 'expression': '계단 쪽 두 칸'} | matched | 0/2 |
| AN019 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 0/2 |
| AN020 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '동쪽 연장부', 'expression': '동쪽 연장부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AN021 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AN022 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/3 |
| AN028 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/3 |
| AN030 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN032 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN033 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN039 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN040 | {'extent': 'part', 'quantity': 3, 'total': 8, 'unit': '개', 'part_label': '남쪽', 'expression': '여덟 개 중 남쪽 세 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '여덟 개 중 남쪽 세 개'} | mismatched | 0/2 |
| AN041 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전량'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AN042 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AN043 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '장', 'part_label': '정문 반납함용', 'expression': '정문 반납함용 한 장'} | {'extent': 'unspecified', 'quantity': 1, 'total': None, 'unit': '장', 'part_label': None, 'expression': '한 장'} | mismatched | 0/0 |
| AN044 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN045 | {'extent': 'part', 'quantity': 3, 'total': 8, 'unit': '개', 'part_label': '북쪽', 'expression': '여덟 개 중 북쪽 세 개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '여덟 개 중 북쪽 세 개'} | mismatched | 0/0 |
| AN046 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN047 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AN048 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '장', 'part_label': None, 'expression': '열두 장 모두'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AN049 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/4 |
| AN050 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN051 | {'extent': 'whole', 'quantity': 11, 'total': 11, 'unit': '칸', 'part_label': None, 'expression': '열한 칸 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AN052 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN053 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/5 |
| AN055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AN057 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전면'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AN058 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '옥외 임시함', 'expression': '옥외 임시함'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AN060 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '별관 오른편', 'expression': '별관 오른편 띠지 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AN064 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AN066 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전부'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전부'} | matched | 0/1 |
| AN068 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '장', 'part_label': '출입구 쪽', 'expression': '출입구 쪽 한 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AN071 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AN002/AM010/EV013 | used_verified_business | [] | 상부 개폐창이 바람을 맞으면 잠금쇠가 풀려 시설보전 담당자가 8월 7일 천창 배수홈 세척을 허락하지 않았다. |
| AN002/AM031/EV051 | used_verified_business | [] | 같은 판정서에 천창 배수홈 세척은 개폐창 걸쇠 문제로 불허되었다고 기록돼 있다. |
| AN003/AM005/EV007 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 임시 유도등이 비상 사다리 쪽을 비추지 못해 안전검토 담당자는 수변잔교 야간 안전등 교체에 허가를 내주지 않았다. |
| AN003/AM022/EV034 | excluded_at_binding | ['different_or_unresolved_target'] | 비교용으로 붙인 회신에 따르면 수변잔교 야간 안전등 교체는 4월 9일에 조건부로 승인됐다. |
| AN003/AM026/EV040 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 4월 9일 운영책임자가 통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로 수변잔교 야간 안전등 교체를 결재했다. |
| AN005/AM005/EV007 | used_verified_business | [] | 임시 유도등이 비상 사다리 쪽을 비추지 못해 안전검토 담당자는 수변잔교 야간 안전등 교체에 허가를 내주지 않았다. |
| AN006/AM022/EV034 | used_verified_business | [] | 비교용으로 붙인 회신에 따르면 수변잔교 야간 안전등 교체는 4월 9일에 조건부로 승인됐다. |
| AN006/AM026/EV040 | used_verified_business | [] | 4월 9일 운영책임자가 통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로 수변잔교 야간 안전등 교체를 결재했다. |
| AN007/AM035/EV057 | not_observed_or_excluded | [] | 심의 담당이 8월 12일 천창 완료판 교체 허가를 거둬들인다고 결론을 냈다. |
| AN007/AM035/EV058 | not_observed_or_excluded | [] | 무광 바탕이면 천창 완료판 교체를 다시 승인받는다고 볼 수 있는지는 결정 전이라 알 수 없다. |
| AN009/AM022/EV033 | used_verified_business | [] | 4월 9일 통로심사 담당자가 수변잔교 야간 점등 허가 표지 부착을 불허했다. |
| AN009/AM026/EV041 | used_verified_business | [] | 같은 날 수변잔교 야간 점등 허가 표지 부착 안건은 고정턱이 돌출된다는 이유로 반려됐다. |
| AN016/AM033/EV053 | not_observed_or_excluded | [] | 수변잔교 야간 점등 허가 표지는 물양장 쪽 두 장을 부착했다. |
| AN016/AM033/EV054 | not_observed_or_excluded | [] | 잔교 허가표지 전체 부착은 이날 마무리되지 않았다. |
| AN018/AM020/EV029 | excluded_at_binding | ['different_or_unresolved_target'] | 천창 배수홈 세척은 아치 쪽 네 칸을 끝냈다. |
| AN018/AM020/EV030 | not_observed_or_excluded | [] | 천창 배수홈 세척은 계단 쪽 두 칸에 아직 손을 대지 못했다. |
| AN019/AM019/EV027 | excluded_at_binding | ['different_or_unresolved_target'] | 수거반은 도서반납함 동결 방지 덮개를 네 장 설치했다고 점검지에 적었다. |
| AN019/AM019/EV028 | not_observed_or_excluded | [] | 반납함 덮개 전체 설치에는 아직 손볼 곳이 남았다. |
| AN021/AM008/EV010 | excluded_at_binding | ['different_or_unresolved_action', 'different_or_unresolved_approval_business'] | 6월 13일 자산관리실장은 분말 잉크로 인쇄한 도서반납함 반입 승인 띠지로 바꾸는 작업에 허가를 내줬다. |
| AN022/AM019/EV027 | not_observed_or_excluded | [] | 수거반은 도서반납함 동결 방지 덮개를 네 장 설치했다고 점검지에 적었다. |
| AN022/AM019/EV028 | not_observed_or_excluded | [] | 반납함 덮개 전체 설치에는 아직 손볼 곳이 남았다. |
| AN022/AM024/EV037 | not_observed_or_excluded | [] | 도서반납함 동결 방지 덮개는 열두 장 모두 6월 18일에 설치를 마쳤다. |
| AN028/AM025/EV039 | not_observed_or_excluded | [] | 현장주임은 4월 19일에 수변잔교 야간 점등 허가 표지 전량을 난간에 부착했다고 서명했다. |
| AN028/AM033/EV053 | not_observed_or_excluded | [] | 수변잔교 야간 점등 허가 표지는 물양장 쪽 두 장을 부착했다. |
| AN028/AM033/EV054 | not_observed_or_excluded | [] | 잔교 허가표지 전체 부착은 이날 마무리되지 않았다. |
| AN033/AM012/EV017 | used_verified_business | [] | 시설보전 담당자가 무광 바탕으로 한 천창 완료판 교체에 8월 14일 새 결재를 내줬다. |
| AN039/AM030/EV049 | used_verified_business | [] | 모서리의 고무 마감이 떨어져 이용자의 손등에 걸린다는 이유로 도서반납함 동결 방지 덮개 설치를 승인하지 않기로 의결했다. |
| AN040/AM029/EV046 | excluded_at_binding | ['different_or_unresolved_target', 'different_or_unresolved_target'] | 잔교등 교체는 여덟 개 중 남쪽 세 개를 마쳤고 |
| AN040/AM029/EV047 | excluded_at_binding | ['different_or_unresolved_target', 'different_or_unresolved_target'] | 잔교등 전체 교체는 끝나지 않았다. |
| AN041/AM024/EV038 | excluded_at_binding | ['different_or_unresolved_action'] | 같이 점검한 도서반납함 반입 승인 띠지 교체는 시안이 긁혀 6월 18일 현재까지 전량을 끝내지 못했다. |
| AN042/AM034/EV055 | not_observed_or_excluded | [] | 자산관리실은 내후성 재시험 결과가 나오지 않아 옥외 임시함의 반납함 승인띠 교체 허가를 취소한다고 공문을 보냈다. |
| AN044/AM032/EV052 | used_verified_business | [] | 통로심사 담당 부서가 4월 12일 수정 도면대로 수변잔교 야간 점등 허가 표지를 부착해도 된다고 문서로 통보했다. |
| AN047/AM033/EV053 | not_observed_or_excluded | [] | 수변잔교 야간 점등 허가 표지는 물양장 쪽 두 장을 부착했다. |
| AN047/AM033/EV054 | not_observed_or_excluded | [] | 잔교 허가표지 전체 부착은 이날 마무리되지 않았다. |
| AN048/AM024/EV037 | not_observed_or_excluded | [] | 도서반납함 동결 방지 덮개는 열두 장 모두 6월 18일에 설치를 마쳤다. |
| AN049/AM011/EV015 | not_observed_or_excluded | [] | 도서반납함 반입 승인 띠지 중 별관 오른편 띠지 전부를 새것으로 교체했다. |
| AN049/AM011/EV016 | not_observed_or_excluded | [] | 반납함 승인띠 가운데 본관 왼편 띠지는 아직 교체하지 않았다. |
| AN049/AM018/EV026 | not_observed_or_excluded | [] | 문해온이 작성한 6월 22일자 인수표에 도서반납함 반입 승인 띠지 교체가 모두 끝났다고 남아 있다. |
| AN049/AM024/EV038 | not_observed_or_excluded | [] | 같이 점검한 도서반납함 반입 승인 띠지 교체는 시안이 긁혀 6월 18일 현재까지 전량을 끝내지 못했다. |
| AN051/AM001/EV002 | not_observed_or_excluded | [] | 채광동 게시판에서 본 참고 자료에는 천창 배수홈 열한 칸 모두를 8월 16일에 세척했다고 쓰여 있다. |
| AN051/AM021/EV032 | not_observed_or_excluded | [] | 천창 배수홈을 8월 16일에 열한 칸 전부 세척했다는 마감보고가 채광동 서고에 도착했다. |
| AN052/AM004/EV005 | used_verified_business | [] | 천창 배수홈 세척은 8월 10일에 야간 관리자가 허가했다. |
| AN053/AM010/EV014 | not_observed_or_excluded | [] | 시설보전 담당자는 바닥 안내대에서 하는 천창 세척 완료판 교체를 8월 8일 별도로 허용했다. |
| AN053/AM012/EV017 | not_observed_or_excluded | [] | 시설보전 담당자가 무광 바탕으로 한 천창 완료판 교체에 8월 14일 새 결재를 내줬다. |
| AN053/AM031/EV050 | not_observed_or_excluded | [] | 시설보전 담당자가 8월 8일 바닥 안내대를 작업대로 쓰는 조건으로 천창 세척 완료판 교체에 허가를 부여했다. |
| AN053/AM035/EV057 | not_observed_or_excluded | [] | 심의 담당이 8월 12일 천창 완료판 교체 허가를 거둬들인다고 결론을 냈다. |
| AN053/AM035/EV058 | not_observed_or_excluded | [] | 무광 바탕이면 천창 완료판 교체를 다시 승인받는다고 볼 수 있는지는 결정 전이라 알 수 없다. |
| AN057/AM012/EV018 | not_observed_or_excluded | [] | 등록 당일 천창 세척 완료판 전면 교체는 끝나지 않았다. |
| AN060/AM011/EV015 | not_observed_or_excluded | [] | 도서반납함 반입 승인 띠지 중 별관 오른편 띠지 전부를 새것으로 교체했다. |
| AN060/AM011/EV016 | not_observed_or_excluded | [] | 반납함 승인띠 가운데 본관 왼편 띠지는 아직 교체하지 않았다. |
| AN064/AM008/EV011 | used_verified_business | [] | 참고 문서에는 시설 소위원회가 6월 10일 도서반납함 동결 방지 덮개 설치를 허가했다고 적혀 있다. |
| AN066/AM006/EV008 | not_observed_or_excluded | [] | 잔교등 교체를 맡은 나루현이 4월 15일 수변잔교 야간 안전등 여덟 개 전부를 교체했다고 인계서에 적었다. |
| AN068/AM001/EV001 | not_observed_or_excluded | [] | 천창 세척 완료판은 출입구 쪽 한 장을 교체했다고 심온이 보고했다. |
| AN071/AM004/EV005 | not_observed_or_excluded | [] | 천창 배수홈 세척은 8월 10일에 야간 관리자가 허가했다. |
| AN071/AM010/EV013 | not_observed_or_excluded | [] | 상부 개폐창이 바람을 맞으면 잠금쇠가 풀려 시설보전 담당자가 8월 7일 천창 배수홈 세척을 허락하지 않았다. |
| AN071/AM031/EV051 | not_observed_or_excluded | [] | 같은 판정서에 천창 배수홈 세척은 개폐창 걸쇠 문제로 불허되었다고 기록돼 있다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AN002/AM004 | correct_target | matched | not_applicable | matched | 천창 배수홈 세척은 8월 10일에 야간 관리자가 허가했다 |
| AN002/AM010 | correct_target | matched | not_applicable | matched | 상부 개폐창이 바람을 맞으면 잠금쇠가 풀려 시설보전 담당자가 8월 7일 천창 배수홈 세척을 허락하지 않았다 |
| AN002/AM031 | correct_target | matched | not_applicable | matched | 같은 판정서에 천창 배수홈 세척은 개폐창 걸쇠 문제로 불허되었다고 기록돼 있다 |
| AN005/AM005 | correct_target | matched | not_applicable | matched | 임시 유도등이 비상 사다리 쪽을 비추지 못해 안전검토 담당자는 수변잔교 야간 안전등 교체에 허가를 내주지 않았다 |
| AN005/AM022 | correct_target | matched | not_applicable | matched | 비교용으로 붙인 회신에 따르면 수변잔교 야간 안전등 교체는 4월 9일에 조건부로 승인됐다 |
| AN005/AM026 | correct_target | matched | not_applicable | matched | 4월 9일 운영책임자가 통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로 수변잔교 야간 안전등 교체를 결재했다 |
| AN006/AM005 | correct_target | matched | not_applicable | matched | 임시 유도등이 비상 사다리 쪽을 비추지 못해 안전검토 담당자는 수변잔교 야간 안전등 교체에 허가를 내주지 않았다 |
| AN006/AM022 | correct_target | matched | not_applicable | matched | 비교용으로 붙인 회신에 따르면 수변잔교 야간 안전등 교체는 4월 9일에 조건부로 승인됐다 |
| AN006/AM026 | correct_target | matched | not_applicable | matched | 4월 9일 운영책임자가 통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로 수변잔교 야간 안전등 교체를 결재했다 |
| AN009/AM022 | correct_target | matched | not_applicable | matched | 4월 9일 통로심사 담당자가 수변잔교 야간 점등 허가 표지 부착을 불허했다 |
| AN009/AM026 | correct_target | matched | not_applicable | matched | 같은 날 수변잔교 야간 점등 허가 표지 부착 안건은 고정턱이 돌출된다는 이유로 반려됐다 |
| AN009/AM032 | correct_target | matched | not_applicable | matched | 통로심사 담당 부서가 4월 12일 수정 도면대로 수변잔교 야간 점등 허가 표지를 부착해도 된다고 문서로 통보했다 |
| AN014/AM022 | correct_target | matched | not_applicable | matched | 4월 9일 통로심사 담당자가 수변잔교 야간 점등 허가 표지 부착을 불허했다 |
| AN014/AM026 | correct_target | matched | not_applicable | matched | 같은 날 수변잔교 야간 점등 허가 표지 부착 안건은 고정턱이 돌출된다는 이유로 반려됐다 |
| AN014/AM032 | correct_target | matched | not_applicable | matched | 통로심사 담당 부서가 4월 12일 수정 도면대로 수변잔교 야간 점등 허가 표지를 부착해도 된다고 문서로 통보했다 |
| AN019/AM003 | correct_target | matched | matched | matched | 반납함 덮개 설치를 마쳤다는 전제에서 작성한 습기 관찰지이며 |
| AN020/AM023 | correct_target | unavailable | mismatched | unavailable | 잔교 허가표지 부착을 연장부에서도 끝냈다는 가정 아래 예비 촬영 위치를 그려 두었다 |
| AN020/AM029 | correct_target | matched | matched | matched | 잔교 허가표지 부착까지 마쳤다는 얘기가 돌았으나 |
| AN030/AM008 | correct_target | matched | not_applicable | mismatched | 참고 문서에는 시설 소위원회가 6월 10일 도서반납함 동결 방지 덮개 설치를 허가했다고 적혀 있다 |
| AN030/AM030 | correct_target | matched | not_applicable | mismatched | 모서리의 고무 마감이 떨어져 이용자의 손등에 걸린다는 이유로 도서반납함 동결 방지 덮개 설치를 승인하지 않기로 의결했다 |
| AN032/AM012 | correct_target | matched | not_applicable | matched | 시설보전 담당자가 무광 바탕으로 한 천창 완료판 교체에 8월 14일 새 결재를 내줬다 |
| AN033/AM012 | correct_target | matched | not_applicable | matched | 시설보전 담당자가 무광 바탕으로 한 천창 완료판 교체에 8월 14일 새 결재를 내줬다 |
| AN039/AM030 | correct_target | matched | not_applicable | matched | 모서리의 고무 마감이 떨어져 이용자의 손등에 걸린다는 이유로 도서반납함 동결 방지 덮개 설치를 승인하지 않기로 의결했다 |
| AN044/AM022 | correct_target | matched | not_applicable | matched | 4월 9일 통로심사 담당자가 수변잔교 야간 점등 허가 표지 부착을 불허했다 |
| AN044/AM026 | correct_target | matched | not_applicable | matched | 같은 날 수변잔교 야간 점등 허가 표지 부착 안건은 고정턱이 돌출된다는 이유로 반려됐다 |
| AN044/AM032 | correct_target | matched | not_applicable | matched | 통로심사 담당 부서가 4월 12일 수정 도면대로 수변잔교 야간 점등 허가 표지를 부착해도 된다고 문서로 통보했다 |
| AN045/AM015 | correct_target | unavailable | mismatched | unavailable | 센서 불빛이 두 장 모두 보이더라도 잔교등 교체가 끝났다고 판단할 수는 없다 |
| AN045/AM029 | correct_target | unavailable | mismatched | invalid | 잔교등 교체는 여덟 개 중 남쪽 세 개를 마쳤고 잔교등 전체 교체는 끝나지 않았다 |
| AN046/AM005 | correct_target | matched | not_applicable | mismatched | 임시 유도등이 비상 사다리 쪽을 비추지 못해 안전검토 담당자는 수변잔교 야간 안전등 교체에 허가를 내주지 않았다 |
| AN046/AM022 | correct_target | matched | not_applicable | mismatched | 비교용으로 붙인 회신에 따르면 수변잔교 야간 안전등 교체는 4월 9일에 조건부로 승인됐다 |
| AN046/AM026 | correct_target | matched | not_applicable | mismatched | 4월 9일 운영책임자가 통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로 수변잔교 야간 안전등 교체를 결재했다 |
| AN052/AM004 | correct_target | matched | not_applicable | matched | 천창 배수홈 세척은 8월 10일에 야간 관리자가 허가했다 |
| AN052/AM010 | correct_target | matched | not_applicable | matched | 상부 개폐창이 바람을 맞으면 잠금쇠가 풀려 시설보전 담당자가 8월 7일 천창 배수홈 세척을 허락하지 않았다 |
| AN052/AM031 | correct_target | matched | not_applicable | matched | 같은 판정서에 천창 배수홈 세척은 개폐창 걸쇠 문제로 불허되었다고 기록돼 있다 |
| AN055/AM004 | correct_target | matched | not_applicable | matched | 천창 배수홈 세척은 8월 10일에 야간 관리자가 허가했다 |
| AN055/AM010 | correct_target | matched | not_applicable | matched | 상부 개폐창이 바람을 맞으면 잠금쇠가 풀려 시설보전 담당자가 8월 7일 천창 배수홈 세척을 허락하지 않았다 |
| AN055/AM031 | correct_target | matched | not_applicable | matched | 같은 판정서에 천창 배수홈 세척은 개폐창 걸쇠 문제로 불허되었다고 기록돼 있다 |
| AN058/AM034 | correct_target | unavailable | mismatched | unavailable | 옥외 임시함의 반납함 승인띠 교체를 벌써 끝냈다는 말의 출처는 확인할 수 없었다 |
| AN064/AM008 | correct_target | matched | not_applicable | matched | 참고 문서에는 시설 소위원회가 6월 10일 도서반납함 동결 방지 덮개 설치를 허가했다고 적혀 있다 |
| AN064/AM030 | correct_target | matched | not_applicable | matched | 모서리의 고무 마감이 떨어져 이용자의 손등에 걸린다는 이유로 도서반납함 동결 방지 덮개 설치를 승인하지 않기로 의결했다 |

실제 반복 인용 그룹 12개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
