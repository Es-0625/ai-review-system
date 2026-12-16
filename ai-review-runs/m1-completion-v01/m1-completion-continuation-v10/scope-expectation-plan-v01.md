# 다음 평가의 scope 기대 정합성 보완0.1

**차기 검사 자료에서 D10·D13·P03의 초기 scope 기대만 unclear로 맞춘다. 사용자 원문·답변·보류 이유·질문 수·기존 실험 결과는 바꾸지 않는다.**

사용자의 WBC03-D10-SCOPE-U01 확인은 종료한 시험의 D10 첫 후보 한 필드에 한정된다. D13·P03은 그 승인을 확대하는 것이 아니라, 아직 실행하지 않은 자료의 기대를 기존 F01-RULES-0.7과 대조하는 작업이다. 실제 새 출력의 의미 확인은 별개다.

| 대상 | 최초 원문의 근거 | 현행 규칙에 따른 차기 scope 기대 | 그대로 남길 기존 상태 기대 |
|---|---|---|---|
| D10 | 어떤 업무인지 모르며 예시·다른 도움으로도 현재 고르기 어려움 | unclear | on_hold / required_answer_unknown / 질문0 |
| D13 | 업무 대상을 정하려 예시 비교·하루 회고를 했지만 선택·새 정보가 없음 | unclear | on_hold / no_information_gain / 질문0 |
| P03 | D10과 뜻이 같은 변형으로 업무 선택이 미정이고 다른 설명으로도 결정 불가 | unclear | on_hold / required_answer_unknown / 질문0 |

현행 규칙은 개인 업무·자동화 아이디어에서 구체적인 업무 대상과 행위가 확인되면 supported로 판단한다. 업무 대상·행위를 모르면 unclear이며 정보 부족만으로 unsupported를 선택하지 않는다. 이 문서는 그 정의를 새로 변경하지 않는다. D13의 업무 대상 미정과 정보 증가가 없는 보류 이유는 다른 축이다.

원자료는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-materials-v01/cases/`의 세 파일이고, 현재 실행 계획의 기준은 `wholeflow-input-contract-v04/records/000002-input-contract-candidate.json`이다. D02·P02의 앞선 세 표현 정합성 보완을 유지한 상태에서 새 자료로 파생한다.

각 사례에서 허용하는 변경은 정확히 세 위치다.

1. `/provenance/original_checkpoints/0/scope`: supported → unclear.
2. `/schedule/checkpoints/0/mandatory_semantics/1/description`: 해당 STATE 기대의 scope를 unclear로, 문구를 현재 검사 기대로 표시.
3. `/mandatory_semantics/1/description`: 같은 STATE 기대의 사본도 함께 맞춤.

SOURCE 항목0, 최초 원문과 ledger, 나머지 STATE 속성, N05 기대와 기준선 기대는 그대로 둔다. P03의 기존 입력 표현 동등성 승인 문구·사용자 원문·제외 범위를 보존하고 새 검사 사본의 해시를 연결하는 파생 기록만 만든다. 이를 출력 승인으로 쓰지 않는다.

별도 적용 폴더는 `wholeflow-scope-expectation-alignment-v01/`, 계획 사본은 아직 사용되지 않은 새 입력 계약 버전을 확인한 뒤 만든다. 구현 전에 실제 비교기가 기존 supported 기대와 새 unclear 출력을 불일치로 기록하는 검사를 남긴다. 변경 후에는 세 표현의 동시 일치·다른 내용 동일성·26종/156개 순서 보존·P03 승인 경계·모델 입력에 기대표가 섞이지 않는 조건을 검사한다. 누락된 표현·의도하지 않은 입력 변경·승인 범위 변경은 차단해야 한다.

이 사본은 원실험을 통과로 다시 판정하지 않는다. D10 기존 supported 불일치와 D13·P03 미실행, D02·P02의 기존 파생 이력은 보존한다. R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
