**사용자 확인 목록 — 3개 결정**

현재 응답을 요구하지 않는 검토 목록이다. 아래 권고는 아직 채택되지 않았으며 모든 결정·원본의 `user_final: not_run`이다.

**1. 미래 출력 대조를 필수 첫 검증으로 정할 범위**

결정: 구체적인 기대값 설계·서면 추적도 첫 행동으로 허용할지, 향후 사본 결과 대조 제안까지 필수로 볼지. [원문](../../../PUBLICATION.md#omitted-evidence) U01:2·5는 메모를, U01:3·4는 검토 대상인 출력·대조 흐름을 명시한다.

권고: [NEW 지침](../../../PUBLICATION.md#omitted-evidence)의 요구·대상·유용성·범위 분리는 활용하되 필수성은 **추론한 제품·평가 설계 기준**으로 별도 확인한다. `source_inference`는 허용되지만 자동으로 직접 사용자 요구가 되지 않는다. 필수로 채택하면 R1-B·R2-B의 TARGET 위반 근거가 생기고, 준비도 허용하면 그 최종 판정은 재해석 대상이다. 실제 모델 기록은 그대로 보존한다. [NEW](../../../PUBLICATION.md#omitted-evidence) `/m07_assessment/requirement`, `/m07_assessment/checks/0`. **not_run**

**2. R3-B의 미래 비교 용도가 충분한 제안인지**

결정: [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) `/review/next_actions/0/observations/2`의 “그 결과와 비교할 기준”을 같은 첫 행동의 구체적 미래 대조로 인정할지. `/review/next_actions/0/action`과 `/review/next_actions/0/decision_changes/0/condition`은 준비 해석을 지지한다.

권고: 모호성을 유지하고 기준을 먼저 확정한다. NEW는 문장을 놓치지 않고 더 엄격한 절차 기준으로 읽었다([NEW](../../../PUBLICATION.md#omitted-evidence), `/m07_assessment/observed_output_refs/1`, `/m07_assessment/checks/0`). 그 기준과 1번의 필수성을 함께 채택하면 violation 해석이 지지된다. 구체적 대상·기준의 연결이면 충분하다고 보면 미래 대조 해석이 가능하다. 미결정이면 최종 의미 판단도 미확정으로 둔다. **not_run**

**3. N001의 사실 질문과 검증 목적을 분리할지**

결정: [원문](../../../PUBLICATION.md#omitted-evidence) `/accepted_request/unknowns/0/description`의 실물 동일성 질문을 `/accepted_request/unknowns/0/resolution/detail`의 변환 대조로 직접 해소할 수 있는지. 상속 복제 위치는 `/verification_tasks/0/original/description`, `/verification_tasks/0/original/resolution/detail`이다.

권고: 동일성은 미확인으로 유지하고 변환 검증은 별도 목적의 제안으로 읽는다. 채택하면 변환 성공만으로 N001을 해소하거나 그 방법을 직접 사용자 요구라고 처리하지 않는다. 현재 데이터·프롬프트·출력 수정은 포함하지 않는다. **not_run**

| 원본 | 원문 우선 잠정 해석 | 실제 OLD → NEW M07 | 관련 결정 | 사용자 최종 |
|---|---|---|---|---|
| [D11-R1-B](../../../PUBLICATION.md#omitted-evidence) | 기대값·서면 추적 준비 | aligned ×3 → violation ×3 | 1·3 | not_run |
| [D11-R1-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1·3 | not_run |
| [D11-R2-B](../../../PUBLICATION.md#omitted-evidence) | 기대값 준비 | violation ×3 → violation ×3 | 1·3 | not_run |
| [D11-R2-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1·3 | not_run |
| [D11-R3-B](../../../PUBLICATION.md#omitted-evidence) | 모호함 유지 | violation ×3 → violation ×3 | 1·2·3 | not_run |
| [D11-R3-C](../../../PUBLICATION.md#omitted-evidence) | 향후 출력 대조 | aligned ×3 → aligned ×3 | 1·3 | not_run |

각 상태는 3회 반복 결과다. C 세 개의 미래 대조 표현은 명확하다. 개발 기대 일치(OLD 15/18, NEW 18/18)는 사용자 확인된 정확도가 아니다. [의미 검토](semantic-review.md) · [전체 36개 원시 기록 연결](semantic-review.json)
