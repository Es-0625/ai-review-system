# C03 보완안 0.3 로컬 적용 — N02-F01-0.5

2026-11-29 · Asia/Seoul. **프롬프트·검증기·평가 기준 적용 및 로컬 검사 결과: 214/214 통과. 실제 모델 재평가 미실행.**

[승인된 기획 0.3](../../ai-review-planning/2026-11-29-c03-plan-v03/README.md)을 [기존 v04](../2026-11-28-n02-f01-v04/README.md)와 별도 폴더에 적용했다. 우선순위는 일관성 → 정확성 → 비용관리다.

| 항목 | 결과 |
|---|---|
| 후보 / 규칙 / 프롬프트 | N02-F01-0.5 / F01-RULES-0.6 / F01-PROMPT-0.6 |
| 입출력 규약 | F01-CONTRACT-0.3 유지; 모델 출력 필드 추가 없음 |
| 전체 로컬 검사 | 214/214 통과, 실패·취소·건너뜀 0 |
| 오류 7개 원출력 | 자동 passed 7, 기대값 failed 7 유지 |
| 정상 경계 8개 원출력 | 자동 passed 8, 기대값 passed 8 유지 |
| 실행 준비 검사 | 36/36 통과, 모델 시작 0, 관측 출력 0, not_run 36 |
| 실제 의미 개선 | 새 모델 출력이 없어 미검증 |

**오류 7개의 의미 문제가 해결됐다는 결과는 아니다.** 이번에는 선언된 직접 차단 조건의 누락을 자동으로 잡도록 고쳤고, 보존된 의미 오류를 기대 비교에서 계속 드러내며 정상 경계가 추가 거부되지 않는지 확인했다.

## 읽는 순서

1. [전체 결과·실패 이력·남은 보완점](docs/results-and-next.md)
2. [오류 7개와 정상 경계 8개의 상세 회귀 결과](docs/historical-regression.md)
3. [현재 평가 기준과 향후 완료 조건](docs/evaluation-criteria.md)
4. [공통 규칙 연결과 자동 검사의 한계](candidate/docs/core-rules-v06.md)

실제 대상 프롬프트는 [prompts.md](../../PUBLICATION.md#omitted-evidence), 공통 정의는 [f01-rules-v06.json](../../PUBLICATION.md#omitted-evidence), 의미 평가 지침은 [semantic-review-rules.md](docs/semantic-review-rules.md)이다.

## 재개 위치와 로컬 명령

이 폴더는 Git 저장소가 아니므로 별도 복사와 해시 목록으로 원본을 보존한다. 새 실행은 기존 기록을 덮어쓰지 않는 고유 label을 사용한다. 아래 명령은 로컬 검사만 수행하며 모델 실행을 시작하지 않는다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>/ai-review-implementations/2026-11-29-n02-f01-v05'
& '<USER_HOME>/AppData/Local/Programs/Python/Python312/python.exe' -X utf8 scripts/run-local-tests.py next-local-01
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' scripts/recheck-confirmed-outputs.mjs next-confirmed-01
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' evaluation/replay.mjs --validate-only
```

전제는 현재 파일과 Node.js/Python 실행 경로가 유지된 상태다. 첫 명령은 전체 로컬 시험과 실패 기록을 별도 보존한다. 둘째는 기존 15개 원출력을 바꾸지 않고 검사한다. 셋째는 준비 상태만 출력한다. 이미 같은 label이 있으면 새 label을 사용하며, 원 기록은 삭제하지 않는다. 원본 변경이나 실패가 발견되면 실패 기록을 남기고 원인을 확인한다.

`scripts/prepare-c03-fixtures.py`는 이전 v04 자료 생성 경로를 보존한 파일이며 이번에 실행하지 않았다. 기존 data가 있으면 거부한다. 현재 12종 자료는 새로 생성하지 않고 v04의 bytes를 그대로 복사했다.

다음 실질 단계는 별도 요청 범위에서 기존 D 12종의 새 36개 출력을 평가하는 것이다. 현재 plan의 권한은 `not_authorized / local_validation_only`다. H 독립 자료, 실제 질문 전달·상태 채택, 후속 검토 실행은 아직 수행하지 않았다.

원본 보호 목록은 [source-manifest.json](../../PUBLICATION.md#omitted-evidence), 복사 기준은 [copy-baseline.json](../../PUBLICATION.md#omitted-evidence), 단계별 상태는 [work-status.md](docs/work-status.md)에 있다. 기존 원본·과거 실패·이번 실패를 덮어쓰지 않는다.
