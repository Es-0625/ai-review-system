# dev 저장 결과의 질문·근거·상태 방향 진단

서비스 호출·점수 재계산 0회. 업무 대상과 상태 방향은 각각의 주석 대조이며 사건 시점·수량·완전한 의미 이해를 보증하지 않는다.

질문 성격 24/30; 초점 {'matched': 30, 'unresolved': 7}.
인용의 업무 판정 {'correct_target': 88, 'wrong_target': 0, 'mixed_targets': 0, 'unannotated': 0, 'not_in_source': 0, 'malformed': 0}; 선언 상태 대조 {'matched': 75, 'mismatched': 13, 'attribute_mismatch': 0, 'conflicting_reference': 0, 'unavailable': 0, 'missing': 0, 'invalid': 0}.
상태 불일치의 세부 원인 {'mixed_definite_and_uncertain': 4, 'uncertain_against_reference': 9}. 반대 상태 확정과 불확실 관찰을 구분한다.
정답 참조 31질의, 같은 업무 근거 12, 근거 미사용 19, 상태 일치 있음 10, 상태 불일치 있음 3.

## 모든 사용 근거

| 질문 | 문서 | 정답 문서 | 업무 판정 | 선언 상태 | 참조 상태 | 상태 판정 | 인용 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X001 | W004 | True | correct_target | ['approved'] | ['approved'] | matched | 동관 냉장창고 온도경보 교체는 9월 4일 시설책임자가 승인했다 |
| X001 | W027 | True | correct_target | ['approved'] | ['approved'] | matched | 냉장창고 온도경보 교체의 근거 결재는 9월 4일 승인된 네 대 교체 건이다 |
| X001 | W031 | True | correct_target | ['approved'] | ['approved'] | matched | 냉장창고 온도경보 교체에는 9월 4일 승인된 네 대와 1,200,000원의 범위가 그대로 적용된다 |
| X001 | W034 | True | correct_target | ['approved'] | ['approved'] | matched | 냉장창고 온도경보 교체는 전날인 9월 4일 별도 승인됐다 |
| X003 | W006 | True | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다 |
| X003 | W009 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 아직 설치하지 않았으므로 조명 교체와 함께 완료 처리할 수 없다 |
| X003 | W021 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 두 개 모두 설치 전이어서 미완료다 |
| X003 | W030 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 두 개 모두 미설치 상태로 남아 미완료다 |
| X004 | W006 | True | correct_target | ['done', 'uncertain'] | ['done'] | mismatched | 동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다 |
| X005 | W006 | True | correct_target | ['done', 'uncertain'] | ['done'] | mismatched | 동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다 |
| X011 | W006 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다 |
| X011 | W009 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 아직 설치하지 않았으므로 조명 교체와 함께 완료 처리할 수 없다 |
| X011 | W021 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 두 개 모두 설치 전이어서 미완료다 |
| X011 | W030 | False | correct_target | ['not_done'] | ['not_done'] | matched | 비상통로 유도등 보강은 두 개 모두 미설치 상태로 남아 미완료다 |
| X015 | W006 | False | correct_target | ['not_done'] | ['not_done'] | matched | 동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다 |
| X015 | W009 | False | correct_target | ['done'] | ['done'] | matched | 출하대 조명 교체는 9월 25일 전량 완료한 상태이며 |
| X015 | W015 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 여섯 등 모두 기존 제품을 쓰고 있어 아직 미완료다 |
| X015 | W027 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다 |
| X015 | W030 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 동관 출하대 조명 교체는 여섯 등 전부를 9월 25일 인수한 완료 상태다 |
| X015 | W031 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 9월 9일 현재 설치를 시작하지 않아 미완료다 |
| X015 | W034 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 승인을 받았으나 아직 한 등도 교체하지 않아 미완료다 |
| X016 | W006 | False | correct_target | ['not_done'] | ['not_done'] | matched | 동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다 |
| X016 | W009 | False | correct_target | ['done'] | ['done'] | matched | 출하대 조명 교체는 9월 25일 전량 완료한 상태이며 |
| X016 | W015 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 여섯 등 모두 기존 제품을 쓰고 있어 아직 미완료다 |
| X016 | W027 | True | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다 |
| X016 | W030 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 동관 출하대 조명 교체는 여섯 등 전부를 9월 25일 인수한 완료 상태다 |
| X016 | W031 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 9월 9일 현재 설치를 시작하지 않아 미완료다 |
| X016 | W034 | False | correct_target | ['not_done'] | ['not_done'] | matched | 출하대 조명 교체는 승인을 받았으나 아직 한 등도 교체하지 않아 미완료다 |
| X019 | W002 | False | correct_target | ['approved'] | ['approved'] | matched | 출하대 조명 교체는 9월 5일 승인한 여섯 등과 1,800,000원의 범위 안에서 진행한다 |
| X019 | W004 | False | correct_target | ['uncertain'] | ['not_approved'] | mismatched | 동관 출하대 조명 교체는 9월 4일 현재 승인 대기 상태다 |
| X019 | W009 | False | correct_target | ['approved'] | ['approved'] | matched | 출하대 조명 교체의 집행 근거는 9월 5일 승인한 여섯 등 교체 건이다 |
| X019 | W031 | False | correct_target | ['approved'] | ['approved'] | matched | 출하대 조명 교체는 9월 5일 여섯 등 범위로 승인됐다 |
| X019 | W034 | True | correct_target | ['approved'] | ['approved'] | matched | 동관 출하대 조명 교체는 9월 5일 여섯 등 전체 범위로 승인됐다 |
| X019 | W034 | True | correct_target | ['approved'] | ['approved'] | matched | 출하대 조명 교체는 승인을 받았으나 |
| X038 | W007 | False | correct_target | ['approved'] | ['approved'] | matched | 북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다 |
| X038 | W007 | False | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체는 승인을 받았지만 |
| X038 | W018 | False | correct_target | ['approved'] | ['approved'] | matched | 북문 방문안내판 교체는 9월 10일 다섯 장 범위로 승인됐다 |
| X038 | W024 | False | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체는 9월 10일 승인한 다섯 장과 1,500,000원의 범위로 진행한다 |
| X038 | W032 | False | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체의 집행 근거는 9월 10일 승인한 다섯 장 교체 건이다 |
| X039 | W005 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 북문 방문안내판 교체는 다섯 장을 10월 1일 인수한 완료 상태로 유지한다 |
| X039 | W007 | False | correct_target | ['not_done'] | ['not_done'] | matched | 방문안내판 교체는 승인을 받았지만 아직 부착 전이라 전체 미완료다 |
| X039 | W014 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다 |
| X039 | W032 | False | correct_target | ['done'] | ['done'] | matched | 북문 방문안내판 교체는 10월 1일 다섯 장 전량을 완료한 건으로 비용대장에 연결한다 |
| X039 | W036 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 아직 한 장도 교체하지 않아 미완료다 |
| X040 | W005 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 북문 방문안내판 교체는 다섯 장을 10월 1일 인수한 완료 상태로 유지한다 |
| X040 | W007 | False | correct_target | ['not_done'] | ['not_done'] | matched | 방문안내판 교체는 승인을 받았지만 아직 부착 전이라 전체 미완료다 |
| X040 | W014 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다 |
| X040 | W032 | False | correct_target | ['done'] | ['done'] | matched | 북문 방문안내판 교체는 10월 1일 다섯 장 전량을 완료한 건으로 비용대장에 연결한다 |
| X040 | W036 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 아직 한 장도 교체하지 않아 미완료다 |
| X043 | W007 | True | correct_target | ['approved'] | ['approved'] | matched | 북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다 |
| X043 | W007 | True | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체는 승인을 받았지만 |
| X043 | W018 | False | correct_target | ['approved'] | ['approved'] | matched | 북문 방문안내판 교체는 9월 10일 다섯 장 범위로 승인됐다 |
| X043 | W024 | False | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체는 9월 10일 승인한 다섯 장과 1,500,000원의 범위로 진행한다 |
| X043 | W032 | False | correct_target | ['approved'] | ['approved'] | matched | 방문안내판 교체의 집행 근거는 9월 10일 승인한 다섯 장 교체 건이다 |
| X044 | W005 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 북문 방문안내판 교체는 다섯 장을 10월 1일 인수한 완료 상태로 유지한다 |
| X044 | W007 | False | correct_target | ['not_done'] | ['not_done'] | matched | 방문안내판 교체는 승인을 받았지만 아직 부착 전이라 전체 미완료다 |
| X044 | W014 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다 |
| X044 | W032 | False | correct_target | ['done'] | ['done'] | matched | 북문 방문안내판 교체는 10월 1일 다섯 장 전량을 완료한 건으로 비용대장에 연결한다 |
| X044 | W036 | False | correct_target | ['not_done'] | ['not_done'] | matched | 북문 방문안내판 교체는 아직 한 장도 교체하지 않아 미완료다 |
| X051 | W017 | True | correct_target | ['not_done'] | ['not_done'] | matched | 공용복도 음성안내기 설치는 장비를 들이지 않은 상태라 미완료다 |
| X051 | W019 | False | correct_target | ['not_done'] | ['not_done'] | matched | 공용복도 음성안내기 설치는 10월 19일에도 장비 반입 전으로 미완료다 |
| X051 | W022 | False | correct_target | ['not_done'] | ['not_done'] | matched | 공용복도 음성안내기 설치는 제안한 한 대가 모두 미설치 상태여서 미완료다 |
| X051 | W033 | False | correct_target | ['not_done'] | ['not_done'] | matched | 공용복도 음성안내기 설치는 한 대도 설치하지 않아 미완료다 |
| X053 | W010 | True | correct_target | ['done'] | ['done'] | matched | 서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을 마쳐 전체 완료됐다 |
| X062 | W001 | False | correct_target | ['uncertain'] | ['not_approved'] | mismatched | 서관 교육실 무선망 확장은 9월 16일 현재 승인 대기 상태다 |
| X062 | W008 | True | correct_target | ['not_approved'] | ['not_approved'] | matched | 서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다 |
| X062 | W013 | False | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장은 9월 17일 승인한 네 대와 2,400,000원의 범위로 진행한다 |
| X062 | W019 | False | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장의 집행 근거는 9월 17일 승인한 접속기 네 대 범위다 |
| X062 | W026 | False | correct_target | ['approved'] | ['approved'] | matched | 서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로 승인됐다 |
| X062 | W026 | False | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장은 승인을 받았으나 |
| X062 | W035 | False | correct_target | ['approved'] | ['approved'] | matched | 서관 교육실 무선망 확장은 9월 17일 접속기 네 대 범위로 승인됐다 |
| X063 | W008 | False | correct_target | ['not_done'] | ['not_done'] | matched | 교육실 무선망 확장은 새 접속기를 한 대도 설치하지 않아 미완료다 |
| X063 | W017 | False | correct_target | ['not_done'] | ['not_done'] | matched | 서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체 미완료다 |
| X063 | W019 | False | correct_target | ['done', 'uncertain'] | ['done'] | mismatched | 서관 교육실 무선망 확장은 10월 15일 네 대의 설치와 시험을 끝낸 완료 건이다 |
| X063 | W022 | False | correct_target | ['uncertain'] | ['done'] | mismatched | 서관 교육실 무선망 확장은 접속기 네 대를 10월 15일 인수한 완료 상태로 유지한다 |
| X063 | W026 | False | correct_target | ['not_done'] | ['not_done'] | matched | 교육실 무선망 확장은 승인을 받았으나 아직 설치 전으로 전체 미완료다 |
| X063 | W028 | False | correct_target | ['not_done'] | ['not_done'] | matched | 서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다 |
| X063 | W033 | False | correct_target | ['done'] | ['done'] | matched | 서관 교육실 무선망 확장은 10월 15일 접속기 네 대의 설치와 이동 접속 시험을 모두 마쳐 전체 완료됐다 |
| X063 | W035 | False | correct_target | ['not_done'] | ['not_done'] | matched | 교육실 무선망 확장은 9월 22일 현재 접속기를 설치하지 않아 미완료다 |
| X065 | W019 | True | correct_target | ['done', 'uncertain'] | ['done'] | mismatched | 서관 교육실 무선망 확장은 10월 15일 네 대의 설치와 시험을 끝낸 완료 건이다 |
| X065 | W033 | True | correct_target | ['done'] | ['done'] | matched | 서관 교육실 무선망 확장은 10월 15일 접속기 네 대의 설치와 이동 접속 시험을 모두 마쳐 전체 완료됐다 |
| X068 | W001 | False | correct_target | ['uncertain'] | ['not_approved'] | mismatched | 서관 교육실 무선망 확장은 9월 16일 현재 승인 대기 상태다 |
| X068 | W008 | False | correct_target | ['not_approved'] | ['not_approved'] | matched | 서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다 |
| X068 | W013 | False | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장은 9월 17일 승인한 네 대와 2,400,000원의 범위로 진행한다 |
| X068 | W019 | False | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장의 집행 근거는 9월 17일 승인한 접속기 네 대 범위다 |
| X068 | W026 | True | correct_target | ['approved'] | ['approved'] | matched | 서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로 승인됐다 |
| X068 | W026 | True | correct_target | ['approved'] | ['approved'] | matched | 교육실 무선망 확장은 승인을 받았으나 |
| X068 | W035 | False | correct_target | ['approved'] | ['approved'] | matched | 서관 교육실 무선망 확장은 9월 17일 접속기 네 대 범위로 승인됐다 |

