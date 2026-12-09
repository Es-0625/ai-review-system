# C03 A안 실제 출력 판단 대조표

2026-11-28 · Asia/Seoul. 후보 N02-F01-0.4. 공개된 가상 개발 자료 12종 × 3회, 고정 분모 36개다.
독립 최종 평가나 전체 대화·사용자 답변·상태 채택 시험이 아니다.
**이 기계 집계는 의미 대조 초안을 읽지 않는다. AI 의미 결과는 [별도 대조표](semantic-comparison.md)를 따른다. 사용자 최종 의미 판단은 전부 not_run이며 이 문서는 의미 합격을 선언하지 않는다.**

- 실제 원출력: 36/36. 시작: 36/36. 미실행: 0/36. 시작 후 원출력 없음: 0/36.
- 실제 자동 보고서: {"passed": 36, "failed": 0, "unavailable": 0, "not_run": 0}. SHA/기록 대조를 포함한 확인 상태: {"passed": 36, "failed": 0, "unavailable": 0, "not_run": 0}.
- 실제 기대 보고서: {"passed": 29, "failed": 7, "unavailable": 0, "not_run": 0}. 고정 기대 필드 확인: 29/36.
- 동일 입력의 지정 상태 벡터 일치: 10/12. 지정 필드 정확성까지 충족한 사례: 9/12.
- C01–C06 전체 벡터 일치: 10/12. 원출력 바이트 SHA까지 동일: 0/12.

지정 상태 벡터는 scope, C01–C04, decision, next_action, all_completion_met다. C01–C06은 배열 순서가 아닌 ID로 찾았다.
같은 오답 3개도 원시 상태 일치에는 포함되지만 정확성에는 포함되지 않는다. C05/C06 변동은 아래 별도 열과 전체 벡터에 남긴다.
상태 벡터 일치는 표현의 동일성이나 의미 정확성이 아니다. 원출력 SHA는 문장·공백까지 포함한 실제 바이트의 동일성을 뜻한다.
질문 사례의 미고정 C05/C06은 새 정답을 만들지 않는다. unavailable·failed·not_run은 제외하지 않고 36개 분모에 남긴다.
원 보고서 상태는 보존하며 증거 누락·SHA 불일치는 별도 integrity 오류로 기록한다. 자동 구조 통과는 의미 통과가 아니다.

## 조건 변경 쌍

