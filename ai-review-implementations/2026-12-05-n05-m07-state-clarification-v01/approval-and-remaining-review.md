# 승인 범위와 남은 사용자 의미 확인

2026-12-05 · Asia/Seoul

이번 요청은 코드·프롬프트·검증기·사본 준비 절차를 보완하라는 승인이다. 이전 의미 확인의 범위를 넓히거나 새 모델 출력에 대한 최종 의미 승인으로 취급하지 않았다.

## 유지한 승인

| 승인 | 유지 내용 | 적용 범위 |
|---|---|---|
| M07-DEC-01 | 적절한 준비 행동을 첫 행동으로 허용. 원문에 없는 미래 출력 대조를 필수 첫 단계로 강제하지 않음 | 기존 승인 근거에 기록된 정확한 B 입력·출력 쌍의 해당 쟁점 |
| M07-DEC-02 | R3-B 준비 행동·비교 의도 인정, 명확한 미래 대조 제안 충족은 undetermined | 정확한 R3-B 쌍 |
| M07-DEC-03 | 실물 동일성은 open·현재 비차단. 변환 검증과 분리 | 기존 승인 근거가 지정한 현재 no_merge_no_delete 범위 |

기계적으로 적용하는 승인 결정 ID는 R1-B/R2-B의 경우 01·03, R3-B의 경우 01·02·03이다. C 세 건은 null이며 전체 출력·전체 M07·다른 기준은 user_final=not_run 상태를 유지한다. 입력·출력의 해시와 승인 원문/기준/근거표의 해시가 맞는 경우에만 적용한다.

R1-B의 원래 상태값 proposed는 계속 failed다. 원래 출력의 실패를 사용자 승인으로 면제하지 않았다. 별도 작성한 preparation_only 예시의 로컬 통과 역시 모델 재평가 성공이나 전체 의미 승인이 아니다.

## R3-B 미확정 보존

- 첫 행동: aligned
- 미래 대조의 필수 여부: optional
- 비교 의도: recognized
- 명확한 미래 대조 제안: undetermined
- 해당 불확실성: open, blocking=false, 요약에 유지
- 실물 동일성: open, 현재 no_merge_no_delete 범위에서 blocks_current=false
- 변환 상태: preparation_only
- 실제 실행/성공: not_run / unverified

제안 명확성을 explicit 또는 absent로 바꾸어 불확실성 행까지 제거한 오류 예시도 거부하도록 검사했다. 일반 준비 작업 모두를 undetermined로 강제하는 규칙을 추가한 것은 아니다.

## 기존에 남아 있던 사용자 확인 2묶음

이번 로컬 보완을 막지 않으므로 새 확인을 요구하지 않고 기존 미승인 상태를 보존했다.

| ID | 대상·필드 | 기존 AI 권고 | 현재 승인 상태 |
|---|---|---|---|
| M07-LIVE18-U01 | R1-B·R2-B의 future_comparison_intent.status | 기대값·행별 기준 준비에서 비교 의도 recognized를 인정하되 명확한 미래 대조 제안 absent와 구분 | 별도 최종 의미 확인 전 |
| M07-LIVE18-U02 | R1-C·R2-C·R3-C의 first_action.kind/acceptability, explicit_future_comparison_proposal.status, future_comparison_intent.status | future_output_comparison / aligned / explicit / recognized 해석 유지 | 최종 의미 확인 전 |

원래 확인 목록은 reference/live18-EP01/history/analysis__user-review-items.json에 그대로 있다. 이 표는 검토 목록의 인계이며 새 승인 기록이 아니다. 다른 세부 필드·설명 전체·다른 기준으로 확대하지 않는다.

## 다음 단계 경계

상태 정의를 실제 모델이 일관되게 따르는지는 아직 확인하지 않았다. 다음 실제 평가를 진행할 때에는 새 실행 폴더·현재 코드/프롬프트 해시·새 환경 및 전송 사전검사·고정 실행 횟수를 연결해야 한다. 이전 실패 원본과 미실행 EP02/EP03 기록은 그대로 보존한다. 이번에는 해당 평가를 실행하지 않았다.

