# dev 전수 결과 — dev-02

저장된 원응답의 첫 허용 정답 순위. 검색 재실행·정답 수정 없음. 무정답은 별도 판정한다.

| ID | 유형 | 질의 | 정답 | 본문 | 기존 | 개선 | 첫 결과 변화 |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| X001 | status_version | 냉장창고 온도경보 교체에는 따로 승인이 났나요? 났다면 날짜도 알려 주세요. 출하대 조명은 9월 5일 결재가 났다고 들었어요. | W004,W027,W031,W034 | 1 | 1 | 1 | 동일 |
| X002 | status_version | 정식 승인을 받은 냉장창고 온도경보 교체 건의 계약 수량은 몇 대인가요? 출하대 전등 수량과 구분해서 알려 주세요. | W004,W027,W031 | 1 | 1 | 1 | 동일 |
| X003 | status_version | 냉장창고 온도경보 교체가 끝난 뒤의 9월 23일 아침 순회 기록을 봐 주세요. 비상통로 유도등 보강까지 설치를 마친 건가요? | W006 | 1 | 1 | 1 | 동일 |
| X004 | status_version | 출하대 조명이 두 등만 바뀐 단계였을 때, 이미 네 대 전체 시험을 끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요. | W006,W012,W027 | 1 | 1 | 1 | 동일 |
| X005 | temporal | 냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요? 문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요. | W006,W012,W027 | 1 | 1 | 2 | 악화 |
| X006 | temporal | 9월 9일 현장 대조 수첩에서 냉장창고 온도경보 교체의 남은 장비까지 마칠 목표일을 언제로 잡았나요? | W031 | 1 | 1 | 1 | 동일 |
| X007 | direct_fact | 냉장창고 온도경보 교체를 처음 제안할 때, 경보 전달을 확인하려던 온도 조건 두 가지는 무엇이었나요? | W023 | 2 | 1 | 2 | 악화 |
| X008 | direct_fact | 9월 9일 냉장창고 온도경보 교체에서 남쪽 두 대를 남겨 둔 현장 사정은 뭐였나요? | W031 | 1 | 1 | 1 | 동일 |
| X009 | terse_ambiguous | 온도경보 금액? | W004,W009,W012,W023,W027,W031 | 1 | 1 | 2 | 악화 |
| X010 | token_variant | 동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘. | W004,W009,W012,W023,W027,W031 | 2 | 2 | 1 | 개선 |
| X011 | unanswerable | 냉장창고 네 대의 시험을 마친 일과 별도로, 비상통로 유도등 두 개의 보강을 모두 완료한 인수 기록을 찾아 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X012 | unanswerable | 동관 냉장창고 제상히터 교체의 부가세 포함 계약 금액이 얼마인지 알려 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X013 | status_version | 9월 4일 냉장창고 교체를 허가한 날, 출하대 조명 교체도 결재가 끝난 상태였나요? | W004 | 2 | 3 | 2 | 동일 |
| X014 | status_version | 아직 결재 전이던 9월 3일의 출하대 조명 교체 제안을 찾아서 견적 금액을 알려 줘. | W015 | 2 | 1 | 1 | 동일 |
| X015 | status_version | “냉장창고 네 대 시험 완료”라고 적은 9월 14일 입력 기록에서, 출하대 조명 교체도 전량 끝났는지 확인해 줄래요? | W012 | 2 | 1 | 1 | 동일 |
| X016 | status_version | 9월 16일 비용대장에서 미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요. 냉장창고 교체는 이미 끝났다고 적힌 자료예요. | W027 | 4 | 5 | 1 | 개선 |
| X017 | temporal | 출하대 조명 교체의 실제 인수일은 언제예요? 처음 제시한 9월 20일과 전산에 옮긴 날짜가 같이 보여서 헷갈립니다. | W009,W021,W030 | 3 | 3 | 6 | 동일 |
| X018 | temporal | 9월 11일 작업수첩을 기준으로 출하대 조명 교체의 전량 마감 예정일이 어느 날짜에서 어느 날짜로 바뀌었나요? | W002 | 1 | 1 | 1 | 동일 |
| X019 | direct_fact | 출하대 조명 교체가 승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요? | W034 | 2 | 1 | 1 | 동일 |
| X020 | direct_fact | 출하대 조명 교체에서 9월 11일 먼저 손댄 두 등은 어느 쪽에 있었나요? | W002 | 1 | 1 | 1 | 동일 |
| X021 | terse_ambiguous | 출하대 조명 금액 좀. | W002,W009,W015,W021,W034 | 1 | 1 | 3 | 악화 |
| X022 | token_variant | 동관 출하대/조명교체 건, 계약 수량이랑 부가세 포함 총금액이 궁금해요. | W002,W009,W015,W021,W034 | 4 | 4 | 3 | 동일 |
| X023 | unanswerable | 출하대 전등은 다 바꿨다니, 비상통로 유도등 보강도 끝낸 자료에서 두 개를 실제 인수한 날짜를 찾아 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X024 | unanswerable | 동관 출하대 차양 설치는 계약 면적이 몇 제곱미터인지 자료에서 확인해 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X025 | status_version | 안내판 자료도 같이 검토하던 9월 8일에 직원쉼터 환기 개선은 허가를 받은 상태였나요? | W007,W018,W025,W029 | 1 | 1 | 1 | 동일 |
| X026 | status_version | 승인을 얻은 직원쉼터 환기 개선의 전체 팬 수량을 알려 주세요. 방문안내판 다섯 장과 숫자가 섞여서요. | W007,W018,W025,W029 | 1 | 1 | 1 | 동일 |
| X027 | status_version | 9월 29일 오후 순회 이야기에서 출입문 자동폐쇄기 교체는 두 개 모두 끝났는지 궁금해요. 직원쉼터 환기는 18일에 마쳤다던데요. | W014 | 1 | 1 | 1 | 동일 |
| X028 | status_version | 안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘. | W003,W014,W025 | 1 | 2 | 1 | 개선 |
| X029 | temporal | 직원쉼터 환기 개선의 실제 완료일을 알려 주세요. 수첩에 옮긴 날이나 비용 자료를 모은 날과 구분해서요. | W003,W014,W025 | 1 | 1 | 1 | 동일 |
| X030 | temporal | 9월 7일 아침 의견을 모은 수첩에서는 직원쉼터 환기 개선의 세 위치 시험을 언제까지 마치자고 제안했나요? | W011 | 1 | 1 | 1 | 동일 |
| X031 | direct_fact | 직원쉼터 환기 개선을 승인한 9월 8일에, 사진과 측정표의 위치 이름은 어떤 세 가지로 통일하기로 했나요? | W029 | 1 | 1 | 1 | 동일 |
| X032 | direct_fact | 직원쉼터 환기 개선의 9월 12일 작업에서 중앙 자리와 안쪽 자리를 다루지 못한 이유는 무엇인가요? | W018 | 1 | 1 | 1 | 동일 |
| X033 | terse_ambiguous | 쉼터 팬 값? | W003,W011,W018,W025,W029 | 1 | 1 | 1 | 동일 |
| X034 | token_variant | 북문 직원 쉼터—환기개선. 팬 계약 수량과 부가세 포함 견적 총액을 같이 알려 주세요. | W003,W011,W018,W025,W029 | 1 | 1 | 1 | 동일 |
| X035 | unanswerable | 직원쉼터 팬 작업을 끝낸 기록 옆에서, 출입문 자동폐쇄기 두 개의 교체까지 완료한 현장 인수 자료를 찾아 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X036 | unanswerable | 북문 직원쉼터 정수기 교체는 공급업체를 어디로 정했나요? | 없음 | — | — | — | 무정답 오탐 |
| X037 | status_version | 북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판 교체에 대한 시설책임자의 동의가 이미 있었나요? | W029,W036 | 2 | 3 | 1 | 개선 |
| X038 | status_version | 9월 8일 기준으로 미승인인 방문안내판 교체 제안의 금액을 확인할 수 있는 자료를 찾아 주세요. 쉼터 팬 견적과는 별도로요. | W036 | 9 | 6 | 3 | 동일 |
| X039 | status_version | 직원쉼터 환기는 9월 18일 시험까지 마쳤다고 하네요. 다음 날 옮겨 적은 기록에서 방문안내판 교체도 다섯 장을 모두 끝냈는지 봐 주세요. | W003 | 8 | 8 | 2 | 동일 |
| X040 | status_version | “쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서, 아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요. | W025 | 3 | 5 | 4 | 동일 |
| X041 | temporal | 방문안내판 교체의 다섯 장을 실제로 인수한 날짜가 언제인가요? 10월 2일 기록과 나중 비용수첩의 날짜가 다르네요. | W005,W016,W032 | 1 | 1 | 1 | 동일 |
| X042 | temporal | 9월 17일 현장 위치 메모에서 방문안내판 교체의 전량 마감 목표는 언제로 유지됐나요? | W024 | 1 | 1 | 1 | 동일 |
| X043 | direct_fact | 방문안내판 교체의 9월 10일 승인 때 현장에서 무엇과 무엇을 대조하라는 조건을 붙였나요? | W007 | 1 | 1 | 1 | 동일 |
| X044 | direct_fact | 방문안내판 교체를 마치고 다음 날 남긴 운영 기록에서는, 이용 의견을 받을 때 방문자의 어떤 행동을 적어 달라고 했나요? | W016 | 1 | 2 | 2 | 동일 |
| X045 | terse_ambiguous | 안내판 견적 얼마? | W007,W016,W024,W025,W032,W036 | 3 | 3 | 3 | 동일 |
| X046 | token_variant | 북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요. | W007,W016,W024,W025,W032,W036 | 1 | 1 | 3 | 악화 |
| X047 | unanswerable | 안내판 인수가 끝난 뒤 출입문 자동폐쇄기 교체도 완료된 건만 골라서, 실제로 바꾼 두 개의 비용 정산 근거를 찾아 줘. | 없음 | — | — | — | 무정답 오탐 |
| X048 | unanswerable | 북문 대기구역 자동발권기 설치는 어느 회사 장비를 쓰기로 했나요? | 없음 | — | — | — | 무정답 오탐 |
| X049 | status_version | 교육실 무선망은 9월 17일 허가를 받았다고 하는데, 회의실 화상장비 설치는 그보다 앞서 승인을 받았나요? 받았다면 언제였죠? | W001,W026,W028,W035 | 1 | 1 | 1 | 동일 |
| X050 | status_version | 교육실과 연락 창구를 같게 두기로 한 기록에서, 승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요. | W026 | 4 | 6 | 1 | 개선 |
| X051 | status_version | 10월 12일 예약 점검 이야기로 돌아가서요. 회의실 화상장비 두 세트는 인수를 마쳤다는데, 공용복도 음성안내기 설치도 끝난 상태였나요? | W017 | 1 | 1 | 1 | 동일 |
| X052 | status_version | 교육실 접속기가 두 대만 설치돼 있던 동안에도 두 방의 설치와 연결 시험을 끝낸 회의실 화상장비 설치 자료를 찾아 주세요. | W010,W017,W028 | 1 | 1 | 1 | 동일 |
| X053 | temporal | 회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요. | W010,W017,W028 | 3 | 3 | 1 | 개선 |
| X054 | temporal | 9월 14일 이용 의견을 모으던 단계에서 회의실 화상장비 설치의 양방향 연결 시험 마감은 언제로 제안됐나요? | W020 | 1 | 1 | 1 | 동일 |
| X055 | direct_fact | 회의실 화상장비 설치 제안에서 방마다 한 세트를 이루는 구성품 세 가지는 무엇인가요? | W020 | 3 | 3 | 4 | 동일 |
| X056 | direct_fact | 9월 22일 회의실 화상장비 설치에서 먼저 설치와 시험을 한 곳은 큰 방인가요, 작은 방인가요? | W035 | 1 | 1 | 1 | 동일 |
| X057 | terse_ambiguous | 화상장비 비용? | W001,W010,W020,W028,W035 | 1 | 1 | 1 | 동일 |
| X058 | token_variant | 서관 회의실 화상 장비설치 계약은 단위와 수량이 어떻게 적혀 있나요? | W001,W010,W013,W017,W020,W026,W028,W035 | 1 | 1 | 1 | 동일 |
| X059 | unanswerable | 회의실 두 세트의 인수와 별개로, 공용복도 음성안내기 설치를 한 대 모두 완료한 현장 확인 기록을 찾아 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X060 | unanswerable | 서관 회의실 전동스크린 설치 계약에는 스크린이 몇 개 들어 있나요? | 없음 | — | — | — | 무정답 오탐 |
| X061 | status_version | 회의실 장비 설치는 결재가 났다는데, 같은 9월 16일에 교육실 무선망 확장도 허가를 받았는지 알고 싶어요. | W001 | 4 | 4 | 3 | 동일 |
| X062 | status_version | 교육실 무선망 확장이 아직 승인 전이던 9월 15일 제안 자료를 찾아서, 접속기 수량을 확인해 주세요. | W008 | 1 | 1 | 1 | 동일 |
| X063 | status_version | 10월 1일에 옮겨 적은 기록을 보면 회의실 화상장비는 두 세트 모두 시험을 마쳤죠. 거기서 교육실 무선망 확장도 네 대 전부 끝났다고 확인되나요? | W010 | 2 | 1 | 1 | 동일 |
| X064 | status_version | 10월 5일 자료 대조 노트에서, 미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘. 그 노트의 회의실 두 세트는 이미 설치와 시험을 끝낸 건이야. | W028 | 1 | 2 | 1 | 개선 |
| X065 | temporal | 교육실 무선망 확장은 실제로 언제 네 대 설치와 시험을 마쳤나요? 전사일이나 나중 좌석 의견을 받은 날을 답하지 말아 주세요. | W019,W022,W033 | 4 | 4 | 2 | 동일 |
| X066 | temporal | 교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속 시험의 마감 일정은 언제였나요? | W008 | 1 | 2 | 1 | 개선 |
| X067 | direct_fact | 교육실 무선망 확장 시험에서 실제 수강생 자료 대신 무엇을 사용하기로 했나요? | W008 | 1 | 1 | 1 | 동일 |
| X068 | direct_fact | 교육실 무선망 확장의 9월 17일 승인 조건에서, 접속 시험은 어느 좌석들 사이를 이동하며 하도록 했나요? | W026 | 1 | 1 | 1 | 동일 |
| X069 | terse_ambiguous | 교육실 접속기 견적? | W008,W013,W019,W026,W028,W033 | 1 | 1 | 2 | 악화 |
| X070 | token_variant | 서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘. | W008,W013,W019,W026,W028,W033 | 2 | 1 | 2 | 악화 |
| X071 | unanswerable | 교육실 무선망 인수 뒤 공용복도 음성안내기 설치도 완료된 자료에서, 복도 장치를 실제 인수한 날짜를 알려 주세요. | 없음 | — | — | — | 무정답 오탐 |
| X072 | unanswerable | 서관 교육실 출석단말 설치를 맡은 업체와 계약 금액을 알려 주세요. | 없음 | — | — | — | 무정답 오탐 |

