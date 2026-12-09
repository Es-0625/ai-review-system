# N02-F01-0.3 코드 품질 검토

2026-11-27 · Asia/Seoul. 판정: **NOT APPROVED — Important 1건 미해결**. 새 후보와 개발 snapshot 재시험 준비 코드만 검토했다. 실제 모델 호출·설치·원본 변경은 하지 않았다. 이 판정은 구현 품질에 관한 것이며 F01 전체 합격이나 사용자 최종 의미 판단이 아니다.

## 수정이 필요한 사항

### Q01 · Important · 기록/검사 예외 뒤 병렬 worker가 다음 모델 호출을 계속함

위치: [evaluation/replay.mjs](../evaluation/replay.mjs)의 최초 검토본 65–82행. 전송 호출까지의 try/catch가 64행에서 끝나므로, 원출력 복사·검사기·기대값 대조·result.json 저장(70–77행)의 예외는 공통 stopReason을 설정하지 않는다. Promise.all은 첫 worker의 reject에서 즉시 이탈하지만 다른 worker를 멈추거나 기다려 주지 않는다. CLI의 finally도 이 시점에 중단 처리기를 제거한다.

검토자가 임시 폴더에 5건·2병렬의 합성 fixture를 만들고 첫 모델 응답 직전에 result.json 경로를 디렉터리로 만들어 배타 쓰기 EEXIST를 발생시켰다. replaySnapshots가 호출 수 **1**에서 reject된 뒤에도 다른 worker가 **5/5**까지 합성 모델 함수를 호출했고 summary.json은 없었다. 이는 실제 디스크 장애를 관측했다는 뜻이 아니라, 결과 저장 실패 시 코드 경로를 직접 재현한 결함이다. 실제 모델 호출은 0건이었다.

이 경로에서는 예외 보고 후에도 추가 비용이 발생하고, 한 번만 실행하기로 한 시험의 호출/미실행/실패 집계가 완성되지 않을 수 있다. 검사기 예외도 동일한 try/catch 밖에 있다. 결과 처리 예외를 공통 중단 상태로 전환하고 미시작 호출을 차단하며, 이미 시작한 worker를 정리한 뒤 보존 가능한 원출력·오류·요약을 기록해야 한다. 같은 결과 파일을 덮어쓰거나 모델을 재호출하는 방식으로 복구해서는 안 된다.

정확한 합성 probe 코드와 실제 stdout은 [quality-persistence-probe-01.json](../../../PUBLICATION.md#omitted-evidence)에 보존했다. 구현 담당자가 보완하기로 했으며, 검토자는 코드를 고치지 않았다. 보완 후 회귀 검사와 재검토 전에는 실제 12건 실행을 승인하지 않는다.

## 직접 확인한 결과

| 범위 | 확인 |
|---|---|
| V05 변경분 | Ref 배열만 정렬하며 중복은 유지한다. 원래 summary 필드에서 기존 critical ID를 찾아 이동·변경·삭제에 note와 새 Ref를 요구한다. 기존 unknown 보존 검사는 유지된다. |
| V06 변경분 | 공통 JSON의 goal/done_criteria 최소 조건과 C02의 open blocking conflict 차단을 사용한다. wire 0.3 구조는 유지한다. |
| 기대 필드 비교기 | 전체 출력 shape와 6개 고유 completion을 검사한 뒤 명시적 필드를 비교한다. 객관적 차이와 전달받은 의미 평가를 분리하고 semantic_assessed=false를 유지한다. 구조 실패·잘못된 기대 정의를 passed로 만들지 않는다. |
| 정상 및 전송 실패 | 현재 전체 테스트 144/144 통과. 별도 합성 검사에서 최대 3병렬, 전송 실패 후 미시작 차단, 무출력의 검사 not_run, 부분 원바이트/전송 usage 보존, 운영자 중단 후 추가 호출 차단, 고정 입력 해시 변경 거부를 확인했다. |
| 실제/fixture 경계 | 재시험은 과거 상태를 개발 fixture로 명시한다. 모델 인자로는 해당 입력 바이트와 고정 instructions만 전달한다. 채택/실제 질문 전송/handoff는 0, 사용자 최종 의미는 not_run이다. |
| 프롬프트 연결 | 현재 공유 규칙 렌더 결과가 실제 고정 본문에 정확히 포함된다. 본문 SHA-256은 538837637fa1fa1048d6737dbe6af0a769d85d2f819b298e9ad6f7e4357d4376이고 preflight 기록과 일치한다. |

독립 전체 검사 명령:

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/*.test.mjs
```

최초 검사에서는 공유 규칙/프롬프트 정확 일치 1개가 실패하여 143/144였다. 구현 담당자가 문서 링크 수정 중 생긴 LF→CRLF 변환을 확인하고 LF를 복원했다. 검토자는 복원 후 prompt/preflight hash와 정확 일치를 직접 확인했고 전체 검사를 한 번 다시 실행하여 **144 통과, 실패 0, exit 0**을 확인했다. 실패 기록을 성공 기록으로 덮어쓰지 않았다.

- 최초 결과: [quality-review-tests-01.txt](../../../PUBLICATION.md#omitted-evidence).
- 현재 전체 재검사: [quality-review-tests-02.txt](../../../PUBLICATION.md#omitted-evidence).
- 추가 합성 경계 결과: [quality-targeted-checks-01.json](../../../PUBLICATION.md#omitted-evidence).

검토 범위에서 Q01 외의 Critical/Important 문제는 확인하지 못했다. 전체 테스트 통과가 Q01의 실패 저장 경로를 검증한 것은 아니며, 의미 적합성·실제 API 실행 결과·전체 대화 재현성도 검증하지 않았다. 기존 1,672개 원본 해시와 12개 입력/source binding은 별도 명세 검토의 근거이며 이번 품질 검토에서 전부 다시 감사한 것으로 주장하지 않는다.

