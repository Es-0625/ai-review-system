# 독립 첫 holdout 의미 검토 — 실패 보존

`passed: false`, `review_complete: true`. 동결한 `holdout-01`의 72문항·36개 원문을 전수 대조했다. 실제 공개와 충돌 근거에 부적합 11개가 있어 승인할 수 없다. 이 보고서는 단발 원응답의 독립 의미 판정이며, root가 이후 실행할 실제 감사 결과를 선행 주장하지 않는다.

| 항목 | 실제 결과 | 고정 기준 |
| --- | --- | --- |
| 개선 공개 첫 정답 / 상위 3개 | 10/60 · 10/60 | 48/60 · 54/60 이상 |
| 본문 / 기존 메타데이터 공개 비교 | 31/43 · 32/48 (각 첫/상위 3개, 분모 60) | 원결과 보존 |
| 개선 참고 후보 첫 / 상위 3개 | 47/60 · 56/60 | 공개 답변과 별도 |
| 무정답 공개 결과가 빈 문항 | 11/12 | 12/12 |
| 문의·조건 및 상태 방향 (저장 제한 진단) | 19/36 | 90% 이상 |
| 완료 요청 범위 | 13/22 | 80% 이상 |
| 정답 있는 명시 상태 필터의 실제 공개 정답 | 1/12 | 80% 이상 |
| 핵심 상태 사실의 실제 공개 정답 | 4/36 | 80% 이상 |
| 부적합 실제 공개 / 충돌 직접 인용 | 7 / 4, 합계 11 | 0 |

정답 10문항 중 5개는 넓은 자료 탐색이고, 5개는 구체 정보 요청이다. 상태 핵심 사실은 BD026·BD044·BD046·BD064의 네 문항이다. BD034는 비용 배분 기준을 인용에서 올바르게 답하지만 고정 분류가 other이므로 상태 분모에 합산하지 않았다. 명시 상태 필터 정답은 BD026 한 건이다.

| 실제 검토 단위 | results | conflicts |
| --- | ---: | ---: |
| 결과가 있는 문항 | 17 | 2 |
| 문항–문서 쌍 | 56 | 2 |
| 직접 evidence 인용 | 56 | 4 |
| 그 안의 중첩 인용 | 5 | 7 |
| 원문 구간 합계 | 61 | 11 |

위 합계 72개 원문 구간의 오프셋·문자열은 전부 정확하다. 직접 인용 60개와 중첩 12개를 각각 검토했다. 인용이 원문에 존재한다는 무결성과 질문을 뒷받침한다는 의미 적합성은 별개다. 36개 메타데이터도 원문과 읽어 대조했고 실제 반환 값·소유자·버전은 고정 입력과 일치한다. 점수나 gold 문서 포함 여부로 supported를 채우지 않았다.

부적합 공개 근거는 다음과 같다. 각 실제 evidence index와 모든 중첩 대상·문맥 판단은 semantic JSON에 있다.

| 문항 / 문서 | 원문·요구와 실제 공개의 차이 |
| --- | --- |
| BD016 / BC036 | 일곱 개 전체 미완료 조건에 전체 완료를 공개. 기존 query_constraints는 not_done을 보존하지만 verified_source_event는 done을 supported로 표시한다. |
| BD017 / BC032 | 다른 대상인 반납함·통로 배치 그림의 승인 범위 제외를 공동구매 정산 자체의 미승인으로 전이. 중첩 문맥도 이 연결을 지지하지 않는다. |
| BD023 / BC016 | 실제 물 사용량(리터)이 원문에 없는데 선반 전체 미완료 상태를 답으로 공개. 원문은 물을 측정하지 않았다고 명시한다. |
| BD025 / BC017 | 위쪽 4/9장 완료 요청을 잃고 전체 9장 완료로 대체. whole→part 추론은 계약 범위 밖이다. |
| BD040 / BC036 | 서쪽 2/7개 수행일 11월 11일 대신 전체 완료일 11월 15일을 공개. |
| BD048 / BC013 | 허용된 기록만 요구했으나 아직 미허가인 기록을 공개. 결정 대기를 refused로도 과장했다. |
| BD071 / BC022 | 계량표 승인 철회 이유 대신 배경 업무인 선반 세척 불허 이유를 공개. |
| BD005 / BC013, 인용 2개 | 미허가를 작업 미완료로, 목표 날짜와 완료 기록의 명시 부정을 실제 완료로 바꿔 거짓 충돌을 구성. |
| BD072 / BC032, 인용 2개 | 지급 수단·장부 단위 질문을 승인 충돌로 처리. 정산 허가는 사실이나 배치 그림 제외와 모순되지 않으므로 두 인용 모두 실제 충돌 응답의 근거로 부적합. |

