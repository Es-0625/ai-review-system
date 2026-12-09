# N02-F01-0.3 코드 품질 재검토 02

2026-11-27 · Asia/Seoul. 판정: **APPROVED — 검토 범위에서 미해결 Critical/Important 없음**. [최초 검토](quality-review.md)의 Important Q01은 해결됐다. 최초 검토와 실패 로그는 그대로 보존하며 이 문서가 현재 보완본에 대한 판정이다. 실행 자료 고정과 기존 preflight 검사를 거쳐 계획된 개발 시험을 진행할 수 있다.

## Q01 재검토 근거

[evaluation/replay.mjs](../evaluation/replay.mjs)의 worker 전체를 감싼 예외 처리(88–102행)가 검증·결과 저장 실패에서도 공통 stopReason을 먼저 설정한다. 다음 호출 직전과 반복 시작의 중단 검사가 미시작 작업을 막고, Promise.allSettled(104행)가 이미 시작한 worker의 정리를 기다린다. 따라서 함수가 먼저 이탈하여 CLI 중단 처리기만 제거하던 최초 경로가 사라졌다.

result_ref는 성공한 쓰기 뒤에만 설정된다. 별도 runner-failure.json은 입력·출력 원바이트를 base64로 보존하고, summary는 recording_failed와 미실행 수를 기록한다. 요약 파일 쓰기까지 실패할 경우 오류 객체에 executionSummary를 붙여 CLI의 unpersisted_summary 필드로 출력하는 경로도 코드에서 확인했다. 이 마지막 CLI stderr 경로는 실제 파일시스템 장애로 실행 검증한 범위는 아니다.

검토자는 최초 [동일 probe](../../../PUBLICATION.md#omitted-evidence)의 script를 변경 없이 다시 실행했다.

| 직접 관측 | 최초 | 보완 후 |
|---|---:|---:|
| 계획한 합성 호출 | 5 | 5 |
| 최종 실제 합성 함수 호출 수 | 5 | 2 |
| 미실행 기록 | 최종 summary 없음 | 3 |
| 기록 실패 수 | 최종 summary 없음 | 1 |
| summary.json | 없음 | 있음, status=failed |
| 함수의 예외 이탈 | 1회 호출 시점에 이탈 | 없음; 진행 중 작업 정리 후 실패 요약 반환 |

보완 후 저장된 summary와 runner-failure를 직접 읽어 시작 2·미실행 3·recording_failed 1을 확인했다. fallback의 출력 base64, output.raw.json, 결과 행의 SHA-256은 일치했다. 의도적으로 충돌시킨 result.json 디렉터리는 그대로였고 failed row의 result_ref는 null이었다. 채택·전송·handoff는 모두 0, 사용자 최종 의미 상태는 not_run이었다. 실제 API 모델 호출은 0건이다.

정확한 재실행 stdout과 후속 파일 검증 결과는 [quality-persistence-probe-02.json](../../../PUBLICATION.md#omitted-evidence)에 보존했다. 추가된 회귀 테스트가 이전 구현에서 실패하고 보완 뒤 통과한 담당자 기록도 읽었으며, 검토자는 보완본을 독립적으로 다시 실행했다.

## 회귀 검사와 범위

다음 전체 명령을 보완 후 한 번 직접 실행하여 **145/145 통과, 실패 0, exit 0**을 확인했다. 새 저장 실패 회귀가 포함된 결과이며, 전체 stdout은 [quality-review-tests-03.txt](../../../PUBLICATION.md#omitted-evidence)에 있다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/*.test.mjs
```

프롬프트 공유 규칙 정확 일치 테스트도 통과했고, 고정 본문 SHA-256은 538837637fa1fa1048d6737dbe6af0a769d85d2f819b298e9ad6f7e4357d4376으로 현재 preflight 기록과 직접 일치 확인했다. 검토한 replay.mjs SHA-256은 1bcfa413b6611ca4853f9ace69a5c0e46a4fe21a22d142eca53666b1c1054150이다.

이번 재검토는 Q01 보완 코드·회귀·동일 재현의 확인이다. 최초 검토의 V05/V06·공유 규칙·기대 필드 비교·실제/fixture 경계 판단은 유지한다. 코드·원본·설정은 수정하지 않았고 설치나 실제 모델 호출도 하지 않았다. 12건 실출력의 의미 적합성, 전체 대화 실행, 사용자 최종 의미 승인 또는 F01 전체 합격을 뜻하지 않는다.

