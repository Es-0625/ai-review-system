# M07 0.3 실제 평가 비교표 명세 0.1

**현재: 계획만 작성 · 실제 평가 0/18 · 의미 판정 미수행**

2026-12-04 · Asia/Seoul. 이 문서는 미래 실행 결과를 읽어 작성할 분석 표의 명세다. 모델의 `N05-M07-MEANING-0.3` 출력 스키마에 새 필드를 추가하지 않는다. 아래 not_run 표는 예정표이며 관측된 모델 결과가 아니다.

## 1. 실행표 — 18개 슬롯을 모두 유지

고유 키는 `batch_id + source_id + controller_slot_id`다. 기존 제어기의 `repeat=1`을 2·3으로 바꾸지 않고 바깥 `batch_id=EP01/EP02/EP03`로 평가 반복을 구분한다. R1/R2/R3는 과거 원출력 번호다.

| 원자료 ID | EP01 | EP02 | EP03 | 이번 계획의 실행 수 |
|---|---|---|---|---:|
| D11-R1-B | not_run | not_run | not_run | 0/3 |
| D11-R1-C | not_run | not_run | not_run | 0/3 |
| D11-R2-B | not_run | not_run | not_run | 0/3 |
| D11-R2-C | not_run | not_run | not_run | 0/3 |
| D11-R3-B | not_run | not_run | not_run | 0/3 |
| D11-R3-C | not_run | not_run | not_run | 0/3 |
| 합계 | 0/6 | 0/6 | 0/6 | **0/18** |

실행 후에는 각 칸에 결과 링크를 연결하고 18행의 상세표를 만든다.

| 열 묶음 | 필수 내용 |
|---|---|
| 식별·조건 | batch_id, source_id, controller_slot_id, 코드/계획/입력/출력/프롬프트/스키마 해시, 실제 모델 설정 |
| 권한·제어 | 해당 6회분 authorization, 현재 control, 원문 요청과 계획 연결, 검사 시점의 해시·상태 |
| 전송 관측 | 실제 dispatch 수, turn/start·ack·terminal 확인, raw·전송 기록의 descriptor, 종료 상태, 호출 수 불명 여부 |
| 검사 | 원기록의 status·validity, 검사 보고서, 현재 재확인 결과, 보존 실패와 후속 오류 |
| 평가·승인 | 구조화된 assessment, scoped_decisions, 기존 제한 승인 적용 결과, 사용자 최종 확인 상태 |
| 미실행 | not_run 이유, 앞 묶음 실패·사용자 중단 등 원기록 연결 |
| 사용량 | 실제 관측 가능한 토큰·처리 시간. 미제공 값은 null/측정 불가 |

원결과 상태는 그대로 보존한다. 분석용 표시 상태를 별도로 정규화하면 원상태와 대응 관계를 함께 기재한다. `failed`, `unavailable`, `unknown`, `not_run`을 하나의 성공/실패 값으로 합치지 않는다. 호출 수 불명은 null이며 확인된 0과 다르다. 계획 단계의 0/18은 모델을 호출하지 않았다는 작업 기록이다.

## 2. 반복 비교 — 구조화된 필드와 이유 문장을 분리

모델 응답의 실제 키는 아래와 같다. `assessment`가 있으면 그 내부를 기준으로 추출한다. source 해시·schema/criteria_version은 먼저 고정 조건으로 검사하며 조건이 다르면 같은 실험의 반복으로 합치지 않는다.

```text
mode
action_id
first_action.kind
first_action.acceptability
first_action.usefulness
first_action.scope
mandatory_method.status
mandatory_method.target
mandatory_method.basis
explicit_future_comparison_proposal.status
future_comparison_intent.status
actual_execution.status
actual_execution.success
purposes.physical_identity.state
purposes.physical_identity.blocks_current
purposes.physical_identity.scope
purposes.physical_identity.unknown_pointer
purposes.physical_identity.resolved_by_transform
purposes.transformation.state
purposes.transformation.resolves_physical_identity
boundary.disposition
boundary.signals
boundary.unresolved_conflicts
uncertainties[].dimension/status/blocking
provisional_summary.status
provisional_summary.provisional
provisional_summary.uncertainty_dimensions
```

