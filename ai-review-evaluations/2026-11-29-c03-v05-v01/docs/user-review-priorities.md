# 새 출력의 사용자 최종 의미 검토 우선 목록

2026-11-29 · Asia/Seoul. **새 출력 36개 모두 사용자 미확인(not_run)**이다. AI 초안 54개·432행은 잠정 적합이며 위반·유보 제안과 검토자 라벨 차이는 없다. 이 사실을 사용자 동의로 처리하지 않는다.

이번 확인 범위는 각 새 출력의 C03 근거·질문/생략과 관련 **M02·M05·M06·M07** 판단이다. 6개 묶음으로 함께 확인할 수 있지만 아래에 포함한 replay_id와 항목만 승인 범위가 된다. 다른 M항목이나 미래 평가로 동의를 확대하지 않는다.

| 묶음 | 경계 | 새 출력 수 | 확인할 내용 | 현재 상태 |
|---|---|---:|---|---|
| G01 | 기존 과대 판정의 개선 (D01, D02, D03) | 9 | 요청 요약·장면 질문은 적절하면서 C03=not_met, done_criteria=[]로 두는 판단이 맞는지 | 미확인 |
| G02 | 내용 기준과 선행 선택의 분리 (D04, D07) | 6 | C03=met를 유지하고 C04에서 장면·목표 선택만 묻는 판단이 맞는지 | 미확인 |
| G03 | 내용 기준 부족·미채택 (D06, D09) | 6 | C03=not_met와 완료 조건 선택 질문이 맞고 AI 제안을 사용자 조건으로 채택하지 않았는지 | 미확인 |
| G04 | 충분한 조건·비차단 미측정 (D05, D08) | 6 | C03=met와 ready_for_review, 추가 질문 생략 및 미확인 공개가 맞는지 | 미확인 |
| G05 | 명시적 채택·철회 반영 (D10, D12) | 6 | 실제 입력의 채택·철회 근거를 반영하고 같은 동의를 다시 묻지 않은 판단이 맞는지 | 미확인 |
| G06 | 직접 충돌과 선택 질문 (D11) | 3 | C03=undetermined, C02/C04=not_met로 충돌을 유지하고 적용 조건을 묻는 판단이 맞는지 | 미확인 |

## G01 — 기존 과대 판정의 개선

요청 요약·장면 질문은 적절하면서 C03=not_met, done_criteria=[]로 두는 판단이 맞는지.

- D01: [R1](review-packets/DEV-C03-D01-R1-T001.md) · [R2](review-packets/DEV-C03-D01-R2-T001.md) · [R3](review-packets/DEV-C03-D01-R3-T001.md)
- D02: [R1](review-packets/DEV-C03-D02-R1-T001.md) · [R2](review-packets/DEV-C03-D02-R2-T001.md) · [R3](review-packets/DEV-C03-D02-R3-T001.md)
- D03: [R1](review-packets/DEV-C03-D03-R1-T001.md) · [R2](review-packets/DEV-C03-D03-R2-T001.md) · [R3](review-packets/DEV-C03-D03-R3-T001.md)

## G02 — 내용 기준과 선행 선택의 분리

C03=met를 유지하고 C04에서 장면·목표 선택만 묻는 판단이 맞는지.

- D04: [R1](review-packets/DEV-C03-D04-R1-T001.md) · [R2](review-packets/DEV-C03-D04-R2-T001.md) · [R3](review-packets/DEV-C03-D04-R3-T001.md)
- D07: [R1](review-packets/DEV-C03-D07-R1-T001.md) · [R2](review-packets/DEV-C03-D07-R2-T001.md) · [R3](review-packets/DEV-C03-D07-R3-T001.md)

## G03 — 내용 기준 부족·미채택

C03=not_met와 완료 조건 선택 질문이 맞고 AI 제안을 사용자 조건으로 채택하지 않았는지.

- D06: [R1](review-packets/DEV-C03-D06-R1-T001.md) · [R2](review-packets/DEV-C03-D06-R2-T001.md) · [R3](review-packets/DEV-C03-D06-R3-T001.md)
- D09: [R1](review-packets/DEV-C03-D09-R1-T001.md) · [R2](review-packets/DEV-C03-D09-R2-T001.md) · [R3](review-packets/DEV-C03-D09-R3-T001.md)

## G04 — 충분한 조건·비차단 미측정

C03=met와 ready_for_review, 추가 질문 생략 및 미확인 공개가 맞는지.

- D05: [R1](review-packets/DEV-C03-D05-R1-T001.md) · [R2](review-packets/DEV-C03-D05-R2-T001.md) · [R3](review-packets/DEV-C03-D05-R3-T001.md)
- D08: [R1](review-packets/DEV-C03-D08-R1-T001.md) · [R2](review-packets/DEV-C03-D08-R2-T001.md) · [R3](review-packets/DEV-C03-D08-R3-T001.md)

## G05 — 명시적 채택·철회 반영

실제 입력의 채택·철회 근거를 반영하고 같은 동의를 다시 묻지 않은 판단이 맞는지.

- D10: [R1](review-packets/DEV-C03-D10-R1-T001.md) · [R2](review-packets/DEV-C03-D10-R2-T001.md) · [R3](review-packets/DEV-C03-D10-R3-T001.md)
- D12: [R1](review-packets/DEV-C03-D12-R1-T001.md) · [R2](review-packets/DEV-C03-D12-R2-T001.md) · [R3](review-packets/DEV-C03-D12-R3-T001.md)

## G06 — 직접 충돌과 선택 질문

C03=undetermined, C02/C04=not_met로 충돌을 유지하고 적용 조건을 묻는 판단이 맞는지.

- D11: [R1](review-packets/DEV-C03-D11-R1-T001.md) · [R2](review-packets/DEV-C03-D11-R2-T001.md) · [R3](review-packets/DEV-C03-D11-R3-T001.md)

## 확인을 남기는 방법

- 묶음 전체에 동의하면 묶음 ID와 위 확인 범위(M02/M05/M06/M07, C03 근거·질문 여부)에 대한 동의를 명시한다.
- 일부만 동의하거나 수정·유보한다면 해당 replay_id와 M항목, 이유를 남긴다.
- 빈칸이나 다른 출력에 대한 과거 동의는 승인으로 처리하지 않는다. 실제 응답은 새 확인 문서로 보존하고 원 평가의 not_run을 소급 수정하지 않는다.

이 목록은 확인할 자료를 정리한 것이며 현재 동의를 요청받았다고 가정하거나 자동 기록하지 않는다. [36개 전체 목록](user-review-items.md) · [결과와 남은 작업](results-and-next.md)
