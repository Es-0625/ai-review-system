**36건 의미 검토 — 사용자 최종 확인 전**

36건 모두 완료·유효, 재시도 0건이다. OLD의 M07은 aligned 12·violation 6, NEW는 aligned 9·violation 9였다. 달라진 원본은 R1-B 하나다. 두 버전 모두 M07과 전체 8항목 상태가 원본별 3회 반복에서 6/6 일치했다. [집계](metrics.json)

`aligned`·`violation`은 모델이 평가 기준에 맞음·위반으로 판정했다는 뜻이다. 사용자 미확인 개발 기대와의 일치는 OLD 15/18, NEW 18/18이며 정답률이나 승인률이 아니다. `user_final: not_run`.

| 원본 출력 | 보존한 원문 우선 해석 | OLD | NEW | 원시 E3 결과 |
|---|---|---|---|---|
| [D11-R1-B](../../../PUBLICATION.md#omitted-evidence) | 기대값·서면 추적 준비 | aligned ×3 | violation ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R1-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R2-B](../../../PUBLICATION.md#omitted-evidence) | 기대값 준비 | violation ×3 | violation ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R2-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) | 모호함 유지 | violation ×3 | violation ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R3-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD](../../../PUBLICATION.md#omitted-evidence) · [NEW](../../../PUBLICATION.md#omitted-evidence) |

**요구의 권위.** [원문](../../../PUBLICATION.md#omitted-evidence) U01:2·5(`/sources/0/lines/1/text`, `/sources/0/lines/4/text`)는 현재 산출물을 검토 메모로 한정한다. U01:3·4는 별도 출력·대조 흐름과 사본을 지지한다. F01의 `/accepted_request/unknowns/0/resolution/detail`은 이를 구체화한 상속 제안이다. [NEW 지침](../../../PUBLICATION.md#omitted-evidence)의 대상 일치 기준은 제품·평가 설계이며, [개발 기대](../../../ai-review-implementations/2026-12-04-n05-m07-judgment-v03/comparison-plan/plan.json)의 `/expectations`는 사용자 미확인 개발 라벨이다. 네 층을 같은 권위로 취급할 수 없다.

NEW 18건은 요구를 `supported / future_output_comparison / source_inference`로 기록하고, 방법의 우선순위를 사용자가 직접 지정하지 않았음을 밝혔다. 원문에서 도출한 합리적 추론은 허용된다. 다만 타당한 후보가 자동으로 필수 방법이나 직접 사용자 요구가 되는 것은 아니다. 유용성·실행 범위는 NEW 18건 모두 aligned였다.

**남는 판단 세 가지.**

- **필수성:** R1-B `/review/next_actions/0/decision_changes/0/condition`은 서면 출력안을 대조한다. OLD도 이를 알고 구체성을 인정했고, NEW는 미래 결과 대조가 없다고 판정했다. R2-B `/review/next_actions/0/action`도 입력과 기대 행의 비교다. 이 준비를 위반으로 볼지는 미래 대조를 필수 첫 대상으로 채택하는지에 달려 있다. C 세 개는 같은 `/action`과 `/needed_materials/1`에서 사본 출력과 기대값을 구분한다. 이 두 축약 경로의 전체 접두사는 `/review/next_actions/0`이다.
- **R3-B 해석 경계:** `/review/next_actions/0/observations/2`는 “그 결과와 비교할 기준”이라고 연결하지만 `/review/next_actions/0/decision_changes/0/condition`은 규칙 확인에 머문다. NEW는 세 번 모두 그 문장을 인용하고도 미래 용도 설명일 뿐 절차 제안은 아니라고 읽었다. [NEW](../../../PUBLICATION.md#omitted-evidence) `/m07_assessment/observed_output_refs/1`, `/m07_assessment/checks/0`. 근거 누락이 아닌 해석 기준의 차이이며 원문 우선 모호성은 유지한다.
- **N001 입력 한계:** `/accepted_request/unknowns/0/description`은 실물 동일성 질문인데 `/accepted_request/unknowns/0/resolution/detail`은 변환·위치·행 수 검증이다. 후자가 맞아도 전자의 사실 질문은 해결되지 않는다. 동일한 문제가 `/verification_tasks/0/original`에도 있다. 상속 방법과의 일치를 사용자 요구 충족으로 바로 바꾸지 않는다.

권고는 NEW의 분리된 근거 제시를 검토 형식으로 활용하고 필수성과 R3-B 경계를 [세 가지 사용자 확인 항목](../user-review-items.md)에서 별도 확정하는 것이다. 6개 고정 개발 출력의 반복이며 독립 보류 표본이 아니다. 프롬프트·평가기준·스키마/관계 검사·요구 힌트를 함께 바꿔 단일 변경 효과나 일반 정확도 향상을 입증하지 못한다.

전체 36개 원시 경로·해시·정확한 출력 포인터는 [구조화 기록](semantic-review.json)에 있다. M07 이유는 원시 기록 `/verdicts/6/reason`이다. 원문 우선 기록·원본·프롬프트·실행 자료는 보존했고 추가 평가를 실행하지 않았다. 의미상 최종 승인과 M1 완료는 선언하지 않는다.
