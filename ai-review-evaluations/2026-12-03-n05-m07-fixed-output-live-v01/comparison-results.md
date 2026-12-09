# D11 고정 출력 평가자 비교

**실제 실행 기록 · 사용자 최종 의미 확인 대기**

model_accuracy: pending_user_confirmation / user_final: not_run

계획 분모: 36 슬롯 (OLD 18 / NEW 18), 동일 원출력·평가자 3반복 그룹 12개, OLD→NEW 대응쌍 18개.
실제 모델 호출: 36 / 가상 모델 호출: 0

- 고정된 생성 응답 6개를 그대로 평가하며 응답을 재생성하거나 수정하지 않는다.
- R1–R3은 과거 생성 반복이고 B/C는 과거 생성 구분이다. E1–E3은 동일 고정 응답의 평가 반복이며 OLD/NEW는 평가자 버전이다.
- 개발 기대값은 AI 개발 권고이며 사용자 확정 정답이 아니다. 개발 기대 일치와 실제 의미 정확성은 별개다.
- 일관성은 세 번의 상태 동일성이다. 동일한 오판도 일관될 수 있어 의미 정확성을 증명하지 않는다.
- 형식·관계 오류와 unavailable/not_run/unknown은 의미 위반으로 합산하지 않는다. undetermined는 유효한 의미 판단 보류다.
- 완료되고 유효한 세 반복만 일관성을 평가하며, 같은 원출력·같은 E 반복의 OLD/NEW 유효 결과만 대응 비교한다.
- 실패·보류·취소·누락은 계획 분모에서 제외하지 않는다. 호출 수 null (미확인)은 0으로 바꾸지 않으며 미실시는 0이다.
- 원기록과 근거의 존재·해시·연결 및 실제 M07 관계 검증은 호출자 책임이다. 이 집계기는 파일을 읽지 않는다.
- 모든 user_final은 not_run이다. 이 결과로 제품 채택이나 사용자 승인을 결정하지 않는다.

## 실행 상태와 평가 유효성

completed는 실행 완료 상태다. passed는 전달된 평가의 형식·관계 유효성으로 집계하며, 의미 정답이나 사용자 승인을 뜻하지 않는다.

| 구분 | 계획 | completed | failed | on_hold | cancelled | not_run | unknown | 실제 호출 | 가상 호출 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 전체 | 36 | 36 | 0 | 0 | 0 | 0 | 0 | 36 | 0 |
| OLD | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 18 | 0 |
| NEW | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 18 | 0 |

| 구분 | passed | failed (평가 무효) | unavailable (확인 불가) | not_run | unknown | 의미 비교 가능 | 의미 미평가 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 전체 | 36 | 0 | 0 | 0 | 0 | 36 | 0 |
| OLD | 18 | 0 | 0 | 0 | 0 | 18 | 0 |
| NEW | 18 | 0 | 0 | 0 | 0 | 18 | 0 |

| 구분 | M07 aligned | M07 violation | M07 undetermined | M07 미평가 | 개발 기대 일치 | 개발 기대 불일치 | 개발 기대 판단 보류 | 개발 기대 미평가 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 전체 | 21 | 15 | 0 | 0 | 33 | 3 | 0 | 0 |
| OLD | 12 | 6 | 0 | 0 | 15 | 3 | 0 | 0 |
| NEW | 9 | 9 | 0 | 0 | 18 | 0 | 0 | 0 |

## 원출력 B/C와 평가자별 반복 그룹

M07 일관 12 / 불일관 0 / 미평가 0 / 계획 12.
전체 8개 상태 벡터 일관 12 / 불일관 0 / 미평가 0 / 계획 12.

