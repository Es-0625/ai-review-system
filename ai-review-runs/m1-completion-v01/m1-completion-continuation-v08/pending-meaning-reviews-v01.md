# 진행 중 의미 대조 목록0.1

**현재 고정 평가의 원출력·기대값을 유지한다. 아래 목록은 전체 정확성 판정이나 사용자 승인이 아니다.**

| 항목 | 상태 | 정확한 범위와 다음 처리 |
|---|---|---|
| WBC03-D10-SCOPE-U01 | 사용자 확인 요청, 답변 대기 | 현재 wholeflow-baseline-contract-actual-v03의 D10-R1-candidate T001 `/scope/status=unclear` 한 필드. 원문·현행 규칙과 맞는다는 권고이며, 고정 기대 supported와 불일치는 보존한다. |
| D04 첫 쌍의 미래 대조 관련성 | 추가 원문·반복 대조, 사용자 질문은 아직 하지 않음 | 서로 다른 첫 행동의 not_applicable 대 optional 판정. 정의된 입력–기대 출력의 서면 대응 조건에 해당하는지 확인한다. 같은 출력의 재판정 불일치로 확정하지 않는다. |
| D09 첫 쌍의 진행 판단 | 추가 원문·반복 대조, 사용자 질문은 아직 하지 않음 | 실제 분류 결과의 후속 대조를 제안한 후보의 proceed_to_validation과, 쓰임·분류 이유를 확보하는 기준선의 needs_evidence. 실제 첫 행동과 판단을 바꾸는 자료 부족 여부를 함께 본다. |

D10의 [검토 문서](d10-scope-watch-v01.md), [입력·출력·지침 근거](d10-scope-watch-evidence-v01.json), [확인 요청 기록](d10-scope-user-review-request-v01.json)을 연결한다. 답변이 오면 별도 확인 기록으로 남기며 이 대기 기록을 사용자 확인 완료로 덮어쓰지 않는다. D02 확인은 D10으로 확대하지 않았다. 진행 중 기대값·원출력·모델 판정을 수정하지 않는다.

D04는 [상세 대조](d04-relatedness-watch-v01.md), D09는 [첫9종 기록](first-nine-cases-v01.md)에 있다. 서로 다른 허용 행동 때문에 달라진 값과 의미 오류를 구분하고, 해석이 필요한 부분만 원문·실제 출력·권고·지정 필드로 사용자에게 제시한다. 기존 승인 질문을 반복하거나 반복 다수결을 정답으로 쓰지 않는다.

기존 D11 R3-B=undetermined는 이번 전체 흐름의 새 D11과 별개다. 이 목록으로 R3-B, 전체 출력 또는 M1을 승인하지 않는다. 전체 user_final=not_run·approval_expanded=false·M1_complete=false다.
