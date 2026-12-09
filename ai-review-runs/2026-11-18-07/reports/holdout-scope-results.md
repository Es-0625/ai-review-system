# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 34 |
| reference_stages | {'not_observed_or_excluded': 26, 'used_verified_business': 2, 'excluded_at_binding': 6} |
| state_tasks_with_gold_references | 24 |
| tasks_with_any_verified_gold_reference | 2 |
| tasks_with_all_gold_references_unused | 22 |
| tasks_with_all_gold_references_used | 1 |
| focus_status_counts | {'unresolved': 27} |
| used_evidence_counts | {'correct_target': 6, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 2, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 2, 'mismatched': 1, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 5, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 12, 'mismatched': 9, 'matched': 6} |
| scope_counts | {'matched': 2, 'mismatched': 3, 'conflicting_reference': 0, 'unavailable': 2, 'missing': 0, 'invalid': 0, 'not_applicable': 1} |
| requirement_fit_counts | {'matched': 3, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 5, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |
| requirement_summary_counts | {'matched': 3, 'mismatched': 0, 'conflicting_reference': 0, 'unavailable': 321, 'missing': 0, 'invalid': 0, 'not_applicable': 0} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AX001 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX002 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX006 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX007 | {'extent': 'whole', 'quantity': 30, 'total': 30, 'unit': '통', 'part_label': None, 'expression': '서른 통 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 1/2 |
| AX009 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AX010 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '장', 'part_label': None, 'expression': '열두 장 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AX011 | {'extent': 'part', 'quantity': 5, 'total': None, 'unit': '병', 'part_label': '앞 선반', 'expression': '앞 선반에 둘 다섯 병'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AX012 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX015 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '모두'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '모두'} | matched | 0/2 |
| AX017 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AX021 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX022 | {'extent': 'part', 'quantity': 3, 'total': None, 'unit': '개', 'part_label': '동쪽', 'expression': '동쪽 세 개'} | {'extent': 'unspecified', 'quantity': 3, 'total': None, 'unit': '개', 'part_label': None, 'expression': '세 개'} | mismatched | 0/2 |
| AX024 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | matched | 0/0 |
| AX028 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX032 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/2 |
| AX034 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/1 |
| AX045 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/0 |
| AX046 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX055 | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '권', 'part_label': None, 'expression': '스무 권 전량'} | {'extent': 'whole', 'quantity': 20, 'total': 20, 'unit': '권', 'part_label': None, 'expression': '스무 권 전량'} | matched | 1/1 |
| AX058 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '장', 'part_label': None, 'expression': '여덟 장 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/1 |
| AX061 | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전부'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AX062 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX063 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/1 |
| AX064 | {'extent': 'part', 'quantity': 4, 'total': 12, 'unit': '장', 'part_label': '난간 쪽', 'expression': '열두 장 중 난간 쪽 네 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AX071 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AX072 | {'extent': 'whole', 'quantity': 30, 'total': 30, 'unit': '통', 'part_label': None, 'expression': '서른 통 전량'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AX001/AW014/EAA023 | not_observed_or_excluded | [] | 시설주임은 달여울 빛판 회수의 시행 허가를 내주지 않았다. |
| AX002/AW001/EAA001 | not_observed_or_excluded | [] | 바늘함의 걸쇠가 떨어져 어린이가 열 수 있게 된 사실을 확인한 작업방장은 눈버들 보자기 수선의 허가를 취소했다. |
| AX006/AW013/EAA021 | not_observed_or_excluded | [] | 고정 끈의 매듭이 느슨한 사실이 확인된 뒤 운영장은 호박등 파도병 진열에 대한 허가를 철회했다. |
| AX007/AW003/EAA004 | used_verified_business | [] | 들누리 우편벽 봉투 분류 담당 모람해는 11월 13일 봉투 서른 통 전부의 분류를 마쳤다고 내역서에 보고했다. |
| AX007/AW033/EAA050 | not_observed_or_excluded | [] | 같은 날 접수한 별건 들누리 우편벽 봉투 분류 내역에는 서른 통 전량을 11월 13일에 분류했다고 적혀 있다. |
| AX009/AW001/EAA002 | excluded_at_binding | ['different_or_unresolved_target'] | 한편 같은 방을 쓸 계획인 들누리 우편벽 봉투 분류는 별도 안건이며 11월 6일 공방 운영진의 승인을 받았다. |
| AX009/AW007/EAA011 | not_observed_or_excluded | [] | 운영장은 11월 6일 들누리 우편벽 봉투 분류 안건을 결재하고 승인란에 자필로 이름을 적었다. |
| AX010/AW027/EAA040 | not_observed_or_excluded | [] | 9월 17일 저녁 달여울 빛판 열두 장 전체의 회수를 끝냈다고 무대반이 인수 일지에 남겼다. |
| AX011/AW011/EAA018 | not_observed_or_excluded | [] | 전시반이 앞 선반에 둘 다섯 병을 진열해 놓았다. |
| AX011/AW011/EAA019 | not_observed_or_excluded | [] | 파도병 열한 병 전체의 진열은 아직 진행 중이다. |
| AX012/AW026/EAA039 | not_observed_or_excluded | [] | 운영장은 칸마다 길 이름을 달기 전에는 들누리 우편벽 봉투 분류에 결재를 내줄 수 없다고 했고 그 신청을 반려했다. |
| AX015/AW028/EAA041 | excluded_at_binding | ['different_or_unresolved_target'] | 호박등 파도병 진열이 끝났다면 확인란에 책임자 이름과 마친 시각을 함께 쓸 예정이다. |
| AX015/AW028/EAA042 | excluded_at_binding | ['different_or_unresolved_target'] | 상자째 옮겼다는 이야기를 듣고 병을 모두 놓았냐고 물었지만, 실제 진열 상태는 확인되지 않았다. |
| AX017/AW015/EAA024 | not_observed_or_excluded | [] | 구름솔 온실 받침 교체 작업을 맡은 솔마루는 10월 12일에 받침 전부를 교체했다고 인계 기록에 쓰고 그 아래에 서명했다. |
| AX021/AW008/EAA013 | not_observed_or_excluded | [] | 이날 운영책임자가 모래별 소리책 배부를 불허한 사실이 안내대 장부에 남았다. |
| AX022/AW017/EAA028 | excluded_at_binding | ['different_or_unresolved_target'] | 작업반은 서쪽 여섯 개의 온실 받침 교체를 마쳤다. |
| AX022/AW017/EAA029 | not_observed_or_excluded | [] | 동쪽 세 개의 온실 받침 교체는 다음 근무까지 미뤘다. |
| AX028/AW032/EAA048 | not_observed_or_excluded | [] | 운영진은 안쪽 선반 아래에 고정 끈을 달도록 한 뒤 호박등 파도병 진열을 허가했다. |
| AX032/AW016/EAA025 | excluded_at_binding | ['different_or_unresolved_target'] | 자재 담당은 집게 상자 수령을 마쳤다고 확인서에 쓰고 그 확인란에 서명했다. |
| AX032/AW016/EAA026 | not_observed_or_excluded | [] | 양식 하단에 눈버들 보자기 수선 완료란이 인쇄돼 있으나 실제 수선 상태는 아직 확인하지 못했다. |
| AX034/AW004/EAA005 | not_observed_or_excluded | [] | 모래별 소리책 배부가 끝났으면 종이 주머니를 반납하기로 했으나 배부가 실제로 끝났는지는 당번에게 확인되지 않았다. |
| AX046/AW031/EAA046 | not_observed_or_excluded | [] | 시설주임은 그날 달여울 빛판 회수를 허가했다. |
| AX049/AW006/EAA009 | excluded_at_binding | ['different_or_unresolved_target'] | 운영책임자는 2026년 9월 15일 모래별 소리책 배부 안건을 결재해 승인 표시를 남겼다. |
| AX055/AW021/EAA033 | used_verified_business | [] | 가상 모래별 소리책 배부를 맡은 잎고은이 2026년 9월 20일에 스무 권 전량의 배부를 끝냈다는 보고가 9월 22일 운영실에 도착했다. |
| AX058/AW033/EAA049 | not_observed_or_excluded | [] | 눈버들 보자기 수선을 맡은 온새롬은 11월 14일 오후에 보자기 여덟 장 전체를 수선했다고 기록했다. |
| AX062/AW035/EAA052 | not_observed_or_excluded | [] | 잠금장치가 있는 바늘함을 설치한 뒤 작업방장이 눈버들 보자기 수선을 다시 승인했다. |
| AX063/AW017/EAA027 | not_observed_or_excluded | [] | 시설장이 수정된 도면을 보고 구름솔 온실 받침 교체를 다시 승인했다. |
| AX064/AW029/EAA043 | not_observed_or_excluded | [] | 달여울 빛판 회수 담당 도새미가 9월 13일에 열두 장 중 난간 쪽 네 장의 회수를 마쳤다고 전했다. |
| AX064/AW029/EAA044 | not_observed_or_excluded | [] | 열두 장 전체의 달여울 빛판 회수는 끝나지 않았다. |
| AX071/AW013/EAA022 | not_observed_or_excluded | [] | 그 업무의 허가는 10월 4일 취소되었다. |
| AX071/AW019/EAA030 | not_observed_or_excluded | [] | 시설장은 새 받침 규격을 다시 재기로 하고 구름솔 온실 받침 교체의 허가를 취소했다. |
| AX072/AW005/EAA006 | not_observed_or_excluded | [] | 들누리 우편벽 봉투 분류를 맡은 가은숲이 전날 위 칸의 열다섯 통을 분류했다. |
| AX072/AW005/EAA007 | not_observed_or_excluded | [] | 봉투 서른 통 전량의 분류는 아직 마치지 못했다. |
| AX072/AW005/EAA008 | not_observed_or_excluded | [] | 길 이름표 부착 작업은 11월 8일 마쳤고 시설담당은 이름표 대장에 날인했다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AX007/AW003 | correct_target | unavailable | mismatched | unavailable | 들누리 우편벽 봉투 분류 담당 모람해는 11월 13일 봉투 서른 통 전부의 분류를 마쳤다고 내역서에 보고했다 |
| AX007/AW022 | correct_target | matched | matched | matched | 누군가 서랍 맨 뒤에서 빈 나무 그릇을 보아 들누리 우편벽 봉투 분류가 끝났는지 물었다 |
| AX021/AW006 | correct_target | mismatched | not_applicable | matched | 운영책임자는 2026년 9월 15일 모래별 소리책 배부 안건을 결재해 승인 표시를 남겼다 |
| AX022/AW034 | unannotated | unavailable | unavailable | unavailable | 현장 확인 전에 도장을 본 사람들 사이에 구름솔 온실 받침 교체가 다 끝났다는 말이 돌았지만 |
| AX024/AW034 | unannotated | unavailable | unavailable | unavailable | 현장 확인 전에 도장을 본 사람들 사이에 구름솔 온실 받침 교체가 다 끝났다는 말이 돌았지만 |
| AX045/AW003 | correct_target | unavailable | mismatched | unavailable | 들누리 우편벽 봉투 분류 담당 모람해는 11월 13일 봉투 서른 통 전부의 분류를 마쳤다고 내역서에 보고했다 |
| AX045/AW022 | correct_target | matched | matched | matched | 누군가 서랍 맨 뒤에서 빈 나무 그릇을 보아 들누리 우편벽 봉투 분류가 끝났는지 물었다 |
| AX055/AW021 | correct_target | unavailable | mismatched | unavailable | 배부를 끝냈다는 보고가 9월 22일 운영실에 도착했다 |

실제 반복 인용 그룹 3개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
