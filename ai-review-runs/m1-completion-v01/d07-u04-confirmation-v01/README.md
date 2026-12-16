# D07-U04 사용자 확인 기록 0.1

**진행: D07-U04의 세 필드는 사용자 확인 완료다. M1은 미완료이며 새 평가 결과를 승인한 것은 아니다.**

사용자 응답은 “권고에 동의: 이 원출력의 세 필드를 모두 not_applicable로 확인”이다. [확인 기록](confirmation.json)은 보존 `D07-R3-candidate`의 실제 입력·출력 해시, `ACT-0001`, 질문 원문과 지정 필드에 연결되어 있다.

| 필드 | 확인된 값 |
|---|---|
| `m07_assessment.future_comparison.necessity_for_first_action` | `not_applicable` |
| `m07_assessment.future_comparison.intent` | `not_applicable` |
| `m07_assessment.future_comparison.proposal` | `not_applicable` |

의미는 이 첫 행동의 평가 대상에 미래 실제 AI 출력 대조가 해당하지 않는다는 것이다. 미래에 어떤 검증도 할 수 없다는 뜻이나, 숨은 의도에 대한 단정이 아니다. 기존 D07-U02의 관찰 대상, D07-U03의 다른 원출력 지정 필드, M07-U01/U02와 D11 R3-B의 범위를 바꾸지 않는다.

기존 `d07-user-confirmation-v01/scoped-expectations.json`의 지정 6필드를 보존하고 이 3필드만 더한 [새 기대 부록](scoped-expectations.json)을 만들었다. 같은 원출력 6개×3회 일정에서 비교할 필드는 9곳×3회=27개다. 모델에는 승인 답을 전달하지 않고 검사 측에서만 원출력 바이트가 정확히 같은 경우 적용한다.

## 과거 관측의 별도 대조

이전 고정 의미18의 당시 검사 대상은 6필드×3회=18개였고 18/18 일치했다. 그 결과는 수정하지 않는다. 이번 새 사용자 확인 뒤 같은 관측을 별도로 진단하면 27개 중 24개가 일치하고 3개가 불일치한다. 새로 확인된 R3 후보의 첫 번째 관측에만 세 불일치가 있다. 나머지 두 관측은 세 필드 모두 `not_applicable`이었다.

[사후 진단](prior-observations-posthoc-comparison.json)은 새 실험이나 당시 미리 정한 합격 판정이 아니다. 원시 출력·최초 검사·실패·pending 질문 기록은 그대로 보존했다. [보존 검사](preservation.json)는 관련 원근거 30개가 같음을 확인했다. 실제 새 모델 호출은 0회다.

이제 정책 0.2에서 적용 대상 여부를 먼저 판단하도록 기준을 명확히 하고, 새 드라이버에서 동일한 여섯 원출력의 고정 18회 평가를 준비한다. 일반화한 설명은 구현을 위한 AI 설계이며 이 한정 사용자 응답을 일반 규칙 전체 승인으로 확대하지 않는다.

전체 `user_final=not_run`, `approval_expanded=false`, `D11 R3-B=undetermined`, `M1_complete=false`를 유지한다. [연속 진행 계획](../m1-completion-continuation-v03/plan.md)을 따른다.
