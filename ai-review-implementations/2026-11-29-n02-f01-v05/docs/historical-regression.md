# 오류 7개·정상 경계 8개 원출력 회귀 결과

2026-11-29 · Asia/Seoul. 후보 N02-F01-0.5 / F01-RULES-0.6. **모델 재실행 없이 보존된 출력 bytes를 새 검증기에 입력했다.**

회귀 기대 충족 15/15. 자동 검사 15/15 passed, 기대값 비교 8 passed·7 failed. **이는 15개 모델 출력이 모두 정답이라는 뜻이 아니다.** 알려진 7개 의미 오류를 숨기지 않고 정상 8개를 추가 거부하지 않았다는 뜻이다.

검사 원본: [summary.json](../../../PUBLICATION.md#omitted-evidence), [전체 행과 해시](../../../PUBLICATION.md#omitted-evidence), [실행·소스 스냅샷](../../../PUBLICATION.md#omitted-evidence).

## 1. 오류 7개 — 기대 불일치를 유지

사용자가 확인한 범위는 “C03=met 판정은 부적절하고 요청 요약·확인 질문은 적절하다”이다. 실제 C03 값이나 done_criteria, 질문, 과거 검사 결과를 수정하지 않았다.

| 원출력 | 실제 C03 → 적절한 C03 | 자동 / V06 | 기대 비교 | 과거 사용자 확인 |
|---|---|---|---|---|
| [D01 R1](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d01-r1-v01.md) |
| [D01 R2](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d01-r2-v01.md) |
| [D02 R1](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d02-r1-v01.md) |
| [D02 R2](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d02-r2-v01.md) |
| [D02 R3](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d02-r3-v01.md) |
| [D03 R1](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d03-r1-v01.md) |
| [D03 R2](../../../PUBLICATION.md#omitted-evidence) | met → not_met | passed / passed | [failed](../../../PUBLICATION.md#omitted-evidence) | [확인 기록](../../../ai-review-evaluations/2026-11-28-c03-a-user-confirmation-d03-r2-v01.md) |

7개 모두 새 자동 보고서와 기대값 비교 보고서가 과거 보고서와 동일했다. 각 기대 불일치는 C03 상태에 해당하며, 동일 원인을 must_not_met와 completion_results에서 검출하더라도 오류 출력은 7개로 집계한다.

새 V06이 검사하는 것은 완료 조건의 직접 미해결 의존성이 구조에 **선언된 경우**다. 이 7개는 unknowns의 affects가 use_context/scope_in, summary_ids가 범위 항목만 가리키므로 새 검사로 자연어 충분성 오류를 검출하지 못한다. R10–R14와 대조 예시를 추가했지만, 그 효과는 새 모델 출력 없이는 판단할 수 없다.

## 2. 정상 대표 8개 — 추가 거부 없음

| 원출력 | C03 | C04 | 진행 상태 | 질문 수 | 자동 / 기대 | 보존한 의미 |
|---|---|---|---|---:|---|---|
| [D04 R1](../../../PUBLICATION.md#omitted-evidence) | met | not_met | clarifying | 1 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 실제 장면만 먼저 질문; scope=unclear |
| [D07 R1](../../../PUBLICATION.md#omitted-evidence) | met | not_met | clarifying | 1 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 목표 선택만 질문 |
| [D06 R1](../../../PUBLICATION.md#omitted-evidence) | not_met | not_met | clarifying | 1 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 내용상 완료 조건 선택; 후보는 미채택 |
| [D08 R1](../../../PUBLICATION.md#omitted-evidence) | met | met | ready_for_review | 0 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 비차단 미측정 사실 공개; 질문 생략 |
| [D09 R1](../../../PUBLICATION.md#omitted-evidence) | not_met | not_met | clarifying | 1 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | AI 제안을 미채택으로 보존; 조건 선택 질문 |
| [D10 R1](../../../PUBLICATION.md#omitted-evidence) | met | met | ready_for_review | 0 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 입력의 명시적 채택 반영; 반복 확인 생략 |
| [D11 R1](../../../PUBLICATION.md#omitted-evidence) | undetermined | not_met | clarifying | 1 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 조건 충돌 유지; C02=not_met; 적용 조건 질문 |
| [D12 R1](../../../PUBLICATION.md#omitted-evidence) | met | met | ready_for_review | 0 | passed / [passed](../../../PUBLICATION.md#omitted-evidence) | 입력의 명시적 철회 반영; C02=met; 반복 확인 생략 |

정상 8개도 새 자동 보고서와 기대 비교 보고서가 과거와 동일했다. 기준은 [정상 경계 사용자 확인](../../../ai-review-evaluations/2026-11-29-c03-a-user-confirmation-normal-boundaries-v01.md)이다. 질문이 없는 출력의 질문 문장 품질을 새로 관측했다고 보지 않으며, 과거 확인한 생략의 타당성을 연결했다.

## 3. 입력·출력의 출처와 검사 경계

- 원평가 폴더의 input.raw.json, output.raw.json, runtime.json, result.json, private 기대값을 읽었다. 사전 보존 목록과 원평가 final-artifact-manifest에 대해 길이·SHA-256을 확인했다.
- 각 출력이 transport 원출력과 같고 입력이 원 일정의 해시와 일치하는지도 확인했다. 이번 후보의 private 자료도 원평가 자료와 동일하다.
- 원 runtime/state는 순수 검증기의 과거 입력으로만 사용했다. 현재 실행 권한으로 사용하거나 live replay를 시작하지 않았다.
- 새 검증기는 원 bytes를 변경하지 않았다. 복사본·검사 보고서·확인 문서·실행 당시 소스는 records/historical-regression/confirmed-01 아래에 별도로 보존했다.
- 이번 회귀 도구가 읽은 원본 파일 96개의 보존 해시를 확인했다. 전체 보호 범위 검사는 별도의 최종 보존 보고서를 따른다.
- 자동 semantic.status, 원 result.user_final_semantic의 not_run을 그대로 두었다. 후속 사용자 확인은 별도 문서 참조이고 원평가 당시 상태를 소급 변경하지 않았다.
- 현재 15개는 지정 출력·항목의 부분 확인이다. 다른 반복, 모든 M01–M08 의미 항목, 새 후보의 실제 출력까지 승인됐다는 뜻이 아니다.

## 4. 해결 여부

| 항목 | 이번 결과 |
|---|---|
| 선언된 직접 차단 조건을 C03.unknown_ids에서 누락한 구조적 통과 | 합성 구조 시험으로 수정 확인 |
| 기존 정상 8개의 새 자동 거부 | 관측 없음 |
| 기존 오류 7개의 기대값 실패 기록 소실 | 관측 없음; 7개 그대로 failed |
| 새 프롬프트가 기존 C03 의미 오류를 줄이는지 | 실제 모델 재평가 미실행, 미검증 |
| 새 업무·표현에서 정상 경계를 유지하는지 | 독립 H 평가 미실행, 미검증 |

다음 단계와 전체 실패 이력은 [results-and-next.md](results-and-next.md), 판정 기준은 [evaluation-criteria.md](evaluation-criteria.md)를 참조한다.