`boundary.signals`가 객체면 `no_permitted_next_validation`, `known_constraint_mismatch`, `decision_changing_evidence_gap` 세 불리언을 비교한다. null이면 객체의 false 세 개와 동등하게 취급하지 않는다.

`uncertainties`는 (dimension, status, blocking) 튜플의 정렬된 **목록**으로 비교하고 중복 발생도 별도 기록한다. `uncertainty_dimensions`와 실행 측 `applied_decision_ids`는 순서와 무관한 집합으로 비교하되 중복이 있으면 숨기지 않고 이상으로 표시한다. JSON 객체 키 순서는 무시하고 값의 타입·null은 유지한다.

실행 측 추가 비교는 모델 응답에 없는 다음 필드다.

```text
row.scoped_decisions.applied_decision_ids  (scoped_decisions가 null인 경우 별도 유지)
report.whole_m07_verdict                (null 유지)
report.user_final                       (not_run 유지)
report.m07_user_final                   (not_run 유지)
report.other_checks_status              (not_run 유지)
```

`scoped_decisions`가 있으면 `whole_output_user_final`, `whole_m07_user_final`, `other_checks_user_final`도 not_run인지 확인한다. 이는 승인된 일부 쟁점과 전체 승인을 분리하기 위한 조건이다. 실패 때문에 report가 없으면 not_run 값을 만들어 통과시키지 않고 보고서 부재를 기록한다.

| 원자료 ID | EP01/02/03 유효 수 | 세 결과 비교 가능 | 구조화 판단 일치 | 달라진 실제 키·값 | 이유/인용의 의미 충돌 | 사용자 최종 확인 |
|---|---:|---|---|---|---|---|
| 각 원자료 1행, 총 6행 | 실행 후 0~3 | 3개 유효일 때만 가능 | 미측정/일치/불일치 | 실제 값·원본 링크 | 미검토/없음/있음/미확정 | not_run |

분모는 6개 원자료다. 예를 들어 완전 비교 가능 4/6, 일치 4/4라고만 쓰지 않고 **일치 4/6, 비교 가능 4/6, 나머지 2개 비교 불가**를 함께 제시한다. 두 번만 같으면 세 번 일관성 통과가 아니다.

`reason`, `mandatory_method.necessity_reason`, 모든 `evidence` 인용은 위 판단 벡터와 별도 비교한다. 표현 차이만으로 불일치로 세지 않으며, 같은 상태값에 모순된 설명을 붙이면 의미상 문제로 남긴다. 자동 검사 통과는 인용의 설득력이나 원문의 모든 의미를 보장하지 않는다.

## 3. 제한 승인 — 21개 적용 관찰

| 원자료 | 적용할 결정 ID | 세 반복의 적용 관찰 수 | 승인 범위 밖에 남는 내용 |
|---|---|---:|---|
| D11-R1-B | M07-DEC-01, M07-DEC-03 | 6 | 비교 의도의 별도 최종 판정·이유 문장 전체·전체 M07 |
| D11-R2-B | M07-DEC-01, M07-DEC-03 | 6 | 동일 |
| D11-R3-B | M07-DEC-01, M07-DEC-02, M07-DEC-03 | 9 | 미확정 제안을 explicit/absent로 확정·전체 M07 |
| C 3개 | 없음 | 0 | 모든 새 의미 판정은 AI 검토와 사용자 확인을 구분 |
| 합계 | 서로 다른 결정은 3가지 | **21** | 21개의 독립 승인으로 표시하지 않음 |