## 초점 미일치·미해결

| 질문 | 판정 | 추출 대상 | 질의 |
| --- | --- | --- | --- |
| X002 | unresolved | [{'topic': '정식', 'businesses': [], 'status': 'unresolved'}] | 정식 승인을 받은 냉장창고 온도경보 교체 건의 계약 수량은 몇 대인가요? 출하대 전등 수량과 구분해서 알려 주세요. |
| X026 | unresolved | [{'topic': '', 'businesses': [], 'status': 'unresolved'}] | 승인을 얻은 직원쉼터 환기 개선의 전체 팬 수량을 알려 주세요. 방문안내판 다섯 장과 숫자가 섞여서요. |
| X028 | unresolved | [{'topic': '안내판있던시기자료중풍량', 'businesses': [], 'status': 'unresolved'}] | 안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘. |
| X050 | unresolved | [{'topic': '', 'businesses': [], 'status': 'unresolved'}] | 교육실과 연락 창구를 같게 두기로 한 기록에서, 승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요. |
| X052 | unresolved | [{'topic': '교육실접속기설치돼있던동안에도두방설치연결', 'businesses': [], 'status': 'unresolved'}] | 교육실 접속기가 두 대만 설치돼 있던 동안에도 두 방의 설치와 연결 시험을 끝낸 회의실 화상장비 설치 자료를 찾아 주세요. |
| X059 | unresolved | [{'topic': '공용복', 'businesses': [], 'status': 'unresolved'}] | 회의실 두 세트의 인수와 별개로, 공용복도 음성안내기 설치를 한 대 모두 완료한 현장 확인 기록을 찾아 주세요. |
| X064 | unresolved | [{'topic': '자료대조노트', 'businesses': [], 'status': 'unresolved'}] | 10월 5일 자료 대조 노트에서, 미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘. 그 노트의 회의실 두 세트는 이미 설치와 시험을 끝낸 건이야. |

## 원자료

- [집계](../../../PUBLICATION.md#omitted-evidence)
- [전수 근거 검사](../../../PUBLICATION.md#omitted-evidence)
- [후보 설명](../../../PUBLICATION.md#omitted-evidence)
