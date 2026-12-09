# N02 · F01 근거 표기 보완 0.2

**현재 위치: N02 최소 연결 완료 → D08 혼합 근거 보완과 한정 관측 완료 → N03 반복 평가 미착수.**  
2026-11-27 · Asia/Seoul · 후보 `N02-F01-0.2` · 프롬프트 `F01-PROMPT-0.3.1` · 입출력 규약 `F01-CONTRACT-0.3`

D08의 사용자 지시와 문서 설명을 같은 `user_explicit` 항목에 섞는 문제를 보완했다. 기존 검증 동작에 맞춰 프롬프트와 검사 기준에 **모든 근거 Ref의 출처 조건**을 명시했다. 문서 설명은 별도 `provided_claim` 항목으로, 사용자가 실제로 채택한 문서 조건은 `user_confirmed`와 직접 사용자 확인 근거로 연결한다.

## 결과

| 확인 범위 | 실제 결과 |
|---|---|
| 기존 자동 검사와 신규 검사 | **102/102 통과**: 기존 86 + 신규 16 |
| 고정 근거 경계 14개 | 정상 6개 채택, 오류 8개 차단. **14/14 기대 일치** |
| 과거 D08 원출력 재생 | V03 failed 유지. 원출력을 고쳐 성공 처리하지 않음 |
| 새 실제 D08 · 1회차 | 자동 passed·채택·ready_for_review. 문서 설명과 사용자 지시를 분리 |
| 새 실제 D12 · 1회차 | 자동 passed·채택·ready_for_review. 문서 조건 6개에 직접 사용자 확인 연결 |
| 재질문·실패 보완 재호출 | 두 실제 사례 모두 질문 0개, 보완 재호출 0회 |
| 의미 최종 확인·반복 평가 | 사용자 확인 not_run, N03/N04 미실행 |

**형식 보완은 이번 개발 관측에서 확인됐지만 F01의 일반적인 일관성·정확성이 완료된 것은 아니다.** AI가 원문과 응답을 대조한 결과는 별도 초안이며 사용자 최종 확인을 받은 것으로 표시하지 않았다. `ready_for_review`는 다음 아이디어 검토에 필요한 이해 상태이고 구현·보고서 작성 완료 또는 후속 실행 승인이 아니다.

## 사전 완료 조건

| 기준 | 결과·근거 |
|---|---|
| D08-AC01 문서·프롬프트·검증 기준의 일치 | 충족. [규칙 대응표](docs/evidence-basis-rules.md), [규약 검토](docs/spec-review.md), [품질 검토](docs/quality-review.md) |
| D08-AC02 정상·오류 경계와 기존 검사 유지 | 충족. 102/102와 14/14, 과거 D08 실패 유지 |
| D08-AC03 동결 후 지정된 실제 관측과 실패 보존 원칙 | 충족. [38개 파일 고정](../../PUBLICATION.md#omitted-evidence) 후 D08·D12 각 1회차, 추가 보완 호출 없음 |
| D08-AC04 기존 원본과 새 실행 구분 | [최종 검사](../../PUBLICATION.md#omitted-evidence)에서 기존 1,064개·기존 코드/검사 16개·고정 파일 38개·새 실제 기록 55개 지문 확인 |
| D08-AC05 실제 결과·한계·후속 작업 기록 | [결과](docs/results.md), [의미 대조 초안](docs/semantic-review.md), [남은 작업](docs/remaining-work.md) |

## 파일 안내

- [수정한 고정 프롬프트](../../PUBLICATION.md#omitted-evidence) · [규약과 검사 기준](../../PUBLICATION.md#omitted-evidence) · [근거 분리 예시](../../PUBLICATION.md#omitted-evidence)
- [고정 경계 자료](../2026-12-01-f01-resume-v02/candidate/fixtures/evidence-cases.json) · [저장된 14개 실제 검사 기록](../../PUBLICATION.md#omitted-evidence) · [전체 검사 TAP](../../PUBLICATION.md#omitted-evidence)
- [실제 실행 요약](../../PUBLICATION.md#omitted-evidence) · [실제 관측 감사](../../PUBLICATION.md#omitted-evidence) · [의미 대조 JSON](../../PUBLICATION.md#omitted-evidence)
- [구현 전 계획](implementation-plan.md) · [재개·검사 안내](docs/run-and-resume.md) · [기준 자료 안내](../../PUBLICATION.md#omitted-evidence)
- [보존한 이전 후보 0.1](../2026-11-26-n02-f01-v01/README.md)

다음 권고 작업은 **고정한 후보를 바탕으로 N03 기본 일관성 평가용 새 자료와 기대 판단을 준비하는 것**이다. 의미 대조는 AI 초안 → 사용자 최종 확인 방식을 유지한다. 검사 도구의 선택적 보완 1건과 실행 환경의 한계는 남은 작업 문서에 기록했다.
