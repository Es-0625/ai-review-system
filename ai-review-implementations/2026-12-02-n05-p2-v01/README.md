# N05-P2 최소 검토 연결 적용본 0.1

**진행 상태: N05 2/4단계 — P1 규약화·P2 구현/로컬 검사 완료 · P3 실제 평가·P4 M1 근거 취합 미완료**  
2026-12-02 · Asia/Seoul · 일관성 → 정확성 → 비용관리

F01의 채택 결과를 받아 고정 프롬프트와 입력을 만들고, 응답의 실제 검사 결과에 따라 잠정 검토 보고서 또는 상태 안내로 연결하는 로컬 구현이다. 이번에는 작성된 가상 응답을 재생했다. **F01/N05 평가용 모델 호출은 0회이며, 모델 판단의 정확성은 아직 확인하지 않았다.** 개발·코드 검토를 위한 보조 에이전트 작업은 이 평가 호출 수와 다른 범위다.

먼저 [결과와 남은 작업](results-and-remaining.md)을 읽으면 된다. 실제 입력과 검사 경계는 [구현 설명](implementation-notes.md), P1의 42개 분기 대응은 [범위 대조표](coverage-matrix.md)에 정리했다. [구현 계획](implementation-plan.md)과 실패를 포함한 `records/`도 보존했다.

## 무엇을 연결했는가

```mermaid
flowchart LR
  F[F01 원본·채택·검사·인계] --> G[실제 수신 검사]
  G -->|통과| I[고정 프롬프트·정확한 입력 바이트]
  I --> L[로컬 응답 재생 1회]
  L --> V[원응답 보존·출력 검사]
  V --> C[최신 제어·의미 기록 확인]
  C -->|유효| R[MD 구성·저장 바이트 검사]
  R --> P[잠정 보고서와 실행 결과]
  G -->|차단| S[상태 안내·실패 보존]
  V -->|실패 또는 확인 불가| S
  C -->|취소·보류·변경| S
  R -->|표시 실패| S
```

수신·출력·표시·안내 검사를 별도로 저장한다. 정상 검토의 `hold`는 유효한 검토 결론이고, 검사 실패·확인 불가로 차단된 실행의 결론은 `null`이다. F01과 N05, 자동 검사와 AI 대조, 사용자 최종 확인도 서로 다른 상태로 남긴다.

## 읽어 볼 실행 예시

모두 가상 자료의 로컬 재생이며 의미 정답 사례로 인증한 자료가 아니다.

| 예시 | 결과와 파일 |
|---|---|
| 정상 | [잠정 보고서](../../PUBLICATION.md#omitted-evidence), [실행 결과](../../PUBLICATION.md#omitted-evidence) |
| 정상 형식의 보류 판단 | [보고서](../../PUBLICATION.md#omitted-evidence), [실행 결과](../../PUBLICATION.md#omitted-evidence). 내용 판단의 적절성은 미평가 |
| 원본 해시 불일치 | [상태 안내](../../PUBLICATION.md#omitted-evidence), [실행 결과](../../PUBLICATION.md#omitted-evidence) |
| 출력 검사기 없음 | [상태 안내](../../PUBLICATION.md#omitted-evidence), [실행 결과](../../PUBLICATION.md#omitted-evidence) |
| 응답 도착 뒤 취소 | [상태 안내](../../PUBLICATION.md#omitted-evidence), [실행 결과](../../PUBLICATION.md#omitted-evidence) |

## 로컬 재현

확인된 실행 환경은 Windows PowerShell 7.6.9, Node.js 24.18.0이다. 설치 명령이나 외부 서비스 연결은 없다. 아래 명령은 이 새 폴더를 작업 디렉터리로 사용한다. 실행할 때마다 새 기록이 생기며 기존 결과를 덮어쓰지 않는다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>/ai-review-implementations/2026-12-02-n05-p2-v01'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs local-check
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/local-demo.mjs normal
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/local-demo.mjs failed
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/local-demo.mjs unavailable
```

`run-tests.mjs`는 테스트 성공과 실패 모두 JSON·텍스트 로그로 보존하고 원래 종료 코드를 반환한다. `local-demo.mjs`는 `normal`, `hold`, `failed`, `unavailable`, `cancelled`를 받는다. 재생은 한 번이며 자동 보정·자동 재호출은 없다.

다음은 선택적으로 다시 확인할 읽기·로컬 검사 명령이다. 스키마 교차 검사는 로컬 테스트와 예시가 생성된 뒤 수행한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/check-f01-compatibility.mjs
& ./candidate/scripts/check-schema-oracle.ps1
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/verify-preservation.mjs
```

## 이어서 할 작업

다음 권고는 **N05-P3 개발 자료 실제 평가의 준비안**이다. 자료·정답 기대·반복·비교 기준선을 먼저 고정하고, 실제 전송 연결과 평가 범위를 정한다. 독립 신규 자료 검증을 연기한 결정과 사용자 최종 의미 확인 상태를 그대로 유지한다. 이번 로컬 검사로 N03/N04 전체 또는 M1의 완료를 선언하지 않는다.
