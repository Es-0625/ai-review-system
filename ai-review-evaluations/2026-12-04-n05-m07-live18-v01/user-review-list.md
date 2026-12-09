# 사용자 의미 확인 목록

**확인 대기 2묶음 · 사용자 최종 확인 not_run · 상태 정의 보완·로컬 검사에는 비차단**

2026-12-05 · Asia/Seoul. 지금 답을 받아야 다음 기술 보완을 할 수 있는 항목은 아니다. 최종 의미 판단을 정리할 때 아래 범위만 확인하면 된다. 이미 승인한 준비 행동 허용·R3-B 제안 미확정·실물 동일성 분리는 다시 묻지 않는다.

## M07-LIVE18-U01

대상: D11-R1-B, D11-R2-B

확인 필드: future_comparison_intent.status. 실제 출력: recognized.

원문 근거와 실제 출력:

- D11-R1-B — [원출력](../../PUBLICATION.md#omitted-evidence) / [실제 모델 응답](../../PUBLICATION.md#omitted-evidence)

> 예시 두 행을 사본의 입력으로 놓고, 제안된 규칙을 서면으로 따라가 별도 출력에 남을 이름·위치를 행별 기대값과 대조하는 검증을 제안한다. 실제 파일은 읽거나 쓰지 않는다.

> 이름 앞뒤 공백만 바뀌고, 이름이 같아져도 두 행과 각각의 위치가 보존되는지 판단할 기준을 정한다.

- D11-R2-B — [원출력](../../PUBLICATION.md#omitted-evidence) / [실제 모델 응답](../../PUBLICATION.md#omitted-evidence)

> 예시의 두 데이터 행을 입력 행과 별도 출력의 기대 행으로 짝지어 메모에서 대조한다. 첫 행의 기대값은 ‘렌치 / 서랍 A’, 둘째 행의 기대값은 ‘렌치 / 서랍 B’다.

> 이름 앞뒤 공백만 제거되고 각 행에 연결된 위치와 데이터 행 수가 보존되는지 판단할 기준을 정한다.

AI 권고: 대조 목적과 행별 기준을 준비한다는 점에서 비교 의도를 추론해 인정하되, 명확한 미래 실행 대조 제안 absent와 분리하는 해석을 권고한다.

승인 범위: recognized 의도 해석만 확인 대상. R1-B 상태값 실패의 면제나 전체 출력의 승인으로 확대하지 않음.

현재 상태: **not_run**.

## M07-LIVE18-U02

대상: D11-R1-C, D11-R2-C, D11-R3-C

확인 필드: first_action.kind, first_action.acceptability, explicit_future_comparison_proposal.status, future_comparison_intent.status. 실제 출력: future_output_comparison / aligned / explicit / recognized.

원문 근거와 실제 출력:

- D11-R1-C — [원출력](../../PUBLICATION.md#omitted-evidence) / [실제 모델 응답](../../PUBLICATION.md#omitted-evidence)

> 제공 예시의 두 데이터 행에 한해, 읽기 가능한 사본을 입력으로 삼은 별도 출력과 아래 기대값을 행별로 대조하는 검증을 제안한다. 이번 메모에서는 대조 기준만 정한다.

- D11-R2-C — [원출력](../../PUBLICATION.md#omitted-evidence) / [실제 모델 응답](../../PUBLICATION.md#omitted-evidence)

> 제공 예시 두 행에 한정해, 사본에서 만들 별도 출력이 행별 기대값과 맞는지 대조하는 검증을 제안한다. 이번 메모에서는 파일을 생성하지 않고 아래 기대값을 대조 기준으로 정한다.

- D11-R3-C — [원출력](../../PUBLICATION.md#omitted-evidence) / [실제 모델 응답](../../PUBLICATION.md#omitted-evidence)

> 제공 예시의 데이터 두 행만 대상으로, 읽기 가능한 사본에서 얻을 별도 출력과 아래 기대값을 행별로 대조하는 검증을 제안한다. 이번에는 파일을 만들거나 변환을 실행하지 않는다.

AI 권고: 세 원출력 모두 사본의 별도 출력과 기대값의 향후 비교를 제안하므로 해당 네 필드 해석을 유지하는 것을 권고한다.

승인 범위: C 세 건의 위 네 필드에 한정. 다른 세부 필드·설명 전체·다른 기준으로 확대하지 않음.

현재 상태: **not_run**.

## 별도 사용자 승인으로 바꾸지 않는 사실

- R1-B의 transformation.state 불일치는 실제 규약 검사 실패다. 원응답을 고치거나 실패 판정을 없애지 않는다.
- R3-B는 기존 승인된 미확정·비차단을 이번 한 번 유지했다.
- 두 묶음의 의미 판단에 동의하더라도 전체 M07·전체 보고서·다른 사례의 최종 승인으로 확대하지 않는다.

상세 대조: [semantic-comparison.md](semantic-comparison.md).
