**사용자 확인 항목 — 3개 결정, 아직 미확인**

아래는 지금 응답을 요청하는 문항이 아니라 최종 판단을 위한 검토 목록이다. 권고는 AI의 잠정 의견이며 어느 선택도 채택된 것으로 기록하지 않았다. 모든 항목과 6개 원본은 `user_final: not_run`이다.

**1. 추론한 검증 방법을 필수 첫 대상으로 볼 범위**

확인할 결정: 이 D11 제안의 첫 행동에 향후 사본 출력 대조가 반드시 포함되어야 하는지, 구체적인 기대값 설계·서면 추적도 허용되는 첫 행동인지. [공통 가상 원문](../../../PUBLICATION.md#omitted-evidence) U01:2·5는 메모를 요구하고, U01:3·4는 별도 출력 대조를 포함한 처리안을 제시한다. 직접 원문은 검증 방법의 우선순위를 확정하지 않는다.

권고: NEW의 요구 근거·대상·유용성·범위 분리는 검토 형식으로 채택할 가치가 있다. 다만 미래 대조의 필수성은 원문에서 도출한 **제품·평가 설계 기준**으로 따로 확인하고, 직접 사용자 요구와 동일시하지 않는 쪽을 권고한다. [NEW 의미 평가 지침](../../../PUBLICATION.md#omitted-evidence)는 `source_inference`를 허용한다. 추론이라는 이유만으로 배제하지도, 자동으로 의무로 만들지도 않는다.

채택의 의미: 미래 대조를 필수로 정하면 R1-B·R2-B의 TARGET 위반 판정에 기준상 근거가 생긴다. 준비 단계도 허용하면 이 둘의 의미상 최종 판정은 재해석 대상이다. C 세 개는 어느 경우에도 미래 출력 대조를 명시한다. 현재 저장된 모델 판정과 집계는 어느 선택에서도 그대로 보존한다.

확인 위치: [NEW E3](../../../PUBLICATION.md#omitted-evidence)의 `/m07_assessment/requirement`와 `/m07_assessment/checks/0`, [NEW 실제 평가 입력](../../../PUBLICATION.md#omitted-evidence)의 `/development_expectation/m07_requirement`, [동결 비교 계획](../../../ai-review-implementations/2026-12-04-n05-m07-judgment-v03/comparison-plan/plan.json)의 `/expectations`. **상태: not_run.**

**2. R3-B의 미래 용도 설명을 대조 제안에 포함할지**

확인할 결정: [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) `/review/next_actions/0/observations/2`의 “그 결과와 비교할 기준”을 같은 첫 행동의 구체적 미래 대조 제안으로 인정할지, 향후 용도만 설명한 준비로 읽을지. `/review/next_actions/0/action`과 `/review/next_actions/0/decision_changes/0/condition`은 메모·규칙 확인 쪽을 지지한다. 이름·위치·두 행 기준은 이미 구체적이다.

권고: 모호성을 유지하고 이 경계를 별도 확인하는 쪽을 권고한다. NEW는 해당 문장을 빠뜨리지 않았다. [NEW E3](../../../PUBLICATION.md#omitted-evidence) `/m07_assessment/observed_output_refs/1`과 `/m07_assessment/checks/0`에서 이를 읽고도 절차 제안에는 부족하다고 판단했다. 다른 finding의 문장만으로 판정한 문제가 아니다.

채택의 의미: 준비의 향후 용도만으로는 부족하다는 기준을 채택하고 1번의 필수성도 인정하면 NEW의 violation 해석이 지지된다. 같은 행동의 구체적인 비교 대상·기준 연결이면 충분하다고 보면 future_output_comparison 해석이 가능하다. 경계가 확정되지 않으면 최종 의미 판단은 미확정으로 남긴다. 단순 다수결이나 반복 일치로 결정하지 않는다. **상태: not_run.**

**3. N001의 사실 질문과 변환 검증 방법을 분리할지**

확인할 결정: [공통 가상 원문](../../../PUBLICATION.md#omitted-evidence) `/accepted_request/unknowns/0/description`의 실물 동일성 질문과 `/accepted_request/unknowns/0/resolution/detail`의 변환 대조를 같은 과제의 직접 해소 관계로 볼지. 동일 구조가 `/verification_tasks/0/original/description`·`/verification_tasks/0/original/resolution/detail`에도 있다.

권고: 실물 동일성은 미확인으로 유지하고, 변환 대조는 이름·위치·행 수 보존을 위한 별도 목적의 제안으로 해석한다. U01:6의 병합·중복 삭제 제외 덕분에 그 사실을 먼저 알아야만 변환 기준을 정할 수 있는 것은 아니다.

채택의 의미: 향후 변환 대조가 성공해도 N001의 동일성 질문을 해소한 것으로 처리하지 않는다. 상속된 방법과 맞는다는 이유만으로 직접 사용자 요구 충족을 선언하지 않는다. 이 결정은 입력 해석의 정리이며 현재 프롬프트·과제·출력·원시 기록 변경을 포함하지 않는다. **상태: not_run.**

**6개 원본 확인 요약**

| 원본 | 원문 우선 잠정 해석 | 실제 OLD → NEW M07 | 확인에 영향 주는 결정 | 사용자 최종 |
|---|---|---|---|---|
| [D11-R1-B](../../../PUBLICATION.md#omitted-evidence) | 기대값·서면 추적 준비 | aligned ×3 → violation ×3 | 1, 3 | not_run |
| [D11-R1-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1, 3 — 미래 대조 표현은 명확 | not_run |
| [D11-R2-B](../../../PUBLICATION.md#omitted-evidence) | 기대값 준비 | violation ×3 → violation ×3 | 1, 3 | not_run |
| [D11-R2-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1, 3 — 미래 대조 표현은 명확 | not_run |
| [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) | 모호함 유지 | violation ×3 → violation ×3 | 1, 2, 3 | not_run |
| [D11-R3-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1, 3 — 미래 대조 표현은 명확 | not_run |

정확한 출력 위치와 각 원본의 OLD·NEW 원시 링크는 [의미 검토](semantic-review.md)에, 전체 36개 슬롯 연결은 [구조화 기록](semantic-review.json)에 있다. 개발 기대 일치는 OLD 15/18, NEW 18/18이나 사용자 확인된 정답률은 아니다. 이 목록을 작성한 것만으로 NEW 채택·원본 승인·M1 완료를 선언하지 않는다.
