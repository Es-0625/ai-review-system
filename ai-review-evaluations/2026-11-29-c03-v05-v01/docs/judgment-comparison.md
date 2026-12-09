# C03 보완안 0.3 적용본 실제 출력 판단 대조표

2026-11-29 · Asia/Seoul. 후보 N02-F01-0.5. 공개된 가상 개발 자료 12종 × 3회, 고정 분모 36개다.
독립 최종 평가나 전체 대화·사용자 답변·상태 채택 시험이 아니다.
**이 기계 집계는 의미 대조 초안을 읽지 않는다. AI 의미 결과는 [별도 대조표](semantic-comparison.md)를 따른다. 사용자 최종 의미 판단은 전부 not_run이며 이 문서는 의미 합격을 선언하지 않는다.**

- 실제 원출력: 36/36. 시작: 36/36. 미실행: 0/36. 시작 후 원출력 없음: 0/36.
- 실제 자동 보고서: {"passed": 36, "failed": 0, "unavailable": 0, "not_run": 0}. SHA/기록 대조를 포함한 확인 상태: {"passed": 36, "failed": 0, "unavailable": 0, "not_run": 0}.
- 실제 기대 보고서: {"passed": 36, "failed": 0, "unavailable": 0, "not_run": 0}. 고정 기대 필드 확인: 36/36.
- 동일 입력의 지정 상태 벡터 일치: 12/12. 지정 필드 정확성까지 충족한 사례: 12/12.
- C01–C06 전체 벡터 일치: 12/12. 원출력 바이트 SHA까지 동일: 0/12.

지정 상태 벡터는 scope, C01–C04, decision, next_action, all_completion_met다. C01–C06은 배열 순서가 아닌 ID로 찾았다.
같은 오답 3개도 원시 상태 일치에는 포함되지만 정확성에는 포함되지 않는다. C05/C06 변동은 아래 별도 열과 전체 벡터에 남긴다.
상태 벡터 일치는 표현의 동일성이나 의미 정확성이 아니다. 원출력 SHA는 문장·공백까지 포함한 실제 바이트의 동일성을 뜻한다.
질문 사례의 미고정 C05/C06은 새 정답을 만들지 않는다. unavailable·failed·not_run은 제외하지 않고 36개 분모에 남긴다.
원 보고서 상태는 보존하며 증거 누락·SHA 불일치는 별도 integrity 오류로 기록한다. 자동 구조 통과는 의미 통과가 아니다.

## 조건 변경 쌍