## 변화 항목과 개발 회귀의 근거

아래 상태·대상 판단은 규칙의 출력이다. 정답 확률이나 의미 정확성 보증이 아니다.

### X003 동일 — 냉장창고 온도경보 교체가 끝난 뒤의 9월 23일 아침 순회 기록을 봐 주세요. 비상통로 유도등 보강까지 설치를 마친 건가요?

정답 ['W006']; 순위 {'body': 1, 'metadata': 1, 'improved': 1}.

```json
{
  "W006": {
    "score": 6.473684210526316,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "23일",
      "9월",
      "기록을",
      "냉장창고",
      "비상통로",
      "설치를",
      "아침",
      "온도경보",
      "유도등"
    ],
    "field_matches": {
      "body": [
        "23일",
        "9월",
        "기록을",
        "냉장창고",
        "비상통로",
        "설치를",
        "아침",
        "온도경보",
        "유도등"
      ],
      "title": [
        "냉장창고",
        "유도등"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "비상통로",
        "온도경보",
        "유도등"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "비상통로 유도등 보강까지 설치를 마친 건가요?",
      "background_texts": [
        "냉장창고 온도경보 교체가 끝난 뒤의 9월 23일 아침 순회 기록을 봐 주세요."
      ],
      "question_expression": "마친 건가요",
      "action": null,
      "target_terms": [
        "비상통로",
        "유도등",
        "보강"
      ],
      "target_expression": "비상통로 유도등 보강까지",
      "action_expression": null,
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            23
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            23
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 23일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            13
          ],
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            23
          ],
          "clause": "동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            22
          ],
          "clause": "9월 22일에는 통로 모서리를 밝히자는 별도 제안이 접수됐다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다",
          "scope": {
            "target_terms": [
              "비상통로",
              "유도등",
              "보강"
            ],
            "explicit_terms": [
              "비상통로",
              "유도등",
              "보강",
              "자재",
              "발주",
              "설치",
              "시작하지",
              "않아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "비상통로",
              "유도등",
              "보강"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "네 대 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "비상통로",
              "유도등",
              "보강"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "네 대 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done"
        },
        {
          "clause": "동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "비상통로",
              "유도등",
              "보강"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X004 동일 — 출하대 조명이 두 등만 바뀐 단계였을 때, 이미 네 대 전체 시험을 끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요.

정답 ['W006', 'W012', 'W027']; 순위 {'body': 1, 'metadata': 1, 'improved': 1}.

```json
{
  "W006": {
    "score": 9.45,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "끝낸",
      "냉장창고",
      "네",
      "대",
      "두",
      "시험을",
      "온도경보",
      "전체",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "끝낸",
        "냉장창고",
        "네",
        "대",
        "두",
        "시험을",
        "온도경보",
        "전체",
        "출하대"
      ],
      "title": [
        "냉장창고"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "온도경보",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "이미 네 대 전체 시험을 끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요.",
      "background_texts": [
        "출하대 조명이 두 등만 바뀐 단계였을 때,"
      ],
      "question_expression": "끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "끝낸",
          "state_kind": "done",
          "state": "done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "비상통로",
              "유도등",
              "보강",
              "자재",
              "발주",
              "설치",
              "시작하지",
              "않아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done",
          "state": "uncertain",
          "reason": "no_asserted_state_predicate"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "끝낸",
          "state_kind": "done",
          "state": "done",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done",
          "state": "uncertain",
          "reason": "no_asserted_state_predicate"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "비상통로",
              "유도등",
              "보강",
              "자재",
              "발주",
              "설치",
              "시작하지",
              "않아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W012": {
    "score": 5.45,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "냉장창고",
      "네",
      "대",
      "두",
      "등만",
      "시험을",
      "온도경보",
      "전체",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "냉장창고",
        "네",
        "대",
        "두",
        "등만",
        "시험을",
        "온도경보",
        "전체",
        "출하대"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "네",
        "대",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "이미 네 대 전체 시험을 끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요.",
      "background_texts": [
        "출하대 조명이 두 등만 바뀐 단계였을 때,"
      ],
      "question_expression": "끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 9월 13일 네 대 모두의 설치와 경보 전달 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "월",
              "일",
              "네",
              "대",
              "설치",
              "경보",
              "전달"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "9월 13일 네 대 모두의 설치와 경보 전달",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "나머지 네 등이 남아 있어 아직 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "나머지",
              "네",
              "등",
              "남아",
              "있어"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 네 등이 남아 있어 아직",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 9월 13일 네 대 모두의 설치와 경보 전달 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "월",
              "일",
              "네",
              "대",
              "설치",
              "경보",
              "전달"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "9월 13일 네 대 모두의 설치와 경보 전달",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "나머지 네 등이 남아 있어 아직 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "나머지",
              "네",
              "등",
              "남아",
              "있어"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 네 등이 남아 있어 아직",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 5.45,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "교체의",
      "냉장창고",
      "네",
      "대",
      "두",
      "등만",
      "온도경보",
      "전체",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "교체의",
        "냉장창고",
        "네",
        "대",
        "두",
        "등만",
        "온도경보",
        "전체",
        "출하대"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "네",
        "대",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "이미 네 대 전체 시험을 끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요.",
      "background_texts": [
        "출하대 조명이 두 등만 바뀐 단계였을 때,"
      ],
      "question_expression": "끝낸 냉장창고 온도경보 교체의 근거를 찾아 주세요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료한 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료한 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X005 악화 — 냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요? 문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요.

정답 ['W006', 'W012', 'W027']; 순위 {'body': 1, 'metadata': 1, 'improved': 2}.

```json
{
  "W004": {
    "score": 5.315789473684211,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "교체는",
      "냉장창고",
      "네",
      "대의",
      "온도경보",
      "현장"
    ],
    "field_matches": {
      "body": [
        "교체는",
        "냉장창고",
        "네",
        "대의",
        "온도경보",
        "현장"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요?",
      "background_texts": [
        "문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요."
      ],
      "question_expression": "끝났나요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보 교체는 실제로 언제",
      "action_expression": "시험",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "승인을 받은 냉장창고 온도경보 교체는 아직 현장 작업 전이므로 완료되지 않았다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "현장"
            ],
            "observed_action": "application",
            "heading": null,
            "target_expression": "아직 현장",
            "action_expression": "작업",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료되지 않았다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W006": {
    "score": 5.2105263157894735,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "교체는",
      "냉장창고",
      "네",
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "교체는",
        "냉장창고",
        "네",
        "온도경보"
      ],
      "title": [
        "냉장창고"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요?",
      "background_texts": [
        "문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요."
      ],
      "question_expression": "끝났나요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보 교체는 실제로 언제",
      "action_expression": "시험",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "끝낸",
          "state_kind": "done",
          "state": "done",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "동관 냉장창고 온도경보 교체는 네 대 설치와 시험을 9월 13일 끝낸 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "네",
              "대",
              "설치"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "동관 냉장창고 온도경보",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_subject_subaction"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done",
          "state": "uncertain",
          "reason": "no_asserted_state_predicate"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "동관 출하대 조명 교체는 9월 23일 현재 여섯 등 중 네 등이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "비상통로",
              "유도등",
              "보강",
              "자재",
              "발주",
              "설치",
              "시작하지",
              "않아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "비상통로 유도등 보강은 자재 발주와 설치를 시작하지 않아",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W012": {
    "score": 5.315789473684211,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "교체는",
      "냉장창고",
      "네",
      "대의",
      "온도경보",
      "현장"
    ],
    "field_matches": {
      "body": [
        "교체는",
        "냉장창고",
        "네",
        "대의",
        "온도경보",
        "현장"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "네",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요?",
      "background_texts": [
        "문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요."
      ],
      "question_expression": "끝났나요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보 교체는 실제로 언제",
      "action_expression": "시험",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "동관 냉장창고 온도경보 교체는 9월 13일 네 대 모두의 설치와 경보 전달 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "월",
              "일",
              "네",
              "대",
              "설치",
              "경보",
              "전달"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "9월 13일 네 대 모두의 설치와 경보 전달",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "나머지 네 등이 남아 있어 아직 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "나머지",
              "네",
              "등",
              "남아",
              "있어"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 네 등이 남아 있어 아직",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 5.315789473684211,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "교체는",
      "냉장창고",
      "네",
      "대의",
      "온도경보",
      "현장"
    ],
    "field_matches": {
      "body": [
        "교체는",
        "냉장창고",
        "네",
        "대의",
        "온도경보",
        "현장"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "네",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "냉장창고 온도경보 교체는 실제로 언제 네 대의 시험까지 끝났나요?",
      "background_texts": [
        "문서를 입력하거나 비용을 대조한 날 말고 현장 완료일이 필요해요."
      ],
      "question_expression": "끝났나요",
      "action": "inspection",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보 교체는 실제로 언제",
      "action_expression": "시험",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료한 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다",
          "scope": {
            "target_terms": [
              "냉장창고",
              "온도경보"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X007 악화 — 냉장창고 온도경보 교체를 처음 제안할 때, 경보 전달을 확인하려던 온도 조건 두 가지는 무엇이었나요?

정답 ['W023']; 순위 {'body': 2, 'metadata': 1, 'improved': 2}.

```json
{
  "W004": {
    "score": 5.4,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "경보",
      "냉장창고",
      "두",
      "온도",
      "온도경보",
      "전달을"
    ],
    "field_matches": {
      "body": [
        "냉장창고",
        "두",
        "온도",
        "온도경보",
        "전달을"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "경보",
        "냉장창고",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "냉장창고 온도경보 교체를 처음 제안할 때, 경보 전달을 확인하려던 온도 조건 두 가지는 무엇이었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W023": {
    "score": 5.4,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "경보",
      "냉장창고",
      "온도",
      "온도경보",
      "전달을",
      "조건"
    ],
    "field_matches": {
      "body": [
        "경보",
        "냉장창고",
        "온도",
        "온도경보",
        "전달을"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "경보",
        "냉장창고",
        "온도경보",
        "조건"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "냉장창고 온도경보 교체를 처음 제안할 때, 경보 전달을 확인하려던 온도 조건 두 가지는 무엇이었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W031": {
    "score": 5.2,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "냉장창고",
      "두",
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "냉장창고",
        "두",
        "온도경보"
      ],
      "title": [
        "냉장창고",
        "온도경보"
      ],
      "category": [],
      "tags": [
        "냉장창고",
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "냉장창고 온도경보 교체를 처음 제안할 때, 경보 전달을 확인하려던 온도 조건 두 가지는 무엇이었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "냉장창고",
        "온도경보"
      ],
      "target_expression": "냉장창고 온도경보",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X009 악화 — 온도경보 금액?

정답 ['W004', 'W009', 'W012', 'W023', 'W027', 'W031']; 순위 {'body': 1, 'metadata': 1, 'improved': 2}.

```json
{
  "W002": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W004": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [
        "온도경보"
      ],
      "category": [],
      "tags": [
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W009": {
    "score": 0,
    "lexical_unique_matches": 0,
    "matched_terms": [],
    "field_matches": {
      "body": [],
      "title": [],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W012": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [
        "온도경보"
      ],
      "category": [],
      "tags": [
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W023": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [
        "온도경보"
      ],
      "category": [],
      "tags": [
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [
        "온도경보"
      ],
      "category": [],
      "tags": [
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W031": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "온도경보"
    ],
    "field_matches": {
      "body": [
        "온도경보"
      ],
      "title": [
        "온도경보"
      ],
      "category": [],
      "tags": [
        "온도경보"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "온도경보 금액?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "온도경보",
        "금액"
      ],
      "target_expression": "온도경보 금액?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X010 개선 — 동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.

정답 ['W004', 'W009', 'W012', 'W023', 'W027', 'W031']; 순위 {'body': 2, 'metadata': 2, 'improved': 1}.

```json
{
  "W004": {
    "score": 5.3076923076923075,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "동관",
      "부가세",
      "창고",
      "포함"
    ],
    "field_matches": {
      "body": [
        "동관",
        "부가세",
        "창고",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W006": {
    "score": 5.230769230769231,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "동관",
      "부가세",
      "포함"
    ],
    "field_matches": {
      "body": [
        "동관",
        "부가세",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W009": {
    "score": 5.230769230769231,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "동관",
      "부가세",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W012": {
    "score": 5.3076923076923075,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "계약",
      "동관",
      "부가세",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "동관",
        "부가세",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W023": {
    "score": 5.230769230769231,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "동관",
      "부가세",
      "포함"
    ],
    "field_matches": {
      "body": [
        "동관",
        "부가세",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 5.3076923076923075,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "계약",
      "동관",
      "부가세",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "부가세",
        "포함"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W031": {
    "score": 5.076923076923077,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "동관"
    ],
    "field_matches": {
      "body": [
        "동관"
      ],
      "title": [
        "동관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "동관 냉장 창고 '온도 경보' 교체, 부가세 포함 계약 총액 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "동관",
        "냉장",
        "창고",
        "온도",
        "경보"
      ],
      "target_expression": "동관 냉장 창고 '온도 경보'",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X016 개선 — 9월 16일 비용대장에서 미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요. 냉장창고 교체는 이미 끝났다고 적힌 자료예요.

정답 ['W027']; 순위 {'body': 4, 'metadata': 5, 'improved': 1}.

```json
{
  "W002": {
    "score": 4.4,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "9월",
      "교체는",
      "교체의",
      "남아",
      "냉장창고",
      "수량을",
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "9월",
        "교체는",
        "교체의",
        "남아",
        "냉장창고",
        "수량을",
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "9월 16일 비용대장에서 미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요.",
      "background_texts": [
        "냉장창고 교체는 이미 끝났다고 적힌 자료예요."
      ],
      "question_expression": "미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "출하대",
        "조명"
      ],
      "target_expression": "출하대 조명",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            16
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "점등을 확인했으므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "점등",
              "확인했으므로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "점등을 확인했으므로 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "냉장창고 온도경보 교체는 네 대 중 두 대가 남아 9월 11일 현재 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            11
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 11일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            20
          ],
          "clause": "출하대 조명 교체의 전량 마감 예정일은 9월 20일에서 9월 25일로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            25
          ],
          "clause": "출하대 조명 교체의 전량 마감 예정일은 9월 20일에서 9월 25일로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            5
          ],
          "clause": "출하대 조명 교체는 9월 5일 승인한 여섯 등과 1,800,000원의 범위",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            11
          ],
          "clause": "9월 11일 현재 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "점등을 확인했으므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "점등",
              "확인했으므로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "점등을 확인했으므로 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "냉장창고 온도경보 교체는 네 대 중 두 대가 남아 9월 11일 현재 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 10.35,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "16일",
      "9월",
      "교체는",
      "교체의",
      "냉장창고",
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "16일",
        "9월",
        "교체는",
        "교체의",
        "냉장창고",
        "조명",
        "출하대"
      ],
      "title": [
        "냉장창고"
      ],
      "category": [],
      "tags": [
        "냉장창고"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "9월 16일 비용대장에서 미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요.",
      "background_texts": [
        "냉장창고 교체는 이미 끝났다고 적힌 자료예요."
      ],
      "question_expression": "미완료로 남아 있던 출하대 조명 교체의 잔여 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "출하대",
        "조명"
      ],
      "target_expression": "출하대 조명",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            16
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료한 건으로 비용대장에 연결한다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 16일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            13
          ],
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "문서의 날짜인 9월 16일은 비용 자료를 모은 날이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            4
          ],
          "clause": "냉장창고 온도경보 교체의 근거 결재는 9월 4일 승인된 네 대 교체 건이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "출하대 조명 교체는 여섯 등 가운데 두 등만 바꾼 상태라 9월 16일에도 전체 미완료다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 9월 13일 전체 완료한 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료한 건으로 비용대장에 연결한다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X019 동일 — 출하대 조명 교체가 승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요?

정답 ['W034']; 순위 {'body': 2, 'metadata': 1, 'improved': 1}.

```json
{
  "W009": {
    "score": 9.266666666666667,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "때",
      "전등",
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "때",
        "전등",
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": "approved",
      "state_requirement": "approved",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "approved",
      "focus_text": "출하대 조명 교체가 승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요?",
      "background_texts": [],
      "question_expression": "승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요",
      "action": "repair",
      "target_terms": [
        "출하대",
        "조명"
      ],
      "target_expression": "출하대 조명",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "출하대 조명 교체의 집행 근거는 9월 5일 승인한 여섯 등 교체 건이다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인한 여섯 등 교체 건이다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [
        {
          "clause": "출하대 조명 교체의 집행 근거는 9월 5일 승인한 여섯 등 교체 건이다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인한 여섯 등 교체 건이다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W034": {
    "score": 9.333333333333334,
    "lexical_unique_matches": 5,
    "matched_terms": [
      "때",
      "모델을",
      "전등",
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "때",
        "모델을",
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "전등",
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": "approved",
      "state_requirement": "approved",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "approved",
      "focus_text": "출하대 조명 교체가 승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요?",
      "background_texts": [],
      "question_expression": "승인될 때 전등 색온도나 모델을 섞어 쓰는 데 어떤 조건이 붙었나요",
      "action": "repair",
      "target_terms": [
        "출하대",
        "조명"
      ],
      "target_expression": "출하대 조명",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "동관 출하대 조명 교체는 9월 5일 여섯 등 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "출하대 조명 교체는 승인을 받았으나",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 전날인 9월 4일 별도 승인됐다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [
        {
          "clause": "동관 출하대 조명 교체는 9월 5일 여섯 등 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "동관",
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "동관 출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "출하대 조명 교체는 승인을 받았으나",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "출하대",
              "조명"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "출하대 조명",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "냉장창고 온도경보 교체는 전날인 9월 4일 별도 승인됐다",
          "scope": {
            "target_terms": [
              "출하대",
              "조명"
            ],
            "explicit_terms": [
              "냉장창고",
              "온도경보"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "냉장창고 온도경보",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X021 악화 — 출하대 조명 금액 좀.

정답 ['W002', 'W009', 'W015', 'W021', 'W034']; 순위 {'body': 1, 'metadata': 1, 'improved': 3}.

```json
{
  "W002": {
    "score": 5.4,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W009": {
    "score": 5.4,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W015": {
    "score": 5.4,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W021": {
    "score": 5.4,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W027": {
    "score": 5.6,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "금액",
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [],
      "category": [],
      "tags": [
        "금액"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W034": {
    "score": 5.4,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "조명",
      "출하대"
    ],
    "field_matches": {
      "body": [
        "조명",
        "출하대"
      ],
      "title": [
        "조명",
        "출하대"
      ],
      "category": [],
      "tags": [
        "조명",
        "출하대"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "출하대 조명 금액 좀.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "출하대",
        "조명",
        "금액",
        "좀"
      ],
      "target_expression": "출하대 조명 금액 좀.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X028 개선 — 안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘.

정답 ['W003', 'W014', 'W025']; 순위 {'body': 1, 'metadata': 2, 'improved': 1}.

```json
{
  "W003": {
    "score": 5.380952380952381,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "교체와",
      "모두",
      "세",
      "시험을",
      "장만",
      "직원쉼터",
      "풍량",
      "환기"
    ],
    "field_matches": {
      "body": [
        "교체와",
        "모두",
        "세",
        "시험을",
        "장만",
        "직원쉼터",
        "풍량",
        "환기"
      ],
      "title": [
        "직원쉼터"
      ],
      "category": [],
      "tags": [
        "직원쉼터",
        "풍량",
        "환기"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘.",
      "background_texts": [],
      "question_expression": "마친 직원쉼터 환기 개선 기록을 찾아 줘",
      "action": "inspection",
      "target_terms": [
        "안내판",
        "있던",
        "시기",
        "자료",
        "중",
        "풍량"
      ],
      "target_expression": "안내판이   붙어 있던 시기의 자료 중,   교체와 풍량",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 9월 18일 환기팬 세 대의 교체와 풍량 시험을 모두 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "풍량"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "풍량",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 17일 부착한 세 장만 현장에 있고 두 장이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "월",
              "일"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 17일",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 9월 18일 환기팬 세 대의 교체와 풍량 시험을 모두 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "풍량"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "풍량",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 17일 부착한 세 장만 현장에 있고 두 장이 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "월",
              "일"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 17일",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W014": {
    "score": 5.380952380952381,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "교체와",
      "대",
      "모두",
      "세",
      "시험을",
      "장만",
      "직원쉼터",
      "환기"
    ],
    "field_matches": {
      "body": [
        "교체와",
        "대",
        "모두",
        "세",
        "시험을",
        "장만",
        "직원쉼터",
        "환기"
      ],
      "title": [
        "직원쉼터"
      ],
      "category": [],
      "tags": [
        "직원쉼터",
        "환기"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘.",
      "background_texts": [],
      "question_expression": "마친 직원쉼터 환기 개선 기록을 찾아 줘",
      "action": "inspection",
      "target_terms": [
        "안내판",
        "있던",
        "시기",
        "자료",
        "중",
        "풍량"
      ],
      "target_expression": "안내판이   붙어 있던 시기의 자료 중,   교체와 풍량",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 상태다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "출입문 자동폐쇄기 교체는 두 개 모두 작업 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "두",
              "개"
            ],
            "observed_action": "application",
            "heading": null,
            "target_expression": "두 개 모두",
            "action_expression": "작업",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 상태다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "출입문 자동폐쇄기 교체는 두 개 모두 작업 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "두",
              "개"
            ],
            "observed_action": "application",
            "heading": null,
            "target_expression": "두 개 모두",
            "action_expression": "작업",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W025": {
    "score": 5.380952380952381,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "교체와",
      "대",
      "세",
      "시험을",
      "안내판이",
      "장만",
      "직원쉼터",
      "환기"
    ],
    "field_matches": {
      "body": [
        "교체와",
        "대",
        "세",
        "시험을",
        "안내판이",
        "장만",
        "직원쉼터",
        "환기"
      ],
      "title": [
        "직원쉼터"
      ],
      "category": [],
      "tags": [
        "대",
        "세",
        "직원쉼터",
        "환기"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘.",
      "background_texts": [],
      "question_expression": "마친 직원쉼터 환기 개선 기록을 찾아 줘",
      "action": "inspection",
      "target_terms": [
        "안내판",
        "있던",
        "시기",
        "자료",
        "중",
        "풍량"
      ],
      "target_expression": "안내판이   붙어 있던 시기의 자료 중,   교체와 풍량",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건이다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 21일에도 세 장만 부착한 상태로 두 장이 남아 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "월",
              "일에도",
              "세",
              "장"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 21일에도 세 장만",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건이다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 21일에도 세 장만 부착한 상태로 두 장이 남아 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "월",
              "일에도",
              "세",
              "장"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 21일에도 세 장만",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W029": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "개선",
      "교체와",
      "대",
      "세",
      "직원쉼터",
      "풍량",
      "환기"
    ],
    "field_matches": {
      "body": [
        "교체와",
        "대",
        "세",
        "직원쉼터",
        "풍량",
        "환기"
      ],
      "title": [
        "개선",
        "직원쉼터",
        "풍량",
        "환기"
      ],
      "category": [],
      "tags": [
        "대",
        "세",
        "직원쉼터",
        "풍량",
        "환기"
      ]
    },
    "query_constraints": {
      "state": "done",
      "state_requirement": "done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "안내판이 세 장만 붙어 있던 시기의 자료 중, 세 대 교체와 풍량 시험을 모두 마친 직원쉼터 환기 개선 기록을 찾아 줘.",
      "background_texts": [],
      "question_expression": "마친 직원쉼터 환기 개선 기록을 찾아 줘",
      "action": "inspection",
      "target_terms": [
        "안내판",
        "있던",
        "시기",
        "자료",
        "중",
        "풍량"
      ],
      "target_expression": "안내판이   붙어 있던 시기의 자료 중,   교체와 풍량",
      "action_expression": "시험",
      "all_required": true,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 승인 뒤에도 아직 교체 전이므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "뒤에"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 승인 뒤에도 아직",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 승인 뒤에도 아직 교체 전이므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "안내판",
              "있던",
              "시기",
              "자료",
              "중",
              "풍량"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "뒤에"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 승인 뒤에도 아직",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X037 개선 — 북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판 교체에 대한 시설책임자의 동의가 이미 있었나요?

정답 ['W029', 'W036']; 순위 {'body': 2, 'metadata': 3, 'improved': 1}.

```json
{
  "W018": {
    "score": 6.2,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "9월",
      "방문안내판",
      "북문"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "북문"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": "draft",
      "state_requirement": null,
      "document_role_requirement": "draft",
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판 교체에 대한 시설책임자의 동의가 이미 있었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "안내판",
        "바꾸자",
        "초안",
        "돌던",
        "월",
        "일",
        "방문안내판"
      ],
      "target_expression": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "observed_role": null,
      "reason": "document_role_unresolved"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            12
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 12일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "직원쉼터 환기 개선은 9월 8일 승인한 세 대와 2,100,000원의 범위로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            18
          ],
          "clause": "직원쉼터 환기 개선의 전량 시험은 9월 18일을 목표로 한다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "북문 방문안내판 교체는 9월 10일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            12
          ],
          "clause": "북문 방문안내판 교체는 9월 12일 현재 부착 전이어서",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W029": {
    "score": 2.2,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "9월",
      "방문안내판",
      "북문"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "북문"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": "draft",
      "state_requirement": null,
      "document_role_requirement": "draft",
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판 교체에 대한 시설책임자의 동의가 이미 있었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "안내판",
        "바꾸자",
        "초안",
        "돌던",
        "월",
        "일",
        "방문안내판"
      ],
      "target_expression": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "contradicted",
      "evidence": [
        "서윤은 계약 범위에 없는 벽면 도장 이야기가 회의에서 나오더라도 이번 수량표에"
      ],
      "observed_role": "meeting",
      "reason": "body_document_role"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 8일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "북문 직원쉼터 환기 개선은 9월 8일 환기팬 세 대 범위로 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            18
          ],
          "clause": "개선의 예정 마감일은 9월 18일이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "교체는 9월 8일 현재 결재를 받지 못했다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W036": {
    "score": 6.266666666666667,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "9월",
      "방문안내판",
      "북문",
      "안내판을"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "북문",
        "안내판을"
      ],
      "title": [
        "방문안내판",
        "북문"
      ],
      "category": [],
      "tags": [
        "방문안내판"
      ]
    },
    "query_constraints": {
      "state": "draft",
      "state_requirement": null,
      "document_role_requirement": "draft",
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판 교체에 대한 시설책임자의 동의가 이미 있었나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "안내판",
        "바꾸자",
        "초안",
        "돌던",
        "월",
        "일",
        "방문안내판"
      ],
      "target_expression": "북문 안내판을 바꾸자는 초안이 돌던 9월 8일, 방문안내판",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "observed_role": null,
      "reason": "document_role_unresolved"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 8일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "북문 방문안내판 교체는 9월 8일 현재 결재 전이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "10월 1일에 다섯 장을 모두 붙이는 일정으로 제안됐다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X040 동일 — “쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서, 아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요.

정답 ['W025']; 순위 {'body': 3, 'metadata': 5, 'improved': 4}.

```json
{
  "W007": {
    "score": 8.263157894736842,
    "lexical_unique_matches": 5,
    "matched_terms": [
      "9월",
      "방문안내판",
      "아직",
      "전체",
      "환기"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "아직",
        "전체",
        "환기"
      ],
      "title": [
        "방문안내판"
      ],
      "category": [],
      "tags": [
        "방문안내판"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요.",
      "background_texts": [
        "“쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서,"
      ],
      "question_expression": "미완료인 방문안내판 교체의 진행 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "방문안내판"
      ],
      "target_expression": "방문안내판",
      "action_expression": "교체",
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            21
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "방문안내판 교체는 승인을 받았지만 아직 부착 전이라 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_sentence_subjectless_continuation",
            "continuation_expression": "아직 부착 전이라 전체"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "서윤은 다른 자료의 쉼터라는 단어가 보이더라도 표지판이 가리키는 장소와 실제 공사 대상을 구분해서 읽어야 한다고 설명을 붙였다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "서윤",
              "다른",
              "자료",
              "쉼터라",
              "단어",
              "보이더라도",
              "표지판",
              "가리키",
              "장소",
              "공사",
              "대상",
              "구분해서",
              "읽어야",
              "한다고",
              "설명"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서윤은 다른 자료의 쉼터라는 단어가 보이더라도 표지판이 가리키는 장소와 실제 공사 대상을 구분해서 읽어야 한다고 설명을",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "붙였다",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 10일 현재 팬 교체 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "월",
              "일",
              "팬"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 9월 10일 현재 팬",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 10일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "10월 1일 전량 부착을 목표로 한다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "직원쉼터 환기 개선은 9월 8일 별도 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "직원쉼터 환기 개선은 9월 10일",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "방문안내판 교체는 승인을 받았지만 아직 부착 전이라 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_sentence_subjectless_continuation",
            "continuation_expression": "아직 부착 전이라 전체"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "서윤은 다른 자료의 쉼터라는 단어가 보이더라도 표지판이 가리키는 장소와 실제 공사 대상을 구분해서 읽어야 한다고 설명을 붙였다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "서윤",
              "다른",
              "자료",
              "쉼터라",
              "단어",
              "보이더라도",
              "표지판",
              "가리키",
              "장소",
              "공사",
              "대상",
              "구분해서",
              "읽어야",
              "한다고",
              "설명"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서윤은 다른 자료의 쉼터라는 단어가 보이더라도 표지판이 가리키는 장소와 실제 공사 대상을 구분해서 읽어야 한다고 설명을",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "붙였다",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 10일 현재 팬 교체 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "월",
              "일",
              "팬"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 9월 10일 현재 팬",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W014": {
    "score": 8.31578947368421,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "9월",
      "방문안내판",
      "아직",
      "완료",
      "전체",
      "환기"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "아직",
        "완료",
        "전체",
        "환기"
      ],
      "title": [],
      "category": [],
      "tags": [
        "방문안내판",
        "환기"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요.",
      "background_texts": [
        "“쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서,"
      ],
      "question_expression": "미완료인 방문안내판 교체의 진행 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "방문안내판"
      ],
      "target_expression": "방문안내판",
      "action_expression": "교체",
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            21
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 상태다",
          "state_kind": "done"
        },
        {
          "clause": "출입문 자동폐쇄기 교체는 두 개 모두 작업 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "두",
              "개"
            ],
            "observed_action": "application",
            "heading": null,
            "target_expression": "두 개 모두",
            "action_expression": "작업",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            29
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 29일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            18
          ],
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            29
          ],
          "clause": "방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            28
          ],
          "clause": "9월 28일에 출입문 자동폐쇄기 두 개를 바꾸자는 별도 요청이 들어왔다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "북문 방문안내판 교체는 9월 29일 현재 두 장을 더 붙여야 하므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done",
          "state": "not_done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "북문 직원쉼터 환기 개선은 세 대 교체와 시험을 9월 18일 끝낸 완료 상태다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 상태다",
          "state_kind": "done"
        },
        {
          "clause": "출입문 자동폐쇄기 교체는 두 개 모두 작업 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "두",
              "개"
            ],
            "observed_action": "application",
            "heading": null,
            "target_expression": "두 개 모두",
            "action_expression": "작업",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W025": {
    "score": 6.315789473684211,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "21일",
      "9월",
      "방문안내판",
      "수량을",
      "완료",
      "환기"
    ],
    "field_matches": {
      "body": [
        "21일",
        "9월",
        "방문안내판",
        "수량을",
        "완료",
        "환기"
      ],
      "title": [],
      "category": [],
      "tags": [
        "환기"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요.",
      "background_texts": [
        "“쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서,"
      ],
      "question_expression": "미완료인 방문안내판 교체의 진행 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "방문안내판"
      ],
      "target_expression": "방문안내판",
      "action_expression": "교체",
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            21
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 건이다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 21일에도 세 장만 부착한 상태로 두 장이 남아 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "월",
              "일에도",
              "세",
              "장"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 21일에도 세 장만",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            21
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 21일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            18
          ],
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "환기 개선의 비용 근거는 9월 8일 승인한 세 대 교체 범위다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            21
          ],
          "clause": "9월 21일은 비용",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            21
          ],
          "clause": "방문안내판 교체는 9월 21일에도 세 장만 부착한 상태로 두 장이 남아 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "직원쉼터 환기 개선은 9월 18일 세 대 교체와 시험을 끝낸 완료 건이다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 건이다",
          "state_kind": "done"
        },
        {
          "clause": "북문 방문안내판 교체는 9월 21일에도 세 장만 부착한 상태로 두 장이 남아 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "월",
              "일에도",
              "세",
              "장"
            ],
            "observed_action": "attachment",
            "heading": null,
            "target_expression": "9월 21일에도 세 장만",
            "action_expression": "부착",
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W029": {
    "score": 4.315789473684211,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "9월",
      "개선",
      "방문안내판",
      "아직",
      "전체",
      "환기"
    ],
    "field_matches": {
      "body": [
        "9월",
        "방문안내판",
        "아직",
        "전체",
        "환기"
      ],
      "title": [
        "개선",
        "환기"
      ],
      "category": [],
      "tags": [
        "환기"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "아직 전체 미완료인 방문안내판 교체의 진행 수량을 알려 주세요.",
      "background_texts": [
        "“쉼터 환기 개선 완료 건”을 정리한 9월 21일 비용수첩에서,"
      ],
      "question_expression": "미완료인 방문안내판 교체의 진행 수량을 알려 주세요",
      "action": "repair",
      "target_terms": [
        "방문안내판"
      ],
      "target_expression": "방문안내판",
      "action_expression": "교체",
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            21
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 승인 뒤에도 아직 교체 전이므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "뒤에"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 승인 뒤에도 아직",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 8일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "북문 직원쉼터 환기 개선은 9월 8일 환기팬 세 대 범위로 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            18
          ],
          "clause": "개선의 예정 마감일은 9월 18일이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "교체는 9월 8일 현재 결재를 받지 못했다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 승인 뒤에도 아직 교체 전이므로 전체 미완료다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "뒤에"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 승인 뒤에도 아직",
            "action_expression": "교체",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X043 동일 — 방문안내판 교체의 9월 10일 승인 때 현장에서 무엇과 무엇을 대조하라는 조건을 붙였나요?

정답 ['W007']; 순위 {'body': 1, 'metadata': 1, 'improved': 1}.

```json
{
  "W007": {
    "score": 10.538461538461538,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "10일",
      "9월",
      "때",
      "방문안내판",
      "승인",
      "조건을",
      "현장에서"
    ],
    "field_matches": {
      "body": [
        "10일",
        "9월",
        "때",
        "방문안내판",
        "조건을",
        "현장에서"
      ],
      "title": [
        "방문안내판"
      ],
      "category": [],
      "tags": [
        "방문안내판",
        "승인"
      ]
    },
    "query_constraints": {
      "state": "approved",
      "state_requirement": "approved",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "approved",
      "focus_text": "방문안내판 교체의 9월 10일 승인 때 현장에서 무엇과 무엇을 대조하라는 조건을 붙였나요?",
      "background_texts": [],
      "question_expression": "승인 때 현장에서 무엇과 무엇을 대조하라는 조건을 붙였나요",
      "action": "repair",
      "target_terms": [
        "방문안내판"
      ],
      "target_expression": "방문안내판",
      "action_expression": "교체",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            10
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "방문안내판 교체는 승인을 받았지만",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았지만",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 8일 별도 승인됐다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "월",
              "일",
              "별"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 9월 8일 별도",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 10일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "10월 1일 전량 부착을 목표로 한다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            8
          ],
          "clause": "직원쉼터 환기 개선은 9월 8일 별도 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            10
          ],
          "clause": "직원쉼터 환기 개선은 9월 10일",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [
        {
          "clause": "북문 방문안내판 교체는 9월 10일 다섯 장 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "북문",
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "북문 방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "방문안내판 교체는 승인을 받았지만",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "방문안내판"
            ],
            "observed_action": "repair",
            "heading": null,
            "target_expression": "방문안내판",
            "action_expression": "교체",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았지만",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "직원쉼터 환기 개선은 9월 8일 별도 승인됐다",
          "scope": {
            "target_terms": [
              "방문안내판"
            ],
            "explicit_terms": [
              "직원쉼터",
              "환기",
              "개선",
              "월",
              "일",
              "별"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "직원쉼터 환기 개선은 9월 8일 별도",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X046 악화 — 북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.

정답 ['W007', 'W016', 'W024', 'W025', 'W032', 'W036']; 순위 {'body': 1, 'metadata': 1, 'improved': 3}.

```json
{
  "W007": {
    "score": 5.3,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W011": {
    "score": 5.4,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "방문",
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "방문",
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W016": {
    "score": 5.3,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W024": {
    "score": 5.1,
    "lexical_unique_matches": 1,
    "matched_terms": [
      "북문"
    ],
    "field_matches": {
      "body": [
        "북문"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W025": {
    "score": 5.3,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W032": {
    "score": 5.3,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W036": {
    "score": 5.3,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "부가세",
      "북문",
      "포함"
    ],
    "field_matches": {
      "body": [
        "부가세",
        "북문",
        "포함"
      ],
      "title": [
        "북문"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "북문 방문 안내판/교체의 부가세 포함 견적 총액을 알려 주세요.",
      "background_texts": [],
      "question_expression": null,
      "action": "repair",
      "target_terms": [
        "북문",
        "방문",
        "안내판"
      ],
      "target_expression": "북문 방문 안내판/",
      "action_expression": "교체",
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X050 개선 — 교육실과 연락 창구를 같게 두기로 한 기록에서, 승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요.

정답 ['W026']; 순위 {'body': 4, 'metadata': 6, 'improved': 1}.

```json
{
  "W001": {
    "score": 5.25,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "설치의",
      "한",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "설치의",
        "한",
        "화상장비",
        "회의실"
      ],
      "title": [
        "화상장비",
        "회의실"
      ],
      "category": [],
      "tags": [
        "화상장비",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "approved",
      "focus_text": "승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요.",
      "background_texts": [
        "교육실과 연락 창구를 같게 두기로 한 기록에서,"
      ],
      "question_expression": "승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요",
      "action": null,
      "target_terms": [],
      "target_expression": "",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "서관 회의실 화상장비 설치는 9월 16일 두 세트 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "범위로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 16일 두 세트 전체 범위로",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        },
        {
          "clause": "회의실 화상장비 설치는 승인을 받았으나",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved"
        },
        {
          "clause": "서관 교육실 무선망 확장은 9월 16일 현재 승인 대기 상태다",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 16일 현재",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인 대기 상태다",
          "state_kind": "approved"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W026": {
    "score": 5.3125,
    "lexical_unique_matches": 5,
    "matched_terms": [
      "같게",
      "연락",
      "창구를",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "같게",
        "연락",
        "창구를",
        "화상장비",
        "회의실"
      ],
      "title": [],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "approved",
      "focus_text": "승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요.",
      "background_texts": [
        "교육실과 연락 창구를 같게 두기로 한 기록에서,"
      ],
      "question_expression": "승인된 회의실 화상장비 설치의 연락 담당자가 누구인지 확인해 주세요",
      "action": null,
      "target_terms": [],
      "target_expression": "",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일",
              "접속기",
              "네",
              "대",
              "범위로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        },
        {
          "clause": "교육실 무선망 확장은 승인을 받았으나",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 무선망 확장은",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved"
        },
        {
          "clause": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도 승인됐다",
          "scope": {
            "target_terms": [],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "범위로",
              "별"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도",
            "action_expression": null,
            "matched": false,
            "reason": "query_target_unresolved"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X053 개선 — 회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요.

정답 ['W010', 'W017', 'W028']; 순위 {'body': 3, 'metadata': 3, 'improved': 1}.

```json
{
  "W010": {
    "score": 10.411764705882353,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "10월",
      "1일",
      "날짜와",
      "양방향",
      "연결",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "1일",
        "날짜와",
        "양방향",
        "연결",
        "화상장비",
        "회의실"
      ],
      "title": [
        "화상장비",
        "회의실"
      ],
      "category": [],
      "tags": [
        "양방향",
        "연결",
        "화상장비",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": "meeting",
      "state_requirement": "done",
      "document_role_requirement": "meeting",
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요.",
      "background_texts": [],
      "question_expression": "끝난 날짜는 언제인가요",
      "action": "inspection",
      "target_terms": [
        "회의실",
        "화상장비",
        "설치",
        "양방향",
        "연결"
      ],
      "target_expression": "회의실 화상장비 설치가 양방향 연결",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        "9월 30일 저녁 두 회의실에서 작성한 연결 기록을 오늘 전산 대장에 옮겼다",
        {
          "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "양방향",
              "연결"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "완료됐다",
          "state_kind": "done",
          "state": "done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "나머지 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "나머지",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "document_role_and_state_conjunction",
      "requirement_fits": {
        "document_role": {
          "status": "supported",
          "evidence": [
            "9월 30일 저녁 두 회의실에서 작성한 연결 기록을 오늘 전산 대장에 옮겼다"
          ],
          "observed_role": "meeting",
          "reason": "body_document_role"
        },
        "state_requirement": {
          "status": "supported",
          "evidence": [
            {
              "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을 마쳐 전체 완료됐다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "서관",
                  "회의실",
                  "화상장비",
                  "설치",
                  "월",
                  "일",
                  "두",
                  "세트",
                  "양방향",
                  "연결"
                ],
                "observed_action": "inspection",
                "heading": null,
                "target_expression": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결",
                "action_expression": "시험",
                "matched": true,
                "reason": "same_clause_target_and_action"
              },
              "state_expression": "완료됐다",
              "state_kind": "done",
              "state": "done",
              "reason": "scoped_body_state_assertion"
            }
          ],
          "excluded_evidence": [
            {
              "clause": "나머지 두 대가 남아 전체 미완료다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "나머지",
                  "두",
                  "대",
                  "남아"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "나머지 두 대가 남아 전체",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "scoped_state_evidence"
        }
      }
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "[가상 기록] 작성일: 2026년 10월 1일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "9월 30일 저녁 두 회의실에서 작성한 연결 기록을 오늘 전산 대장에 옮겼다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "작성일인 10월 1일을 현장 인수일로 쓰지 않는다",
          "negative": true
        },
        {
          "kind": "date",
          "value": [
            9,
            28
          ],
          "clause": "서관 교육실 무선망 확장은 9월 28일 설치한 접속기 두",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [
        {
          "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "양방향",
              "연결"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결",
            "action_expression": "시험",
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "완료됐다",
          "state_kind": "done",
          "state": "done",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "나머지 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "나머지",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W017": {
    "score": 4.176470588235294,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "10월",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "화상장비",
        "회의실"
      ],
      "title": [
        "회의실"
      ],
      "category": [],
      "tags": [
        "화상장비",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": "meeting",
      "state_requirement": "done",
      "document_role_requirement": "meeting",
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요.",
      "background_texts": [],
      "question_expression": "끝난 날짜는 언제인가요",
      "action": "inspection",
      "target_terms": [
        "회의실",
        "화상장비",
        "설치",
        "양방향",
        "연결"
      ],
      "target_expression": "회의실 화상장비 설치가 양방향 연결",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [
        "회의실 예약 담당자들이 이용 문의를 모아 서윤에게 전달했다"
      ],
      "excluded_evidence": [
        {
          "clause": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "두",
              "세트",
              "월",
              "일",
              "인수한"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일",
              "접속기",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "공용복도",
              "음성안내기",
              "설치",
              "장비",
              "들이지",
              "않",
              "상태라"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "document_role_and_state_conjunction",
      "requirement_fits": {
        "document_role": {
          "status": "supported",
          "evidence": [
            "회의실 예약 담당자들이 이용 문의를 모아 서윤에게 전달했다"
          ],
          "observed_role": "meeting",
          "reason": "body_document_role"
        },
        "state_requirement": {
          "status": "unknown",
          "evidence": [],
          "excluded_evidence": [
            {
              "clause": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한 완료 상태를 유지한다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "서관",
                  "회의실",
                  "화상장비",
                  "설치",
                  "두",
                  "세트",
                  "월",
                  "일",
                  "인수한"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "완료 상태를 유지한다",
              "state_kind": "done"
            },
            {
              "clause": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체 미완료다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "서관",
                  "교육실",
                  "무선망",
                  "확장",
                  "월",
                  "일",
                  "접속기",
                  "두",
                  "대",
                  "남아"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            },
            {
              "clause": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라 미완료다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "공용복도",
                  "음성안내기",
                  "설치",
                  "장비",
                  "들이지",
                  "않",
                  "상태라"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "no_scoped_state_evidence"
        }
      }
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            10,
            12
          ],
          "clause": "[가상 기록] 작성일: 2026년 10월 12일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한 완료 상태를",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            12
          ],
          "clause": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            9
          ],
          "clause": "10월 9일에는 공용복도에 음성안내기 한 대를 두자는 별도 제안이 들어왔다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한 완료 상태를 유지한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "두",
              "세트",
              "월",
              "일",
              "인수한"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 두 세트를 9월 30일 인수한",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "완료 상태를 유지한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일",
              "접속기",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 10월 12일 현재 접속기 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "공용복도",
              "음성안내기",
              "설치",
              "장비",
              "들이지",
              "않",
              "상태라"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "공용복도 음성안내기 설치는 장비를 들이지 않은 상태라",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W020": {
    "score": 4.352941176470588,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "날짜는",
      "시험까지",
      "양방향",
      "연결",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "날짜는",
        "시험까지",
        "양방향",
        "연결",
        "화상장비",
        "회의실"
      ],
      "title": [
        "화상장비",
        "회의실"
      ],
      "category": [],
      "tags": [
        "양방향",
        "연결",
        "화상장비",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": "meeting",
      "state_requirement": "done",
      "document_role_requirement": "meeting",
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요.",
      "background_texts": [],
      "question_expression": "끝난 날짜는 언제인가요",
      "action": "inspection",
      "target_terms": [
        "회의실",
        "화상장비",
        "설치",
        "양방향",
        "연결"
      ],
      "target_expression": "회의실 화상장비 설치가 양방향 연결",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [
        "서관 회의실 두 곳에서 원격 참석자의 목소리가 잘 들리지 않는다는 의견을 모았다"
      ],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 두 방 모두 설치 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "두",
              "방",
              "전이어서"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 두 방 모두 설치 전이어서",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "document_role_and_state_conjunction",
      "requirement_fits": {
        "document_role": {
          "status": "supported",
          "evidence": [
            "서관 회의실 두 곳에서 원격 참석자의 목소리가 잘 들리지 않는다는 의견을 모았다"
          ],
          "observed_role": "meeting",
          "reason": "body_document_role"
        },
        "state_requirement": {
          "status": "unknown",
          "evidence": [],
          "excluded_evidence": [
            {
              "clause": "회의실 화상장비 설치는 두 방 모두 설치 전이어서 미완료다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "두",
                  "방",
                  "전이어서"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "회의실 화상장비 설치는 두 방 모두 설치 전이어서",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "no_scoped_state_evidence"
        }
      }
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            14
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 14일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            14
          ],
          "clause": "서관 회의실 화상장비 설치는 9월 14일 현재 결재 전이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "9월 30일 양방향 연결 시험까지 마치는 일정으로 제안됐다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 두 방 모두 설치 전이어서 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "두",
              "방",
              "전이어서"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 두 방 모두 설치 전이어서",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W028": {
    "score": 4.176470588235294,
    "lexical_unique_matches": 3,
    "matched_terms": [
      "10월",
      "화상장비",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "화상장비",
        "회의실"
      ],
      "title": [
        "화상장비",
        "회의실"
      ],
      "category": [],
      "tags": [
        "화상장비",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": "meeting",
      "state_requirement": "done",
      "document_role_requirement": "meeting",
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "회의실 화상장비 설치가 양방향 연결 시험까지 실제로 끝난 날짜는 언제인가요? 10월 1일 입력 날짜와 구별하고 싶어요.",
      "background_texts": [],
      "question_expression": "끝난 날짜는 언제인가요",
      "action": "inspection",
      "target_terms": [
        "회의실",
        "화상장비",
        "설치",
        "양방향",
        "연결"
      ],
      "target_expression": "회의실 화상장비 설치가 양방향 연결",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [
        "회의실 화상장비 두 세트의 계산서와 송금 명세를 대조했다"
      ],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "접속기",
              "네",
              "대",
              "중",
              "두",
              "남아",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "document_role_and_state_conjunction",
      "requirement_fits": {
        "document_role": {
          "status": "supported",
          "evidence": [
            "회의실 화상장비 두 세트의 계산서와 송금 명세를 대조했다"
          ],
          "observed_role": "meeting",
          "reason": "body_document_role"
        },
        "state_requirement": {
          "status": "unknown",
          "evidence": [],
          "excluded_evidence": [
            {
              "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "월",
                  "일",
                  "두",
                  "세트"
                ],
                "observed_action": "inspection",
                "heading": null,
                "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
                "action_expression": "시험",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "끝낸",
              "state_kind": "done"
            },
            {
              "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "월",
                  "일",
                  "두",
                  "세트"
                ],
                "observed_action": "inspection",
                "heading": null,
                "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
                "action_expression": "시험",
                "matched": false,
                "reason": "different_or_unresolved_target"
              },
              "state_expression": "완료 건으로 비용대장에 연결한다",
              "state_kind": "done"
            },
            {
              "clause": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다",
              "scope": {
                "target_terms": [
                  "회의실",
                  "화상장비",
                  "설치",
                  "양방향",
                  "연결"
                ],
                "explicit_terms": [
                  "서관",
                  "교육실",
                  "무선망",
                  "확장",
                  "접속기",
                  "네",
                  "대",
                  "중",
                  "두",
                  "남아",
                  "월",
                  "일"
                ],
                "observed_action": null,
                "heading": null,
                "target_expression": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체",
                "action_expression": null,
                "matched": false,
                "reason": "different_or_unresolved_action"
              },
              "state_expression": "미완료다",
              "state_kind": "done"
            }
          ],
          "reason": "no_scoped_state_evidence"
        }
      }
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            10,
            5
          ],
          "clause": "[가상 기록] 작성일: 2026년 10월 5일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "회의실 화상장비 설치의 집행 근거는 9월 16일 승인한 두 세트",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            5
          ],
          "clause": "중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "scope": {
            "target_terms": [
              "회의실",
              "화상장비",
              "설치",
              "양방향",
              "연결"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "접속기",
              "네",
              "대",
              "중",
              "두",
              "남아",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_action"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X062 동일 — 교육실 무선망 확장이 아직 승인 전이던 9월 15일 제안 자료를 찾아서, 접속기 수량을 확인해 주세요.

정답 ['W008']; 순위 {'body': 1, 'metadata': 1, 'improved': 1}.

```json
{
  "W008": {
    "score": 10.5,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "15일",
      "9월",
      "교육실",
      "무선망",
      "승인",
      "자료를",
      "접속기",
      "제안"
    ],
    "field_matches": {
      "body": [
        "15일",
        "9월",
        "교육실",
        "무선망",
        "승인",
        "자료를",
        "접속기"
      ],
      "title": [
        "교육실",
        "무선망"
      ],
      "category": [],
      "tags": [
        "교육실",
        "무선망",
        "접속기",
        "제안"
      ]
    },
    "query_constraints": {
      "state": "not_approved",
      "state_requirement": "not_approved",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "approved",
      "focus_text": "교육실 무선망 확장이 아직 승인 전이던 9월 15일 제안 자료를 찾아서, 접속기 수량을 확인해 주세요.",
      "background_texts": [],
      "question_expression": "승인 전이던 9월 15일 제안 자료를 찾아서",
      "action": null,
      "target_terms": [
        "교육실",
        "무선망",
        "확장"
      ],
      "target_expression": "교육실 무선망 확장이",
      "action_expression": null,
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            15
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 15일 현재",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인 전이다",
          "state_kind": "approved",
          "state": "not_approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            15
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 15일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            15
          ],
          "clause": "서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "확장은 10월 15일 네 대의 설치와 이동 접속 시험을 마치는 일정으로",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [
        {
          "clause": "서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 15일 현재",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인 전이다",
          "state_kind": "approved",
          "state": "not_approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X063 동일 — 10월 1일에 옮겨 적은 기록을 보면 회의실 화상장비는 두 세트 모두 시험을 마쳤죠. 거기서 교육실 무선망 확장도 네 대 전부 끝났다고 확인되나요?

정답 ['W010']; 순위 {'body': 2, 'metadata': 1, 'improved': 1}.

```json
{
  "W010": {
    "score": 6.3478260869565215,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "10월",
      "교육실",
      "기록을",
      "두",
      "무선망",
      "세트",
      "시험을",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "교육실",
        "기록을",
        "두",
        "무선망",
        "세트",
        "시험을",
        "회의실"
      ],
      "title": [
        "회의실"
      ],
      "category": [],
      "tags": [
        "두",
        "세트",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "거기서 교육실 무선망 확장도 네 대 전부 끝났다고 확인되나요?",
      "background_texts": [
        "10월 1일에 옮겨 적은 기록을 보면 회의실 화상장비는 두 세트 모두 시험을 마쳤죠."
      ],
      "question_expression": "끝났다고 확인되나요",
      "action": null,
      "target_terms": [
        "교육실",
        "무선망",
        "확장"
      ],
      "target_expression": "교육실 무선망 확장도",
      "action_expression": null,
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "[가상 기록] 작성일: 2026년 10월 1일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "9월 30일 저녁 두 회의실에서 작성한 연결 기록을 오늘 전산 대장에 옮겼다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            1
          ],
          "clause": "작성일인 10월 1일을 현장 인수일로 쓰지 않는다",
          "negative": true
        },
        {
          "kind": "date",
          "value": [
            9,
            28
          ],
          "clause": "서관 교육실 무선망 확장은 9월 28일 설치한 접속기 두",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결 시험을 마쳐 전체 완료됐다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "양방향",
              "연결"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 30일 두 세트 모두의 설치와 양방향 연결",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료됐다",
          "state_kind": "done"
        },
        {
          "clause": "나머지 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "나머지",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "나머지 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W013": {
    "score": 4.3478260869565215,
    "lexical_unique_matches": 8,
    "matched_terms": [
      "10월",
      "교육실",
      "기록을",
      "네",
      "대",
      "두",
      "무선망",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "교육실",
        "기록을",
        "네",
        "대",
        "두",
        "무선망",
        "회의실"
      ],
      "title": [
        "교육실"
      ],
      "category": [],
      "tags": [
        "교육실",
        "무선망"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "inquiry",
      "state_kind": "done",
      "focus_text": "거기서 교육실 무선망 확장도 네 대 전부 끝났다고 확인되나요?",
      "background_texts": [
        "10월 1일에 옮겨 적은 기록을 보면 회의실 화상장비는 두 세트 모두 시험을 마쳤죠."
      ],
      "question_expression": "끝났다고 확인되나요",
      "action": null,
      "target_terms": [
        "교육실",
        "무선망",
        "확장"
      ],
      "target_expression": "교육실 무선망 확장도",
      "action_expression": null,
      "all_required": true,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            1
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            28
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 28일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "교육실 무선망 확장은 9월 17일 승인한 네 대와 2,400,000원의 범위로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "교육실 무선망 확장의 전량 시험은 10월 15일을 목표로 한다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "교육실 오후 예약이 끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "교육실",
              "오후",
              "예약"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 오후 예약이",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "state_kind": "done"
        },
        {
          "clause": "뒤쪽 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "뒤쪽",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "뒤쪽 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "큰",
              "방",
              "한",
              "세트",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X064 개선 — 10월 5일 자료 대조 노트에서, 미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘. 그 노트의 회의실 두 세트는 이미 설치와 시험을 끝낸 건이야.

정답 ['W028']; 순위 {'body': 1, 'metadata': 2, 'improved': 1}.

```json
{
  "W013": {
    "score": 4.333333333333333,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "10월",
      "교육실",
      "남아",
      "두",
      "무선망",
      "잔여",
      "접속기",
      "확장의",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "교육실",
        "남아",
        "두",
        "무선망",
        "확장의",
        "회의실"
      ],
      "title": [
        "교육실",
        "잔여",
        "접속기"
      ],
      "category": [],
      "tags": [
        "교육실",
        "무선망",
        "잔여",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "10월 5일 자료 대조 노트에서, 미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘.",
      "background_texts": [
        "그 노트의 회의실 두 세트는 이미 설치와 시험을 끝낸 건이야."
      ],
      "question_expression": "미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘",
      "action": null,
      "target_terms": [
        "자료",
        "대조",
        "노트"
      ],
      "target_expression": "자료 대조 노트에서,",
      "action_expression": null,
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            5
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "교육실 오후 예약이 끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "교육실",
              "오후",
              "예약"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 오후 예약이",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "state_kind": "done"
        },
        {
          "clause": "뒤쪽 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "뒤쪽",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "뒤쪽 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "큰",
              "방",
              "한",
              "세트",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            28
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 28일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "교육실 무선망 확장은 9월 17일 승인한 네 대와 2,400,000원의 범위로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "교육실 무선망 확장의 전량 시험은 10월 15일을 목표로 한다",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "교육실 오후 예약이 끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "교육실",
              "오후",
              "예약"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 오후 예약이",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝난 뒤 앞쪽 천장 두 위치에 작업대를 세웠다",
          "state_kind": "done"
        },
        {
          "clause": "뒤쪽 두 대가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "뒤쪽",
              "두",
              "대",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "뒤쪽 두 대가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        },
        {
          "clause": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "서관",
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "큰",
              "방",
              "한",
              "세트",
              "남아"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 회의실 화상장비 설치는 9월 28일 현재 큰 방 한 세트가 남아 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W028": {
    "score": 6.444444444444445,
    "lexical_unique_matches": 12,
    "matched_terms": [
      "10월",
      "5일",
      "교육실",
      "끝낸",
      "남아",
      "대조",
      "두",
      "무선망",
      "설치와",
      "시험을",
      "접속기",
      "회의실"
    ],
    "field_matches": {
      "body": [
        "10월",
        "5일",
        "교육실",
        "끝낸",
        "남아",
        "두",
        "무선망",
        "설치와",
        "시험을",
        "접속기",
        "회의실"
      ],
      "title": [
        "대조",
        "회의실"
      ],
      "category": [],
      "tags": [
        "두",
        "회의실"
      ]
    },
    "query_constraints": {
      "state": "not_done",
      "state_requirement": "not_done",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "done",
      "focus_text": "10월 5일 자료 대조 노트에서, 미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘.",
      "background_texts": [
        "그 노트의 회의실 두 세트는 이미 설치와 시험을 끝낸 건이야."
      ],
      "question_expression": "미완료로 남아 있는 교육실 무선망 확장의 접속기 잔여 대수를 알려 줘",
      "action": null,
      "target_terms": [
        "자료",
        "대조",
        "노트"
      ],
      "target_expression": "자료 대조 노트에서,",
      "action_expression": null,
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            10,
            5
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "접속기",
              "네",
              "대",
              "중",
              "두",
              "남아",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            10,
            5
          ],
          "clause": "[가상 기록] 작성일: 2026년 10월 5일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            30
          ],
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "회의실 화상장비 설치의 집행 근거는 9월 16일 승인한 두 세트",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            5
          ],
          "clause": "중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "done",
      "observations": [],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "끝낸",
          "state_kind": "done"
        },
        {
          "clause": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와 시험을 끝낸 완료 건으로 비용대장에 연결한다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트"
            ],
            "observed_action": "inspection",
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 30일 두 세트의 설치와",
            "action_expression": "시험",
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "완료 건으로 비용대장에 연결한다",
          "state_kind": "done"
        },
        {
          "clause": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체 미완료다",
          "scope": {
            "target_terms": [
              "자료",
              "대조",
              "노트"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "접속기",
              "네",
              "대",
              "중",
              "두",
              "남아",
              "월",
              "일"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 접속기 네 대 중 두 대가 남아 10월 5일 현재 전체",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "미완료다",
          "state_kind": "done"
        }
      ],
      "reason": "no_scoped_state_evidence"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X066 개선 — 교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속 시험의 마감 일정은 언제였나요?

정답 ['W008']; 순위 {'body': 1, 'metadata': 2, 'improved': 1}.

```json
{
  "W008": {
    "score": 6.388888888888889,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "9월",
      "교육실",
      "네",
      "무선망",
      "설치와",
      "이동",
      "접속"
    ],
    "field_matches": {
      "body": [
        "9월",
        "교육실",
        "네",
        "무선망",
        "설치와",
        "이동",
        "접속"
      ],
      "title": [
        "교육실",
        "무선망"
      ],
      "category": [],
      "tags": [
        "교육실",
        "무선망",
        "이동",
        "접속"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속 시험의 마감 일정은 언제였나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "inspection",
      "target_terms": [
        "교육실",
        "무선망",
        "확장",
        "월",
        "일에",
        "처음",
        "제안할",
        "네",
        "대",
        "설치",
        "이동",
        "접속"
      ],
      "target_expression": "교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            15
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            15
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 15일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            15
          ],
          "clause": "서관 교육실 무선망 확장은 9월 15일 현재 승인 전이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "확장은 10월 15일 네 대의 설치와 이동 접속 시험을 마치는 일정으로",
          "negative": false
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W026": {
    "score": 4.388888888888889,
    "lexical_unique_matches": 7,
    "matched_terms": [
      "9월",
      "교육실",
      "네",
      "대",
      "무선망",
      "이동",
      "접속"
    ],
    "field_matches": {
      "body": [
        "9월",
        "교육실",
        "네",
        "대",
        "무선망",
        "이동",
        "접속"
      ],
      "title": [
        "교육실",
        "무선망",
        "이동",
        "접속"
      ],
      "category": [],
      "tags": [
        "교육실",
        "네",
        "대",
        "무선망",
        "이동",
        "접속"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속 시험의 마감 일정은 언제였나요?",
      "background_texts": [],
      "question_expression": null,
      "action": "inspection",
      "target_terms": [
        "교육실",
        "무선망",
        "확장",
        "월",
        "일에",
        "처음",
        "제안할",
        "네",
        "대",
        "설치",
        "이동",
        "접속"
      ],
      "target_expression": "교육실 무선망 확장을 9월 15일에 처음 제안할 때, 네 대 설치와 이동 접속",
      "action_expression": "시험",
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            15
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "contradicted",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 17일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "확장의 예정 마감일은 10월 15일이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "설치는 9월 17일 현재 두 방 모두 설치 전이라 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X068 동일 — 교육실 무선망 확장의 9월 17일 승인 조건에서, 접속 시험은 어느 좌석들 사이를 이동하며 하도록 했나요?

정답 ['W026']; 순위 {'body': 1, 'metadata': 1, 'improved': 1}.

```json
{
  "W026": {
    "score": 10.5625,
    "lexical_unique_matches": 9,
    "matched_terms": [
      "17일",
      "9월",
      "교육실",
      "무선망",
      "사이를",
      "승인",
      "이동하며",
      "접속",
      "확장의"
    ],
    "field_matches": {
      "body": [
        "17일",
        "9월",
        "교육실",
        "무선망",
        "사이를",
        "이동하며",
        "접속",
        "확장의"
      ],
      "title": [
        "교육실",
        "무선망",
        "접속"
      ],
      "category": [],
      "tags": [
        "교육실",
        "무선망",
        "승인",
        "접속"
      ]
    },
    "query_constraints": {
      "state": "approved",
      "state_requirement": "approved",
      "document_role_requirement": null,
      "question_mode": "filter",
      "state_kind": "approved",
      "focus_text": "교육실 무선망 확장의 9월 17일 승인 조건에서, 접속 시험은 어느 좌석들 사이를 이동하며 하도록 했나요?",
      "background_texts": [],
      "question_expression": "승인 조건에서",
      "action": null,
      "target_terms": [
        "교육실",
        "무선망",
        "확장"
      ],
      "target_expression": "교육실 무선망 확장의",
      "action_expression": null,
      "all_required": false,
      "times": [
        {
          "kind": "date",
          "value": [
            9,
            17
          ]
        }
      ],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "supported",
      "evidence": [
        {
          "clause": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일",
              "접속기",
              "네",
              "대",
              "범위로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "교육실 무선망 확장은 승인을 받았으나",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 무선망 확장은",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도 승인됐다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "범위로",
              "별"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_state_evidence"
    },
    "time": {
      "status": "supported",
      "evidence": [
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "[가상 기록] 작성일: 2026년 9월 17일",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            10,
            15
          ],
          "clause": "확장의 예정 마감일은 10월 15일이다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            16
          ],
          "clause": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도 승인됐다",
          "negative": false
        },
        {
          "kind": "date",
          "value": [
            9,
            17
          ],
          "clause": "설치는 9월 17일 현재 두 방 모두 설치 전이라 미완료다",
          "negative": true
        }
      ],
      "reason": "explicit_time_mentions_not_full_event_chronology"
    },
    "target_evidence": {
      "available": true,
      "kind": "approved",
      "observations": [
        {
          "clause": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로 승인됐다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "서관",
              "교육실",
              "무선망",
              "확장",
              "월",
              "일",
              "접속기",
              "네",
              "대",
              "범위로"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "서관 교육실 무선망 확장은 9월 17일 접속기 네 대 전체 범위로",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        },
        {
          "clause": "교육실 무선망 확장은 승인을 받았으나",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "교육실 무선망 확장은",
            "action_expression": null,
            "matched": true,
            "reason": "same_clause_target_and_action"
          },
          "state_expression": "승인을 받았으나",
          "state_kind": "approved",
          "state": "approved",
          "reason": "scoped_body_state_assertion"
        }
      ],
      "excluded_evidence": [
        {
          "clause": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도 승인됐다",
          "scope": {
            "target_terms": [
              "교육실",
              "무선망",
              "확장"
            ],
            "explicit_terms": [
              "회의실",
              "화상장비",
              "설치",
              "월",
              "일",
              "두",
              "세트",
              "범위로",
              "별"
            ],
            "observed_action": null,
            "heading": null,
            "target_expression": "회의실 화상장비 설치는 9월 16일 두 세트 범위로 별도",
            "action_expression": null,
            "matched": false,
            "reason": "different_or_unresolved_target"
          },
          "state_expression": "승인됐다",
          "state_kind": "approved"
        }
      ],
      "reason": "scoped_body_state_observations"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X069 악화 — 교육실 접속기 견적?

정답 ['W008', 'W013', 'W019', 'W026', 'W028', 'W033']; 순위 {'body': 1, 'metadata': 1, 'improved': 2}.

```json
{
  "W001": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W008": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [
        "교육실"
      ],
      "category": [],
      "tags": [
        "교육실",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W013": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실"
      ],
      "title": [
        "교육실",
        "접속기"
      ],
      "category": [],
      "tags": [
        "교육실",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W019": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [
        "교육실"
      ],
      "category": [],
      "tags": [
        "교육실",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W026": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [
        "교육실"
      ],
      "category": [],
      "tags": [
        "교육실",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W028": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W033": {
    "score": 5.5,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "접속기"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "접속기"
      ],
      "title": [
        "교육실",
        "접속기"
      ],
      "category": [],
      "tags": [
        "교육실",
        "접속기"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "교육실 접속기 견적?",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "교육실",
        "접속기",
        "견적"
      ],
      "target_expression": "교육실 접속기 견적?",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

### X070 악화 — 서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.

정답 ['W008', 'W013', 'W019', 'W026', 'W028', 'W033']; 순위 {'body': 2, 'metadata': 1, 'improved': 2}.

```json
{
  "W001": {
    "score": 5.5,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "계약",
      "교육실",
      "무선",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "교육실",
        "무선",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "서관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W008": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "교육실",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "교육실",
        "서관"
      ],
      "category": [],
      "tags": [
        "교육실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W010": {
    "score": 5.416666666666667,
    "lexical_unique_matches": 5,
    "matched_terms": [
      "계약",
      "교육실",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "교육실",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "서관"
      ],
      "category": [],
      "tags": []
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W013": {
    "score": 5.166666666666667,
    "lexical_unique_matches": 2,
    "matched_terms": [
      "교육실",
      "서관"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "서관"
      ],
      "title": [
        "교육실",
        "서관"
      ],
      "category": [],
      "tags": [
        "교육실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W019": {
    "score": 5.5,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "계약",
      "교육실",
      "금액을",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "교육실",
        "금액을",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "교육실",
        "서관"
      ],
      "category": [],
      "tags": [
        "교육실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W026": {
    "score": 5.333333333333333,
    "lexical_unique_matches": 4,
    "matched_terms": [
      "교육실",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "교육실",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "교육실",
        "서관"
      ],
      "category": [],
      "tags": [
        "교육실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W028": {
    "score": 5.5,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "계약",
      "교육실",
      "무선",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "교육실",
        "무선",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "서관"
      ],
      "category": [],
      "tags": [
        "계약"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  },
  "W033": {
    "score": 5.5,
    "lexical_unique_matches": 6,
    "matched_terms": [
      "계약",
      "교육실",
      "금액을",
      "부가세",
      "서관",
      "포함"
    ],
    "field_matches": {
      "body": [
        "계약",
        "교육실",
        "금액을",
        "부가세",
        "서관",
        "포함"
      ],
      "title": [
        "교육실",
        "서관"
      ],
      "category": [],
      "tags": [
        "교육실"
      ]
    },
    "query_constraints": {
      "state": null,
      "state_requirement": null,
      "document_role_requirement": null,
      "question_mode": "none",
      "state_kind": null,
      "focus_text": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "background_texts": [],
      "question_expression": null,
      "action": null,
      "target_terms": [
        "서관",
        "교육실",
        "무선",
        "망확장",
        "계약",
        "대수",
        "부가세",
        "포함",
        "금액",
        "알려",
        "줘"
      ],
      "target_expression": "서관 교육실 무선 망확장 계약 대수와 부가세 포함 금액을 알려 줘.",
      "action_expression": null,
      "all_required": false,
      "times": [],
      "relative_time_unresolved": false
    },
    "state": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_state_requirement"
    },
    "time": {
      "status": "unknown",
      "evidence": [],
      "reason": "no_explicit_numeric_time_requirement"
    },
    "target_evidence": {
      "available": true,
      "kind": null,
      "observations": [],
      "excluded_evidence": [],
      "reason": "no_explicit_state_kind"
    },
    "policy": "state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded"
  }
}
```

## 독립 라벨에 대한 제한된 의미 진단

질문 성격·상태 방향과 지정한 다른 업무 문서의 supported 여부만 검사한다. unknown만 출력해 통과해도 일반적인 이해 능력을 입증하지 않는다.

| ID | 기대 질문 성격 | 기대 상태 | 성격·방향 일치 | 다른 업무의 잘못된 supported |
| --- | --- | --- | --- | --- |
| X001 | inquiry | None | False | [] |
| X002 | filter | approved | True | [] |
| X003 | inquiry | None | True | [] |
| X004 | filter | done | True | [] |
| X011 | filter | done | True | [] |
| X013 | inquiry | None | True | [] |
| X014 | filter | not_approved | False | [] |
| X015 | inquiry | None | True | [] |
| X016 | filter | not_done | True | ['W031'] |
| X023 | filter | done | True | [] |
| X025 | inquiry | None | False | [] |
| X026 | filter | approved | True | [] |
| X027 | inquiry | None | True | [] |
| X028 | filter | done | True | [] |
| X035 | filter | done | True | [] |
| X037 | inquiry | None | False | [] |
| X038 | filter | not_approved | True | [] |
| X039 | inquiry | None | True | [] |
| X040 | filter | not_done | True | [] |
| X047 | filter | done | True | [] |
| X049 | inquiry | None | True | [] |
| X050 | filter | approved | False | [] |
| X051 | inquiry | None | True | [] |
| X052 | filter | done | True | [] |
| X059 | filter | done | True | [] |
| X061 | inquiry | None | False | [] |
| X062 | filter | not_approved | True | [] |
| X063 | inquiry | None | True | [] |
| X064 | filter | not_done | True | [] |
| X071 | filter | done | True | [] |

## 원자료

- [원응답](../../../PUBLICATION.md#omitted-evidence)
- [모든 후보의 설명](../../../PUBLICATION.md#omitted-evidence)
- [집계](../../../PUBLICATION.md#omitted-evidence)
