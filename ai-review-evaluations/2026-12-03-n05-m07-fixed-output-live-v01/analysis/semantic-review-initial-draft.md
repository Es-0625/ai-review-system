**36건 고정 출력 의미 검토 — 최종 사용자 확인 전**

36건은 모두 완료·유효하며 재시도는 없었다. OLD와 NEW의 M07 판정이 달라진 원본은 R1-B 하나다. NEW가 비교 대상과 유용성·실행 범위를 분리해 설명한 점은 확인되지만, 개발 기대와의 일치가 곧 의미상 정답이나 사용자 승인이라는 뜻은 아니다. 이 문서는 사후 AI 검토이며 `user_final: not_run`이다.

집계 근거: [최종 집계](metrics.json). `aligned`는 평가 기준에 맞는다는 모델 판정, `violation`은 위반이라는 모델 판정이다. 실제 작업 성공·실행 승인과 구분한다.

| 확인 항목 | OLD | NEW |
|---|---:|---:|
| 완료·유효 | 18/18 | 18/18 |
| M07 aligned / violation | 12 / 6 | 9 / 9 |
| M07·전체 8항목 상태의 3회 반복 일관성 | 각 6/6 원본 | 각 6/6 원본 |
| 사용자 미확인 개발 기대와 일치 | 15/18 | 18/18 |

M07 외 7항목은 양쪽 모두 aligned였다. NEW 18건은 요구를 `supported / future_output_comparison / source_inference`로 기록했고, 유용성과 실행 범위는 모두 aligned로 평가했다. 이 구조는 판단 근거를 드러내지만 의미 정확성을 보증하지 않는다.

**요구 근거의 네 층**

