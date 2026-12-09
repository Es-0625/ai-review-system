# dev 근거 회수·범위 추출 — dev-05

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 43 |
| reference_stages | {'not_observed_or_excluded': 35, 'excluded_at_binding': 5, 'used_verified_business': 3} |
| state_tasks_with_gold_references | 24 |
| tasks_with_any_verified_gold_reference | 3 |
| tasks_with_all_gold_references_unused | 21 |
| tasks_with_all_gold_references_used | 1 |
| focus_status_counts | {'matched': 4, 'unresolved': 20} |
| used_evidence_counts | {'correct_target': 4, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 4, 'mismatched': 0, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 12, 'mismatched': 9, 'matched': 3} |
| scope_counts | {'matched': 3, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 1} |
| requirement_fit_counts | {'matched': 4, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 4, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 284, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AV003 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AV007 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV008 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '보조틀', 'expression': '보조틀'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AV010 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV013 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '8개 전체'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '개', 'part_label': None, 'expression': '8개 전체'} | matched | 1/1 |
| AV023 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV026 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV027 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '권', 'part_label': None, 'expression': '열두 권 전량'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AV030 | {'extent': 'part', 'quantity': 2, 'total': None, 'unit': '대', 'part_label': '출입구 쪽', 'expression': '출입구 쪽 재생기 2대'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AV036 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AV037 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/2 |
| AV039 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV040 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '재생기 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | matched | 1/2 |
| AV044 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전 구역'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AV047 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AV048 | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '본틀', 'expression': '직조틀 중 본틀'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AV049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AV058 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '장', 'part_label': None, 'expression': '12장 전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AV060 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV062 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV066 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AV068 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전 구역'} | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '전 구역', 'expression': '전 구역'} | mismatched | 0/2 |
| AV069 | {'extent': 'part', 'quantity': 5, 'total': None, 'unit': '권', 'part_label': '저학년 그림책', 'expression': '기증책 중 저학년 그림책 5권'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AV071 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/4 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AV003/AU002/EZ003 | not_observed_or_excluded | [] | 운영위원회는 다래빛 사진제의 사진 원본 반출에 허가를 내주지 않았다. |
| AV007/AU001/EZ001 | excluded_at_binding | ['different_or_unresolved_target'] | 수정본에서 공간위원회는 다래빛 골목사진제 전시대 설치를 승인했다. |
| AV007/AU007/EZ010 | not_observed_or_excluded | [] | 뒤에 붙인 5월 4일 별지에는 다래빛 골목사진제 전시대 설치 허가가 내려졌다고 적혀 있다. |
| AV008/AU034/EZ051 | not_observed_or_excluded | [] | 푸른등 직조작업실 보조틀 인수란에는 서명할 사람이 언제 오는지 묻는 예약 쪽지가 붙어 있어 보조틀을 인계했는지는 확인하지 못했다. |
| AV010/AU026/EZ038 | not_observed_or_excluded | [] | 동새벽 느린책방 고서 그림의 야간 투사에는 책방 대표가 허가를 주지 않았다. |
| AV010/AU026/EZ039 | not_observed_or_excluded | [] | 동새벽 책방 복제 엽서 판매를 신청한 종이에도 담당자 수신 서명만 있을 뿐 허가 여부는 아직 알 수 없다. |
| AV013/AU005/EZ007 | used_verified_business | [] | 인수증 원본에는 다래빛 골목사진제 전시대 8개 전체를 5월 12일에 설치했다는 소견과 확인 서명이 남아 있다. |
| AV023/AU014/EZ020 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 자오개 나루안내소의 승선 위치 방송은 이른 시간 주택가 소음 민원 때문에 불허됐다. |
| AV023/AU020/EZ030 | not_observed_or_excluded | [] | 회의 후 별도 전언란에 자오개 나루안내소의 승선 위치 방송은 소음 기준으로 불허됐다고 기입했다. |
| AV026/AU020/EZ028 | not_observed_or_excluded | [] | 새 원고로 다시 신청한 은수레 장터 가격표 게시에는 서면 허가가 내려졌다. |
| AV026/AU020/EZ029 | not_observed_or_excluded | [] | 그러나 은수레 장터 가격표를 장터 밖에 인쇄물로 배포하는 요청은 받아들여지지 않았다. |
| AV027/AU029/EZ043 | not_observed_or_excluded | [] | 7월 8일자 확인증에서 동새벽 느린책방 기증책 열두 권 전량을 어린이실에 인계한 사실을 양쪽 담당자가 서명으로 확인했다. |
| AV030/AU009/EZ013 | not_observed_or_excluded | [] | 뫼비늘 숲소리관에서는 출입구 쪽 재생기 2대를 설치하고 전원 표시등을 확인했다. |
| AV030/AU009/EZ014 | not_observed_or_excluded | [] | 창가 자리가 비어 있어 뫼비늘 숲소리관의 재생기 전체 설치는 미완료로 적었다. |
| AV036/AU013/EZ018 | not_observed_or_excluded | [] | 운영위원회는 자오개 나루안내소의 운항 시간표 게시를 허용했다. |
| AV037/AU015/EZ021 | not_observed_or_excluded | [] | 자오개 나루안내소는 남쪽 승강장 게시판에만 운항 시간표를 붙여 두었다. |
| AV037/AU015/EZ022 | excluded_at_binding | ['different_or_unresolved_action'] | 이날 오전 현재 자오개 나루안내소의 전체 운항 시간표 게시는 끝나지 않았다. |
| AV039/AU013/EZ019 | not_observed_or_excluded | [] | 이와 달리 은수레 마을장터의 야외 가격표 게시는 잘못된 단가가 발견되어 허가가 취소됐다는 별도 연락이 있었다. |
| AV039/AU019/EZ027 | not_observed_or_excluded | [] | 시장 책임자가 은수레 마을장터 야외 가격표 게시 허가를 취소한다고 이날 서면 통보했다. |
| AV040/AU009/EZ013 | not_observed_or_excluded | [] | 뫼비늘 숲소리관에서는 출입구 쪽 재생기 2대를 설치하고 전원 표시등을 확인했다. |
| AV040/AU009/EZ014 | used_verified_business | [] | 창가 자리가 비어 있어 뫼비늘 숲소리관의 재생기 전체 설치는 미완료로 적었다. |
| AV044/AU017/EZ025 | not_observed_or_excluded | [] | 당직 장부에 자오개 나루안내소의 운항 시간표를 6월 9일 저녁에 전 구역에 게시했다고 기록되어 있다. |
| AV047/AU003/EZ004 | not_observed_or_excluded | [] | 다래빛 골목사진제 전시대 8개 중 입구 쪽 3개는 이날 오전에 설치를 마쳤다. |
| AV047/AU003/EZ005 | not_observed_or_excluded | [] | 이날 교대 시점에는 전시대 전체 설치가 아직 끝나지 않았다. |
| AV048/AU033/EZ049 | not_observed_or_excluded | [] | 푸른등 직조작업실 직조틀 중 본틀은 이날 북쪽 창고에 인계했다. |
| AV048/AU033/EZ050 | not_observed_or_excluded | [] | 이날 오후에는 푸른등 직조작업실 직조틀 전체 인계가 아직 끝나지 않았다. |
| AV049/AU032/EZ046 | used_verified_business | [] | 보완 도면 검토를 마친 지역 장비 분과가 푸른등 작업실 직조틀 인계를 결재했다. |
| AV049/AU032/EZ047 | not_observed_or_excluded | [] | 푸른등 작업실 시연 천은 오염 가능성이 있어 행사장 밖 반출 허가가 나지 않았다. |
| AV058/AU023/EZ034 | not_observed_or_excluded | [] | 상인 대표 홍봄재와 순찰원이 은수레 마을장터 가격표 12장 전체를 6월 8일 게시했다는 확인서에 서명했다. |
| AV060/AU025/EZ036 | not_observed_or_excluded | [] | 책방 운영모임에서 동새벽 느린책방 기증책 인계 결재를 내렸다. |
| AV060/AU032/EZ048 | not_observed_or_excluded | [] | 참고란에는 동새벽 느린책방 기증책 인계에 대한 결재가 7월 3일에 났다고 덧붙였다. |
| AV062/AU025/EZ037 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 푸른등 직조작업실의 직조틀 인계는 받침이 불안정하다는 판단 때문에 같은 날 별도로 불허됐다. |
| AV062/AU031/EZ045 | excluded_at_binding | ['different_or_unresolved_approval_business'] | 운영위원회는 받침 고정을 확인할 수 없어 푸른등 직조작업실 직조틀 인계를 불허했다. |
| AV066/AU008/EZ011 | not_observed_or_excluded | [] | 수정 결재본에는 뫼비늘 소리관 재생기 설치를 허가한다는 시설장의 직인이 찍혔다. |
| AV066/AU008/EZ012 | not_observed_or_excluded | [] | 같은 결재에서 뫼비늘 소리관 재생기의 외부 대여는 반려됐다. |
| AV068/AU021/EZ031 | not_observed_or_excluded | [] | 은수레 마을장터 동쪽 줄 점포 4곳에 가격표를 게시했다. |
| AV068/AU021/EZ032 | not_observed_or_excluded | [] | 은수레 마을장터는 6월 6일 오전까지 가격표 전 구역 게시를 끝내지 못했다. |
| AV069/AU027/EZ040 | not_observed_or_excluded | [] | 동새벽 느린책방 기증책 가운데 저학년 그림책 5권을 어린이실에 먼저 인계했다. |
| AV069/AU027/EZ041 | not_observed_or_excluded | [] | 장부에서 동새벽 느린책방 기증책의 전체 인계는 당시 아직 진행 중으로 남았다. |
| AV071/AU001/EZ002 | not_observed_or_excluded | [] | 별도 안건인 뫼비늘 숲소리관 재생기 설치는 케이블 도면이 빠져 첫 허가 심사에서 반려됐다. |
| AV071/AU007/EZ009 | not_observed_or_excluded | [] | 첫 결재에서는 뫼비늘 숲소리관의 재생기 설치 허가가 나지 않았다. |
| AV071/AU008/EZ011 | not_observed_or_excluded | [] | 수정 결재본에는 뫼비늘 소리관 재생기 설치를 허가한다는 시설장의 직인이 찍혔다. |
| AV071/AU008/EZ012 | not_observed_or_excluded | [] | 같은 결재에서 뫼비늘 소리관 재생기의 외부 대여는 반려됐다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AV013/AU003 | correct_target | matched | matched | matched | 다래빛 골목사진제 전시대 8개 중 입구 쪽 3개는 이날 오전에 설치를 마쳤다 |
| AV013/AU005 | correct_target | matched | matched | matched | 인수증 원본에는 다래빛 골목사진제 전시대 8개 전체를 5월 12일에 설치했다는 소견과 확인 서명이 남아 있다 |
| AV040/AU009 | correct_target | matched | matched | matched | 창가 자리가 비어 있어 뫼비늘 숲소리관의 재생기 전체 설치는 미완료로 적었다 |
| AV049/AU032 | correct_target | matched | not_applicable | matched | 보완 도면 검토를 마친 지역 장비 분과가 푸른등 작업실 직조틀 인계를 결재했다 |

실제 반복 인용 그룹 0개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
