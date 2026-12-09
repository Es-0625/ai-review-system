# dev 근거 회수·범위 추출 — dev-05

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 71 |
| reference_stages | {'used_verified_business': 12, 'not_observed_or_excluded': 49, 'excluded_at_binding': 10} |
| state_tasks_with_gold_references | 40 |
| tasks_with_any_verified_gold_reference | 11 |
| tasks_with_all_gold_references_unused | 29 |
| tasks_with_all_gold_references_used | 4 |
| focus_status_counts | {'unresolved': 25, 'matched': 21} |
| used_evidence_counts | {'correct_target': 27, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 15, 'mismatched': 6, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 6, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'mismatched': 7, 'matched': 14, 'not_applicable': 25} |
| scope_counts | {'matched': 11, 'mismatched': 6, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 10} |
| requirement_fit_counts | {'matched': 18, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 6, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 18, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 531, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AL001 | {'extent': 'part', 'quantity': 2, 'total': 6, 'unit': '장', 'part_label': '안전편', 'expression': '전체 여섯 장 중 안전편 두 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체 여섯 장 중 안전편 두 장'} | mismatched | 1/1 |
| AL002 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '개', 'part_label': None, 'expression': '절차 다섯 개 전체'} | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '개', 'part_label': None, 'expression': '다섯 개 전체'} | matched | 0/0 |
| AL003 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL004 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL005 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '구획', 'part_label': '남쪽', 'expression': '남쪽 두 구획'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AL007 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |
| AL008 | {'extent': 'part', 'quantity': 1, 'total': None, 'unit': '장', 'part_label': '예약편', 'expression': '예약편 한 장'} | {'extent': 'unspecified', 'quantity': 1, 'total': None, 'unit': '장', 'part_label': None, 'expression': '한 장'} | mismatched | 0/0 |
| AL011 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 1/1 |
| AL012 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL013 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '구획', 'part_label': '남쪽', 'expression': '남쪽 두 구획'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AL014 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/4 |
| AL017 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '훈련 순서 여덟 개 전체'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전체'} | matched | 2/2 |
| AL020 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AL021 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL024 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/3 |
| AL025 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '권', 'part_label': None, 'expression': '대장 여섯 권 전체'} | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '권', 'part_label': None, 'expression': '여섯 권 전체'} | matched | 1/2 |
| AL027 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '훈련 순서 여덟 개 전체'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '여덟 개 전체'} | matched | 0/0 |
| AL028 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL029 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AL030 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '대', 'part_label': None, 'expression': '보관함 열 대 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '대', 'part_label': None, 'expression': '열 대 전체'} | matched | 0/1 |
| AL031 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '모두'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '모두'} | matched | 0/1 |
| AL034 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/3 |
| AL035 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL037 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '개', 'part_label': None, 'expression': '절차 다섯 개 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AL039 | {'extent': 'part', 'quantity': 2, 'total': 6, 'unit': '구획', 'part_label': '북쪽', 'expression': '여섯 구획 중 북쪽 두 구획'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 1/2 |
| AL040 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AL041 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL042 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/4 |
| AL043 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL047 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL048 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/1 |
| AL050 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AL051 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AL052 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL054 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/0 |
| AL055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL056 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/4 |
| AL057 | {'extent': 'part', 'quantity': 2, 'total': 6, 'unit': '권', 'part_label': '앞', 'expression': '대장 여섯 권 중 앞 두 권'} | {'extent': 'part', 'quantity': 2, 'total': 6, 'unit': '권', 'part_label': '앞', 'expression': '여섯 권 중 앞 두 권'} | matched | 0/1 |
| AL058 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AL060 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '장', 'part_label': None, 'expression': '전체 여섯 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AL065 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AL066 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AL067 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AL069 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AL072 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AL001/AK033/EK063 | used_verified_business | [] | 서이루는 운영 매뉴얼 개편에서 전체 여섯 장 중 안전편 두 장의 개편을 6월 8일 마쳤다고 보고했다. |
| AL003/AK020/EK037 | not_observed_or_excluded | [] | 대조 구획을 표시한 수정 도면이 제출되어 연구책임자가 5월 17일 파종 조사 실시를 최종 결재했다. |
| AL004/AK002/EK005 | not_observed_or_excluded | [] | 함께 묶인 별도 안건인 야간 열람 운영 점검은 안전요원 배치표가 없어 4월 4일 허가를 받지 못했다. |
| AL004/AK007/EK013 | not_observed_or_excluded | [] | 운영책임자는 안전요원 두 명의 배치표가 제출되지 않아 4월 4일 야간 열람 점검을 허락하지 않았다. |
| AL007/AK014/EK027 | not_observed_or_excluded | [] | 한편 시범 파종 조사는 대조 구획의 위치 표시가 없어 5월 13일 실시 허가가 거절되었다. |
| AL007/AK019/EK035 | not_observed_or_excluded | [] | 연구책임자는 대조 구획 위치가 도면에 표시되지 않았다며 5월 13일 시범 파종 조사 실시를 허용하지 않았다. |
| AL007/AK020/EK037 | not_observed_or_excluded | [] | 대조 구획을 표시한 수정 도면이 제출되어 연구책임자가 5월 17일 파종 조사 실시를 최종 결재했다. |
| AL011/AK017/EK032 | used_verified_business | ['different_or_unresolved_target'] | 저온함 교체로 보관함 열 대 전체를 교체 완료했다고 다음 회의에 보고할 예정이지만, 현재 실제 완료 여부는 확인되지 않았다. |
| AL012/AK002/EK005 | not_observed_or_excluded | [] | 함께 묶인 별도 안건인 야간 열람 운영 점검은 안전요원 배치표가 없어 4월 4일 허가를 받지 못했다. |
| AL012/AK007/EK013 | not_observed_or_excluded | [] | 운영책임자는 안전요원 두 명의 배치표가 제출되지 않아 4월 4일 야간 열람 점검을 허락하지 않았다. |
| AL013/AK022/EK041 | not_observed_or_excluded | [] | 파종 조사는 5월 21일에도 여섯 구획 전체의 조사가 마무리되지 않았다. |
| AL013/AK022/EK042 | not_observed_or_excluded | [] | 파종 조사의 남쪽 두 구획은 고인 물 때문에 아직 조사를 끝내지 못했다. |
| AL014/AK013/EK023 | not_observed_or_excluded | [] | 시설책임자는 임시 전원 연결도를 확인할 수 없다는 이유로 5월 12일 저온함 교체에 대한 허가를 내주지 않았다. |
| AL014/AK014/EK025 | not_observed_or_excluded | [] | 수정된 임시 전원 연결도를 검토한 시설책임자는 5월 16일 저온함 교체 작업에 동의하고 착수 허가를 냈다. |
| AL014/AK017/EK031 | not_observed_or_excluded | [] | 저온함 교체의 작업 허가가 취소되었다는 말은 전달됐지만, 승인권자의 답변을 아직 확인하지 못했다. |
| AL014/AK020/EK039 | not_observed_or_excluded | [] | 비교용 일정표에 적힌 저온함 교체에는 5월 16일 착수 허가가 났다. |
| AL017/AK030/EK057 | used_verified_business | [] | 윤새봄이 작성한 종료 보고는 조명 전환 훈련의 훈련 순서 여덟 개 전체를 6월 12일 마쳤다고 명시한다. |
| AL017/AK035/EK068 | used_verified_business | [] | 한편 조명 전환 훈련의 현장 보고는 훈련 순서 여덟 개 전체를 6월 12일 마쳤다고 적고 있다. |
| AL020/AK018/EK033 | excluded_at_binding | ['different_or_unresolved_target'] | 강유담 명의의 인수 보고서에는 저온함 교체의 보관함 열 대 전체를 5월 23일 교체 완료했다는 사실이 적혀 있다. |
| AL021/AK002/EK003 | not_observed_or_excluded | [] | 보존위원장은 4월 6일 성명 가림 기준과 이중확인표가 반영된 승인대장 정비안을 받아들여 작업을 허용했다. |
| AL024/AK001/EK001 | used_verified_business | [] | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다. |
| AL024/AK002/EK003 | not_observed_or_excluded | [] | 보존위원장은 4월 6일 성명 가림 기준과 이중확인표가 반영된 승인대장 정비안을 받아들여 작업을 허용했다. |
| AL024/AK008/EK017 | excluded_at_binding | ['different_or_unresolved_action'] | 별도 참고 안건인 반출대장 정비는 4월 6일 보존위원장의 작업 승인을 받은 상태였다. |
| AL025/AK004/EK007 | used_verified_business | [] | 4월 11일 확인 결과 반출대장 정비는 대장 여섯 권 전체를 놓고 보면 아직 미완료 상태이다. |
| AL025/AK004/EK008 | not_observed_or_excluded | [] | 반출대장 정비의 뒤 두 권은 인명 대조가 남아 정비를 마치지 못했다. |
| AL028/AK026/EK048 | not_observed_or_excluded | [] | 무대감독은 청록색 동선 표시를 반영한 안을 검토하고 6월 5일 조명 전환 연습을 해도 좋다고 정식 통지했다. |
| AL028/AK032/EK062 | not_observed_or_excluded | [] | 같은 회의 자료에서 다룬 조명 전환 훈련은 6월 5일 실시 허가를 받은 별도 업무이다. |
| AL029/AK026/EK050 | used_verified_business | [] | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다. |
| AL029/AK031/EK058 | excluded_at_binding | ['different_or_unresolved_target'] | 운영위원회는 비상시 이전 판본으로 돌아가는 절차가 없다는 이유로 6월 3일 운영 매뉴얼 개편에 동의하지 않고 시행 승인을 보류했다. |
| AL030/AK018/EK033 | excluded_at_binding | ['different_or_unresolved_target'] | 강유담 명의의 인수 보고서에는 저온함 교체의 보관함 열 대 전체를 5월 23일 교체 완료했다는 사실이 적혀 있다. |
| AL031/AK011/EK021 | not_observed_or_excluded | [] | 야간 열람 점검을 모두 마쳤을 것이라는 안내원의 추측만 있으며, 이날 기록자는 실제 점검 결과를 확인하지 못했다. |
| AL034/AK025/EK046 | not_observed_or_excluded | [] | 무대감독은 암전 때 이동할 동선이 도면에 빠졌다며 6월 2일 조명 전환 훈련의 실시를 거절했다. |
| AL034/AK026/EK048 | not_observed_or_excluded | [] | 무대감독은 청록색 동선 표시를 반영한 안을 검토하고 6월 5일 조명 전환 연습을 해도 좋다고 정식 통지했다. |
| AL034/AK032/EK062 | not_observed_or_excluded | [] | 같은 회의 자료에서 다룬 조명 전환 훈련은 6월 5일 실시 허가를 받은 별도 업무이다. |
| AL035/AK002/EK003 | not_observed_or_excluded | [] | 보존위원장은 4월 6일 성명 가림 기준과 이중확인표가 반영된 승인대장 정비안을 받아들여 작업을 허용했다. |
| AL035/AK008/EK017 | excluded_at_binding | ['different_or_unresolved_action'] | 별도 참고 안건인 반출대장 정비는 4월 6일 보존위원장의 작업 승인을 받은 상태였다. |
| AL037/AK006/EK012 | not_observed_or_excluded | [] | 첨부된 다른 업무 현황에 따르면 4월 15일 야간 열람 운영 점검은 절차 다섯 개 전체의 점검이 끝나지 않았다. |
| AL037/AK010/EK019 | not_observed_or_excluded | [] | 야간 열람 점검은 절차 다섯 개 전체의 점검을 4월 15일 현재 끝내지 못했다. |
| AL039/AK016/EK030 | used_verified_business | [] | 별도 현장인 시범 파종 조사는 여섯 구획 중 북쪽 두 구획의 조사를 5월 19일 마쳤다는 보고가 접수되었다. |
| AL039/AK021/EK040 | excluded_at_binding | ['different_or_unresolved_target'] | 민도하가 시범 파종조사의 여섯 구획 중 북쪽 두 구획 조사를 5월 19일 끝냈다고 보고했다. |
| AL040/AK030/EK057 | not_observed_or_excluded | [] | 윤새봄이 작성한 종료 보고는 조명 전환 훈련의 훈련 순서 여덟 개 전체를 6월 12일 마쳤다고 명시한다. |
| AL041/AK013/EK023 | not_observed_or_excluded | [] | 시설책임자는 임시 전원 연결도를 확인할 수 없다는 이유로 5월 12일 저온함 교체에 대한 허가를 내주지 않았다. |
| AL042/AK026/EK050 | used_verified_business | [] | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다. |
| AL042/AK028/EK054 | not_observed_or_excluded | [] | 함께 참조한 물빛 공연장 정기 운영 매뉴얼 개편은 6월 6일 수정안 시행에 대한 결재를 받았다. |
| AL042/AK031/EK058 | excluded_at_binding | ['different_or_unresolved_target'] | 운영위원회는 비상시 이전 판본으로 돌아가는 절차가 없다는 이유로 6월 3일 운영 매뉴얼 개편에 동의하지 않고 시행 승인을 보류했다. |
| AL042/AK032/EK060 | excluded_at_binding | ['different_or_unresolved_target'] | 운영위원장은 이전 판본 복귀 절차를 추가한 정기운영 매뉴얼 손질 수정안의 시행을 6월 6일 결재하여 승인했다. |
| AL043/AK014/EK025 | not_observed_or_excluded | [] | 수정된 임시 전원 연결도를 검토한 시설책임자는 5월 16일 저온함 교체 작업에 동의하고 착수 허가를 냈다. |
| AL043/AK020/EK039 | not_observed_or_excluded | [] | 비교용 일정표에 적힌 저온함 교체에는 5월 16일 착수 허가가 났다. |
| AL047/AK014/EK027 | not_observed_or_excluded | [] | 한편 시범 파종 조사는 대조 구획의 위치 표시가 없어 5월 13일 실시 허가가 거절되었다. |
| AL047/AK019/EK035 | not_observed_or_excluded | [] | 연구책임자는 대조 구획 위치가 도면에 표시되지 않았다며 5월 13일 시범 파종 조사 실시를 허용하지 않았다. |
| AL048/AK017/EK031 | not_observed_or_excluded | [] | 저온함 교체의 작업 허가가 취소되었다는 말은 전달됐지만, 승인권자의 답변을 아직 확인하지 못했다. |
| AL049/AK001/EK001 | used_verified_business | [] | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다. |
| AL051/AK029/EK055 | not_observed_or_excluded | [] | 전환 훈련이 끝났다면 무대를 비울 수 있다는 가정이 회의 메모에 적혔을 뿐, 훈련을 마쳤다는 현장 확인은 없다. |
| AL052/AK020/EK037 | not_observed_or_excluded | [] | 대조 구획을 표시한 수정 도면이 제출되어 연구책임자가 5월 17일 파종 조사 실시를 최종 결재했다. |
| AL055/AK025/EK046 | not_observed_or_excluded | [] | 무대감독은 암전 때 이동할 동선이 도면에 빠졌다며 6월 2일 조명 전환 훈련의 실시를 거절했다. |
| AL056/AK002/EK005 | not_observed_or_excluded | [] | 함께 묶인 별도 안건인 야간 열람 운영 점검은 안전요원 배치표가 없어 4월 4일 허가를 받지 못했다. |
| AL056/AK004/EK009 | not_observed_or_excluded | [] | 비교 자료로 가져온 별마루 기록관 야간 열람 운영 점검에는 4월 9일 시행 허가가 내려졌다. |
| AL056/AK007/EK013 | not_observed_or_excluded | [] | 운영책임자는 안전요원 두 명의 배치표가 제출되지 않아 4월 4일 야간 열람 점검을 허락하지 않았다. |
| AL056/AK008/EK015 | used_verified_business | [] | 운영책임자는 안전요원 두 명을 상시 배치한다는 운영 조건을 붙여 4월 9일 야간 열람 점검의 시행을 승인했다. |
| AL057/AK003/EK006 | excluded_at_binding | ['different_or_unresolved_target'] | 반출대장 정비를 맡은 이서온은 대장 여섯 권 중 앞 두 권의 정비를 4월 8일 마쳤다고 4월 10일 보고했다. |
| AL058/AK008/EK016 | not_observed_or_excluded | [] | 야간 열람 점검은 절차 다섯 개 전체를 4월 18일에 마무리할 예정이다. |
| AL060/AK029/EK056 | not_observed_or_excluded | [] | 별도로 확인한 운영 매뉴얼 개편은 6월 10일 기준 전체 여섯 장의 개편을 아직 끝내지 못했다. |
| AL060/AK034/EK064 | not_observed_or_excluded | [] | 운영 매뉴얼 개편은 전체 여섯 장의 개편을 6월 10일 현재 마치지 못했다. |
| AL060/AK034/EK065 | not_observed_or_excluded | [] | 운영 매뉴얼 개편의 예약편 한 장은 취소 시각 표기가 맞지 않아 개편이 아직 끝나지 않았다. |
| AL065/AK024/EK045 | not_observed_or_excluded | [] | 현장 책임자 민도하는 파종 조사의 여섯 구획 전체에 대한 조사를 5월 24일 끝냈다고 서명한 결과표를 제출했다. |
| AL066/AK014/EK027 | not_observed_or_excluded | [] | 한편 시범 파종 조사는 대조 구획의 위치 표시가 없어 5월 13일 실시 허가가 거절되었다. |
| AL066/AK019/EK035 | not_observed_or_excluded | [] | 연구책임자는 대조 구획 위치가 도면에 표시되지 않았다며 5월 13일 시범 파종 조사 실시를 허용하지 않았다. |
| AL067/AK026/EK050 | used_verified_business | [] | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다. |
| AL067/AK031/EK058 | excluded_at_binding | ['different_or_unresolved_target'] | 운영위원회는 비상시 이전 판본으로 돌아가는 절차가 없다는 이유로 6월 3일 운영 매뉴얼 개편에 동의하지 않고 시행 승인을 보류했다. |
| AL069/AK026/EK048 | not_observed_or_excluded | [] | 무대감독은 청록색 동선 표시를 반영한 안을 검토하고 6월 5일 조명 전환 연습을 해도 좋다고 정식 통지했다. |
| AL072/AK036/EK069 | not_observed_or_excluded | [] | 편집 책임자 서이루는 운영 매뉴얼 개편의 전체 여섯 장을 6월 14일 개편 완료했다고 최종본 인계서에 기록했다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AL001/AK033 | correct_target | unavailable | mismatched | unavailable | 서이루는 운영 매뉴얼 개편에서 전체 여섯 장 중 안전편 두 장의 개편을 6월 8일 마쳤다고 보고했다 |
| AL004/AK008 | correct_target | matched | not_applicable | matched | 운영책임자는 안전요원 두 명을 상시 배치한다는 운영 조건을 붙여 4월 9일 야간 열람 점검의 시행을 승인했다 |
| AL008/AK034 | correct_target | unavailable | mismatched | unavailable | 운영 매뉴얼 개편의 예약편 한 장은 취소 시각 표기가 맞지 않아 개편이 아직 끝나지 않았다 |
| AL011/AK017 | correct_target | unavailable | mismatched | unavailable | , 현재 실제 완료 여부는 확인되지 않았다 |
| AL012/AK008 | correct_target | matched | not_applicable | matched | 운영책임자는 안전요원 두 명을 상시 배치한다는 운영 조건을 붙여 4월 9일 야간 열람 점검의 시행을 승인했다 |
| AL017/AK027 | correct_target | matched | matched | matched | 현장 담당 윤새봄은 전환 훈련에서 훈련 순서 여덟 개 중 첫 세 개를 6월 7일 훈련 완료했다고 보고했다 |
| AL017/AK030 | correct_target | mismatched | matched | mismatched | 윤새봄이 작성한 종료 보고는 조명 전환 훈련의 훈련 순서 여덟 개 전체를 6월 12일 마쳤다고 명시한다 |
| AL017/AK034 | correct_target | matched | matched | matched | 별도 업무인 전환 훈련은 훈련 순서 여덟 개 중 첫 세 개를 6월 7일 마쳤다는 보고가 있었다 |
| AL017/AK035 | correct_target | mismatched | matched | mismatched | 한편 조명 전환 훈련의 현장 보고는 훈련 순서 여덟 개 전체를 6월 12일 마쳤다고 적고 있다 |
| AL020/AK017 | correct_target | unavailable | mismatched | unavailable | , 현재 실제 완료 여부는 확인되지 않았다 |
| AL024/AK001 | correct_target | matched | not_applicable | matched | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다 |
| AL025/AK001 | correct_target | matched | matched | matched | 4월 2일 현재 대장 여섯 권 전체에 대한 반출대장 정비는 끝나지 않았다 |
| AL025/AK004 | correct_target | matched | matched | matched | 4월 11일 확인 결과 반출대장 정비는 대장 여섯 권 전체를 놓고 보면 아직 미완료 상태이다 |
| AL025/AK005 | correct_target | matched | matched | matched | 반출대장 정비의 대장 여섯 권 전체가 끝났다는 전화 전언은 있었으나 |
| AL029/AK026 | correct_target | mismatched | not_applicable | mismatched | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다 |
| AL030/AK017 | correct_target | unavailable | mismatched | unavailable | , 현재 실제 완료 여부는 확인되지 않았다 |
| AL031/AK012 | correct_target | mismatched | matched | matched | 현장 진행자 정하늘은 야간 열람 점검을 모두 4월 18일 마쳤다고 서명 보고했다 |
| AL035/AK001 | correct_target | matched | not_applicable | matched | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다 |
| AL039/AK016 | correct_target | unavailable | mismatched | unavailable | 별도 현장인 시범 파종 조사는 여섯 구획 중 북쪽 두 구획의 조사를 5월 19일 마쳤다는 보고가 접수되었다 |
| AL042/AK026 | correct_target | mismatched | not_applicable | matched | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다 |
| AL049/AK001 | correct_target | matched | not_applicable | matched | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다 |
| AL054/AK001 | correct_target | matched | not_applicable | matched | 보존위원회는 이용자 성명을 가리는 기준이 빠졌다는 이유로 4월 2일 반출대장 정비의 실행을 승인하지 않았다 |
| AL056/AK008 | correct_target | matched | not_applicable | matched | 운영책임자는 안전요원 두 명을 상시 배치한다는 운영 조건을 붙여 4월 9일 야간 열람 점검의 시행을 승인했다 |
| AL057/AK001 | correct_target | matched | matched | matched | 4월 2일 현재 대장 여섯 권 전체에 대한 반출대장 정비는 끝나지 않았다 |
| AL057/AK004 | correct_target | matched | matched | matched | 4월 11일 확인 결과 반출대장 정비는 대장 여섯 권 전체를 놓고 보면 아직 미완료 상태이다 |
| AL057/AK005 | correct_target | matched | matched | matched | 반출대장 정비의 대장 여섯 권 전체가 끝났다는 전화 전언은 있었으나 |
| AL067/AK026 | correct_target | mismatched | not_applicable | matched | 참고로 운영 매뉴얼 개편은 비상시 이전 판본으로 돌아가는 절차가 빠져 6월 3일 승인을 얻지 못했다 |

실제 반복 인용 그룹 7개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