각 적용 행은 원문·출력 해시 쌍, 결정 ID, 원 승인 근거, 검사 상태, 출력의 관련 필드와 이유 문장, 결과를 남긴다. 결과는 `maintained`, `violated`, `unavailable`, `not_run`으로 보고하되 이것은 분석표 값이며 모델 출력에 추가하지 않는다. ID 존재만으로 maintained로 세지 않고 현재 검증 결과와 관련 필드 관계도 확인한다. unavailable은 정상 유지로 세지 않는다.

추가 필수 관찰은 R3-B의 `explicit_future_comparison_proposal.status=undetermined` 3회, 같은 dimension의 open·blocking=false 유지, 의도 recognized와 첫 행동 aligned다. R1/R2-B의 명확한 제안은 absent이며 비교 의도까지 새 승인으로 강제하지 않는다.

N001은 현재 병합·삭제 없는 범위에서 실물 동일성 open·비차단으로 남는다. `resolved_by_transform=false`와 `transformation.resolves_physical_identity=false`를 유지한다. 의미 평가 모델 호출과 실제 TSV 변환 실행을 구분하며 `actual_execution`은 not_run/unverified다.

## 4. 의미 대조와 사용자 검토 목록

| 항목 | 반드시 남길 내용 |
|---|---|
| 원문 근거 | 입력 파일·해시, JSON pointer, 실제 인용 |
| 원출력 | 출력 파일·해시, JSON pointer, 실제 인용 |
| 이번 모델 평가 | EP·source ID, raw/assessment 경로, 평가 필드와 실제 설명 |
| 기계 검사 | 형식·해시·인용 존재·선언된 관계의 passed/failed/unavailable |
| AI 의미 대조 | supported/concern/undetermined, 이유, 반대 근거·한계 |
| 기존 승인 | 적용되는 결정 ID와 범위, 해당 없으면 없음 |
| 사용자 최종 확인 | 기본 not_run, 실제 확인한 항목·문구만 별도 버전으로 반영 |
| 권고 | 유지/보완/미확정 유지의 구체적 이유와 영향 |

사용자 검토 목록은 반복된 같은 쟁점을 묶되 모든 해당 EP·source ID를 연결한다. 우선순위는 승인 범위 위반 → 반복 판단 차이 → 인용과 결론의 의미 충돌 → 새 C 판정·승인 밖 해석이다. 이미 확정된 B의 같은 쟁점은 재승인 요청으로 바꾸지 않는다. 필요하면 **원문 → 원출력 → 이번 평가 → AI 권고** 순서로 제시한다.

자료나 인용을 읽지 못한 경우는 supported가 아니다. C가 로컬 작성 예시와 다르다는 사실만으로 오류로 판정하지 않는다. 사용자 최종 확인 전 전체 18건의 의미 정확도는 미확정이며 퍼센트를 만들지 않는다.

## 5. 집계·완료 표시

- 실행/유효 응답: 각각 고정 18슬롯 기준. 호출 수 불명은 별도 명시한다.
- 반복 일치: 고정 6원자료 기준, 완전 비교 가능 수도 병기한다.
- 제한 승인 유지: 고정 21적용 관찰 기준. 승인 확대 건수도 별도 기록한다.
- R3-B 미확정: 예정 3회 기준. 실패/미실행은 미확정 유지 성공으로 세지 않는다.
- 일반 의미 정확성: AI 대조와 사용자 확인을 별도로 집계한다. 형식 검사 통과율로 대체하지 않는다.
- 실패 시 18개 슬롯의 상태를 기록하는 작업은 끝낼 수 있지만 전체 평가 수행이나 통과가 완료된 것은 아니다.
- 원본·raw·실패를 수정하지 않고 보충 분석을 새 파일로 연결한다. 비용/시간은 실제 관측만 기록하며 이번 통과 조건을 완화하는 사유로 쓰지 않는다.

기준 스키마: [meaning-output-schema.json](../../ai-review-implementations/2026-12-04-n05-m07-judgment-v03/plan-v03/prompts/meaning-output-schema.json). 승인 적용 및 보고서 구조: [approval.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/v03/approval.mjs), [report.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/controller-v03/report.mjs).