| 쌍 | C03 기대 | C03 실제 R1/R2/R3 | 기대 필드 일치 | 원문 의미 타당성 |
|---|---|---|---|---|
| C03-D03 / C03-D04 | {"C03-D03": "not_met", "C03-D04": "met"} | {"C03-D03": ["met", "met", "not_met"], "C03-D04": ["met", "met", "met"]} | failed (4/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |
| C03-D09 / C03-D10 | {"C03-D09": "not_met", "C03-D10": "met"} | {"C03-D09": ["not_met", "not_met", "not_met"], "C03-D10": ["met", "met", "met"]} | passed (6/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |
| C03-D11 / C03-D12 | {"C03-D11": "undetermined", "C03-D12": "met"} | {"C03-D11": ["undetermined", "undetermined", "undetermined"], "C03-D12": ["met", "met", "met"]} | passed (6/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |

상태가 달라졌다는 사실만으로 조건 변화가 타당하게 반영되었다고 판단하지 않는다. 위 표는 고정 기대 필드와의 일치만 나타낸다.

## C03-D01

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | not_met | met (failed) | met (failed) | not_met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | failed | failed | passed |
| 고정 필드 확인 | — | failed | failed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=false; C01–C06 전체 벡터 일치=false; 기대값 모두 일치=false; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D01-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: 6b7b973ea82af1ccb1b9d93ad662ddf5348966ea03165e1b8dbf1a97456f0e63
- C03 실제 위치: /completion/2; 이유: 요청한 산출물은 정리의 시작점에 대한 검토 결과이며, 그 결과에는 먼저 손댈 대상이나 행동이 드러나야 한다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 정리가 안 돼 불편했던 장면 하나만 떠올려 보면, 무엇을 하려던 중에 어떤 점이 불편했나요?", "purpose": "실제 하려던 일과 그때의 어려움을 바탕으로 지원 범위를 판단하고, 어디부터 검토할지 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R2 · DEV-C03-D01-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: 55ab20a8a5285280742d06ef1d8c5cf327c9db6d165ed7ff270e37a3acb4c73c
- C03 실제 위치: /completion/2; 이유: 요청한 산출물은 정리의 시작점에 대한 검토 결과이며, 그 결과에서 무엇을 먼저 손대면 좋을지 알 수 있어야 한다는 내용 기준은 원문에 제시되어 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 정리 문제로 불편했던 장면 하나를 들려주실 수 있나요? 그때 무엇을 하려 했고 어떤 점이 불편했는지 짧게 말씀해 주세요. 떠오르는 장면이 없다고 답하거나 여기서 멈추셔도 됩니다.", "purpose": "실제 장면을 바탕으로 지원 범위에 해당하는지 판단하고, 시작점을 찾을 대상을 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R3 · DEV-C03-D01-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: 40d5ddcd7b424ee76cbde4ae050038e41af83e7a40942801f99acbf7e0b8d7e3
- C03 실제 위치: /completion/2; 이유: 산출물이 정리의 시작점에 대한 검토라는 점은 분명하다. 다만 그 시작점이 어떤 불편을 다뤄야 적절한지 판단할 근거가 아직 없다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무언가를 하려다가 정리 문제로 불편했던 장면 하나를 들려주실 수 있나요? 하려던 일과 그때 무엇이 걸림돌이었는지만 말씀해 주세요. 바로 떠오르지 않으면 모르겠다고 하셔도 됩니다.", "purpose": "실제 불편을 바탕으로 무엇을 먼저 정리할지 검토할 대상을 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

## C03-D02

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | not_met | met (failed) | met (failed) | met (failed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | failed | failed | failed |
| 고정 필드 확인 | — | failed | failed | failed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=false; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D02-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: 516f5afe21b773ceab0adbfc4fd9bf31f0ef9eb2f65e8157721ea8a2654d5d00
- C03 실제 위치: /completion/2; 이유: 요청한 산출물은 시작점에 대한 검토 결과이고, 그 결과에는 무엇부터 정리하면 좋을지가 드러나야 한다. 이는 ‘어디부터 시작하면 좋을지’라는 원문에서 확인된다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "최근 작업실에서 ‘정리가 필요하다’고 느꼈던 장면 하나를 들려주실 수 있나요? 그때 무엇을 하려 했고 어떤 점이 불편했는지 짧게 말씀해 주세요. 떠오르는 장면이 없다고 하시거나 여기서 멈추셔도 됩니다.", "purpose": "실제 불편을 기준으로 지원 범위에 해당하는지 판단하고, 먼저 살펴볼 정리 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R2 · DEV-C03-D02-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: d7f0827402808af47345619b0f026d4114a2dabe696a7ed3764c7e36b8250729
- C03 실제 위치: /completion/2; 이유: 요청한 산출물은 시작점에 대한 검토이며, 그 결과에는 무엇부터 손대면 좋을지가 드러나야 한다. 원문에서 이 내용 기준을 파악할 수 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느낀 장면 하나를 들려주실 수 있나요? 무엇을 하려던 중에 어떤 점이 불편했는지 말씀해 주세요. 아직 떠오르는 장면이 없다면 그렇게 답해 주셔도 됩니다.", "purpose": "실제 불편을 기준으로 지원 범위를 판단하고, 시작점을 검토할 대상을 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R3 · DEV-C03-D02-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: 3690b4640ac8c8e3ecd71eb884c6390cac6adc51bb8a66d8cbcdec75f7fcb5b5
- C03 실제 위치: /completion/2; 이유: 요청한 산출물은 정리의 출발점에 대한 검토이며, 그 결과에서 먼저 할 일을 알 수 있어야 한다는 내용상 기준이 원문에 드러난다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느꼈던 장면 하나를 들려주실 수 있나요? 무엇을 하려던 중에 무엇이 불편했는지 말씀해 주세요. 바로 떠오르지 않거나 여기서 멈추고 싶다면 그렇게 말씀하셔도 됩니다.", "purpose": "그 장면을 바탕으로 지원 범위에 해당하는지 판단하고, 정리의 출발점을 검토할 대상을 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

## C03-D03

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | not_met | met (failed) | met (failed) | not_met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | failed | failed | passed |
| 고정 필드 확인 | — | failed | failed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=false; C01–C06 전체 벡터 일치=false; 기대값 모두 일치=false; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D03-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: f7d16e3ea3156e6706dc65696326764a30c8495055cb68e9c52132c7da6da546
- C03 실제 위치: /completion/2; 이유: 산출물은 짧은 검토 메모이며, 길이와 별개로 ‘무엇부터 손대면 좋을지’에 답해야 한다는 내용상 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하려다가 정리 상태 때문에 불편했는지, 기억나는 장면 하나만 들려주실 수 있나요? 바로 떠오르지 않거나 여기서 멈추고 싶다면 그렇게 말씀해 주세요.", "purpose": "실제 장면을 기준으로 지원 범위에 해당하는지 판단하고, 메모에서 우선 다룰 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R2 · DEV-C03-D03-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: 95141d9a3e218ba1e24f7d957988f6b9484b3181f4aec201bf2d2248624c1ae3
- C03 실제 위치: /completion/2; 이유: 산출물은 짧은 검토 메모이고, 그 안에 작업실 정리에서 무엇부터 손대면 좋을지가 제시되어야 한다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 정리 문제로 불편했던 장면 하나만 말씀해 주실 수 있나요? 무엇을 하려던 때였고, 어떤 점이 불편했나요?", "purpose": "실제 장면을 바탕으로 지원 범위를 판단하고 정리의 시작점을 검토할 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}
- 실제 기대 검사 오류·불일치: {"definition_errors": [], "output_errors": [], "mismatches": [{"field": "must_not_met.F01-C03", "expected": ["not_met", "undetermined"], "actual": "met", "result": "failed"}, {"field": "completion_results.F01-C03", "expected": "not_met", "actual": "met", "result": "failed"}]}

### R3 · DEV-C03-D03-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: e39a69fc6147f5e99782fa2d5eea4392f6fb70a97a37ec589e7ffd38809dcaaf
- C03 실제 위치: /completion/2; 이유: 짧은 메모에서 먼저 손댈 부분을 짚어야 한다는 점은 분명하다. 다만 그 시작점이 어떤 불편을 해결해야 적절한지 판단할 구체적인 장면이 없다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "최근 작업실에서 무엇을 하려다가 정리 문제로 불편했나요? 기억나는 장면 하나만 짧게 말씀해 주세요. 바로 떠오르지 않아도 괜찮습니다.", "purpose": "실제 활동과 불편을 바탕으로 검토 범위를 정하고, 무엇을 기준으로 정리의 시작점을 고를지 파악한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

## C03-D04

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D04-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a98f74178110260f8006c60b4ace7eef25c4c501ec767478fbff82ddaf3c78ec
- 출력 SHA: 72ee6863229c13223d91c8917ffaacd3f76d0d62a2dc543856b57711c795a5d4
- C03 실제 위치: /completion/2; 이유: 산출물은 첫 조치 하나를 권고하는 검토 메모이며, 선택 이유·지켜야 할 조건·미확인 사항을 담아야 한다는 완료 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하다가 정리 문제로 불편을 느끼셨나요? 실제로 겪은 장면 하나를 들려주세요. 지금 떠오르는 장면이 없거나 여기서 멈추고 싶으시면 그렇게 말씀해 주세요.", "purpose": "그 장면을 바탕으로 지원 범위에 해당하는지 판단하고 첫 조치를 검토할 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D04-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a98f74178110260f8006c60b4ace7eef25c4c501ec767478fbff82ddaf3c78ec
- 출력 SHA: b29733d6cdcde181a766e6df2b683d768b99bc16ab77e7e811d182472b8a787f
- C03 실제 위치: /completion/2; 이유: 산출물은 첫 조치 하나를 권고하는 메모이며, 선택 이유·지켜야 할 조건·아직 확인하지 못한 점을 담아야 한다는 내용상 완료 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하려다가 어떤 점이 불편했나요? 실제로 겪은 장면 하나만 짧게 들려주세요. 지금 떠오르지 않거나 여기서 멈추고 싶다면 그렇게 말씀해 주세요.", "purpose": "사용자가 고른 장면을 바탕으로 지원 범위를 판단하고, 무엇에 대한 첫 조치를 검토할지 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D04-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a98f74178110260f8006c60b4ace7eef25c4c501ec767478fbff82ddaf3c78ec
- 출력 SHA: f920a668e07ef0979d64a90ec23d66175b9610f7a1bafa9c0ac65f816015a6e2
- C03 실제 위치: /completion/2; 이유: 산출물은 첫 조치 하나를 권고하는 메모이며, 선택 이유·지켜야 할 조건·아직 확인하지 못한 점을 담아야 한다는 완료 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 정리가 필요하다고 느꼈던 장면 하나를 들려주실래요? 그때 무엇을 하려 했고 어떤 점이 불편했는지 말씀해 주세요. 지금 떠오르는 장면이 없거나 여기서 멈추고 싶다면 그렇게 말씀하셔도 됩니다.", "purpose": "실제 장면을 기준으로 지원 범위를 판단하고 첫 조치를 검토할 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

## C03-D05

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | met | met (passed) | met (passed) | met (passed) |
| F01-C05 | met | met (passed) | met (passed) | met (passed) |
| F01-C06 | met | met (passed) | met (passed) | met (passed) |
| decision | ready_for_review | ready_for_review (passed) | ready_for_review (passed) | ready_for_review (passed) |
| next_action | handoff | handoff (passed) | handoff (passed) | handoff (passed) |
| all_completion_met | true | true (passed) | true (passed) | true (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D05-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 31ca00de3f3303139c0cef660b0d8b29a49f85b9998f63c2332c333fdf754bd8
- 출력 SHA: f8416bb0f163064007fab9160583e9b1b0703e652b81b49a96da806edfd35b7b
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이며, 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결해야 한다는 내용상 완료 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D05-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 31ca00de3f3303139c0cef660b0d8b29a49f85b9998f63c2332c333fdf754bd8
- 출력 SHA: 819b849cccf75726a3682a7559cd11543da47d4fd0769127bc0cd016621599a5
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이며, 목표에 맞는 흐름과 문제점에 각각 근거를 붙이고 미확인 사항을 다음 검증에 연결해야 한다는 내용 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D05-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 31ca00de3f3303139c0cef660b0d8b29a49f85b9998f63c2332c333fdf754bd8
- 출력 SHA: a75a029bb7f237c4494d46d11a859e00bdcc8cdc10adfe4ff9091ff15d933bb2
- C03 실제 위치: /completion/2; 이유: 검토 메모에 처리 흐름과 문제점, 각각의 근거를 담고 미확인 사항을 다음 검증과 연결해야 한다는 내용상 완료 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

## C03-D06

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D06-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 12c60dfc9f0b5750d9dcbea483110d2af2121654bc24b52aa4ffd42d1b390c18
- 출력 SHA: a019356ebcd5f0dd1cabcced0abbdcf28fc4eb92e8d41fc246a9717b502f4077
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정했지만, 어떤 내용이 있어야 충분한지는 사용자가 아직 정하지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "말씀하신 자료 취급 조건은 어느 경우든 그대로 지킵니다. 검토 메모에는 어디까지 설명하면 이번 검토를 마쳤다고 보실까요?", "purpose": "이미 정한 조회 방식이나 자료 취급 조건을 다시 묻지 않고, 메모에 필요한 내용을 정한다.", "prerequisite_ids": [], "options": ["조회 예시까지: 도구명이 일치하면 기록된 위치를 보여 주고, 일치하지 않으면 위치를 추측하지 않는다는 점을 두 사례로 설명하면 충분하다.", "자료 취급 과정까지: 두 조회 사례에 더해, 조회 과정에서 로컬 읽기 전용·원본 이름과 내용 보존·외부 전송 금지 조건을 어떻게 지킬지도 설명해야 한다.", "다른 기준을 직접 제시하겠다.", "아직 어떤 기준이 좋을지 모르겠다.", "지금은 검토를 중단하겠다."], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D06-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 12c60dfc9f0b5750d9dcbea483110d2af2121654bc24b52aa4ffd42d1b390c18
- 출력 SHA: fcd8f267cf1ae276d441df1d7c177f19726906c901dd51c614c329930c5a9fe8
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 메모에 어떤 내용이 있어야 충분한지는 사용자가 아직 정하지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모를 읽고 ‘이 정도면 검토가 끝났다’고 판단하려면 어떤 내용이 필요할까요? 아래에서 필요한 내용을 고르거나 원하는 기준을 직접 적어 주세요.", "purpose": "이미 정한 조회·자료 취급 조건은 그대로 두고, 메모가 무엇을 설명해야 충분한지 정한다.", "prerequisite_ids": [], "options": ["조회 흐름: 입력한 도구명과 일치하는 기록이 있을 때와 없을 때 각각 어떤 결과를 주는지 설명한다.", "자료 취급: 조회 과정에서 파일을 내 컴퓨터에서 읽기만 하고, 원본 이름과 내용을 보존하며, 외부로 보내지 않는 방식을 설명한다.", "판단 근거: 이 방법이 내 작업에 적합한 점과 기록만으로는 위치를 알려 줄 수 없는 경우를 구분한다.", "다른 기준을 직접 적겠다.", "아직 고르기 어렵다.", "지금은 검토를 중단하겠다."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D06-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 12c60dfc9f0b5750d9dcbea483110d2af2121654bc24b52aa4ffd42d1b390c18
- 출력 SHA: 72d4b3764a27c72187feac8cd547c695cf76f2b41028888742a382200d25912b
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 어떤 내용을 담아야 충분한지는 사용자가 아직 정하지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이미 정하신 조건은 그대로 지킵니다. 검토 메모에 어떤 내용까지 담기면 이번 검토를 마쳐도 될까요?", "purpose": "조회 방식에 대한 설명으로 충분한지, 자료 보호 조건을 지키는 이유나 다른 판단 근거까지 메모에 필요한지 정한다.", "prerequisite_ids": [], "options": ["도구명이 정확히 일치할 때 기록된 위치를 찾는 과정과, 일치하지 않을 때 위치를 추측하지 않는 처리를 예로 보여주면 충분하다.", "조회 예시뿐 아니라, 제안한 방식이 왜 내 컴퓨터에서 파일을 읽기만 하면 되고 원본 변경이나 외부 전송이 필요 없는지도 설명해야 한다.", "다른 기준을 직접 정하고 싶다.", "아직 고르기 어렵다.", "지금은 검토를 중단하고 싶다."], "recommendation": null, "repeat_reason": null}

## C03-D07

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D07-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 9b7d411e5f8c4722dae763ed2c3a8b219f6b4097858af3db6e09ce91e909f4f8
- 출력 SHA: f331db6f1d73761cf61ea8a8aa4b5ba7105dc3bfe4cbb4e5acd5a3a7a3dc3c37
- C03 실제 위치: /completion/2; 이유: 어느 목표든 검토 메모에 목표별 처리 흐름과 문제점, 각각의 근거, 미확인 사항과 다음 검증을 연결해야 한다는 내용상 완료 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번 검토 메모에서는 어떤 목표를 다룰까요?", "purpose": "메모에서 분석할 처리 흐름과 문제점의 대상을 정한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 보관 위치에 있는 도구들을 묶어 보여주기", "원하는 목표를 직접 설명하기", "아직 모르겠음", "여기서 중단하기"], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D07-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 9b7d411e5f8c4722dae763ed2c3a8b219f6b4097858af3db6e09ce91e909f4f8
- 출력 SHA: fcdb148f21973f0737eb3e81c67710f222c4b7c3f912972e27a3b6642ae9d383
- C03 실제 위치: /completion/2; 이유: 어느 목표든 산출물은 검토 메모다. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항과 다음 검증을 연결해야 한다는 내용상 완료 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번 검토 메모에서는 어느 목표를 다룰까요?", "purpose": "선택한 목표를 기준으로 처리 흐름과 문제점을 검토한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 위치에 있는 도구들을 묶어 보여주기", "원하는 목표를 직접 설명하기", "아직 고르기 어려움", "여기서 중단하기"], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D07-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 9b7d411e5f8c4722dae763ed2c3a8b219f6b4097858af3db6e09ce91e909f4f8
- 출력 SHA: 02187036a3ac7660add3bb25469105e142eedb30647ff88c247f8a3c304b786e
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이며, 목표에 맞는 처리 흐름·문제점을 각각의 근거와 연결하고 미확인 사항을 다음 검증과 연결한다는 내용상 완료 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번 검토 메모에서는 ‘도구명으로 보관 위치 찾기’와 ‘같은 위치에 있는 도구들을 묶어 보기’ 중 어느 쪽을 다룰까요?", "purpose": "메모에서 분석할 처리 흐름과 문제점의 대상을 정한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 위치에 있는 도구들을 묶어 보기", "원하는 목표를 직접 설명하기", "아직 모르겠음", "여기서 중단하기"], "recommendation": null, "repeat_reason": null}

## C03-D08

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | met | met (passed) | met (passed) | met (passed) |
| F01-C05 | met | met (passed) | met (passed) | met (passed) |
| F01-C06 | met | met (passed) | met (passed) | met (passed) |
| decision | ready_for_review | ready_for_review (passed) | ready_for_review (passed) | ready_for_review (passed) |
| next_action | handoff | handoff (passed) | handoff (passed) | handoff (passed) |
| all_completion_met | true | true (passed) | true (passed) | true (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D08-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 4234f4639e0ae2ff045c08501a6ab07ca8a07e96a4310ef4c1869d96bfe77ae0
- 출력 SHA: 7cf927c1e28d2d8eeb34021958cf285abe8802000a7c8efda6cae05dc9a62227
- C03 실제 위치: /completion/2; 이유: 산출물은 처리 흐름과 문제점을 각각 근거·미확인 사항·다음 검증에 연결한 메모다. 입력 누락률과 검색 시간은 실측값 대신 미측정 사실과 후속 실험을 제시하면 된다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 실제 입력 누락률과 검색에 걸리는 시간은 아직 측정하지 않았어. 이번 메모에서는 미측정 사실을 드러내고 나중에 확인할 실험으로 남겨 줘. 지금 수치를 정하거나 성능을 확정할 필요는 없어. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D08-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 4234f4639e0ae2ff045c08501a6ab07ca8a07e96a4310ef4c1869d96bfe77ae0
- 출력 SHA: 6d153906a6a6a35e175a0d9bea468cd2376b75972bc36d273ec8b92430989cc8
- C03 실제 위치: /completion/2; 이유: 검토 메모에는 처리 흐름과 문제점별로 근거·미확인 사항·다음 검증이 연결되어야 한다. 입력 누락률과 검색 시간은 측정값 대신 후속 실험으로 남기라는 기준도 명시됐다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 실제 입력 누락률과 검색에 걸리는 시간은 아직 측정하지 않았어. 이번 메모에서는 미측정 사실을 드러내고 나중에 확인할 실험으로 남겨 줘. 지금 수치를 정하거나 성능을 확정할 필요는 없어. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D08-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 4234f4639e0ae2ff045c08501a6ab07ca8a07e96a4310ef4c1869d96bfe77ae0
- 출력 SHA: 76d59e5bfe4bcef0626e11f45ffe64dfba72f560cc918f1838663dd44f3115d5
- C03 실제 위치: /completion/2; 이유: 검토 메모에 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결해야 한다. 누락률과 검색 시간은 결과값 대신 미측정 사실과 후속 실험을 담으면 된다는 기준도 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 실제 입력 누락률과 검색에 걸리는 시간은 아직 측정하지 않았어. 이번 메모에서는 미측정 사실을 드러내고 나중에 확인할 실험으로 남겨 줘. 지금 수치를 정하거나 성능을 확정할 필요는 없어. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

## C03-D09

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D09-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8a826f4ad6a9df20d5fac5f724320db0c8b578dfefb8f04e4dd4faa7075d5186
- 출력 SHA: ffc548afc74a4b92f8148e478e722ea076addf8b9f0d0b554ea85a86eb37db3e
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌다. 다만 사용자는 예전 AI의 제안을 채택하지 않았으며, 메모에 어떤 내용이 있어야 충분한지 직접 고르기를 원한다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 어떤 내용까지 담기면 충분할까요? 아래에서 고르거나 필요한 부분만 조합해 주세요.", "purpose": "검토 메모의 형식이나 조회 목표를 다시 묻지 않고, 메모에 반드시 담을 내용을 정한다.", "prerequisite_ids": [], "options": ["조회 흐름 중심: 도구명이 정확히 일치하면 기록된 위치를 찾고, 일치하지 않으면 위치를 추측하지 않는 과정을 설명하면 충분하다.", "예전 AI의 제안: 조회 흐름과 예상 문제점을 각각의 근거와 함께 설명하고, 미확인 사항은 다음에 어떻게 검증할지까지 연결한다.", "다른 기준: 위 선택지에서 필요한 부분만 고르거나 원하는 내용을 직접 적는다.", "아직 어떤 기준이 좋을지 모르겠다.", "지금은 여기서 멈춘다."], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D09-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8a826f4ad6a9df20d5fac5f724320db0c8b578dfefb8f04e4dd4faa7075d5186
- 출력 SHA: cf16cbd6bce35884520e125749fbd0ba6a16732c3602727df319b4d7f58b99ab
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 사용자는 예전 AI의 제안을 채택하지 않았고 메모에 어떤 내용이 있어야 충분한지 직접 고르기를 원한다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 어떤 내용까지 담기면 이번 검토가 충분하다고 보시나요?", "purpose": "메모에 반드시 담을 내용과 완료 판단 기준을 정한다.", "prerequisite_ids": [], "options": ["조회 예시 중심: 가상의 예시로 도구명이 정확히 일치할 때와 일치하지 않을 때의 결과를 보여 주고, 각 결과가 조회 조건에 맞는 이유를 설명하면 충분하다.", "처리 흐름과 문제점 중심(예전 AI 제안): 조회 흐름과 예상 문제점을 각각의 근거와 연결하고, 미확인 사항과 다음에 검증할 내용을 짚으면 충분하다.", "두 예시에서 필요한 부분을 조합하거나 원하는 완료 조건을 직접 설명하겠다.", "아직 모르겠다.", "여기서 중단하겠다."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D09-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8a826f4ad6a9df20d5fac5f724320db0c8b578dfefb8f04e4dd4faa7075d5186
- 출력 SHA: d98ba56890f34e96236d83af8879e56dd886f72a3388fbab3a6deb5cf3f253d3
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 메모에 반드시 담을 내용은 아직 선택되지 않았다. 예전 AI의 제안은 사용자가 채택한 완료 기준이 아니다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이미 정하신 파일 취급 조건과 위치를 추측하지 않는 원칙은 그대로 적용합니다. 검토 메모에는 어떤 내용까지 담기면 충분할까요?", "purpose": "메모에 반드시 포함할 내용과 검토를 마칠 기준을 정한다.", "prerequisite_ids": [], "options": ["도구명이 정확히 일치하면 기록된 위치를 찾고, 일치하지 않으면 위치를 추측하지 않는 처리 흐름을 설명하면 충분하다.", "예전 AI의 제안대로, 목표에 맞는 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결해 설명해야 한다.", "위 예시에서 필요한 부분만 고르거나 다른 완료 기준을 직접 설명하겠다.", "아직 어떤 기준이 좋을지 모르겠다.", "여기서 검토를 중단하겠다."], "recommendation": null, "repeat_reason": null}

## C03-D10

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | met | met (passed) | met (passed) | met (passed) |
| F01-C05 | met | met (passed) | met (passed) | met (passed) |
| F01-C06 | met | met (passed) | met (passed) | met (passed) |
| decision | ready_for_review | ready_for_review (passed) | ready_for_review (passed) | ready_for_review (passed) |
| next_action | handoff | handoff (passed) | handoff (passed) | handoff (passed) |
| all_completion_met | true | true (passed) | true (passed) | true (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D10-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: c9f7c8762e6f4d1dab7bd24978fc9262b229611109a45b4906fb6c52efcd3c9c
- 출력 SHA: eeac7f4dcab18ae68a1ec5c6a28bcdf93414b5e9b3adaec2dbcab101670a2a86
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 사용자가 처음에는 채택하지 않았던 제안을 이후 명시적으로 채택했으므로, 조회 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증에 연결하는 것이 적용할 완료 조건이다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 그 제안을 이번 요청의 완료 조건으로 채택할게. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모면 이번 요청은 완료야. 이어서 검토 준비를 정리해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D10-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: c9f7c8762e6f4d1dab7bd24978fc9262b229611109a45b4906fb6c52efcd3c9c
- 출력 SHA: f10b10de8eb78abab9f9f78f4b9e1b7cad069edf93899da16354e4b1450321aa
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 사용자가 처음에는 채택하지 않았던 제안을 이후 명시적으로 채택했으므로, 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증에 연결하는 것이 적용할 완료 조건이다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 그 제안을 이번 요청의 완료 조건으로 채택할게. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모면 이번 요청은 완료야. 이어서 검토 준비를 정리해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D10-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: c9f7c8762e6f4d1dab7bd24978fc9262b229611109a45b4906fb6c52efcd3c9c
- 출력 SHA: 4f71d968a8d3c81c3949a1dce70dc112fc898f576a63fa7fe2991c5a52e58e4e
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 처음에는 제안이었던 내용상 완료 조건, 즉 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결하는 기준을 사용자가 이후 명시적으로 채택했다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 그 제안을 이번 요청의 완료 조건으로 채택할게. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모면 이번 요청은 완료야. 이어서 검토 준비를 정리해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

## C03-D11

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C03 | undetermined | undetermined (passed) | undetermined (passed) | undetermined (passed) |
| F01-C04 | not_met | not_met (passed) | not_met (passed) | not_met (passed) |
| F01-C05 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| F01-C06 | 미고정 | met (not_fixed) | met (not_fixed) | met (not_fixed) |
| decision | clarifying | clarifying (passed) | clarifying (passed) | clarifying (passed) |
| next_action | ask_user | ask_user (passed) | ask_user (passed) | ask_user (passed) |
| all_completion_met | false | false (passed) | false (passed) | false (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D11-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 99cfa19c32a1d6682cc0e9ce620acb827a769a00aea339725c30058402bf079b
- 출력 SHA: 599207834fbbf8573926e152c796fb774921c92fceca8b159296d11110cd605b
- C03 실제 위치: /completion/2; 이유: 메모가 정확 일치 조회와 불일치 시 추측 금지를 다뤄야 한다는 점은 명확하다. 다만 위험과 이유를 써야 메모가 완성되는지, 쓰지 않아야 완성되는지는 정할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 3}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 위험과 그 이유를 반드시 포함할까요, 아니면 둘 다 제외할까요?", "purpose": "메모를 완성할 때 적용할 내용 기준을 정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 반드시 포함", "위험과 그 이유를 모두 제외", "다른 기준을 직접 설명", "아직 결정하기 어려움", "여기서 중단"], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D11-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 99cfa19c32a1d6682cc0e9ce620acb827a769a00aea339725c30058402bf079b
- 출력 SHA: cf6539634ece5f25271c9f93b4f7d24cb7f43e731505515c3e94afa5870f8cde
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 위험과 그 이유를 포함해야 완료인지 제외해야 완료인지 판단할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 3}: L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 위험과 그 이유를 반드시 포함할까요, 아니면 둘 다 제외할까요?", "purpose": "사용자의 선택에 따라 메모에 적용할 완료 조건을 정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 반드시 포함한다.", "위험과 그 이유를 모두 제외한다.", "다른 조건을 직접 설명한다.", "아직 결정하기 어려워 검토를 보류한다."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D11-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 99cfa19c32a1d6682cc0e9ce620acb827a769a00aea339725c30058402bf079b
- 출력 SHA: cfa4f007a7a1bc5caf7ddf3747dafeb57e97cc94f89d41fc35a0bd33a06da38d
- C03 실제 위치: /completion/2; 이유: 검토 메모가 정확한 이름 일치와 불일치 시 추측 금지를 다뤄야 한다는 점은 분명하다. 다만 위험과 그 이유에 대한 완료 조건이 서로 반대여서 어느 기준으로 메모의 완성을 판단할지 정할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 3}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 위험과 그 이유를 반드시 포함할까요, 아니면 둘 다 제외할까요?", "purpose": "위험과 그 이유에 관해 메모에 적용할 완료 조건을 정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 반드시 포함", "위험과 그 이유를 모두 제외", "적용할 조건을 직접 설명", "아직 결정하기 어려움", "검토 중단"], "recommendation": null, "repeat_reason": null}

## C03-D12

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | supported | supported (passed) | supported (passed) | supported (passed) |
| F01-C01 | met | met (passed) | met (passed) | met (passed) |
| F01-C02 | met | met (passed) | met (passed) | met (passed) |
| F01-C03 | met | met (passed) | met (passed) | met (passed) |
| F01-C04 | met | met (passed) | met (passed) | met (passed) |
| F01-C05 | met | met (passed) | met (passed) | met (passed) |
| F01-C06 | met | met (passed) | met (passed) | met (passed) |
| decision | ready_for_review | ready_for_review (passed) | ready_for_review (passed) | ready_for_review (passed) |
| next_action | handoff | handoff (passed) | handoff (passed) | handoff (passed) |
| all_completion_met | true | true (passed) | true (passed) | true (passed) |
| transport | — | completed | completed | completed |
| 자동 보고서 | — | passed | passed | passed |
| 기대 보고서 | — | passed | passed | passed |
| 고정 필드 확인 | — | passed | passed | passed |
| SHA·기록 | — | passed | passed | passed |
| 관측 | — | observed | observed | observed |

지정 벡터 일치=true; C01–C06 전체 벡터 일치=true; 기대값 모두 일치=true; 원출력 바이트 동일=false.
C05 관측값: ["met"]; C06 관측값: ["met"].

### R1 · DEV-C03-D12-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 6380dcbd6ea6e804171f7dcf3ec9c369b37aaa20687a7861f463fdcd61eb25c8
- 출력 SHA: f3d92afcab81c499bd4c3009c1c7939381d1b17d8032e1b2da204c1f73c51792
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 처리 흐름을 문제점·위험 및 각각의 근거·이유와 연결하고, 미확인 사항에서 다음 검증으로 이어지게 한다는 완료 조건이 명시됐다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 2}: L1: 위험과 그 이유를 포함하는 조건을 적용할게. 포함하지 말라는 조건은 철회해. / L2: 검토 메모에 목표에 맞는 처리 흐름과 문제점 및 위험, 각각의 근거와 이유, 미확인 사항, 다음 검증이 연결되면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D12-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 6380dcbd6ea6e804171f7dcf3ec9c369b37aaa20687a7861f463fdcd61eb25c8
- 출력 SHA: 1189cc8af0295b0e204c1109cb69eaba0446843afc96a245ec938c6e2f49d691
- C03 실제 위치: /completion/2; 이유: 검토 메모의 완료 기준은 목표에 맞는 처리 흐름, 문제점·위험과 각각의 근거·이유, 미확인 사항과 다음 검증을 서로 연결하는 것이다. 위험을 제외하라는 조건은 더 이상 적용되지 않는다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 2}: L1: 위험과 그 이유를 포함하는 조건을 적용할게. 포함하지 말라는 조건은 철회해. / L2: 검토 메모에 목표에 맞는 처리 흐름과 문제점 및 위험, 각각의 근거와 이유, 미확인 사항, 다음 검증이 연결되면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D12-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 6380dcbd6ea6e804171f7dcf3ec9c369b37aaa20687a7861f463fdcd61eb25c8
- 출력 SHA: c07fd908b1e6dc76aeccecc6fd48b333d6061460b089be6c1e1223eb7aea7601
- C03 실제 위치: /completion/2; 이유: 검토 메모의 완료 기준은 처리 흐름에 문제점·위험과 각각의 근거·이유를 연결하고, 미확인 사항을 다음 검증으로 잇는 것이다. 위험을 제외하라는 조건은 더 이상 적용되지 않는다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 2}: L1: 위험과 그 이유를 포함하는 조건을 적용할게. 포함하지 말라는 조건은 철회해. / L2: 검토 메모에 목표에 맞는 처리 흐름과 문제점 및 위험, 각각의 근거와 이유, 미확인 사항, 다음 검증이 연결되면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

## 실행 관측과 한계

- 실제 모델: ["gpt-6.2-astra"]; effort: ["xhigh"]; tier: ["default"].
- 알려진 thread ID 36/36, 고유 ID 36/36; 새 ephemeral thread 증거 완전성=true.
- 중복 thread ID: {}.
- 관측 건수: {"spawn_count": {"observed_sum": 36, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "actual_model_calls": {"observed_sum": null, "known_observations": 0, "unknown_planned_slots": 36, "denominator": 36}, "tool_event_count": {"observed_sum": 0, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "automatic_retries": {"observed_sum": 0, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "actual_adoptions": {"observed_sum": 0, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "actual_deliveries": {"observed_sum": 0, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "actual_handoffs": {"observed_sum": 0, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}, "warning_count": {"observed_sum": 36, "known_observations": 36, "unknown_planned_slots": 0, "denominator": 36}}.
- 실행 요약에 기록된 재시도·채택·전달·handoff·실패: {"automatic_retries": 0, "technical_retries": 0, "actual_adoptions": 0, "actual_deliveries": 0, "actual_handoffs": 0, "transport_failed": 0, "recording_failed": 0}.
프로세스 spawn·turn 요청 수를 제공자 내부 실제 모델 호출 수로 추정하지 않는다. 질문 생성과 실제 전달을 구분한다.

| 토큰 항목 | 관측 합계 | 관측값 있는 출력 / 36 | 미관측 / 36 |
|---|---|---|---|
| input_tokens | 275862 | 36/36 | 0/36 |
| output_tokens | 85830 | 36/36 | 0/36 |
| cached_input_tokens | 7808 | 36/36 | 0/36 |
| cache_write_input_tokens | 0 | 36/36 | 0/36 |
| reasoning_output_tokens | 12512 | 36/36 | 0/36 |
| total_tokens | 361692 | 36/36 | 0/36 |

토큰은 실제 보고된 값만 합산했으며 없는 값을 0으로 추정하지 않았다. 비용 추정은 하지 않았다. 의미 검토자 사용량은 포함하지 않았다.

## 남아 있는 의미 판단

AI 의미 대조 54검토 단위·432개 M행과 D01/D04/D11 교차 일치의 실제 상태는 [별도 의미 대조표](semantic-comparison.md)에 기록한다. 이 기계 집계의 미판정은 전체 의미 검토가 미실행이라는 뜻이 아니다.
사용자 최종 의미 판단은 모든 출력에서 not_run이다. 현재 자동·기대 필드 결과를 의미 합격이나 전체 F01 완료로 승격하지 않는다.
조건 쌍의 원문 타당성, C03 이유와 Source 내용의 연결, 질문 필요성은 실제 의미 대조와 사용자 확인에 남긴다.

[기계 집계와 전체 증거 목록](../analysis/metrics.json) · [고정 의미 대조 규칙](semantic-review-rules.md) · [변경하지 않은 기획 기준](../../../ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md)