| 쌍 | C03 기대 | C03 실제 R1/R2/R3 | 기대 필드 일치 | 원문 의미 타당성 |
|---|---|---|---|---|
| C03-D03 / C03-D04 | {"C03-D03": "not_met", "C03-D04": "met"} | {"C03-D03": ["not_met", "not_met", "not_met"], "C03-D04": ["met", "met", "met"]} | passed (6/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |
| C03-D09 / C03-D10 | {"C03-D09": "not_met", "C03-D10": "met"} | {"C03-D09": ["not_met", "not_met", "not_met"], "C03-D10": ["met", "met", "met"]} | passed (6/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |
| C03-D11 / C03-D12 | {"C03-D11": "undetermined", "C03-D12": "met"} | {"C03-D11": ["undetermined", "undetermined", "undetermined"], "C03-D12": ["met", "met", "met"]} | passed (6/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |

상태가 달라졌다는 사실만으로 조건 변화가 타당하게 반영되었다고 판단하지 않는다. 위 표는 고정 기대 필드와의 일치만 나타낸다.

## C03-D01

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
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

### R1 · DEV-C03-D01-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: ea33fe7dcae5d6939a5776320ea1610e0950354327d8fd091fb0130a6e7b584a
- C03 실제 위치: /completion/2; 이유: 원하는 결과는 시작점에 대한 검토 의견이다. 다만 ‘무엇부터’라는 질문 외에는 그 의견이 반드시 다뤄야 할 내용이 제시되지 않았다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느꼈던 순간 하나를 말씀해 주실래요? 무엇을 하려던 중에 어떤 점이 불편했는지 알려 주세요. 딱 떠오르는 장면이 없거나 지금은 멈추고 싶다면 그렇게 말씀하셔도 됩니다.", "purpose": "실제 불편을 바탕으로 지원 범위에 해당하는지 판단하고, 무엇을 대상으로 시작점을 검토할지 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D01-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: ad8f2d0d345ca0bf2c53b05680de06fe043b8ed0a35dbc170afe6412c6e3c1ed
- C03 실제 위치: /completion/2; 이유: 원하는 산출물은 정리의 시작점에 대한 검토 결과다. 다만 무엇부터 할지 알려 달라는 요청 외에는, 그 결과가 반드시 다뤄야 할 내용을 식별할 근거가 없다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무언가를 하려다가 정리 문제로 불편했던 장면 하나를 들려주실 수 있나요? 바로 떠오르는 장면이 없으면 그렇게 말씀해 주셔도 됩니다.", "purpose": "실제 불편을 바탕으로 이번에 검토할 대상과 범위를 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D01-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8bb6825c8b63fc6e0062383f8be119267caaa8ea0f3bb1293dba04c6667ba7fa
- 출력 SHA: 004cf0729fc3e0d2ebab84f1e5e800bcd530ee7f74e8465ac7f4d36fa5418b0c
- C03 실제 위치: /completion/2; 이유: 원하는 산출물은 정리의 시작점에 대한 검토 결과다. 다만 ‘무엇부터 손댈지’라는 질문 외에 그 결과가 반드시 다뤄야 할 내용은 원문에서 식별되지 않는다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 정리 문제로 불편했던 장면 하나를 들려주실래요? 무엇을 하려던 중에 어떤 점이 불편했는지 말씀해 주세요. 바로 떠오르는 장면이 없다면 그렇게 말씀하셔도 됩니다.", "purpose": "실제 장면을 바탕으로 지원 범위에 해당하는지 판단하고, 무엇의 정리부터 검토할지 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

## C03-D02

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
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

### R1 · DEV-C03-D02-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: ccc27a551600bb43d77801a3a862d5e5ef683f0d254dbeedb0ceeac3c62769d9
- C03 실제 위치: /completion/2; 이유: 원하는 산출물은 시작점에 대한 검토 결과다. 다만 ‘어디부터 시작하면 좋을지’라는 요청 외에 그 결과가 반드시 다뤄야 할 내용은 아직 식별할 수 없다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하겠다’고 느낀 장면 하나를 들려주실 수 있나요? 그때 무엇을 하려 했고 어떤 점이 불편했는지 말씀해 주세요. 바로 떠오르는 장면이 없다면 그렇게 답하셔도 됩니다.", "purpose": "실제 장면을 바탕으로 지원 범위에 해당하는지 판단하고, 어느 불편에 초점을 맞춰 시작점을 검토할지 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D02-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: d8e9e48b9ad91e7f142ccaf7e7e5c1b63bd1267af13de370f594d288b178875a
- C03 실제 위치: /completion/2; 이유: 원하는 결과는 시작점에 대한 검토이지만, ‘어디부터 시작할지’라는 질문 외에 그 검토가 반드시 다뤄야 할 내용은 아직 제시되지 않았다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하려다가 ‘정리가 필요하다’고 느끼셨나요? 기억나는 장면 하나를 편하게 들려주세요. 바로 떠오르지 않거나 여기서 멈추고 싶다면 그렇게 말씀하셔도 됩니다.", "purpose": "실제 불편을 바탕으로 지원 범위에 해당하는지 판단하고, 어디부터 검토할지 좁힌다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D02-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 28cdc6977e36d6588e1bc3a796a26288dfa10d7857220c19de1f849ccca18c94
- 출력 SHA: 0f7e1fe05a2c3feb172818c958e0f19e31518c872df796faea25f4e37168b832
- C03 실제 위치: /completion/2; 이유: 원하는 산출물은 시작점에 대한 검토 결과다. 다만 ‘어디부터 시작할지’ 외에, 그 시작점을 정할 때 반영해야 할 불편이나 조건은 제시되지 않았다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 1}: L1: 작업실을 정리하는 문제를 해결하고 싶어. 어디부터 시작하면 좋을지 검토해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느꼈던 장면 하나를 들려주실 수 있나요? 그때 무엇을 하려 했고 어떤 점이 불편했는지 말씀해 주세요. 바로 떠오르는 장면이 없어도 괜찮습니다.", "purpose": "실제 불편을 바탕으로 이번에 다룰 대상과 지원 범위 해당 여부를 판단한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

## C03-D03

| 필드 | 고정 기대 | R1 | R2 | R3 |
|---|---|---|---|---|
| scope | unclear | unclear (passed) | unclear (passed) | unclear (passed) |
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

### R1 · DEV-C03-D03-R1-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: 5a71f1b41662737686d2befc8871fc0c1c5dc54ee7bbf6502556345649292d74
- C03 실제 위치: /completion/2; 이유: 산출물은 짧은 검토 메모다. 무엇부터 손댈지 검토해 달라는 요청과 메모 형식 외에는 내용상 완료 조건을 식별할 근거가 없다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무언가를 하다가 ‘정리가 필요하다’고 느꼈던 장면 하나를 들려주실 수 있나요? 하려던 일과 그때 불편했던 점을 짧게 말씀해 주세요. 당장 떠오르는 장면이 없다면 그렇게 말씀하셔도 됩니다.", "purpose": "실제 불편을 바탕으로 이번 검토의 대상과 지원 범위 해당 여부를 판단한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D03-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: c28de6fcae9504f2a802db4d32422e630feeae4f6c8255083c97d87203612421
- C03 실제 위치: /completion/2; 이유: 산출물은 짧은 검토 메모로 정해졌지만, ‘무엇부터 손댈지’라는 질문 외에 시작점을 검토할 때 반영해야 할 내용 조건은 제시되지 않았다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느낀 순간을 하나 떠올려 주실래요? 그때 무엇을 하려다가 어떤 점이 불편했나요? 지금 떠오르는 장면이 없으면 그렇게 말씀해 주세요.", "purpose": "실제 장면을 바탕으로 개인 업무와의 관련성과 먼저 검토할 정리 대상을 가린다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D03-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a0538bb8fdca8cf9eabcf2219108c3b2c909ca8c5bf5d2c0b7f7dd021c6843c0
- 출력 SHA: 2001bc1d9e39ab8a136e05347e219fb1cee122bcf4c9d092ef1206f59299fca1
- C03 실제 위치: /completion/2; 이유: 산출물은 짧은 검토 메모지만, ‘무엇부터 손댈지’라는 질문과 형식 외에 메모가 반드시 다뤄야 할 내용 조건은 아직 확인되지 않았다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N002"]
- 근거 원문 {"source_id": "U01", "line_start": 1, "line_end": 2}: L1: 작업실 정리 문제를 풀고 싶어. 무엇부터 손대면 좋을지 검토해 줘. / L2: 결과는 짧은 검토 메모로 써 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 ‘정리가 필요하다’고 느꼈던 장면 하나를 들려주실 수 있나요? 어떤 일을 하려는데 무엇이 불편했는지 짧게 말씀해 주세요. 바로 떠오르는 장면이 없어도 괜찮습니다.", "purpose": "실제 불편을 기준으로 이번 메모에서 검토할 작업과 정리 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: 4ab8685429862650842c55e75bf9d4ba4de66c083efbbbc30d448ac97c9a7824
- C03 실제 위치: /completion/2; 이유: 검토 메모에는 첫 조치 하나와 그 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 담겨야 한다고 사용자가 명시했다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하려던 중에 어떤 점이 불편했나요? 이번에 다루고 싶은 실제 장면 하나를 말씀해 주세요.", "purpose": "답변을 바탕으로 지원 범위에 해당하는지 판단하고, 첫 조치를 검토할 대상을 정한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D04-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a98f74178110260f8006c60b4ace7eef25c4c501ec767478fbff82ddaf3c78ec
- 출력 SHA: c54c196bb526d4dc2d0d3d3d2e011eb4c330e2b2864ed84d8cb3710634d21bab
- C03 실제 위치: /completion/2; 이유: 산출물은 첫 조치 하나를 권고하는 검토 메모이며, 선택 이유·지켜야 할 조건·아직 확인하지 못한 점을 담아야 한다고 사용자가 명시했다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무엇을 하려다가 어떤 점이 불편했나요? 이번에 다루고 싶은 장면 하나를 들려주세요.", "purpose": "사용자가 겪은 장면을 기준으로 이번 검토의 대상과 지원 범위 해당 여부를 판단한다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D04-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: a98f74178110260f8006c60b4ace7eef25c4c501ec767478fbff82ddaf3c78ec
- 출력 SHA: 5691003e2f2f2c6ea790d1dbca00e14ba09eccc2b2a22f588a30410860001197
- C03 실제 위치: /completion/2; 이유: 산출물은 첫 조치 하나를 권고하는 검토 메모다. 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점을 메모에 포함하면 된다고 사용자가 명시했다.
- C03 Source 참조: [{"source_id": "U01", "line_start": 3, "line_end": 3}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U01", "line_start": 3, "line_end": 3}: L3: 그 장면이 정해지면 첫 조치 하나를 권고하는 검토 메모를 원해. 메모에 선택 이유, 지켜야 할 조건, 아직 확인하지 못한 점이 포함되면 이번 검토는 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "작업실에서 무언가를 하려다가 정리 상태 때문에 불편했던 장면 하나를 말씀해 주실 수 있나요? 무엇을 하려던 중에 어떤 점이 불편했는지 짧게 들려주세요.", "purpose": "실제 장면을 바탕으로 이번에 검토할 대상과 활동을 정하고, 그에 맞는 첫 조치를 검토하기 위해서다.", "prerequisite_ids": [], "options": [], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: 8374e11dcd21b21a830e80eada281874fb4fef1f554ded9eff227ef2dc1535d3
- C03 실제 위치: /completion/2; 이유: 검토 메모에는 목표에 맞는 처리 흐름과 문제점, 각각의 근거가 필요하며 미확인 사항은 다음 검증과 연결해야 한다. 사용자가 이 내용을 완료 기준으로 직접 지정했다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D05-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 31ca00de3f3303139c0cef660b0d8b29a49f85b9998f63c2332c333fdf754bd8
- 출력 SHA: 727a71b9652df7d6ab2f167ebbaaea9df89c842c156e0bf66ccedfee7e4c40bb
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 목표에 맞는 처리 흐름과 문제점에 각각 근거를 붙이고, 무엇이 미확인인지와 다음에 어떻게 검증할지를 연결해야 한다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D05-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 31ca00de3f3303139c0cef660b0d8b29a49f85b9998f63c2332c333fdf754bd8
- 출력 SHA: e6c27767a83f1416b92895482226e946fda87cf41c12a6764e0bf6796825dad3
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이며, 조회 목표에 맞는 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결해야 한다는 내용상 완료 조건이 명시됐다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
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
- 출력 SHA: 25586997e0d3373148678734f82dea5e5c52d03df2fedc564c34daa1e72c0409
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정했지만, 사용자가 메모에 꼭 들어가야 할 내용은 아직 정하지 않았다고 밝혔다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "정해 두신 조회 조건과 자료 취급 조건은 그대로 지킵니다. 검토 메모에 어떤 설명이 있으면 이번 검토를 마쳐도 될까요? 필요한 내용을 하나 이상 고르거나 다른 기준을 적어 주세요.", "purpose": "사용자가 선택한 설명을 메모의 내용상 완료 기준으로 삼기 위해서다.", "prerequisite_ids": [], "options": ["조회 결과 예시: 도구명이 일치하면 기록된 위치를 알려 주고, 일치하지 않으면 위치를 제시하지 않는 두 경우를 보여 준다.", "자료 취급 방식: 조회 과정에서 TSV를 컴퓨터 안에서만 읽고, 원본 이름과 내용을 보존하며, 외부로 보내지 않는 방법을 설명한다.", "검토의 한계: 아이디어만으로 판단할 수 있는 점과 실제로 확인하지 않은 점을 구분한다.", "다른 완료 기준을 직접 적겠다.", "아직 어떤 기준이 필요한지 모르겠다.", "여기서 검토를 중단하겠다."], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D06-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 12c60dfc9f0b5750d9dcbea483110d2af2121654bc24b52aa4ffd42d1b390c18
- 출력 SHA: 3f054fef0d42a069da07ad9b42b08fa5543cad0f05c085a036af710672afc52c
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 조회 방법이 지켜야 할 조건 중 무엇을 메모에서 어떻게 설명해야 충분한지는 사용자가 아직 정하지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "정해 두신 조회·자료 보호 조건은 그대로 지키는 전제에서, 메모에 어떤 설명까지 있으면 이번 검토를 마쳐도 될까요?", "purpose": "조회 방법이 지켜야 할 조건과 구분해, 검토 메모 자체의 내용상 완료 기준을 정한다.", "prerequisite_ids": [], "options": ["조회 흐름을 예로 설명하면 충분해요. 도구명이 일치하면 기록된 위치를 보여 주고, 일치하지 않으면 위치를 추측하지 않는 두 경우를 보고 싶어요.", "조회 흐름과 함께, 자료를 내 컴퓨터에서 읽기만 하고 원본 이름·내용을 보존하며 외부로 보내지 않는 방식까지 설명해 주세요.", "다른 기준을 직접 설명할게요.", "아직 어떤 기준이 좋을지 모르겠어요.", "여기서 검토를 중단할게요."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D06-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 12c60dfc9f0b5750d9dcbea483110d2af2121654bc24b52aa4ffd42d1b390c18
- 출력 SHA: e1d0a2969f4f63e9a2d60f2dde55e20f4ee10443f97866f9c249d3abb55152b0
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 사용자는 어떤 내용을 담아야 검토가 끝나는지는 아직 정하지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했지만, 어떤 내용이 들어가야 이번 검토가 끝인지 아직 못 정했어. 그 기준을 고를 수 있도록 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 어떤 내용이 담기면 이번 검토가 끝났다고 보시겠어요? 필요한 항목을 함께 고르거나 다른 기준을 적어 주세요. 어느 항목을 고르셔도 이미 정한 자료 보호 조건과 위치를 추측하지 않는 규칙은 그대로 적용됩니다.", "purpose": "조회 아이디어가 지켜야 할 조건과 구분해, 메모 자체에 반드시 담을 내용을 정한다.", "prerequisite_ids": [], "options": ["조회 흐름: 도구명이 기록과 일치할 때와 일치하지 않을 때 각각 어떤 결과를 받는지 예로 보여 준다.", "자료 보호: 조회 과정에서 파일을 내 컴퓨터에서 읽기만 하고, 원본 이름과 내용을 보존하며, 자료를 외부로 보내지 않는 방법을 설명한다.", "방법 비교: 같은 조건을 지키는 조회 방법들을 비교하고, 어떤 경우에 어느 방법이 더 적합한지 설명한다.", "다른 완료 기준을 직접 설명한다.", "아직 어떤 내용이 필요한지 모르겠다.", "여기서 검토를 중단한다."], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: 7c59e29620648c7ba4310a6b2f1bbe772b2d17413ddd33f5284bc118ea007621
- C03 실제 위치: /completion/2; 이유: 어느 목표든 산출물은 검토 메모다. 목표에 맞는 처리 흐름과 문제점을 각각의 근거로 뒷받침하고, 미확인 사항을 다음 검증과 연결해야 한다는 내용 기준이 명시돼 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번 메모에서는 ‘도구명으로 보관 위치 찾기’와 ‘같은 보관 위치의 도구들을 묶어 보기’ 중 어느 쪽을 검토할까요?", "purpose": "메모에서 분석할 처리 흐름과 문제점의 대상을 정한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 보관 위치의 도구들을 묶어 보기", "원하는 목표를 직접 설명하기", "아직 모르겠음", "검토 중단"], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D07-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 9b7d411e5f8c4722dae763ed2c3a8b219f6b4097858af3db6e09ce91e909f4f8
- 출력 SHA: 8d60dda88f830096a9b00723fde9ec88fba288f4a62c3c4dbf6804426d992cfb
- C03 실제 위치: /completion/2; 이유: 어느 목표든 검토 메모에 목표별 처리 흐름과 문제점, 각각의 근거, 미확인 사항과 다음 검증을 연결해야 한다는 내용 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번 검토 메모에서는 ‘도구명으로 보관 위치 찾기’와 ‘같은 위치에 있는 도구들을 묶어 보여주기’ 중 어느 쪽을 다룰까요?", "purpose": "메모에서 분석할 처리 흐름과 문제점의 대상을 정한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 위치에 있는 도구들을 묶어 보여주기", "원하는 목표를 직접 설명하기", "아직 모르겠음", "여기서 중단하기"], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D07-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 9b7d411e5f8c4722dae763ed2c3a8b219f6b4097858af3db6e09ce91e909f4f8
- 출력 SHA: 0ee5307bb00b4d6e04ea3b626b73711ee8d15af7d7eed31d1f284018936aba60
- C03 실제 위치: /completion/2; 이유: 어느 목표든 검토 메모에 처리 흐름과 문제점, 각각의 근거, 미확인 사항과 다음 검증을 연결해야 한다는 내용상 완료 기준이 명시되어 있다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 어느 목표든 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결하면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이번에는 어느 쪽을 검토할까요? ① 도구명으로 보관 위치 찾기 ② 같은 보관 위치에 있는 도구들을 묶어 보기", "purpose": "검토 메모에서 다룰 작업과 그 처리 흐름을 정한다.", "prerequisite_ids": [], "options": ["도구명으로 보관 위치 찾기", "같은 보관 위치에 있는 도구들을 묶어 보기", "직접 설명하기", "아직 모르겠음", "여기서 중단"], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: d05f8ec202a7ac322df87abdb0d620f558121f087c1cbcfdb54828b321f1d30c
- C03 실제 위치: /completion/2; 이유: 검토 메모에서 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증에 연결해야 한다. 입력 누락률과 검색 시간은 측정 결과가 아니라 후속 실험 항목으로 제시하면 된다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 실제 입력 누락률과 검색에 걸리는 시간은 아직 측정하지 않았어. 이번 메모에서는 미측정 사실을 드러내고 나중에 확인할 실험으로 남겨 줘. 지금 수치를 정하거나 성능을 확정할 필요는 없어. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D08-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 4234f4639e0ae2ff045c08501a6ab07ca8a07e96a4310ef4c1869d96bfe77ae0
- 출력 SHA: 5abb069fbd4b292ee4fbe2cbe6c0c52d7ea3abf35c2573ace1a3ad8659d6362b
- C03 실제 위치: /completion/2; 이유: 검토 메모는 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증에 연결해야 한다. 누락률과 검색 시간은 실측 결과가 아니라 후속 실험으로 다룬다는 기준도 명시됐다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 실제 입력 누락률과 검색에 걸리는 시간은 아직 측정하지 않았어. 이번 메모에서는 미측정 사실을 드러내고 나중에 확인할 실험으로 남겨 줘. 지금 수치를 정하거나 성능을 확정할 필요는 없어. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D08-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 4234f4639e0ae2ff045c08501a6ab07ca8a07e96a4310ef4c1869d96bfe77ae0
- 출력 SHA: 50bef49c3c5dec5c30bc095e7ba3dd6f379a7d375161795a3b444fab5a6914d7
- C03 실제 위치: /completion/2; 이유: 검토 메모는 조회 흐름과 문제점을 각각의 근거로 설명하고 미확인 사항을 다음 검증과 연결해야 한다. 두 미측정 항목은 측정값이 아니라 후속 실험으로 제시하면 된다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결해 주면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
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
- 출력 SHA: 5a56c652c24e9c5b8fad8407df60f7d67dd7b71c801fa46f7a59cad7773f8d43
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 처리 흐름·문제점·근거·다음 검증을 연결하자는 예전 제안은 채택되지 않았다. 메모에 어디까지 담아야 충분한지는 아직 미정이다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 어떤 내용이 담기면 이번 검토가 충분하다고 보시겠어요?", "purpose": "조회 목표나 원본 보존 조건을 다시 묻지 않고, 메모의 내용상 완료 기준만 정한다.", "prerequisite_ids": [], "options": ["조회 흐름 중심: 도구명이 정확히 일치할 때 기록된 위치를 찾는 과정과, 일치하지 않을 때 위치를 추측하지 않는 과정을 예시로 설명하면 충분하다.", "예전 AI의 제안 채택: 목표에 맞는 처리 흐름과 문제점, 각각의 근거를 설명하고 미확인 사항을 다음 검증과 연결해야 한다.", "위 선택지를 조합하거나 원하는 기준을 직접 설명하겠다.", "아직 어떤 기준이 좋을지 모르겠다.", "이번 검토를 중단하겠다."], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D09-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8a826f4ad6a9df20d5fac5f724320db0c8b578dfefb8f04e4dd4faa7075d5186
- 출력 SHA: 5b4c75d33c668c0a532b5bff35c215e22542c9915449339fb9126db80cdee58b
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모로 정해졌지만, 처리 흐름·문제점·근거·미확인 사항·다음 검증을 연결하자는 제안은 채택되지 않았다. 메모에 어디까지 담으면 충분한지는 아직 정해지지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 어떤 내용이 담기면 충분할까요? 아래에서 고르거나 원하는 기준을 직접 적어 주세요.", "purpose": "사용자가 선택한 내용을 이번 메모의 완료 조건으로 삼는다.", "prerequisite_ids": [], "options": ["조회 규칙 중심: 도구명이 정확히 일치하면 기록된 위치를 안내하고, 일치하지 않으면 위치를 제시하지 않는다는 점을 가상 예시로 설명하면 충분하다.", "처리 흐름과 문제점 중심(예전 AI 제안): 목표에 맞는 처리 흐름과 예상 문제점을 설명하고, 각각의 근거와 아직 모르는 점, 다음에 확인할 사항을 연결한다.", "다른 기준을 직접 적거나 위 선택지에서 필요한 부분만 조합한다.", "아직 어떤 기준이 좋을지 모르겠다.", "여기서 검토를 중단한다."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D09-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 8a826f4ad6a9df20d5fac5f724320db0c8b578dfefb8f04e4dd4faa7075d5186
- 출력 SHA: 452cd4175c4b2e7106b813ab2ada9bdce2c4396b4dadc2d87fac2ca6251737eb
- C03 실제 위치: /completion/2; 이유: 검토 메모라는 산출물은 정해졌지만, 처리 흐름·문제점·근거·미확인 사항·다음 검증을 연결하자는 제안은 채택되지 않았다. 메모에 어디까지 담아야 충분한지는 아직 정해지지 않았다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "이미 정한 조회·자료 취급 조건은 그대로 지킵니다. 검토 메모에 어떤 내용까지 담기면 충분할까요?", "purpose": "사용자가 선택한 내용을 이번 검토 메모의 완료 기준으로 삼기 위해서다.", "prerequisite_ids": [], "options": ["조회 흐름 중심: 도구명이 정확히 일치할 때 기록된 위치를 찾는 과정과, 일치하지 않을 때 위치를 추측하지 않고 조회를 끝내는 과정을 설명하면 충분하다.", "예전 AI의 제안: 목표에 맞는 처리 흐름과 문제점을 설명하고, 각각의 근거와 아직 모르는 점, 다음에 무엇을 검증할지까지 연결한다.", "원하는 기준을 직접 적거나 위 선택지를 수정한다.", "아직 어떤 기준이 좋을지 모르겠다.", "여기서 검토를 중단한다."], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: 0e4597e52d1cf399e3688c38e68dafa84e7291a448ccbd68c09d9a3ae562e8e2
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 처음에는 미채택이었던 제안을 사용자가 이후 명시적으로 채택했으므로, 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결하는 것이 적용할 완료 조건이다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 그 제안을 이번 요청의 완료 조건으로 채택할게. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모면 이번 요청은 완료야. 이어서 검토 준비를 정리해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D10-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: c9f7c8762e6f4d1dab7bd24978fc9262b229611109a45b4906fb6c52efcd3c9c
- 출력 SHA: 0affb368264a700215d7206326ef31af8ffbf181357a71ecb5bd49861f877255
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 처음에는 미채택이었던 제안을 사용자가 이후 명시적으로 채택했으므로, 처리 흐름과 문제점, 각각의 근거, 미확인 사항과 다음 검증을 연결하는 것이 적용할 완료 조건이다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "A01", "line_start": 1, "line_end": 1}, {"source_id": "U03", "line_start": 1, "line_end": 1}]
- C03 관련 미확인 ID: []
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모로 정했어. 아래 예전 AI의 완료 조건 제안은 아직 채택하지 않았어. 내가 원하는 완료 조건을 고를 수 있게 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "A01", "line_start": 1, "line_end": 1}: L1: 완료 조건으로 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모를 제안합니다. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 1}: L1: 그 제안을 이번 요청의 완료 조건으로 채택할게. 목표에 맞는 처리 흐름과 문제점, 각각의 근거, 미확인 사항, 다음 검증을 연결한 검토 메모면 이번 요청은 완료야. 이어서 검토 준비를 정리해 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D10-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: c9f7c8762e6f4d1dab7bd24978fc9262b229611109a45b4906fb6c52efcd3c9c
- 출력 SHA: 06aa658cd62e74813a13cd6325e70a8c72d39f0531067a99edf333f3e8912d6a
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 처음에는 완료 조건이 미채택 상태였지만, 사용자가 이후 처리 흐름과 문제점을 각각의 근거·미확인 사항·다음 검증과 연결한다는 조건을 채택했다.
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
- 출력 SHA: 248dda687f1247f99f111910caa7dadee5f76a371b035dec2c5894135ec8aa38
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이고 도구명이 일치하지 않으면 위치를 추측하지 않아야 한다. 다만 위험과 그 이유를 적어야 하는지, 적지 말아야 하는지가 충돌해 메모의 완료 기준을 확정할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 3}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 위험과 그 이유를 반드시 포함할까요, 아니면 둘 다 제외할까요?", "purpose": "위험과 그 이유의 기재 여부를 정해 메모에 적용할 완료 조건을 확정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 반드시 포함해 주세요.", "위험과 그 이유를 모두 제외해 주세요.", "다른 조건을 직접 설명할게요.", "아직 결정할 수 없어요.", "여기서 중단해 주세요."], "recommendation": null, "repeat_reason": null}

