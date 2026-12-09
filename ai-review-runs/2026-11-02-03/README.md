# 개정 0.3 — 충분한 합성 근거와 상충 근거 비교

**사례 A는 진행, 사례 B는 추가 검증으로 달라졌다.** 두 사례 모두 새 조정 배정 → 여섯 독립 검토 → 새 조정 취합을 실제 실행했다. 결과의 의미는 아래 가상 조건에 한정된다.

- 실행일: 2026-11-02 (Asia/Seoul), 실행 기록 ID: 2026-11-02-03.
- 세션 ID: `<SESSION_ID_REDACTED>`.
- 프롬프트 개정 0.3, 출력 `schema_version="0.1"`. 이전 0.3의 공통·조정·역할 지침과 출력 규약을 변경하지 않았다.
- 실제 새 에이전트 실행 16건: 배정 2건·검토 12건·취합 2건. 최초 문맥은 모두 분리하고 판단 보완 재시도는 0회다.
- 모든 사람·수치·관측 기록은 합성이다. 실제 고객 조사·문서 처리·결제·보안 시험·서비스 구현을 수행하지 않았다.
- 판단 범위: P1, 고정 12명, 한국어 텍스트 PDF 1–10쪽·5MB 이하, 사용자당 월 문서 100개·질의 1,000개·저장량 500MB 내 후속 시험 1회. 개발·출시·실제 문서 반입의 승인이 아니다.

## 비교 결과

| 항목 | A / DOC-201 | B / DOC-202 |
| --- | --- | --- |
| 합성 근거 | 명시한 C1–C6 기준을 뒷받침하는 기록 | A와 같고 E2-B만 추가 |
| 검색 품질 기록 | 70/72, 기준은 최소 69/72 | 동일 실행·출력·정답·규칙에 70/72와 45/72가 공존 |
| C1 문제·가치 | 충족 | 충족 |
| C2 업무·사용 흐름 | 충족 | 근거 부족 |
| C3 기술·데이터 | 충족 | 근거 부족 |
| C4 비용·운영 | 충족 | 충족 |
| C5 권한·복구 | 충족 | 충족 |
| C6 반례·대안 | 충족 | 근거 부족 |
| 검토 작성 범위 | 전체 | 전체 |
| 최종 결정 | **진행** | **추가 검증** |
| 구현 프롬프트 준비 | false: 구현 상세 부족 | false: 필수 품질 근거 미확정 |
| 실제 취합 | [A 원본](../../PUBLICATION.md#omitted-evidence) | [B 원본](../../PUBLICATION.md#omitted-evidence) |

B는 같은 O72·G72의 25개 과제 판정이 충돌한다고 기록했다. 한쪽을 임의로 선택하거나 평균·다수결로 해결하지 않았고, 원출력·정답·집계 이력을 대조할 후속 과제로 남겼다. 실제 검색 결함이 확정됐다는 판단도 하지 않았다. 독립된 수요·비용·권한 기준은 유지하고 품질에 의존하는 판단을 유보한 점이 사전 기대와 부합한다.

## 발견한 보완점

1. **선택 이유 필드명:** A는 `reason`, B는 `selection_reason`을 사용했다. 입력 규약은 키를 고정하지 않았지만 재사용 검증기는 후자만 요구했다. A의 원시 검사 실패를 보존하며 명시 지침 위반과 구분한다.
2. **시간 지표 집계식:** A C2는 중앙값끼리의 비율, B C2는 개인별 비율의 중앙값을 계산했다. E0의 정의가 모호했고 이번에는 모두 0.8 이하였지만 경계값에서는 달라질 수 있다. 후속 입력에 계산식을 고정해야 한다.

현재 프롬프트·사례·원본을 사후 수정하지 않았다. 보완 제안은 [실행·규약 메모](runtime-notes.md)와 [본문 의미 검토](manual-review.md)에 기록했다.

## 검증 결과

- 16/16 원본 JSON 파싱. 검토 12건·취합 2건의 필드·고정값·ID·참조 검사 통과.
- [A 원시 검사](case-a/validation-all.json): 계획의 `selection_reason` 6건으로 `pass=false`. [B 원시 검사](case-b/validation-all.json): `pass=true`.
- 원본 계획·검토 14개 파일의 취합 전후 SHA-256 일치. 사례·배정·검토 JSON을 정규화하지 않고 전달했다.
- [통합 확인](comparison-validation.json)의 `integrity_checks_pass=true`는 전달·원본·명시 규약 대조 범위이며, A의 원시 실패를 삭제한 값이 아니다.
- [의미 판정](semantic-assessment.json)과 [본문 대조](manual-review.md)는 자동 검증과 별도다. 한 쌍·각 1회 결과를 반복 신뢰도나 실제 사업성으로 일반화하지 않는다.

## 기록 목록

| 자료 | 링크 |
| --- | --- |
| 사전 설계·기대·계산 기준 | [시험 설계](test-design.md), [사전 기대](oracle.json), [기준 수치](expected-metrics.json), [입력 사전 점검](fixture-validation.json) |
| A 입력·설정·계획 | [사례](case-a/case-packet.json), [설정](case-a/run-config.json), [조정 입력](case-a/inputs/01-plan.md), [배정 원본](../../PUBLICATION.md#omitted-evidence) |
| B 입력·설정·계획 | [사례](case-b/case-packet.json), [설정](case-b/run-config.json), [조정 입력](case-b/inputs/01-plan.md), [배정 원본](../../PUBLICATION.md#omitted-evidence) |
| 12개 검토 원본과 근거 연결 | [본문 의미 검토의 기준별 표](manual-review.md) |
| 실제 취합 입력 | [A](case-a/inputs/03-synthesize.md), [B](case-b/inputs/03-synthesize.md) |
| 원본 해시 | [A](case-a/handoff-ledger.json), [B](case-b/handoff-ledger.json) |
| 실제 담당·완료 기록 | [실행 목록](execution-manifest.json) |
| 검사·전달 코드 | [A 검증기](case-b/validate-run.mjs), [B 검증기](case-b/validate-run.mjs), [취합 입력 생성](prepare-synthesis.py), [통합 검사](validate-comparison.py) |
| 결과를 반영한 설계 기록 | [전체 문서 16절](../../ai-review-system-design.md#16-개정-03의-합성-근거-조건-변화-시험) |

각 사례의 `inputs/02-C1.md`–`02-C6.md`와 `payloads/`에는 실제 전달 입력을 보존했다. 전체 문서의 변경 전 사본은 `main-document-before.txt`, 변경 대조는 `main-document.diff`에 남긴다.

검사를 다시 실행하려면 이 폴더에서 다음 명령을 사용한다. 검사 결과 파일만 갱신하며 에이전트·서비스를 다시 실행하지 않는다. A 명령의 종료 코드 1은 위에 명시한 선택 이유 키 차이이며 원본 수정으로 숨기지 않는다.

```powershell
node .\case-a\validate-run.mjs all
node .\case-b\validate-run.mjs all
python -X utf8 .\validate-comparison.py
```

