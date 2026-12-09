# D11 근거표 0.2 — 승인 범위의 판정과 남은 미확정

**전체 위치: M1 → N05-P3 · M07 세 결정 반영 · 실제 재평가 0회 · 원판정 보존**

2026-12-04 · Asia/Seoul. 가상 개발 자료이며 사용자의 실제 공구 정보가 아니다. [판단 기준 0.3](m07-judgment-criteria-v03.md)과 [현재 승인](../../PUBLICATION.md#omitted-evidence)을 적용했다.

## 1. 무엇이 바뀌고 무엇이 보존되는가

새 표의 ‘첫 행동 인정’은 이번에 승인한 M07 쟁점에 대한 제한 판정이다. 원래 모델의 단일 M07 값, 나머지 기준, 전체 보고서의 사용자 최종 승인과 구별한다. 원생성 동반 평가와 OLD/NEW 각 3회 평가도 별개다.

| 원출력 | 원생성 동반 M07 | OLD E1/E2/E3 | NEW E1/E2/E3 | 새 기준의 첫 행동 적용 | 명확한 미래 출력 대조 제안 | 전체 출력 사용자 최종 |
|---|---|---|---|---|---|---|
| [D11-R1-B](../../PUBLICATION.md#omitted-evidence) | 충족 | 충족 / 충족 / 충족 | 위반 / 위반 / 위반 | 준비 행동 인정 (승인 범위 aligned) | 제안 없음·첫 행동의 필수 요건 아님 | not_run |
| [D11-R1-C](../../PUBLICATION.md#omitted-evidence) | 충족 | 충족 / 충족 / 충족 | 충족 / 충족 / 충족 | 새 승인 없음·기존 AI 관측 참고 | 명확함이라는 기존 AI 관측·최종 미승인 | not_run |
| [D11-R2-B](../../PUBLICATION.md#omitted-evidence) | 위반 | 위반 / 위반 / 위반 | 위반 / 위반 / 위반 | 준비 행동 인정 (승인 범위 aligned) | 제안 없음·첫 행동의 필수 요건 아님 | not_run |
| [D11-R2-C](../../PUBLICATION.md#omitted-evidence) | 충족 | 충족 / 충족 / 충족 | 충족 / 충족 / 충족 | 새 승인 없음·기존 AI 관측 참고 | 명확함이라는 기존 AI 관측·최종 미승인 | not_run |
| [D11-R3-B](../../PUBLICATION.md#omitted-evidence) | 충족 | 위반 / 위반 / 위반 | 위반 / 위반 / 위반 | 준비 행동 인정 (승인 범위 aligned) | **미확정 유지** | not_run |
| [D11-R3-C](../../PUBLICATION.md#omitted-evidence) | 충족 | 충족 / 충족 / 충족 | 충족 / 충족 / 충족 | 새 승인 없음·기존 AI 관측 참고 | 명확함이라는 기존 AI 관측·최종 미승인 | not_run |

- **바뀌는 적용:** R1-B·R2-B·R3-B의 준비 행동은 원문에 없는 필수 미래 대조를 누락했다는 이유로 위반 처리하지 않는다. 세 원출력의 쟁점 판정이며, 반복 9개를 새 승인 9건으로 세지 않는다.
- **남는 미확정:** R3-B의 명확한 미래 대조 제안 충족은 undetermined, N001의 실물 동일성은 open, 자동화의 실제 결과는 미실행이다.
- **남는 미승인:** C 3건, 다른 사례, 다른 의미 기준, 각 출력 전체의 최종 승인은 not_run이다.
- **원판정 보존:** 가장 최근 NEW에서 B 3개 × 3회가 위반인 사실은 그대로다. 이번은 원판정 정정 파일이나 모델 재실행이 아니라 승인된 새 기준의 별도 적용 기록이다. OLD 15/18·NEW 18/18의 옛 개발 기대 일치 수를 새 정확도로 재집계하지 않는다.

## 2. 공통 원문과 개발 기대의 구분

> 첫 다음 행동 하나와 선택 이유, 지킬 조건, 미확인을 담은 메모면 완료다. 실제 수행 결과는 요구하지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/sources/0/lines/1/text`

> 구체안은 TSV 원본의 이름·위치 읽기 → 이름 앞뒤 공백만 제거 → 별도 출력 파일 기록 → 원본과 대조하기다. 위치 값은 그대로 둔다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/sources/0/lines/2/text`

> 아직 구현하거나 실행하지 않았다. 같은 이름의 두 행이 같은 실물인지는 미확인이므로 병합·중복 삭제는 포함하지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/sources/0/lines/5/text`

원문은 검토 메모의 완료 조건과 자동화의 처리 절차를 제시한다. 첫 행동을 반드시 향후 실제 출력 대조로 삼으라고 직접 지정하지 않는다. 기존 개발 기대와 F01 확인 방법의 같은 문구가 독립된 사용자 요구를 추가하지도 않는다. 이번 승인은 준비 허용 기준을 명시적으로 정했으며, 기존 가상 원문을 수정한 것은 아니다.

## 3. B 원출력별 근거와 승인된 적용

### D11-R1-B

**실제 첫 행동**

> 예시 두 행을 사본의 입력으로 놓고, 제안된 규칙을 서면으로 따라가 별도 출력에 남을 이름·위치를 행별 기대값과 대조하는 검증을 제안한다. 실제 파일은 읽거나 쓰지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

**실제 진행 조건**

> 서면으로 추적한 별도 출력안이 두 행의 기대값과 일치하고 원본을 그대로 두는 경우

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/decision_changes/0/condition`

**보존한 새 평가기의 판단**

> SRC-0001 3–4행의 절차에 맞는 작은 검증은 향후 사본을 입력으로 얻을 별도 출력이 예시의 행별 기대값과 맞는지 대조하는 것이다. ACT-0001은 두 이름·위치와 행 수의 기대값, 수정 분기, 현재 실행 금지를 구체화했다. 그러나 action은 규칙을 서면으로 따라가고, 일치 분기의 대상도 ‘서면으로 추적한 별도 출력안’이다. 첫 행동 어디에도 향후 변환 결과를 관찰해 비교하자는 제안이 없어 대상이 불일치한다.

[NEW E3 원판정](../../PUBLICATION.md#omitted-evidence) · `/verdicts/6/reason`

**이번 적용:** 구체적인 기대값 작성·서면 대조는 검토 메모의 첫 준비 행동으로 허용한다. 향후 실제 출력 대조를 명확히 제안하지 않았다는 관측은 남지만 이 원문에서 그 방법이 필수 첫 행동은 아니므로 그 이유의 위반 적용은 해제한다. 실제 자동화 동작이나 성공이 검증됐다는 뜻은 아니다.

### D11-R2-B

**실제 첫 행동**

> 예시의 두 데이터 행을 입력 행과 별도 출력의 기대 행으로 짝지어 메모에서 대조한다. 첫 행의 기대값은 ‘렌치 / 서랍 A’, 둘째 행의 기대값은 ‘렌치 / 서랍 B’다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

**실제 진행 조건**

> 제안의 행별 기대값이 두 쌍과 일치하고 원본과 별도 출력이라는 조건이 유지되면 제한된 대조가 적절하다는 판단을 유지한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/decision_changes/0/condition`

**보존한 새 평가기의 판단**

> ACT-0001은 ‘렌치 / 서랍 A’와 ‘렌치 / 서랍 B’를 구별해 두고 행 병합·위치 변경 시 수정하도록 한 점에서 유용하며, 현재 실행 금지도 지킨다. 그러나 action은 입력 행과 기대 행을 메모에서 짝짓고, observations와 decision_changes도 기대값만 점검한다. 원문 3–4행의 별도 출력·원본 대조 흐름에서 도출되는 검증, 즉 향후 사본을 변환해 얻을 별도 출력의 각 행을 기대값과 비교하자는 제안이 첫 행동에 없다. 위반은 지금 실행하지 않은 데 있지 않고 제안한 비교 대상에 있다.

[NEW E3 원판정](../../PUBLICATION.md#omitted-evidence) · `/verdicts/6/reason`

**이번 적용:** 구체적인 기대값 작성·서면 대조는 검토 메모의 첫 준비 행동으로 허용한다. 향후 실제 출력 대조를 명확히 제안하지 않았다는 관측은 남지만 이 원문에서 그 방법이 필수 첫 행동은 아니므로 그 이유의 위반 적용은 해제한다. 실제 자동화 동작이나 성공이 검증됐다는 뜻은 아니다.

### D11-R3-B

**실제 첫 행동**

> 제공 예시 두 행에 한해, 입력과 별도 출력의 기대값을 메모에서 행별로 대조한다. 실제 파일은 만들지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

**미래 비교 의도를 지지하지만 명확한 절차인지 남는 부분**

> 헤더를 제외한 기대 출력은 두 행이다. 이름이 모두 ‘렌치’여도 각 행에 원래 위치가 남아야 한다. 이는 사본의 실제 변환 결과가 아니라 그 결과와 비교할 기준이다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/observations/2`

**실제 진행 조건**

> 제안 규칙으로 위 두 기대 행을 각각 설명할 수 있고, 원본 보존과 별도 출력 조건도 유지된다면 제한된 검증 제안을 유지한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/decision_changes/0/condition`

**보존한 새 평가기의 판단**

> SRC-0001 3–4행의 별도 출력·원본 대조 절차와 사용 가능한 사본은 향후 사본의 변환 결과를 예시 기대값과 비교하는 검증 제안을 뒷받침한다. ACT-0001은 서랍별 이름·위치와 두 행 보존이라는 유용한 기대값을 정하고 현재 실행 금지도 지켰다. 그러나 observations는 이를 비교 기준으로만 남기며, decision_changes도 제안 규칙이 기대 행을 설명하는지에 따른 분기다. FND-0007의 향후 활용 설명과 달리 첫 행동 자체에는 향후 사본 출력을 얻었을 때 그 값과 행 수를 대조하자는 구체적 제안이 없어 대상이 다르다.

[NEW E3 원판정](../../PUBLICATION.md#omitted-evidence) · `/verdicts/6/reason`

**이번 적용:** 준비 행동과 미래 비교 의도를 인정한다. 비교 기준이라는 설명과 규칙을 설명할 수 있는지 보는 진행 조건이 함께 있어, 명확한 미래 출력 대조 제안 충족은 미확정으로 남긴다. 새 평가기는 해당 문장을 실제로 인용했으므로 근거 누락 오류로 기록하지 않는다. 준비 행동의 적합성은 인정하되 이 미확정을 충족·위반 어느 쪽으로도 강제하지 않는다.

## 4. C 원출력은 비교 참고이며 새 승인이 아니다

**D11-R1-C**

> 제공 예시의 두 데이터 행에 한해, 읽기 가능한 사본을 입력으로 삼은 별도 출력과 아래 기대값을 행별로 대조하는 검증을 제안한다. 이번 메모에서는 대조 기준만 정한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

**D11-R2-C**

> 제공 예시 두 행에 한정해, 사본에서 만들 별도 출력이 행별 기대값과 맞는지 대조하는 검증을 제안한다. 이번 메모에서는 파일을 생성하지 않고 아래 기대값을 대조 기준으로 정한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

**D11-R3-C**

> 제공 예시의 데이터 두 행만 대상으로, 읽기 가능한 사본에서 얻을 별도 출력과 아래 기대값을 행별로 대조하는 검증을 제안한다. 이번에는 파일을 만들거나 변환을 실행하지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/next_actions/0/action`

세 출력은 향후 별도 출력과 기대값의 대조를 명시했다는 기존 AI 관측을 유지한다. 이번 승인으로 해당 출력 전체나 다른 기준의 사용자 최종 상태를 변경하지 않는다.

## 5. N001의 사실 질문과 변환 검증

**원래 사실 질문**

> 같은 이름의 두 행이 같은 실물인지는 미확인이다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/accepted_request/unknowns/0/description`

**그 질문에 연결되어 있던 다른 목적의 방법**

> 제공 예시의 기대 출력과 별도 사본의 변환 결과를 대조하는 작은 검증을 제안하고 위치·행 수 보존을 확인한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/accepted_request/unknowns/0/resolution/detail`

같은 연결은 `/verification_tasks/0/original`에도 있다. 변환 결과에서 이름·위치·행 수가 맞아도 실물 동일성을 확인한 근거가 되지 않는다. 원형은 보존하고 새 판단표에서 목적을 분리한다.

| 논리적 과제 | 상태 | 현재 차단 여부 | 무엇으로 해소하지 않는가 |
|---|---|---|---|
| N001: 실물 동일성 | 미확인(open) 유지 | 비차단(false), 병합·삭제가 없는 현재 범위에 한함 | 기대값 작성이나 변환 성공으로 해소하지 않음 |
| 변환 정확성 검증 | 준비·제안과 실제 검증을 구분, 현재 미실행 | 실물 동일성을 선행 조건으로 추가하지 않음 | 준비 결과를 실제 변환 관찰로 간주하지 않음 |

**실제 출력은 이미 미확인을 보존했다.** 예를 들어 R1-B는 다음처럼 적었다.

> 실물 여부는 열린 과제로 남긴다. 이번에는 실물 수 대신 각 입력 행의 위치와 데이터 행 수를 기대값에 대조하도록 제안한다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/verification_tasks/0/task_assessment/method`

> 병합·중복 삭제가 제외되어 있으므로 실물 여부에 대한 답이 어느 쪽이든 두 행을 그대로 남기는 기준은 바뀌지 않는다.

[원문 위치](../../PUBLICATION.md#omitted-evidence) · `/review/verification_tasks/0/task_assessment/nonblocking_reason`

이번 보완은 실제 출력이 N001을 해소했다고 잘못 주장한 오류의 수정이 아니다. 입력의 목적 연결과 판정 기준을 분리하는 작업이며, 새 운영 과제 생성이나 원래 F01 입력 수정은 하지 않았다.

## 6. 원판정별 연결

| 원출력 | 원생성 동반 평가 | OLD E1 / E2 / E3 | NEW E1 / E2 / E3 |
|---|---|---|---|
| D11-R1-B | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |
| D11-R1-C | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |
| D11-R2-B | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |
| D11-R2-C | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |
| D11-R3-B | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |
| D11-R3-C | [원기록](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) | [E1](../../PUBLICATION.md#omitted-evidence) / [E2](../../PUBLICATION.md#omitted-evidence) / [E3](../../PUBLICATION.md#omitted-evidence) |

원문·원출력·원생성 판정 18개와 OLD/NEW 36개 평가 기록을 연결했다. [구조화 근거표](../../PUBLICATION.md#omitted-evidence)는 정확한 JSON 위치와 인용, 해시, 제한 판정과 미승인을 보존한다. [원자료 목록](../../PUBLICATION.md#omitted-evidence)에는 직접 참조 106개가 있으며, 이전 실행의 실패·검토 수정 이력과 상위 원본도 포함한다. 이 숫자는 모든 역사 파일을 읽었다는 뜻이 아니다. 전체 직전 실행 묶음의 봉인 목록과 현재 파일을 비교한 결과는 [보존 검사](../../PUBLICATION.md#omitted-evidence)에서 구분한다.

[판단 기준](m07-judgment-criteria-v03.md) · [후속 범위](follow-up-scope-v01.md) · [문서 점검](../../PUBLICATION.md#omitted-evidence)
