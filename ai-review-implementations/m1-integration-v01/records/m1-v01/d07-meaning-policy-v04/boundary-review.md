# 미래 비교 경계 대조 — 정책 0.4

이번 변경은 첫 행동에서 미래 활용 의도와 직접 대조 제안의 관계를 구체화한다. 판정은 적용 여부 → 현재 필수 여부 → 의도 → 제안 명확성의 순서를 유지한다. 현재 원문 요구와 출력의 첫 행동 전체 근거를 구별하고, 기존 reason 안에서 미래 실제 결과의 역할·대조 상대의 역할·둘을 대조하도록 제안한 행위를 연결한다. 빠진 관계를 활용 목적이나 효용이라는 속성으로 채우지 않는다. 이는 일반 명세 보완이며 아래 원출력의 답을 모델에게 제공하는 규칙이 아니다.

| 보호한 근거 | 원문 위치와 대조 | 유지하는 한계 |
|---|---|---|
| D07-U03 R1 후보 | 원출력 ACT-0001 `/decision_changes/0/condition`은 로컬에서 생성한 후보도 같은 도움을 주는지 확인하는 후속 검증을 검토한다. 전체 첫 행동의 현재 관찰은 수작업 후보 전후의 판단이다. | 향후 생성 결과의 활용 의도는 확인되어도 효과를 다시 관찰한다는 뜻과 결과를 특정 상대와 직접 대조한다는 뜻 사이에 해석이 남는다. 기존 두 필드 `recognized / undetermined`만 유지한다. 정성 효과 비교를 전부 배제하는 규칙은 아니다. |
| D07-U03 R2 후보 | ACT-0001 `/decision_changes/0/condition`의 장래 기대 기준 용도와, `/action`·`/observations`의 현재 가상 예문 서면 검토를 함께 읽었다. | 기준의 미래 용도와 직접 대조 행위의 제안은 구별한다. 기존 `recognized / undetermined`를 유지하고 새 원출력 전체 승인으로 확대하지 않는다. |
| D07-U04 R3 후보 | ACT-0001 `/action`의 직접 붙일 분류명과 모의 후보, `/decision_changes/0/condition`의 다른 가상 예문 유용성 검토를 확인했다. | 지정된 necessity/intent/proposal 세 필드만 `not_applicable`이다. 미래라는 말의 부재를 판정 규칙으로 만들지 않는다. |
| S08 B 두 원출력 | `reference/d11/D11-R1-B/output.json`, `D11-R2-B/output.json`의 ACT-0001은 규칙을 서면으로 따라가거나 입력과 기대 행을 메모에서 대조한다. | 출력 대조 차원과 관련될 수 있어도 미래 실제 결과에 사용할 의도는 `not_recognized`라는 지정 확인을 유지한다. proposal 필드까지 승인받았다고 표시하지 않는다. |
| S08 C 세 원출력 | `D11-R1-C`, `D11-R2-C`, `D11-R3-C`의 ACT-0001 `/action`이 사본에서 얻을 별도 출력과 행별 기대값의 직접 대조를 제안한다. | 현재 실제 실행하지 않는다는 조건으로 명확한 미래 제안을 낮추지 않는다. 각 원출력의 지정 네 필드 확인만 유지한다. |
| D11 R3-B | ACT-0001 `/observations/2`는 메모의 기대 행을 실제 변환 결과와 비교할 기준이라고 설명한다. `/action`은 현재 메모에서 기대값을 대조한다. | 장래 기준 용도를 명확한 직접 제안 또는 명백한 부재로 자동 변환하지 않는다. `undetermined`를 유지한다. |

직접 읽은 원근거: `ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/confirmation.json`, `d07-u04-confirmation-v01/scoped-expectations.json`, `s08-user-confirmation-v01.md`, `pending-s08-meaning-review-v02.md`, 위 여섯 D11 원출력과 scope가 가리키는 D07 여섯 원출력. 각 파일은 source-pins에서 해시로 고정된다. pending 문서의 당시 미승인 표시는 뒤의 s08-user-confirmation 기록과 구별했다.

이 대조는 기존 한정 확인을 보존하는 명세 검토이며 새 사용자 승인이 아니다. U04 한정 세 필드를 포함한 기존 9위치/27비교를 바꾸지 않는다. 원문에 없는 필수 방법을 만들지 않고, required-target 관계·첫 행동 정확 인용·optional의 비차단성을 유지한다. 조건부·지시어·정성 비교는 역할과 직접 대조 관계가 분명하면 인정한다. 파일명·수치·동일 문자열·완성 절차는 추가 필수 조건이 아니다. 도움/기준/검토 같은 키워드로 자동 분류하지 않는다.

현재 driver-0.4 actual18의 네 proposal 불일치는 원래 기록에 남는다. 이 문구 보완으로 불일치가 해결됐다는 주장은 아직 할 수 없다. 새 정책은 로컬 고정 검사와 독립 검토 뒤 root가 별도 actual18을 수행해야 한다. `user_final=not_run`, `approval_expanded=false`, `D11 R3-B=undetermined`, `M1_complete=false`.
