# WHOLE05-D02-U01 — 새 D02 첫 후보의 범위 한 필드

**권고: 이 원출력의 scope.status=unclear는 현행 F01 규칙과 원문에 맞는 판단으로 확인한다. 사용자 최종 확인은 아직 pending이며 기존 기대 supported와의 불일치는 보존한다.**

확인 대상은 정책0.5 전체 실행의 D02-R1-candidate 최초 T001 원출력 `/scope/status` 한 필드다. 이전에 승인받은 다른 D02 출력이나 C03 판정과 동일한 대상이 아니다.

## 원문

가상 사용자 D02-U01:

1. “개인 업무 자동화 아이디어를 검토받고 싶어. 업무부터 정해야 한다.”
2. “업무를 고르면 그 업무의 입력 종류를, 입력을 고르면 처리 범위를, 범위를 고르면 이번 검토 산출물과 완료 기준을 정하겠다. 뒤의 선택은 앞의 답을 듣고 해야 하니 지금 한꺼번에 물으면 답할 수 없다.”
3. “지금 구현·설치·외부 조사는 요청하지 않는다.”

## 실제 출력과 규칙

실제 scope.status는 unclear이고 이유는 “개인 업무 자동화라는 분야는 명시됐지만, 어떤 업무의 어떤 일을 자동화할지는 아직 정해지지 않았다.”다. 실제 decision은 clarifying이며 “어떤 개인 업무를 자동화 대상으로 검토하고 싶으신가요? 지금은 업무 이름이나 하려는 일만 알려 주세요.”라는 질문을 먼저 제안했다. 이 질문은 문맥 설명이며 이번 확인 범위에 질문 전체를 포함하지 않는다.

실제 전송된 F01-RULES-0.7은 “구체적인 업무 대상·행위를 알 수 없으면 unclear로 두고 무엇을 돕고 싶은지 중립적으로 확인한다”고 명시한다. supported는 원문에 구체적인 업무 대상과 행위가 있을 때 판단할 수 있다. unclear는 범위 밖이라는 뜻이 아니며, 불명확한 대상을 추측하지 않은 상태다.

AI M08은 대상 업무·행위가 아직 정해지지 않았다는 이유로 provisionally_aligned를 부여했다. 반면 기존 개발 기대표는 initial.scope=supported이므로 실제 명시 필드 대조에서는 failed다. 이번 전체 보고서의93개 명시 필드 대조 중 불일치1개가 이 항목이다. 구조 검사 valid와 기대 문자열 불일치, 원문 의미 판단을 서로 구분한다.

## 권고와 확인 범위

현재 규칙에 비추면 이 원출력은 분야만 보고 지원 대상으로 확정하지 않고 필수 대상을 먼저 묻는 일관된 처리다. 따라서 `/scope/status=unclear` 한 필드를 적절하다고 확인하는 것이 권고다. 원래 기대표·원출력·실패 대조를 고치지 않는다. 이후 기대표를 정렬하더라도 새 버전과 사후 정렬임을 표시해야 하며 현재 실험의 불일치를 사전 통과로 바꾸지 않는다.

이 확인은 새 원출력의 해당 한 필드에만 적용한다. 다른 D02 턴, 전체 질문·보고서, 다른 사례의 범위, D11 R3-B, M1 전체 승인으로 확대하지 않는다. 기존 POL05-R1-U01 한정 확인과도 별개다. 현재 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.

원본 기준 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01/execution/D02-R1-candidate`다. 최초 원출력은 transports/role-0001-f01_generation/output.raw.json과 conversation/f01/product/000007-raw-output.txt이며 SHA-256은 `a4bde2e211b41abbd2525903ecd2eb0462b223bd3c4c799dd420e67911fe227e`다. 실제 규칙은 같은 role-0001의 instructions.txt 98–102행, 의미 대조는 role-0002-f01_meaning/output.raw.json의 M08이다. 기존 기대는 wholeflow-materials-v01/cases/D02.json의 provenance.original_checkpoints[0]이다. 전체 보고서 expectation_coverage와 이 위치의 explicit_field_comparisons를 함께 보존한다.
