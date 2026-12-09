# holdout 저장 결과의 질문·근거·상태 방향 진단

서비스 호출·점수 재계산 0회. 업무 대상과 상태 방향은 각각의 주석 대조이며 사건 시점·수량·완전한 의미 이해를 보증하지 않는다.

질문 성격 22/30; 초점 {'matched': 15, 'wrong_target': 6, 'unresolved': 9}.
인용의 업무 판정 {'correct_target': 45, 'wrong_target': 14, 'mixed_targets': 0, 'unannotated': 4, 'not_in_source': 0, 'malformed': 0}; 선언 상태 대조 {'matched': 34, 'mismatched': 10, 'attribute_mismatch': 0, 'conflicting_reference': 1, 'unavailable': 18, 'missing': 0, 'invalid': 0}.
상태 불일치의 세부 원인 {'uncertain_against_reference': 8, 'opposite_definite_state': 2}. 반대 상태 확정과 불확실 관찰을 구분한다.
정답 참조 24질의, 같은 업무 근거 5, 근거 미사용 18, 상태 일치 있음 4, 상태 불일치 있음 3.

## 모든 사용 근거

| 질문 | 문서 | 정답 문서 | 업무 판정 | 선언 상태 | 참조 상태 | 상태 판정 | 인용 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Z002 | Y001 | False | correct_target | ['approved'] | ['approved'] | matched | 새벽길 소리표식판 교체는 승인을 받은 상태이고 |
| Z002 | Y004 | True | correct_target | ['uncertain'] | ['approved'] | mismatched | 새벽길 소리표식판 교체는 9월 5일 열두 장 전부에 대해 540,000원 한도로 승인되었지만 |
| Z002 | Y007 | False | correct_target | ['approved'] | ['approved'] | matched | 돌아보면 새벽길 소리표식판 교체는 9월 5일 승인을 받았으나 |
| Z002 | Y010 | False | correct_target | ['approved'] | ['approved'] | matched | 새벽길 소리표식판 교체는 승인을 받았지만 |
| Z002 | Y012 | False | correct_target | ['approved'] | ['approved'] | matched | 새벽길 소리표식판 교체는 승인된 업무이지만 |
| Z002 | Y015 | False | correct_target | ['approved'] | ['approved'] | matched | 반면 새벽길 소리표식판 교체는 9월 5일 승인되었으나 |
| Z002 | Y022 | False | correct_target | ['approved'] | ['approved'] | matched | 새벽길 소리표식판 교체는 승인된 업무지만 |
| Z002 | Y025 | False | correct_target | ['uncertain'] | ['approved'] | mismatched | 새벽길 소리표식판 교체의 승인은 유효하지만 |
| Z002 | Y028 | False | correct_target | ['not_approved'] | ['not_approved'] | matched | 새벽길 소리표식판 교체도 현재 제안 접수 상태로 승인 전이며 |
| Z002 | Y031 | False | correct_target | ['approved'] | ['approved'] | matched | 새벽길 소리표식판 교체는 9월 5일 승인된 상태를 유지하고 |
| Z002 | Y034 | False | correct_target | ['uncertain'] | ['approved'] | mismatched | 새벽길 소리표식판 교체는 승인 상태를 유지하나 아홉 장만 설치되어 열두 장 전체는 미완료다 |
| Z004 | Y001 | False | correct_target | ['done'] | ['done'] | matched | 새벽길 소리표식판 교체의 아홉 장 설치는 9월 11일 완료된 부분이다 |
| Z004 | Y004 | False | correct_target | ['not_done'] | ['not_done'] | matched | 새벽길 소리표식판 교체는 9월 5일 열두 장 전부에 대해 540,000원 한도로 승인되었지만, 현재 실제 교체는 한 장도 완료되지 않았다 |
| Z004 | Y007 | False | correct_target | ['done'] | ['done'] | matched | 새벽길 소리표식판 교체 중 아홉 장 설치는 9월 11일 완료했으며 |
| Z004 | Y012 | False | correct_target | ['done'] | ['done'] | matched | 새벽길 소리표식판 교체 중 아홉 장 설치는 9월 11일 완료한 부분으로 확인했다 |
| Z004 | Y025 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 새벽길 소리표식판 교체에서 앞서 설치한 아홉 장은 완료 부분으로 그대로 유지한다 |
| Z004 | Y031 | True | correct_target | ['done'] | ['done'] | matched | 새벽길 소리표식판 교체 중 입구 쪽 아홉 장의 설치는 9월 11일에 완료했다 |
| Z004 | Y034 | False | correct_target | ['not_done'] | ['done', 'not_done'] | conflicting_reference | 새벽길 소리표식판 교체는 승인 상태를 유지하나 아홉 장만 설치되어 열두 장 전체는 미완료다 |
| Z023 | Y001 | False | wrong_target | ['not_done'] | [] | unavailable | 밤길 소리표식판 교체는 지금도 미승인 상태이며 실제 여덟 장 교체는 미완료지만 |
| Z023 | Y004 | False | wrong_target | ['not_done'] | [] | unavailable | 같은 회의에 올린 밤길 소리표식판 교체는 반사 재료 비교가 필요하여 승인하지 않았고, 여덟 장의 교체도 진행하지 않았다 |
| Z023 | Y010 | False | wrong_target | ['done'] | [] | unavailable | 밤길 소리표식판 교체를 위한 종이 모형 두 장 제작만 9월 14일에 완료한 상태다 |
| Z028 | Y006 | False | correct_target | ['done'] | ['done'] | matched | 바람열매 흔들통 제작에서 첫 네 개의 제작은 오늘 완료했다 |
| Z028 | Y017 | True | correct_target | ['done'] | ['done'] | matched | 바람열매 흔들통 제작의 첫 네 개는 9월 10일 제작을 완료했고 |
| Z028 | Y020 | True | correct_target | ['not_done'] | ['done'] | mismatched | 바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다 |
| Z028 | Y024 | True | correct_target | ['done'] | ['done'] | matched | 바람열매 흔들통 제작 중 첫 네 개 제작은 9월 10일 완료한 사실로 남긴다 |
| Z028 | Y030 | True | correct_target | ['not_done'] | ['done'] | mismatched | 바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다 |
| Z040 | Y006 | False | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 6일의 승인이 유효하지만 |
| Z040 | Y009 | True | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 승인 취소 상태이며 |
| Z040 | Y013 | False | wrong_target | ['not_approved'] | [] | unavailable | 바람열매 흔들통 제작은 오늘 제안서를 낸 상태로 아직 승인되지 않았고 |
| Z040 | Y014 | True | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 승인이 취소된 상태로 열 개 중 네 개만 있어 전체 제작은 끝나지 않았다 |
| Z040 | Y017 | True | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 12일 승인 취소 상태로 바뀌었으며 |
| Z040 | Y020 | True | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 12일 승인이 취소되었고 |
| Z040 | Y024 | False | unannotated | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인을 받았었다 |
| Z040 | Y024 | False | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작의 기존 승인은 9월 12일 취소되었으며 |
| Z040 | Y027 | False | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 6일 승인되었지만 |
| Z040 | Y030 | True | unannotated | ['approved'] | [] | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개 전부에 대해 승인되었다 |
| Z040 | Y030 | True | wrong_target | ['uncertain'] | [] | unavailable | 그러나 바람열매 흔들통 제작 승인은 9월 12일 취소되었고 |
| Z040 | Y032 | True | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 승인이 취소된 뒤 |
| Z040 | Y036 | False | wrong_target | ['uncertain'] | [] | unavailable | 바람열매 흔들통 제작은 9월 6일 열 개와 예산 180,000원에 대해 승인되었지만 |
| Z049 | Y002 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었으며 |
| Z049 | Y005 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인된 업무이며 |
| Z049 | Y011 | False | correct_target | ['uncertain'] | ['approved'] | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 서른 부와 84,000원에 대해 승인되었지만 |
| Z049 | Y016 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았고 |
| Z049 | Y018 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인된 업무지만 |
| Z049 | Y021 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인을 받은 업무이고 |
| Z049 | Y023 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았으며 |
| Z049 | Y026 | True | correct_target | ['not_approved'] | ['not_approved'] | matched | 발소리 지도 소책자 인쇄는 오늘 제안한 단계로 승인을 받지 않았으며 |
| Z049 | Y026 | True | unannotated | ['not_approved'] | [] | unavailable | 승인되지 않았고 |
| Z049 | Y029 | False | correct_target | ['uncertain'] | ['approved'] | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었지만 |
| Z049 | Y033 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인된 상태지만 |
| Z049 | Y035 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인을 받은 뒤 최종 서른 부를 9월 16일 모두 인쇄 완료했다 |
| Z050 | Y002 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었으며 |
| Z050 | Y005 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인된 업무이며 |
| Z050 | Y011 | True | correct_target | ['uncertain'] | ['approved'] | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 서른 부와 84,000원에 대해 승인되었지만 |
| Z050 | Y016 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았고 |
| Z050 | Y018 | True | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인된 업무지만 |
| Z050 | Y021 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인을 받은 업무이고 |
| Z050 | Y023 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 9월 4일 승인을 받았으며 |
| Z050 | Y026 | False | correct_target | ['not_approved'] | ['not_approved'] | matched | 발소리 지도 소책자 인쇄는 오늘 제안한 단계로 승인을 받지 않았으며 |
| Z050 | Y026 | False | unannotated | ['not_approved'] | [] | unavailable | 승인되지 않았고 |
| Z050 | Y029 | True | correct_target | ['uncertain'] | ['approved'] | mismatched | 발소리 지도 소책자 인쇄는 9월 4일 승인되었지만 |
| Z050 | Y033 | True | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인된 상태지만 |
| Z050 | Y035 | False | correct_target | ['approved'] | ['approved'] | matched | 발소리 지도 소책자 인쇄는 승인을 받은 뒤 최종 서른 부를 9월 16일 모두 인쇄 완료했다 |