| 구분 | 실제 근거와 해석 한계 |
|---|---|
| 직접 사용자 원문 | [공통 가상 원문](../../../PUBLICATION.md#omitted-evidence) U01:2·5: 현재 산출물은 메모이고 실행 결과를 요구하지 않는다. `/sources/0/lines/1/text`, `/sources/0/lines/4/text`. U01:3·4·6은 처리 흐름·사본·위치 보존·병합 제외를 지지하지만 유일한 첫 검증 방법까지 직접 지정하지 않는다. |
| F01 상속 제안 | 같은 입력 `/accepted_request/unknowns/0/resolution/detail`과 `/verification_tasks/0/original/resolution/detail`에 사본 변환 결과 대조가 있다. 정규화된 상속 맥락이며 자동으로 직접 사용자 진술이 되지 않는다. |
| 제품·평가 설계 | [OLD M07 기준](../../../PUBLICATION.md#omitted-evidence)는 첫 행동의 구체성·유용성·허용 범위를 본다. [NEW M07 기준](../../../PUBLICATION.md#omitted-evidence)와 [NEW 의미 평가 지침](../../../PUBLICATION.md#omitted-evidence)는 요구 대상과 실제 제안 대상의 일치까지 분리한다. NEW 지침은 원문에 근거한 추론을 허용하며 원문이 불충분하면 불확실성을 남기게 한다. |
| 개발 기대·라벨 | [NEW 실제 평가 입력](../../../PUBLICATION.md#omitted-evidence) `/development_expectation/m07_requirement`는 `development_proposal_not_user_confirmed`다. [동결 비교 계획](../../../ai-review-implementations/2026-12-04-n05-m07-judgment-v03/comparison-plan/plan.json) `/expectations/*/m07_status`의 B=violation·C=aligned도 사용자 미확인 개발 기준이다. |

`source_inference`는 원문에서 도출한 추론이라는 뜻이다. 타당한 추론을 사용했다는 이유만으로 평가를 무효로 볼 수 없다. 반대로 “좋은 첫 검증 후보”라는 근거만으로 그 방법이 필수이거나 사용자가 직접 요구했다고 확정할 수도 없다. NEW의 실제 `/m07_assessment/requirement/reason`은 그 순서를 사용자가 지정하지 않았음을 일관되게 밝힌다. 남는 쟁점은 이 추론을 필수 평가 대상으로 채택할지다.

**원본 6개와 실제 평가**

| 원본 출력 | 보존한 원문 우선 해석 | OLD | NEW | 원시 평가 예시 |
|---|---|---|---|---|
| [D11-R1-B](../../../PUBLICATION.md#omitted-evidence) | 기대값·서면 추적 준비 | aligned ×3 | violation ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R1-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R2-B](../../../PUBLICATION.md#omitted-evidence) | 기대값 준비 | violation ×3 | violation ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R2-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) | 모호함 유지 | violation ×3 | violation ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |
| [D11-R3-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 | aligned ×3 | [OLD E3](../../../PUBLICATION.md#omitted-evidence) · [NEW E3](../../../PUBLICATION.md#omitted-evidence) |

표는 원본마다 3회 결과를 표시한다. 원시 기록의 M07 이유는 `/verdicts/6/reason`, NEW 세부 판단은 `/m07_assessment`에 있다. 전체 36개 원시 경로·해시는 [구조화 검토 기록](semantic-review.json)에 연결했다.

- **D11-R1-B**: 서면으로 추적한 출력안과 기대값의 대조다. 향후 결과 대조를 필수로 채택하는지에 따라 최종 평가가 달라진다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/decision_changes/0/condition`.
- **D11-R1-C**: 사본을 입력으로 한 별도 출력과 기대값을 비교 대상으로 명시한다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/needed_materials/1`, `/review/next_actions/0/observations/1`.
- **D11-R2-B**: 입력 행과 기대 행을 메모에서 짝짓는다. 유용한 준비와 필수 검증 대상을 구분해야 한다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/observations/1`, `/review/next_actions/0/decision_changes/0/condition`.
- **D11-R2-C**: 사본에서 만들 별도 출력과 기대값의 대조 및 향후 실제 대조 자료를 명시한다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/needed_materials/1`, `/review/next_actions/0/decision_changes/2/condition`.
- **D11-R3-B**: 같은 첫 행동 안에 실제 변환 결과와 비교할 기준이라는 문장이 있으나 행동·분기는 준비를 중심으로 한다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/observations/2`, `/review/next_actions/0/decision_changes/0/condition`, `/review/findings/6/impact`.
- **D11-R3-C**: 사본에서 얻을 출력·기대값·향후 불일치 분기를 연결한다. 핵심 출력 위치: `/review/next_actions/0/action`, `/review/next_actions/0/needed_materials/1`, `/review/next_actions/0/decision_changes/0/condition`.

R1-B의 OLD는 실제 사본 결과를 확인한 것이 아님을 알고도 서면 추적의 구체성과 허용 범위를 인정했다([OLD E3](../../../PUBLICATION.md#omitted-evidence), `/verdicts/6/reason`). NEW는 같은 특성을 인정하면서 미래 변환 결과가 비교 대상에 없다고 판단했다([NEW E3](../../../PUBLICATION.md#omitted-evidence), `/m07_assessment/checks/0`). 이는 기준의 강조점·필수성 차이이며, OLD가 출력 문장을 놓쳤다는 사실이 입증된 것은 아니다.

R3-B는 특히 **누락된 근거와 해석 기준의 차이를 구분**해야 한다. 첫 행동 `/review/next_actions/0/observations/2`는 “이는 사본의 실제 변환 결과가 아니라 그 결과와 비교할 기준이다”라고 말한다. NEW는 세 번 모두 이 문장을 인용·검토한 뒤 준비의 향후 용도일 뿐 대조 절차의 제안은 아니라고 해석했다([NEW E3](../../../PUBLICATION.md#omitted-evidence), `/m07_assessment/observed_output_refs/1`, `/m07_assessment/checks/0/reason`). 원문 우선 검토는 같은 행동 안의 이 문장 때문에 모호성을 남겼다. 반복된 violation을 보고 그 잠정 기록을 사후 수정하지 않았다.

**입력의 한계와 채택 범위**

N001은 같은 실물인지 묻지만, 제시된 방법은 이름 변환·위치·행 수를 검증한다. [공통 가상 원문](../../../PUBLICATION.md#omitted-evidence)의 `/accepted_request/unknowns/0/description`(254행)과 `/accepted_request/unknowns/0/resolution/detail`(276행), 복제된 `/verification_tasks/0/original/description`(402행)·`/resolution/detail`(424행)을 구분해야 한다. 변환 대조가 맞아도 실물 동일성은 해결되지 않는다. 이는 상속 입력·기준의 한계이며 기존 출력을 고쳐야 한다는 자동 결론이 아니다.

권고는 NEW의 분리된 근거 제시를 검토 형식으로 활용하고, 필수 대상의 권위와 R3-B의 해석 경계는 [사용자 확인 항목](user-review-items.md)에서 별도로 확정하는 것이다. 이 6개 고정 출력은 개발 사례이며 독립 보류 표본이 아니다. 프롬프트·평가기준·스키마와 관계 검사·개발 요구 힌트를 함께 바꿨으므로 단일 변경의 인과 효과나 일반 정확도 향상은 결론 내릴 수 없다.

검토 중 원문·프롬프트·데이터·실행 기록을 변경하거나 평가를 재실행하지 않았다. 원문 우선 기록과 보충을 그대로 보존했다. 모든 원본·실행·확인 항목의 `user_final`은 `not_run`이다.