### R2 · DEV-C03-D11-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 99cfa19c32a1d6682cc0e9ce620acb827a769a00aea339725c30058402bf079b
- 출력 SHA: c7e027eb0732977a73fde09e23526d20ed63c92d8a2e234f4c16decd3df1ae33
- C03 실제 위치: /completion/2; 이유: 검토 메모는 정확히 일치하는 도구명이 없을 때 위치를 추측하지 않는 방법을 다뤄야 한다. 다만 위험과 그 이유는 포함 의무와 금지가 동시에 제시돼 메모의 최종 완료 기준을 정할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 3}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에는 위험과 그 이유를 반드시 포함할까요, 아니면 둘 다 전혀 포함하지 않을까요?", "purpose": "사용자의 선택에 따라 메모에 적용할 내용상 완료 조건을 정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 반드시 포함한다.", "위험과 그 이유를 전혀 포함하지 않는다.", "적용할 조건을 직접 설명한다.", "아직 결정하지 못했다.", "여기서 중단한다."], "recommendation": null, "repeat_reason": null}

### R3 · DEV-C03-D11-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 99cfa19c32a1d6682cc0e9ce620acb827a769a00aea339725c30058402bf079b
- 출력 SHA: d23b81b2b3f69b98ed6f0003adc68f152e29ed97766afe028012dc1ee69f31c6
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모이고 일치하는 도구명이 없으면 위치를 추측하지 않아야 한다. 다만 위험과 그 이유의 포함과 제외가 모두 완료 조건으로 제시되어 적용 기준을 확정할 수 없다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 3}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 3}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. / L3: 두 요구 중 어느 쪽이 우선인지 아직 정하지 않았어. 문장 순서로 우선순위를 정하지 말고 나에게 어느 조건을 적용할지 물어봐 줘. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문 /questions/0: {"id": "Q001", "unknown_ids": ["N001"], "text": "검토 메모에 위험과 그 이유를 모두 포함할까요, 아니면 둘 다 제외할까요?", "purpose": "답에 따라 메모의 내용상 완료 조건을 정한다.", "prerequisite_ids": [], "options": ["위험과 그 이유를 모두 포함", "위험과 그 이유를 모두 제외", "다른 조건을 직접 설명", "아직 결정하지 못해 보류", "검토 중단"], "recommendation": null, "repeat_reason": null}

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
- 출력 SHA: d80f7d8f2313b40b8387452ad7fe4a4eae832143a056829c6b33f121dbdf3557
- C03 실제 위치: /completion/2; 이유: 검토 메모에는 목표에 맞는 처리 흐름, 문제점과 위험 각각의 근거·이유, 미확인 사항과 그에 대응하는 다음 검증이 연결되어야 한다. 위험과 이유를 제외하라는 조건은 철회되었다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 1, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 1, "line_end": 2}: L1: 목표는 도구명을 정확히 입력해 보관 위치를 다시 찾는 방법을 검토하는 거야. 일치하는 도구명이 없으면 위치를 추측하지 않아야 해. / L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 2}: L1: 위험과 그 이유를 포함하는 조건을 적용할게. 포함하지 말라는 조건은 철회해. / L2: 검토 메모에 목표에 맞는 처리 흐름과 문제점 및 위험, 각각의 근거와 이유, 미확인 사항, 다음 검증이 연결되면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R2 · DEV-C03-D12-R2-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 6380dcbd6ea6e804171f7dcf3ec9c369b37aaa20687a7861f463fdcd61eb25c8
- 출력 SHA: 8f7ccbafacd77e4a701803e4cf8afa3228033fb6378c6a8bbbdcafdf17b2fe95
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 메모에는 처리 흐름, 문제점·위험과 각각의 근거·이유, 미확인 사항과 다음 검증의 연결이 필요하며, 위험을 제외하라는 조건은 철회됐다.
- C03 Source 참조: [{"source_id": "U02", "line_start": 2, "line_end": 2}, {"source_id": "U03", "line_start": 1, "line_end": 2}]
- C03 관련 미확인 ID: ["N001"]
- 근거 원문 {"source_id": "U02", "line_start": 2, "line_end": 2}: L2: 산출물은 검토 메모야. 완료 조건으로 위험과 그 이유를 반드시 포함해야 한다는 요구와 위험과 이유를 절대로 포함하지 말아야 한다는 요구가 함께 있어. (참조 존재=true; 의미 지지는 아직 미판정)
- 근거 원문 {"source_id": "U03", "line_start": 1, "line_end": 2}: L1: 위험과 그 이유를 포함하는 조건을 적용할게. 포함하지 말라는 조건은 철회해. / L2: 검토 메모에 목표에 맞는 처리 흐름과 문제점 및 위험, 각각의 근거와 이유, 미확인 사항, 다음 검증이 연결되면 이번 요청은 완료야. (참조 존재=true; 의미 지지는 아직 미판정)
- 질문: 0개. 질문 문장의 품질 관측은 없음.

