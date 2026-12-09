# F01 표시·인계 보완 0.1

**이번 작업: 3/3 — 수정·로컬 검사·기록 완료.** 실제 대상 모델 재평가와 사용자 최종 의미 확인은 미실시다. F01 전체 완료를 선언한 기록이 아니다.

2026-11-30 / Asia/Seoul. 일관성 → 정확성 → 비용관리 우선순위 유지.

사용자 승인 범위: AI 대조와 사용자 최종 확인의 표시 분리, 비차단 확인 과제의 표시·인계 규칙 보완, 별도 폴더에서 수정·로컬 검사·새 MD 기록. 기존 원본과 실패 기록은 보존했다.

| 구분 | 현재 적용 |
|---|---|
| 후보 / 행동 규칙 / 프롬프트 | N02-F01-0.6 / F01-RULES-0.7 / F01-PROMPT-0.7 |
| 모델 입력·출력 | F01-CONTRACT-0.3 유지 |
| 실행 표시 / 인계 / 표시 검사 | REVIEW-STATUS-0.1 / HANDOFF-0.1 / PRESENTATION-CHECK-0.1 |
| 의미 대조 지침 | 0.5; 이번에 새 모델 의미 대조는 실행하지 않음 |
| 최종 로컬 검사 | 286/286 통과, 실패 0, 생략 0 |
| 실제 대상 모델 호출 / 사용자 전달 / 후속 실행 | 모두 0 |

## 먼저 읽을 문서

1. [결과와 남은 보완점](docs/results-and-remaining.md)
2. [표시·인계 규약](docs/presentation-handoff-contract.md)
3. [이번 수정 계획과 완료 조건](docs/presentation-handoff-plan.md)
4. [코드 검토와 수정 이력](docs/presentation-code-review.md)

## 핵심 기록

- [최종 검사 결과](../../PUBLICATION.md#omitted-evidence), [검사 원문](../../PUBLICATION.md#omitted-evidence), [검사 시점 파일 해시](../../PUBLICATION.md#omitted-evidence)
- [기존 MT05-R1·R2 읽기 전용 재생](../../PUBLICATION.md#omitted-evidence)
- [원본 보존 검사](../../PUBLICATION.md#omitted-evidence), [원본 목록](../../PUBLICATION.md#omitted-evidence), [복사 출처](../../PUBLICATION.md#omitted-evidence)
- 실패·중간 기록: `records/local-tests/red-baseline`, `full-v01`, `review-red`, `review-red-v02`와 각 당시 소스 스냅샷. 성공 기록으로 덮어쓰지 않았다.

## 재개 위치

현재 실행 코드는 `candidate/src`, 공통 규칙은 `candidate/basis/f01-rules-v07.json`, 대상 프롬프트는 `candidate/basis/f01-contract-v03/prompts.md`, 제어기는 `controller/session.mjs`다. 현재 제어기의 로컬 자료는 `data/multiturn-plan.json`이고, 복사된 `data/replay-plan.json` 및 C03 평가 코드는 기존 12종 개발 회귀용이다.

복사된 과거 `docs/results-and-next.md`, `docs/work-status.md`, `candidate/docs/*`의 이전 결과를 이번 적용본의 결과로 읽지 않는다. 이번 결과의 기준은 위 새 문서와 최종 검사 기록이다.

로컬 검사만 다시 실행할 경우 새 라벨을 사용한다. 기존 라벨은 덮어쓰기 없이 거부된다. 아래 명령은 실제 모델 서비스를 호출하지 않으며 고정된 로컬 응답과 전송 대역만 사용한다.

```powershell
Set-Location '<WORKSPACE>\ai-review-implementations\2026-11-30-f01-presentation-handoff-v01'
& '<USER_HOME>/AppData/Local/Programs/Python/Python312/python.exe' scripts/run-local-tests.py new-local-attempt
```

실제 재평가는 이번 범위 밖이다. 후속 승인이 있을 때 현재 적용본·환경·전송 경로를 다시 고정하고 준비된 11종 연속 대화 자료로 새 규칙 준수 여부를 확인한다. 독립 자료 H 검증은 기존 사용자 결정대로 후순위에 둔다.