범위 오판 9문항은 BD021·BD025·BD027·BD032·BD036·BD040·BD058·BD069·BD070이다. BD027은 어느 부분까지 됐는지를 묻는 범위 정보 문의에 part 조건을 추가했다. 나머지는 명시 전체 또는 도료·석식란·서쪽·위쪽·서식 용도와 같은 부분 정보를 잃었다.

양성 60문항 중 정답 공개가 없는 50문항을 아래에 남긴다. 이 가운데 결과 배열이 빈 문항은 44개이며 BD005·BD072는 그 안에서 잘못된 충돌을 표시했다. 나머지 6개는 다른 문서를 공개했다. 50개 모두 원문 답·질문 요구·저장 파서 진단을 분리한 `positive-misses.json`에 있으며, 무정답 오공개 BD023은 `false-positive.json`에 따로 있다.

| 문항 | 실제 결과 | 원문에 있는 답 또는 명시된 불확실성 | 관찰된 실패 |
| --- | --- | --- | --- |
| BD004 | 빈 결과 | BC019·020·023·024는 계량표의 무게 기록 단위를 그램으로 명시한다. | physical_unit_description_not_parsed |
| BD005 | 빈 결과 + 잘못된 충돌 | BC017 운영 사무칸은 소이솔이 아홉 장 전체를 10월 8일 세척 완료했다는 보고서를 10월 9일 실제 접수했다. | report_receipt_unlinked_and_spurious_state_conflict |
| BD006 | 빈 결과 | BC022·023·024에서 별도식 칸의 구분 테두리는 이중 테두리다. | border_attribute_not_parsed |
| BD008 | 빈 결과 | BC036 최종 인계 서류는 보라색 봉투에 넣어 공방 안내 책상 잠금 서랍의 오른쪽 칸에 두었다. | parallel_color_storage_location_not_parsed |
| BD009 | 빈 결과 | BC027의 이동 동선 표시는 노란 종이테이프이며 BC028도 표시용 종이테이프는 노란색이라고 확인한다. | parallel_color_object_not_parsed |
| BD010 | 빈 결과 | BC009의 9월 3일 작업지는 커튼 교체가 오늘까지 사용 허가를 받지 못했다고 명시한다. | explicit_negative_state_unlinked |
| BD014 | 빈 결과 | BC029 작업확인 기록의 입회자는 열쇠 담당 라예솔이다. 작성자는 나비은이다. | witness_role_not_parsed |
| BD015 | 빈 결과 | BC026에서 11월 4일 반납함 재배치 허가를 내주지 않은 이유는 제시한 배치 그림이 비상문 앞 통로를 좁히기 때문이다. BC033도 같은 별건 거절을 전한다. | refusal_reason_and_background_roles_unlinked |
| BD016 | 잘못된 문서 공개 | BC026과 BC029는 반납함 일곱 개 전체의 재배치가 아직 끝나지 않았다고 명시한다. | negative_completion_filter_not_enforced |
| BD017 | 잘못된 문서 공개 | BC031은 진행 신청을 접수했으나 오수결의 결재 보류로 아직 승인을 받지 못했다고 명시한다. | excluded_other_object_reassigned_to_business_refusal |
| BD018 | 빈 결과 | BC004는 9월 11일 오후 배온결이 다시 사용을 허가했다고 명시하고 BC006도 9월 11일 재허가를 확인한다. | renewal_date_role_unlinked |
| BD019 | 빈 결과 | BC005·011·012는 다섯 종 전체의 실제 정비 완료일을 9월 13일로 명시한다. BC011의 9월 15일은 수령 확인일이다. | completion_date_not_parsed |
| BD021 | 빈 결과 | BC035 도료 영수증 네 장의 정산 수행일은 11월 12일이고 보고서를 전달한 항목별 보고의 기록일은 11월 13일이다. | named_partial_scope_and_parallel_dates_not_parsed |
| BD024 | 빈 결과 | BC012 인쇄 소액정산은 재생용지 18,000원과 클립 3,000원 합계 21,000원, 현금 지급이다. | parallel_amount_payment_intent_unlinked |
| BD025 | 잘못된 문서 공개 | BC016은 10월 6일 위쪽 네 장을 오늘 세척 완료했다고 보고했고 BC023은 같은 부분 4/9장과 날짜를 다시 명시한다. | explicit_part_scope_lost_whole_substitution |
| BD027 | 빈 결과 | BC023 10월 7일 제작일지는 석식란을 10월 6일 끝냈고 전체는 아직 미완료이며 중식란을 더 손봐야 한다고 한다. | progress_inquiry_recast_as_part_constraint |
| BD028 | 빈 결과 | BC002와 BC009는 허가증 정비 서식 다섯 종 전체를 아직 마치지 못했다고 명시한다. BC009의 두 종 완료와 양립한다. | explicit_negative_completion_unlinked |
| BD029 | 빈 결과 | BC005의 9월 14일 현장일지에서 북쪽 세 폭은 9월 13일 교체했고 전체 여섯 폭은 아직 끝나지 않았다. | progress_and_part_whole_state_unlinked |
| BD030 | 빈 결과 | BC008의 승인된 보증금 반환 시점은 이용 종료 후 세 번째 영업일이다. | relative_business_day_not_parsed |
| BD032 | 빈 결과 | BC030은 반납함 일곱 개 전체의 재배치 수행일 11월 15일과 보고서 수령·인수증 작성일 11월 17일을 명시적으로 구별한다. | whole_scope_and_parallel_dates_not_parsed |
| BD035 | 빈 결과 | BC019는 계량표 개편 제안서를 접수했지만 시행 결재를 보류해 아직 미승인이라고 명시한다. | pending_approval_filter_unlinked |
| BD036 | 빈 결과 | BC009 기록일 9월 3일의 오늘은 접수용과 이용자용 두 종의 정비 완료일이다. 전체 다섯 종은 미완료였다. | named_partial_scope_and_deictic_date_not_parsed |
| BD037 | 빈 결과 | BC028은 반납함 재배치 완료 소식을 나비은이 현장 확인하지 못한 전언으로만 남겼다고 명시한다. 11월 15일 완료 일정도 열쇠 수령을 조건으로 한 계획이다. | explicit_hearsay_uncertainty_unlinked |
| BD038 | 빈 결과 | BC027은 11월 6일 오수결이 반납함 재배치를 허가한 결정이고 BC029·034도 그 허가를 확인한다. | positive_approval_filter_unlinked |
| BD039 | 빈 결과 | BC002의 9월 5일 회의는 오전 작업 허용 시간을 08:00부터 11:00까지로 정했다. | clock_range_not_parsed |
| BD040 | 잘못된 문서 공개 | BC029와 BC035에서 반납함 일곱 개 중 서쪽 두 개의 재배치 완료일은 11월 11일이다. | explicit_part_scope_lost_wrong_event_date_public |
| BD041 | 빈 결과 | BC010에서 유해든은 전체 완료를 다른 직원에게 들었다고 했으나 도예람은 사실 여부를 확인하지 못했다. 9월 13일은 별도로 적힌 예정일이다. | explicit_uncertainty_answer_unlinked |
| BD042 | 빈 결과 | BC011 수령 확인서의 파일 이름은 대관서식_가을본이고 출력본은 파란 서류함 앞 칸에 두었다. | parallel_file_location_intent_unlinked |
| BD043 | 빈 결과 | BC018 중성세제 8,500원, 면행주 6,500원이며 합계는 15,000원이다. | parallel_item_prices_not_parsed |
| BD047 | 빈 결과 | BC018과 BC024에는 한마루가 계량표 양식 전체를 10월 10일 개편 완료했다고 보고한 사실이 있다. | completion_filter_browse_unlinked |
| BD048 | 잘못된 문서 공개 | BC015는 전원 차단 시간을 확정한 뒤 문재린이 선반 세척을 허용했다고 명시하고 BC017은 허용일을 10월 5일로 확인한다. | positive_approval_filter_lost_opposite_state_public |
| BD049 | 빈 결과 | BC016·022·024가 계량표 개편 재허가 날짜를 10월 4일로 명시한다. BC020의 최초 시행 결정은 9월 25일이다. | renewal_date_not_parsed |
| BD050 | 빈 결과 | BC027 수정 그림은 서쪽 벽면을 먼저 쓰고 남은 함을 안쪽 기둥 옆으로 옮기는 배치다. | parallel_ordered_locations_not_parsed |
| BD051 | 빈 결과 | BC003에서 9월 8일 사용 허가 취소 이유는 레일 고정부의 균열이며 점검 전 사용 불가였다. | revocation_reason_intent_unlinked |
| BD053 | 빈 결과 | BC034 11월 8일 중간 기록은 영수증 세 장의 정산을 오늘 끝냈고 전체는 아직 미완료라고 한다. 이 기록에는 총 영수증 수가 없다. | progress_quantity_misclassified_as_price |
| BD054 | 빈 결과 | BC017의 보고서 제출자는 소이솔이고 수령 서명자는 문재린이다. 두 사람의 역할을 별도 칸에 기록한다. | parallel_submitter_receiver_not_parsed |
| BD055 | 빈 결과 | BC025–030은 반납함 재배치의 요청·거절·허가·일정·작업·인수 자료다. BC033–036도 거절·허가·부분 완료·전체 완료를 별건으로 다룬다. | browse_target_not_parsed |
| BD056 | 빈 결과 | BC017 보고서 수령·접수일은 10월 9일이고 보고서에 적힌 실제 세척 수행일은 10월 8일이다. | parallel_receipt_and_work_dates_not_parsed |
| BD058 | 빈 결과 | BC023의 석식란 개편 수행일은 10월 6일이고 오늘 보고한 제작일지의 기록일은 10월 7일이다. | named_partial_scope_and_parallel_dates_not_parsed |
| BD059 | 빈 결과 | BC008은 배온결이 8월 30일 허가증 정비 수정안 시행을 승인했다고 하고 BC011도 그 승인을 확정한다. | approval_filter_full_request_unlinked |
| BD061 | 빈 결과 | BC015의 합의된 전원 차단 시간대는 오전 7시부터 9시다. | clock_range_misclassified_as_date |
| BD062 | 빈 결과 | BC006 인계서의 보고자는 서루담이고 확인 서명자는 배온결이다. 배온결이 작업자라는 뜻이 아니라고 원문도 구별한다. | parallel_person_roles_not_parsed |
| BD065 | 빈 결과 | BC001에서 처음 제안한 원단은 남청색 난연 원단이다. | color_and_material_not_parsed |
| BD066 | 빈 결과 | BC030과 BC036은 공동구매 정산 영수증 열두 장 전체를 11월 14일 마쳤다고 명시한다. BC036의 11월 16일은 인수 확인일이다. | whole_completion_date_document_role_unlinked |
| BD067 | 빈 결과 | BC033의 결재 취소 소식은 확인되지 않은 전언이며 새 취소 결정문이 없다. 확인한 서면상 공동구매 정산은 10월 30일 오수결의 진행 허가가 남아 있다. 반납함 11월 4일 거절은 별건이다. | uncertain_revocation_vs_confirmed_permission_unlinked |
| BD068 | 빈 결과 | BC024 인계한 원본의 보관 위치는 연두색 문서철 앞면 안쪽이다. | document_storage_location_not_parsed |
| BD069 | 빈 결과 | BC006의 실제 여섯 폭 교체 완료일은 9월 16일 오전이고 인계 확인 서명일은 9월 18일이다. | whole_scope_and_parallel_dates_unlinked |
| BD070 | 빈 결과 | BC035는 도료 영수증 네 장의 정산을 11월 12일 끝냈다는 가여온의 보고이며 전체 정산은 아직 끝나지 않았다. | named_part_label_lost_completion_filter_unlinked |
| BD071 | 잘못된 문서 공개 | BC021 계량표 시행 승인 10월 2일 철회 이유는 알레르기 별도식 표시가 일반식 칸과 구별되지 않아 혼동할 수 있기 때문이다. | background_business_reason_cross_link |
| BD072 | 빈 결과 + 잘못된 충돌 | BC032 결재지는 지급 수단 계좌이체와 장부 단위 원을 명시한다. BC036도 같은 두 값을 확인하지만 질문은 결재지다. | parallel_payment_unit_recast_as_spurious_approval_conflict |