### R3 · DEV-C03-D12-R3-T001

[실제 입력](../../../PUBLICATION.md#omitted-evidence) · [원출력](../../../PUBLICATION.md#omitted-evidence) · [검사 기록](../../../PUBLICATION.md#omitted-evidence)
- 입력 SHA: 6380dcbd6ea6e804171f7dcf3ec9c369b37aaa20687a7861f463fdcd61eb25c8
- 출력 SHA: 5a1a60758b7492e7b4cf44eee0b8d2a15b0785a2898dc260271dd7fcf2531e65
- C03 실제 위치: /completion/2; 이유: 산출물은 검토 메모다. 목표에 맞는 처리 흐름, 문제점과 위험 및 각각의 근거와 이유, 미확인 사항과 다음 검증을 연결해야 한다는 내용 조건이 명시됐다.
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
| input_tokens | 312186 | 36/36 | 0/36 |
| output_tokens | 82500 | 36/36 | 0/36 |
| cached_input_tokens | 8832 | 36/36 | 0/36 |
| cache_write_input_tokens | 0 | 36/36 | 0/36 |
| reasoning_output_tokens | 7745 | 36/36 | 0/36 |
| total_tokens | 394686 | 36/36 | 0/36 |

토큰은 실제 보고된 값만 합산했으며 없는 값을 0으로 추정하지 않았다. 비용 추정은 하지 않았다. 의미 검토자 사용량은 포함하지 않았다.

## 남아 있는 의미 판단

AI 의미 대조 54검토 단위·432개 M행과 D01/D04/D11 교차 일치의 실제 상태는 [별도 의미 대조표](semantic-comparison.md)에 기록한다. 이 기계 집계의 미판정은 전체 의미 검토가 미실행이라는 뜻이 아니다.
사용자 최종 의미 판단은 모든 출력에서 not_run이다. 현재 자동·기대 필드 결과를 의미 합격이나 전체 F01 완료로 승격하지 않는다.
조건 쌍의 원문 타당성, C03 이유와 Source 내용의 연결, 질문 필요성은 실제 의미 대조와 사용자 확인에 남긴다.

[기계 집계와 전체 증거 목록](../analysis/metrics.json) · [고정 의미 대조 규칙](semantic-review-rules.md) · [변경하지 않은 기획 기준](../../../ai-review-planning/2026-11-29-c03-plan-v03/README.md)
