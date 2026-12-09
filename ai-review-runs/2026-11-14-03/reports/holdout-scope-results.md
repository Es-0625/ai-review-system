# holdout 근거 회수·범위 추출 — holdout-01

저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.

| 집계 | 값 |
| --- | --- |
| reference_occurrences | 58 |
| reference_stages | {'used_verified_business': 26, 'excluded_at_binding': 8, 'not_observed_or_excluded': 24} |
| state_tasks_with_gold_references | 27 |
| tasks_with_any_verified_gold_reference | 14 |
| tasks_with_all_gold_references_unused | 13 |
| tasks_with_all_gold_references_used | 11 |
| focus_status_counts | {'unresolved': 18, 'matched': 14, 'wrong_target': 3} |
| used_evidence_counts | {'correct_target': 64, 'wrong_target': 40, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0} |
| polarity_counts | {'matched': 47, 'mismatched': 10, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 47, 'missing': 0, 'invalid': 0} |
| requested_scope_status_counts | {'not_applicable': 15, 'matched': 6, 'mismatched': 14} |
| scope_counts | {'matched': 6, 'mismatched': 7, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0, 'not_applicable': 91} |
| requirement_fit_counts | {'matched': 39, 'mismatched': 7, 'conflicting_reference': 0, 'unavailable': 47, 'missing': 0, 'invalid': 0, 'not_applicable': 11} |
| requirement_summary_counts | {'matched': 31, 'mismatched': 6, 'conflicting_reference': 0, 'unavailable': 347, 'missing': 0, 'invalid': 0, 'not_applicable': 36} |

## 질문별 범위와 정답 근거

| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |
| --- | --- | --- | --- | --- |
| AJ007 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '대', 'part_label': None, 'expression': '독서등 다섯 대 전체'} | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '대', 'part_label': None, 'expression': '다섯 대 전체'} | matched | 2/2 |
| AJ008 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '장', 'part_label': None, 'expression': '열 장 전체'} | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '장', 'part_label': None, 'expression': '열 장 전체'} | matched | 0/0 |
| AJ015 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '대', 'part_label': None, 'expression': '조명 여덟 대 전체'} | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '대', 'part_label': None, 'expression': '여덟 대 전체'} | matched | 0/2 |
| AJ018 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ019 | {'extent': 'whole', 'quantity': 12, 'total': 12, 'unit': '통', 'part_label': None, 'expression': '열두 통 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AJ020 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ021 | {'extent': 'whole', 'quantity': 3, 'total': 3, 'unit': '포대', 'part_label': None, 'expression': '세 포대 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '모두'} | mismatched | 0/0 |
| AJ022 | {'extent': 'whole', 'quantity': 9, 'total': 9, 'unit': '상자', 'part_label': None, 'expression': '아홉 상자 전체'} | {'extent': 'whole', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': '전체'} | mismatched | 0/2 |
| AJ023 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ025 | {'extent': 'part', 'quantity': 6, 'total': 16, 'unit': '권', 'part_label': '낮은칸', 'expression': '열여섯 권 중 낮은칸 여섯 권'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AJ027 | {'extent': 'whole', 'quantity': 8, 'total': 8, 'unit': '구역', 'part_label': None, 'expression': '여덟 구역 전체'} | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '여덟 구역', 'expression': '여덟 구역 전체'} | mismatched | 2/2 |
| AJ030 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '묶음', 'part_label': None, 'expression': '여섯 묶음 전체'} | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '묶음', 'part_label': None, 'expression': '여섯 묶음 전체'} | matched | 0/0 |
| AJ031 | {'extent': 'unspecified', 'quantity': 8, 'total': None, 'unit': '개', 'part_label': None, 'expression': '8개'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AJ036 | {'extent': 'whole', 'quantity': 6, 'total': 6, 'unit': '틀', 'part_label': None, 'expression': '여섯 틀 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AJ038 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AJ040 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 2/2 |
| AJ046 | {'extent': 'part', 'quantity': 4, 'total': 10, 'unit': '장', 'part_label': '앞줄', 'expression': '열 장 중 앞줄 네 장'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AJ048 | {'extent': 'unspecified', 'quantity': 7, 'total': None, 'unit': '가닥', 'part_label': None, 'expression': '7가닥'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AJ049 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ052 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AJ053 | {'extent': 'whole', 'quantity': 7, 'total': 7, 'unit': '기둥', 'part_label': None, 'expression': '일곱 기둥 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AJ054 | {'extent': 'part', 'quantity': 2, 'total': 7, 'unit': '기둥', 'part_label': '입구', 'expression': '일곱 기둥 중 입구 두 기둥'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/3 |
| AJ055 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ056 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 1/2 |
| AJ059 | {'extent': 'whole', 'quantity': 5, 'total': 5, 'unit': '대', 'part_label': None, 'expression': '다섯 대 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/0 |
| AJ060 | {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '봉투', 'part_label': None, 'expression': '열 봉투 전체'} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | mismatched | 0/2 |
| AJ061 | {'extent': 'part', 'quantity': 2, 'total': 8, 'unit': '구역', 'part_label': '동쪽', 'expression': '8구역 중 동쪽 2구역'} | {'extent': 'part', 'quantity': None, 'total': None, 'unit': None, 'part_label': '2구역', 'expression': '2구역'} | mismatched | 2/3 |
| AJ063 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ064 | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | matched | 0/2 |
| AJ065 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 0/2 |
| AJ067 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |
| AJ070 | None | {'extent': 'unspecified', 'quantity': None, 'total': None, 'unit': None, 'part_label': None, 'expression': ''} | not_applicable | 2/2 |

## 정답 문서의 근거별 추출 위치

원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.

| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |
| --- | --- | --- | --- |
| AJ007/AI028/ER115 | used_verified_business | [] | 시설지원실이 연분홍 독서등 설치의 독서등 다섯 대 전체를 10월 13일 설치했다고 적은 완료보고가 10월 15일 독서실 상담석에 접수됐다. |
| AJ007/AI034/ER142 | used_verified_business | [] | 연분홍 독서등 설치의 독서등 다섯 대 전체를 10월 13일 설치했다는 시설지원실의 완료보고가 10월 15일 독서실 상담석에 접수됐다. |
| AJ015/AI015/ER061 | excluded_at_binding | ['different_or_unresolved_target'] | 노을막 조명 점검 시행의 조명 여덟 대 전체 점검을 마쳤다는 보고를 접수한다고 가정했을 뿐, 실제 보고가 온 것은 아니다. |
| AJ015/AI021/ER088 | excluded_at_binding | ['different_or_unresolved_target'] | 노을막 조명 점검 시행의 조명 여덟 대 전체를 끝냈다는 보고 접수는 토의에서 세운 가정일 뿐이다. |
| AJ018/AI013/ER053 | used_verified_business | [] | 갈매기 냉장상자 검수에도 냉각 기준표가 빠져 9월 4일 시행 승인이 나오지 않았다. |
| AJ018/AI019/ER076 | used_verified_business | [] | 물류책임자는 냉각 기준표가 없는 갈매기 냉장상자 검수의 시행 승인을 거절했다. |
| AJ019/AI002/ER006 | not_observed_or_excluded | [] | 달무리 필름 이관에서 열두 통 중 앞 네 통의 이관을 9월 11일 마쳤다. |
| AJ019/AI002/ER007 | not_observed_or_excluded | [] | 그러나 달무리 필름 이관의 열두 통 전체 이관은 9월 12일 현재 완료되지 않았다. |
| AJ020/AI027/ER110 | used_verified_business | [] | 연분홍 독서등 설치의 시행 승인이 내려진다면 자리를 정하자는 의견이었고, 승인 여부는 이날 미확인이다. |
| AJ020/AI033/ER137 | used_verified_business | [] | 연분홍 독서등 설치가 시행 승인을 받았는지는 참고 자료에서도 미확인이다. |
| AJ022/AI020/ER081 | excluded_at_binding | ['different_or_unresolved_target'] | 갈매기 냉장상자 검수에서 아홉 상자 중 표본 세 상자의 검수를 9월 12일 마쳤다. |
| AJ022/AI020/ER082 | excluded_at_binding | ['different_or_unresolved_target'] | 갈매기 냉장상자 검수의 아홉 상자 전체 검수는 9월 13일 현재 끝나지 않았다. |
| AJ023/AI016/ER064 | used_verified_business | [] | 극장운영회의는 10월 10일 노을막 조명 점검 시행을 승인했다. |
| AJ023/AI022/ER091 | used_verified_business | [] | 노을막 조명 점검 시행은 10월 10일 극장운영회의의 승인을 받았다. |
| AJ025/AI026/ER106 | not_observed_or_excluded | [] | 풀잎 점자책 배치는 열여섯 권 중 낮은칸 여섯 권의 배치를 9월 13일 마쳤다. |
| AJ025/AI026/ER107 | not_observed_or_excluded | [] | 풀잎 점자책 배치의 열여섯 권 전체 배치는 9월 14일 현재 완료되지 않았다. |
| AJ025/AI032/ER134 | not_observed_or_excluded | [] | 풀잎 점자책 배치는 열여섯 권 중 낮은칸 여섯 권을 9월 13일 배치했다. |
| AJ027/AI008/ER031 | used_verified_business | [] | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 끝냈다. |
| AJ027/AI008/ER032 | used_verified_business | [] | 9월 12일 기준 은모래 급수 전환의 여덟 구역 전체 전환은 아직 끝나지 않았다. |
| AJ031/AI030/ER125 | not_observed_or_excluded | [] | 노랑새 보관의자 반환은 의자 여덟 개를 11월 2일 돌려주었다는 현장보고가 있다. |
| AJ031/AI036/ER148 | not_observed_or_excluded | [] | 운영담당은 노랑새 보관의자 반환에서 의자 여덟 개를 11월 2일 돌려주었다고 쉼터 창구에서 보고했다. |
| AJ036/AI016/ER067 | not_observed_or_excluded | [] | 물류담당 고은채는 누리터 포장틀 회수의 여섯 틀 전체를 10월 12일 회수했다고 10월 14일 창고 안내대에서 보고했다. |
| AJ036/AI022/ER090 | not_observed_or_excluded | [] | 물류담당 고은채는 누리터 포장틀 회수의 여섯 틀 전체를 10월 12일 회수했다고 10월 14일 창고 안내대에서 실제 보고했다. |
| AJ038/AI003/ER012 | excluded_at_binding | ['different_or_unresolved_target'] | 달오름 종자봉투 봉인 역시 승인 여부가 확인되지 않은 채 재료 논의만 있었다. |
| AJ038/AI009/ER035 | used_verified_business | [] | 달오름 종자봉투 봉인의 시행 승인 여부는 아직 확인하지 않은 상태로 회의를 열었다. |
| AJ040/AI029/ER121 | used_verified_business | [] | 노랑새 보관의자 반환을 마쳤다는 전언은 전달 경로와 원보고를 확인할 수 없었다. |
| AJ040/AI035/ER144 | used_verified_business | [] | 노랑새 보관의자 반환을 마쳤다는 전언은 전달 경로와 원보고가 없어 확인되지 않았다. |
| AJ046/AI014/ER056 | not_observed_or_excluded | [] | 별하늘 무대판 교체는 열 장 중 앞줄 네 장의 교체를 9월 12일 마쳤다. |
| AJ046/AI014/ER057 | not_observed_or_excluded | [] | 별하늘 무대판 교체의 열 장 전체 교체는 9월 13일에도 완료되지 않았다. |
| AJ046/AI020/ER084 | not_observed_or_excluded | [] | 별하늘 무대판 교체는 열 장 중 앞줄 네 장을 9월 12일 교체했다. |
| AJ048/AI018/ER073 | not_observed_or_excluded | [] | 음향반은 바람문 음향선 연결에서 음향선 일곱 가닥을 11월 1일 연결했다고 공연장 옆방에서 보고했다. |
| AJ048/AI024/ER100 | not_observed_or_excluded | [] | 음향반은 바람문 음향선 연결의 음향선 일곱 가닥을 11월 1일 연결했다고 보고했다. |
| AJ049/AI030/ER122 | used_verified_business | [] | 분관장은 성분표를 받은 뒤 10월 31일 마루새 반납함 세척의 시행을 승인했다. |
| AJ049/AI036/ER149 | used_verified_business | [] | 마루새 반납함 세척에는 10월 31일 분관장의 시행 승인이 있었다. |
| AJ052/AI029/ER120 | not_observed_or_excluded | [] | 노랑새 보관의자 반환은 운반대 규격 누락으로 10월 24일 시행 승인을 받지 못했다. |
| AJ052/AI035/ER143 | not_observed_or_excluded | [] | 탐방로 책임자는 운반대 규격이 빠진 노랑새 보관의자 반환의 시행 승인을 내주지 않았다. |
| AJ054/AI026/ER109 | not_observed_or_excluded | [] | 아롱길 안내기둥 세움은 일곱 기둥 중 입구 두 기둥을 9월 13일 세웠다. |
| AJ054/AI032/ER131 | not_observed_or_excluded | [] | 아롱길 안내기둥 세움은 일곱 기둥 중 입구 두 기둥을 9월 13일 세웠다. |
| AJ054/AI032/ER132 | not_observed_or_excluded | [] | 아롱길 안내기둥 세움의 일곱 기둥 전체 세움은 9월 14일 아직 끝나지 않았다. |
| AJ055/AI017/ER070 | used_verified_business | [] | 물빛 운반표 부착은 접착제 사양이 빠져 10월 23일 시행 승인을 받지 못했다. |
| AJ055/AI023/ER093 | used_verified_business | [] | 물류책임자는 접착제 사양이 빠진 물빛 운반표 부착의 시행을 승인하지 않았다. |
| AJ056/AI002/ER008 | used_verified_business | [] | 은모래 급수 전환은 9월 10일 원예운영회의에서 시행 승인을 받았다. |
| AJ056/AI008/ER030 | not_observed_or_excluded | [] | 원예운영회의가 9월 10일 은모래 급수 전환의 시행을 허가했다. |
| AJ060/AI004/ER017 | not_observed_or_excluded | [] | 원예지원반은 달오름 종자봉투 봉인의 열 봉투 전체를 10월 11일 봉인했다고 10월 13일 종자실에서 보고했다. |
| AJ060/AI010/ER040 | not_observed_or_excluded | [] | 원예지원반은 달오름 종자봉투 봉인의 열 봉투 전체를 10월 11일 봉인했다고 10월 13일 종자실에서 실제 보고했다. |
| AJ061/AI002/ER009 | used_verified_business | [] | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 마쳤다. |
| AJ061/AI008/ER031 | used_verified_business | [] | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 끝냈다. |
| AJ061/AI008/ER032 | excluded_at_binding | ['different_or_unresolved_target'] | 9월 12일 기준 은모래 급수 전환의 여덟 구역 전체 전환은 아직 끝나지 않았다. |
| AJ063/AI004/ER014 | used_verified_business | [] | 보존책임자는 10월 9일 동백 엽서 보존 봉함의 시행을 승인했다. |
| AJ063/AI010/ER041 | used_verified_business | [] | 동백 엽서 보존 봉함은 10월 9일 보존책임자의 시행 승인을 받았다. |
| AJ064/AI005/ER019 | excluded_at_binding | ['different_or_unresolved_action', 'different_or_unresolved_action'] | 아침종 음성목록 대조를 마쳤다는 말을 전달받았으나, 발언자와 원기록이 확인되지 않아 완료 사실은 미확인이다. |
| AJ064/AI011/ER046 | excluded_at_binding | ['different_or_unresolved_action'] | 아침종 음성목록 대조의 완료 소식 역시 발언자와 원기록이 확인되지 않았다. |
| AJ065/AI018/ER072 | not_observed_or_excluded | [] | 안전담당자는 보완 사양서를 근거로 10월 30일 바람문 음향선 연결의 시행을 승인했다. |
| AJ065/AI024/ER099 | not_observed_or_excluded | [] | 바람문 음향선 연결에는 10월 30일 안전담당자의 시행 승인이 있었다. |
| AJ067/AI001/ER001 | used_verified_business | [] | 시설위원회는 9월 3일 달무리 필름 이관의 시행 승인을 내주지 않았다. |
| AJ067/AI007/ER028 | used_verified_business | [] | 달무리 필름 이관은 9월 3일 시설위원회의 시행 승인을 얻지 못했다. |
| AJ070/AI026/ER108 | used_verified_business | [] | 아롱길 안내기둥 세움은 9월 12일 탐방로 책임자의 시행 승인을 받았다. |
| AJ070/AI032/ER130 | used_verified_business | [] | 탐방로 책임자는 보완 기초 도면을 확인하고 9월 12일 아롱길 안내기둥 세움의 시행을 승인했다. |

## 사용 근거의 별도 정확성

| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |
| --- | --- | --- | --- | --- | --- |
| AJ003/AI013 | correct_target | matched | not_applicable | not_applicable | 운영위원장은 소음 자료가 부족하다며 별하늘 무대판 교체의 시행 승인을 내주지 않았다 |
| AJ003/AI014 | correct_target | matched | not_applicable | not_applicable | 운영위원장은 소음 보완표를 읽고 9월 11일 별하늘 무대판 교체의 시행을 승인했다 |
| AJ003/AI019 | correct_target | matched | not_applicable | not_applicable | 별하늘 무대판 교체 역시 소음 자료 부족으로 9월 4일 시행 승인을 받지 못했다 |
| AJ003/AI020 | correct_target | matched | not_applicable | not_applicable | 별하늘 무대판 교체에는 9월 11일 운영위원장의 시행 승인이 있었다 |
| AJ007/AI027 | correct_target | matched | matched | matched | 연분홍 독서등 설치의 독서등 다섯 대 전체를 설치했다는 보고가 도착했다고 가정해 토의했으며 |
| AJ007/AI028 | correct_target | mismatched | matched | mismatched | 시설지원실이 연분홍 독서등 설치의 독서등 다섯 대 전체를 10월 13일 설치했다고 적은 완료보고가 10월 15일 독서실 상담석에 접수됐다 |
| AJ007/AI033 | correct_target | matched | matched | matched | 연분홍 독서등 설치의 독서등 다섯 대 전체를 설치했다는 보고의 도착은 가상 조건으로만 언급했다 |
| AJ007/AI034 | correct_target | mismatched | matched | mismatched | 연분홍 독서등 설치의 독서등 다섯 대 전체를 10월 13일 설치했다는 시설지원실의 완료보고가 10월 15일 독서실 상담석에 접수됐다 |
| AJ018/AI013 | correct_target | mismatched | not_applicable | matched | 갈매기 냉장상자 검수에도 냉각 기준표가 빠져 9월 4일 시행 승인이 나오지 않았다 |
| AJ018/AI014 | correct_target | matched | not_applicable | matched | 갈매기 냉장상자 검수는 9월 11일 물류책임자의 시행 승인을 받았다 |
| AJ018/AI019 | correct_target | mismatched | not_applicable | matched | 물류책임자는 냉각 기준표가 없는 갈매기 냉장상자 검수의 시행 승인을 거절했다 |
| AJ018/AI020 | correct_target | matched | not_applicable | matched | 물류책임자가 보완 기준표를 보고 9월 11일 갈매기 냉장상자 검수의 시행을 승인했다 |
| AJ020/AI027 | correct_target | matched | not_applicable | matched | 연분홍 독서등 설치의 시행 승인이 내려진다면 자리를 정하자는 의견이었고 |
| AJ020/AI027 | correct_target | matched | not_applicable | matched | 연분홍 독서등 설치의 시행 승인이 내려진다면 자리를 정하자는 의견이었고, 승인 여부는 이날 미확인이다 |
| AJ020/AI028 | correct_target | matched | not_applicable | matched | 도서관 운영자는 10월 11일 연분홍 독서등 설치의 시행을 승인했다 |
| AJ020/AI033 | correct_target | matched | not_applicable | matched | 연분홍 독서등 설치가 시행 승인을 받았는지는 참고 자료에서도 미확인이다 |
| AJ020/AI034 | correct_target | mismatched | not_applicable | matched | 연분홍 독서등 설치는 10월 11일 도서관 운영자의 시행 승인을 얻었다 |
| AJ023/AI015 | correct_target | matched | not_applicable | matched | 노을막 조명 점검 시행이 승인을 받는다면 실습 시간을 잡자는 의견만 있었고 |
| AJ023/AI015 | correct_target | matched | not_applicable | matched | 노을막 조명 점검 시행이 승인을 받는다면 실습 시간을 잡자는 의견만 있었고 승인 사실은 확인되지 않았다 |
| AJ023/AI016 | correct_target | matched | not_applicable | matched | 극장운영회의는 10월 10일 노을막 조명 점검 시행을 승인했다 |
| AJ023/AI021 | correct_target | matched | not_applicable | matched | 노을막 조명 점검 시행의 승인 사실 역시 확인되지 않은 상태라고 메모했다 |
| AJ023/AI022 | correct_target | matched | not_applicable | matched | 노을막 조명 점검 시행은 10월 10일 극장운영회의의 승인을 받았다 |
| AJ027/AI001 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환의 여덟 구역 전체 전환은 아직 끝나지 않았다 |
| AJ027/AI002 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 마쳤다 |
| AJ027/AI007 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환의 여덟 구역 전체 전환은 9월 3일에도 미완료로 남아 있다 |
| AJ027/AI008 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 끝냈다 |
| AJ027/AI008 | correct_target | unavailable | mismatched | unavailable | 9월 12일 기준 은모래 급수 전환의 여덟 구역 전체 전환은 아직 끝나지 않았다 |
| AJ028/AI025 | correct_target | matched | not_applicable | not_applicable | 도서관 운영자는 서가 높이 자료가 부족한 풀잎 점자책 배치의 시행 승인을 내주지 않았다 |
| AJ028/AI026 | correct_target | matched | not_applicable | not_applicable | 9월 12일 풀잎 점자책 배치의 시행을 승인했다 |
| AJ028/AI032 | correct_target | matched | not_applicable | not_applicable | 풀잎 점자책 배치는 9월 12일 도서관 운영자의 시행 승인을 받았다 |
| AJ038/AI004 | correct_target | matched | not_applicable | matched | 달오름 종자봉투 봉인은 10월 9일 원예책임자의 시행 승인을 받았다 |
| AJ038/AI009 | correct_target | matched | not_applicable | matched | 달오름 종자봉투 봉인의 시행 승인 여부는 아직 확인하지 않은 상태로 회의를 열었다 |
| AJ038/AI010 | correct_target | matched | not_applicable | matched | 10월 9일 원예책임자가 달오름 종자봉투 봉인의 시행을 승인했다 |
| AJ040/AI029 | correct_target | matched | matched | matched | 노랑새 보관의자 반환을 마쳤다는 전언은 전달 경로와 원보고를 확인할 수 없었다 |
| AJ040/AI035 | correct_target | matched | matched | matched | 노랑새 보관의자 반환을 마쳤다는 전언은 전달 경로와 원보고가 없어 확인되지 않았다 |
| AJ049/AI029 | correct_target | matched | not_applicable | matched | 분관장은 세척제 성분표가 없는 마루새 반납함 세척의 시행 승인을 거절했다 |
| AJ049/AI030 | correct_target | matched | not_applicable | matched | 분관장은 성분표를 받은 뒤 10월 31일 마루새 반납함 세척의 시행을 승인했다 |
| AJ049/AI035 | correct_target | matched | not_applicable | matched | 마루새 반납함 세척은 성분표 누락으로 10월 24일 분관장의 시행 승인을 받지 못했다 |
| AJ049/AI036 | correct_target | matched | not_applicable | matched | 마루새 반납함 세척에는 10월 31일 분관장의 시행 승인이 있었다 |
| AJ055/AI017 | correct_target | matched | not_applicable | mismatched | 물빛 운반표 부착은 접착제 사양이 빠져 10월 23일 시행 승인을 받지 못했다 |
| AJ055/AI018 | correct_target | mismatched | not_applicable | mismatched | 물빛 운반표 부착에는 10월 30일 물류책임자의 시행 승인이 내려졌다 |
| AJ055/AI023 | correct_target | matched | not_applicable | mismatched | 물류책임자는 접착제 사양이 빠진 물빛 운반표 부착의 시행을 승인하지 않았다 |
| AJ055/AI024 | correct_target | matched | not_applicable | mismatched | 10월 30일 물빛 운반표 부착의 시행을 승인했다 |
| AJ056/AI001 | wrong_target | unavailable | not_applicable | unavailable | 시설위원회는 9월 3일 달무리 필름 이관의 시행 승인을 내주지 않았다 |
| AJ056/AI001 | correct_target | matched | not_applicable | matched | 은모래 급수 전환도 관 연결 도면의 누락 때문에 이날 시행 승인을 받지 못했다 |
| AJ056/AI002 | wrong_target | unavailable | not_applicable | unavailable | 9월 10일 시설위원회는 보완 도면을 근거로 달무리 필름 이관의 시행을 승인했다 |
| AJ056/AI002 | correct_target | matched | not_applicable | matched | 은모래 급수 전환은 9월 10일 원예운영회의에서 시행 승인을 받았다 |
| AJ056/AI003 | wrong_target | unavailable | not_applicable | unavailable | 동백 엽서 보존 봉함의 시행 승인이 날 경우를 놓고 토의했을 뿐, 이날 승인 여부는 확인하지 않았다 |
| AJ056/AI004 | wrong_target | unavailable | not_applicable | unavailable | 보존책임자는 10월 9일 동백 엽서 보존 봉함의 시행을 승인했다 |
| AJ056/AI004 | wrong_target | unavailable | not_applicable | unavailable | 달오름 종자봉투 봉인은 10월 9일 원예책임자의 시행 승인을 받았다 |
| AJ056/AI005 | wrong_target | unavailable | not_applicable | unavailable | 기록관리자는 출처 표기가 빠졌다며 아침종 음성목록 대조의 시행 승인을 거절했다 |
| AJ056/AI005 | wrong_target | unavailable | not_applicable | unavailable | 포구 흙자루 회수에는 운반 경로 자료가 없어 10월 22일 시행 승인이 나지 않았다 |
| AJ056/AI006 | wrong_target | unavailable | not_applicable | unavailable | 10월 29일 기록관리자는 출처 자료를 살핀 뒤 아침종 음성목록 대조의 시행을 승인했다 |
| AJ056/AI006 | wrong_target | unavailable | not_applicable | unavailable | 포구 흙자루 회수는 10월 29일 운반 경로 보완 후 시행 승인을 받았다 |
| AJ056/AI007 | correct_target | matched | not_applicable | matched | 원예운영회의는 연결 도면이 빠진 은모래 급수 전환에 시행 승인을 주지 않았다 |
| AJ056/AI007 | wrong_target | unavailable | not_applicable | unavailable | 달무리 필름 이관은 9월 3일 시설위원회의 시행 승인을 얻지 못했다 |
| AJ056/AI008 | wrong_target | unavailable | not_applicable | unavailable | 달무리 필름 이관에는 9월 10일 시행 승인이 내려졌다 |
| AJ056/AI009 | wrong_target | unavailable | not_applicable | unavailable | 달오름 종자봉투 봉인의 시행 승인 여부는 아직 확인하지 않은 상태로 회의를 열었다 |
| AJ056/AI009 | wrong_target | unavailable | not_applicable | unavailable | 동백 엽서 보존 봉함이 시행 승인을 받았는지는 이 자리에서 확인되지 않았다 |
| AJ056/AI010 | wrong_target | unavailable | not_applicable | unavailable | 10월 9일 원예책임자가 달오름 종자봉투 봉인의 시행을 승인했다 |
| AJ056/AI010 | wrong_target | unavailable | not_applicable | unavailable | 동백 엽서 보존 봉함은 10월 9일 보존책임자의 시행 승인을 받았다 |
| AJ056/AI011 | wrong_target | unavailable | not_applicable | unavailable | 관리소장은 운반 경로 자료가 없다는 이유로 포구 흙자루 회수의 시행을 승인하지 않았다 |
| AJ056/AI011 | wrong_target | unavailable | not_applicable | unavailable | 아침종 음성목록 대조는 출처 표기 문제로 기록관리자에게 시행 승인을 거절당했다 |
| AJ056/AI012 | wrong_target | unavailable | not_applicable | unavailable | 10월 29일 포구 흙자루 회수의 시행을 승인했다 |
| AJ056/AI012 | wrong_target | unavailable | not_applicable | unavailable | 아침종 음성목록 대조에는 10월 29일 기록관리자의 시행 승인이 있었다 |
| AJ057/AI005 | correct_target | matched | not_applicable | not_applicable | 기록관리자는 출처 표기가 빠졌다며 아침종 음성목록 대조의 시행 승인을 거절했다 |
| AJ057/AI006 | correct_target | matched | not_applicable | not_applicable | 10월 29일 기록관리자는 출처 자료를 살핀 뒤 아침종 음성목록 대조의 시행을 승인했다 |
| AJ057/AI011 | correct_target | mismatched | not_applicable | not_applicable | 아침종 음성목록 대조는 출처 표기 문제로 기록관리자에게 시행 승인을 거절당했다 |
| AJ057/AI012 | correct_target | mismatched | not_applicable | not_applicable | 아침종 음성목록 대조에는 10월 29일 기록관리자의 시행 승인이 있었다 |
| AJ061/AI002 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 마쳤다 |
| AJ061/AI008 | correct_target | unavailable | mismatched | unavailable | 은모래 급수 전환은 여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 끝냈다 |
| AJ063/AI003 | correct_target | matched | not_applicable | matched | 동백 엽서 보존 봉함의 시행 승인이 날 경우를 놓고 토의했을 뿐, 이날 승인 여부는 확인하지 않았다 |
| AJ063/AI004 | correct_target | matched | not_applicable | matched | 보존책임자는 10월 9일 동백 엽서 보존 봉함의 시행을 승인했다 |
| AJ063/AI009 | correct_target | matched | not_applicable | matched | 동백 엽서 보존 봉함이 시행 승인을 받았는지는 이 자리에서 확인되지 않았다 |
| AJ063/AI010 | correct_target | matched | not_applicable | matched | 동백 엽서 보존 봉함은 10월 9일 보존책임자의 시행 승인을 받았다 |
| AJ067/AI001 | correct_target | matched | not_applicable | matched | 시설위원회는 9월 3일 달무리 필름 이관의 시행 승인을 내주지 않았다 |
| AJ067/AI002 | correct_target | matched | not_applicable | matched | 9월 10일 시설위원회는 보완 도면을 근거로 달무리 필름 이관의 시행을 승인했다 |
| AJ067/AI007 | correct_target | mismatched | not_applicable | matched | 달무리 필름 이관은 9월 3일 시설위원회의 시행 승인을 얻지 못했다 |
| AJ067/AI008 | correct_target | matched | not_applicable | matched | 달무리 필름 이관에는 9월 10일 시행 승인이 내려졌다 |
| AJ070/AI025 | wrong_target | unavailable | not_applicable | unavailable | 도서관 운영자는 서가 높이 자료가 부족한 풀잎 점자책 배치의 시행 승인을 내주지 않았다 |
| AJ070/AI025 | correct_target | matched | not_applicable | matched | 아롱길 안내기둥 세움도 기초 도면 누락으로 9월 5일 시행 승인을 받지 못했다 |
| AJ070/AI026 | wrong_target | unavailable | not_applicable | unavailable | 9월 12일 풀잎 점자책 배치의 시행을 승인했다 |
| AJ070/AI026 | correct_target | matched | not_applicable | matched | 아롱길 안내기둥 세움은 9월 12일 탐방로 책임자의 시행 승인을 받았다 |
| AJ070/AI027 | wrong_target | unavailable | not_applicable | unavailable | 연분홍 독서등 설치의 시행 승인이 내려진다면 자리를 정하자는 의견이었고 |
| AJ070/AI027 | wrong_target | unavailable | not_applicable | unavailable | 연분홍 독서등 설치의 시행 승인이 내려진다면 자리를 정하자는 의견이었고, 승인 여부는 이날 미확인이다 |
| AJ070/AI027 | wrong_target | unavailable | not_applicable | unavailable | 청솔 우천망 접기의 시행 승인이 있었는지도 토의 자리에서는 확인하지 않았다 |
| AJ070/AI028 | wrong_target | unavailable | not_applicable | unavailable | 도서관 운영자는 10월 11일 연분홍 독서등 설치의 시행을 승인했다 |
| AJ070/AI028 | wrong_target | unavailable | not_applicable | unavailable | 청솔 우천망 접기는 10월 11일 탐방로 책임자의 시행 승인을 받았다 |
| AJ070/AI029 | wrong_target | unavailable | not_applicable | unavailable | 분관장은 세척제 성분표가 없는 마루새 반납함 세척의 시행 승인을 거절했다 |
| AJ070/AI029 | wrong_target | unavailable | not_applicable | unavailable | 노랑새 보관의자 반환은 운반대 규격 누락으로 10월 24일 시행 승인을 받지 못했다 |
| AJ070/AI030 | wrong_target | unavailable | not_applicable | unavailable | 분관장은 성분표를 받은 뒤 10월 31일 마루새 반납함 세척의 시행을 승인했다 |
| AJ070/AI030 | wrong_target | unavailable | not_applicable | unavailable | 노랑새 보관의자 반환에는 10월 31일 탐방로 책임자의 시행 승인이 있었다 |
| AJ070/AI031 | correct_target | mismatched | not_applicable | mismatched | 탐방로 책임자는 기초 도면이 빠진 아롱길 안내기둥 세움에 시행 승인을 주지 않았다 |
| AJ070/AI031 | wrong_target | unavailable | not_applicable | unavailable | 풀잎 점자책 배치도 서가 높이 자료 부족으로 9월 5일 시행 승인을 얻지 못했다 |
| AJ070/AI032 | correct_target | matched | not_applicable | matched | 9월 12일 아롱길 안내기둥 세움의 시행을 승인했다 |
| AJ070/AI032 | wrong_target | unavailable | not_applicable | unavailable | 풀잎 점자책 배치는 9월 12일 도서관 운영자의 시행 승인을 받았다 |
| AJ070/AI033 | wrong_target | unavailable | not_applicable | unavailable | 청솔 우천망 접기의 시행 승인 여부는 확인하지 않았고 |
| AJ070/AI033 | wrong_target | unavailable | not_applicable | unavailable | 연분홍 독서등 설치가 시행 승인을 받았는지는 참고 자료에서도 미확인이다 |
| AJ070/AI034 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 책임자가 10월 11일 청솔 우천망 접기의 시행을 승인했다 |
| AJ070/AI034 | wrong_target | unavailable | not_applicable | unavailable | 연분홍 독서등 설치는 10월 11일 도서관 운영자의 시행 승인을 얻었다 |
| AJ070/AI035 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 책임자는 운반대 규격이 빠진 노랑새 보관의자 반환의 시행 승인을 내주지 않았다 |
| AJ070/AI035 | wrong_target | unavailable | not_applicable | unavailable | 마루새 반납함 세척은 성분표 누락으로 10월 24일 분관장의 시행 승인을 받지 못했다 |
| AJ070/AI036 | wrong_target | unavailable | not_applicable | unavailable | 탐방로 책임자는 보완 규격서를 보고 10월 31일 노랑새 보관의자 반환의 시행을 승인했다 |
| AJ070/AI036 | wrong_target | unavailable | not_applicable | unavailable | 마루새 반납함 세척에는 10월 31일 분관장의 시행 승인이 있었다 |

실제 반복 인용 그룹 29개, 상태 충돌 0개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.

- [원검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