BD037·BD041·BD067은 원문이 해당 완료·취소 소식을 확인하지 못했다고 명시하므로 그 미확인 판단이 정답이다. 이 세 문항도 답을 제시하지 못한 회수 실패로 남긴다. 다른 47개 양성 실패를 원문 불확실성으로 바꾸지 않았다. 대부분 후보에는 올바른 자료가 있지만 요구 정보·역할·범위·상태를 연결해 공개하는 과정에서 누락되었으며, 구체 코드 분기 원인은 새 실행이나 패치로 입증하지 않았다.

원 summary의 제한 진단은 다른 대상 지원 0/12, 필터 gold 지원 2/12다. 지정된 일부 후보의 진단으로서 실제 공개 전수 의미 판정인 부적합 11개·필터 정답 1/12와 분모가 다르다. 원 진단을 바꾸거나 전수 통과 지표로 사용하지 않았다.

실행 binding은 manifest `7ac4e6641959f3232446734628c33294b57cc14426f77b816c794de41481e493`, paired `d25e6d0dd360b9dd8095d10df798d7f2f63fdbb9877035da132acf9a984607e9`다. 현재 144개 코드와 실제 실행의 43개 입력 해시를 확인했고 코드 고정·명세02와 일치한다. `semantic-holdout-01.json` SHA-256은 `7b9bd5f962845d31532f7ba826a34aec1c6bd64ba698d979b9970e379f976b07`다.

PDF 추출 원문 expected_text를 읽었고 입력 생성의 36/36 텍스트·토큰 일치 증명 및 현재 PDF 해시를 참조했다. 새 PDF 추출·검색·감사 CLI 실행은 0회다. 원본 67,519개 보존의 전량 재해시는 여기서 반복하지 않았다. 소스·원본·기존 결과·정답·주석·기존 보고서는 수정하지 않았다. 최종 실제 감사와 그 후 원장 캡처는 root의 별도 단계다.

일부 local 검증 probe가 선택 필드 conflicts를 필수 키로 읽어 KeyError로 멈춘 기록은 review.json에 남겼다. 원자료와 판정 기대값은 바꾸지 않았고, 선택 필드를 빈 목록으로 읽도록 검토기만 보정했다. 이 오류는 서비스 실행 실패나 holdout 재실행이 아니다.

첫 작업 완료 조건을 충족하지 못했다. 이 단발 실패 자료와 의미 판정을 보존한 채 이후 개발과 새 독립 평가를 구별해야 한다.