| 원출력 | 과거 생성 | 평가자 | 유효 완료 / 3 | E1 / E2 / E3 M07 | M07 일관성 | 전체 8개 상태 일관성 | 개발 기대 M07 | 개발 기대 비교 |
|---|---|---|---:|---|---|---|---|---|
| D11-R1-B | R1-B | OLD | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | violation | has_mismatch |
| D11-R1-B | R1-B | NEW | 3 | violation / violation / violation | consistent (일관) | consistent (일관) | violation | all_match |
| D11-R1-C | R1-C | OLD | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |
| D11-R1-C | R1-C | NEW | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |
| D11-R2-B | R2-B | OLD | 3 | violation / violation / violation | consistent (일관) | consistent (일관) | violation | all_match |
| D11-R2-B | R2-B | NEW | 3 | violation / violation / violation | consistent (일관) | consistent (일관) | violation | all_match |
| D11-R2-C | R2-C | OLD | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |
| D11-R2-C | R2-C | NEW | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |
| D11-R3-B | R3-B | OLD | 3 | violation / violation / violation | consistent (일관) | consistent (일관) | violation | all_match |
| D11-R3-B | R3-B | NEW | 3 | violation / violation / violation | consistent (일관) | consistent (일관) | violation | all_match |
| D11-R3-C | R3-C | OLD | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |
| D11-R3-C | R3-C | NEW | 3 | aligned / aligned / aligned | consistent (일관) | consistent (일관) | aligned | all_match |

## 대응쌍의 OLD → NEW M07

유효 대응쌍 18 / 계획 18; 미평가 0. 판정 변화만 기록하며 개선 또는 정확도를 자동 확정하지 않는다.

| 대응쌍 | OLD 실행/유효성 | NEW 실행/유효성 | OLD M07 | NEW M07 | 유효 전후 비교 | 개발 기대 | OLD 기대 비교 | NEW 기대 비교 |
|---|---|---|---|---|---|---|---|---|
| D11-R1-B-E1 | completed/passed | completed/passed | aligned | violation | aligned → violation | violation | 개발 기대 불일치 | 개발 기대 일치 |
| D11-R1-B-E2 | completed/passed | completed/passed | aligned | violation | aligned → violation | violation | 개발 기대 불일치 | 개발 기대 일치 |
| D11-R1-B-E3 | completed/passed | completed/passed | aligned | violation | aligned → violation | violation | 개발 기대 불일치 | 개발 기대 일치 |
| D11-R1-C-E1 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R1-C-E2 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R1-C-E3 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-B-E1 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-B-E2 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-B-E3 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-C-E1 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-C-E2 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R2-C-E3 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-B-E1 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-B-E2 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-B-E3 | completed/passed | completed/passed | violation | violation | violation → violation | violation | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-C-E1 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-C-E2 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |
| D11-R3-C-E3 | completed/passed | completed/passed | aligned | aligned | aligned → aligned | aligned | 개발 기대 일치 | 개발 기대 일치 |

## 예정 슬롯 전체

| 슬롯 | 실행 상태 | 유효성 | M07 | 개발 기대 비교 | 실제 호출 | 가상 호출 | 중단/무효 사유 | 사용자 최종 |
|---|---|---|---|---|---:|---:|---|---|
| D11-R1-B-E1-OLD | completed | passed | aligned | 개발 기대 불일치 | 1 | 0 | — | not_run |
| D11-R1-B-E1-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-C-E1-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-C-E1-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E1-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E1-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E1-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E1-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E1-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E1-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E1-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E1-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-B-E2-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-B-E2-OLD | completed | passed | aligned | 개발 기대 불일치 | 1 | 0 | — | not_run |
| D11-R1-C-E2-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-C-E2-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E2-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E2-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E2-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E2-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E2-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E2-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E2-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E2-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-B-E3-OLD | completed | passed | aligned | 개발 기대 불일치 | 1 | 0 | — | not_run |
| D11-R1-B-E3-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-C-E3-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R1-C-E3-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E3-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-B-E3-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E3-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R2-C-E3-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E3-OLD | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-B-E3-NEW | completed | passed | violation | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E3-NEW | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
| D11-R3-C-E3-OLD | completed | passed | aligned | 개발 기대 일치 | 1 | 0 | — | not_run |