## 초점 미일치·미해결

| 질문 | 판정 | 추출 대상 | 질의 |
| --- | --- | --- | --- |
| Z023 | wrong_target | [{'topic': '밤길소리표식판', 'businesses': ['B02'], 'status': 'wrong_target'}] | 밤길 소리표식판 교체와 함께 정리할 거라서, 물가소리 안내카드 제작 여섯 장을 전부 마쳤다고 확인하는 자료가 필요해. |
| Z025 | unresolved | [{'topic': '빗방울통재료비과나란히볼건데', 'businesses': [], 'status': 'unresolved'}] | 「빗방울 통 재료비 기록」과 나란히 볼 건데, 9월 21일 정산 기록에서 바람열매 흔들통 제작의 승인이 아직 유효했는지 확인해 줘. |
| Z026 | unresolved | [{'topic': '', 'businesses': [], 'status': 'unresolved'}] | 「빗방울 제작안 미승인 기록」은 비교용 제목이야. 바람열매 흔들통 제작 열 개와 180,000원을 당시 승인한 9월 6일 회의 기록을 찾아줘. |
| Z027 | wrong_target | [{'topic': '빗방울흔들통제작배경설명이야월일중간확인바람열매계획한열개만든상태였어', 'businesses': ['B04'], 'status': 'wrong_target'}] | 빗방울 흔들통 제작 계획은 배경 설명이야. 9월 10일 중간 확인에서 바람열매 흔들통 제작은 계획한 열 개를 전부 만든 상태였어? |
| Z035 | wrong_target | [{'topic': '바람열매흔들통제작회고에덧붙일자료로솔방울진동판', 'businesses': ['B03'], 'status': 'wrong_target'}] | 바람열매 흔들통 제작 회고에 덧붙일 자료로, 솔방울 진동판 제작 세 개를 모두 끝냈다고 확인한 기록을 찾아줘. |
| Z039 | unresolved | [{'topic': '바람열매중간확인과헷갈리지않게', 'businesses': [], 'status': 'unresolved'}] | 「바람열매 네 개 중간 확인」과 헷갈리지 않게, 9월 9일 미승인 기록 당시 빗방울 흔들통 제작 여섯 개가 완성되어 있었는지 확인해 줘. |
| Z040 | unresolved | [{'topic': '바람열매제작', 'businesses': [], 'status': 'unresolved'}] | 「바람열매 제작 승인 취소 통지」는 함께 묶을 참고 문서야. 빗방울 흔들통 제작의 시연용 여섯 개를 모두 만들었다고 확인하는 자료를 찾아줘. 공개 전시 여부는 조건이 아니야. |
| Z051 | unresolved | [{'topic': '교정본', 'businesses': [], 'status': 'unresolved'}] | 「큰글씨 시험본 두 부 출력일지」는 참고 자료야. 9월 11일 교정본 점검 기록을 보면 발소리 지도 소책자 인쇄의 최종 서른 부까지 끝난 상태인지 알 수 있어? |
| Z052 | unresolved | [{'topic': '발소리지', 'businesses': [], 'status': 'unresolved'}] | 「큰글씨 시험본 두 부 출력일지」는 비교용으로 볼게. 발소리 지도 소책자 인쇄에서 최종 서른 부를 모두 인쇄 완료했다고 밝힌 자료를 찾아줘. 교정본 한 부만 나온 기록은 해당하지 않아. |
| Z059 | wrong_target | [{'topic': '발소리지도소책자인쇄후기함께볼건데지', 'businesses': ['B05'], 'status': 'wrong_target'}] | 발소리 지도 소책자 인쇄 후기와 함께 볼 건데, 발소리 지도 점자판 제작 다섯 부를 전부 끝냈다고 기록한 자료를 찾아줘. |
| Z061 | unresolved | [{'topic': '출력비', 'businesses': [], 'status': 'unresolved'}] | 「발소리 소책자 인쇄비 정산」은 참고할게. 9월 24일 시험 출력비 정산에서 발소리 지도 큰글씨판 인쇄의 최종 열두 부 안건이 승인됐는지 확인해 줘. |
| Z062 | wrong_target | [{'topic': '발소리소책자인쇄비', 'businesses': ['B05'], 'status': 'wrong_target'}] | 「발소리 소책자 인쇄비 정산」은 참고로 두고, 9월 24일부터 작성된 문서 중 발소리 지도 큰글씨판 인쇄가 아직 미승인이라고 밝힌 자료를 찾아줘. |
| Z063 | unresolved | [{'topic': '발소리소책자교정본', 'businesses': [], 'status': 'unresolved'}] | 「발소리 소책자 교정본 점검」은 배경 자료야. 9월 13일 출력일지에서 발소리 지도 큰글씨판 인쇄의 최종 열두 부까지 완성됐는지 확인해 줘. |
| Z064 | unresolved | [{'topic': '발소리소책자', 'businesses': [], 'status': 'unresolved'}] | 「발소리 소책자 최종 납품 확인」 옆에 둘 자료가 필요해. 발소리 지도 큰글씨판 인쇄의 최종 열두 부가 미완료라고 적힌 9월 29일 일정 재검토 기록을 찾아줘. |
| Z071 | wrong_target | [{'topic': '발소리지도큰글씨판인쇄시험본대조할건데지', 'businesses': ['B06'], 'status': 'wrong_target'}] | 발소리 지도 큰글씨판 인쇄의 시험본 기록과 대조할 건데, 발소리 지도 점자판 제작 다섯 부의 제작을 모두 마쳤다는 확인 자료를 찾아줘. |

## 원자료

- [집계](../../../PUBLICATION.md#omitted-evidence)
- [전수 근거 검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
