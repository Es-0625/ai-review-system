# 감시 검사 중간 종료 진단 계획 0.1

진행: M1 → N05-P3 / 이번 진단 1/4. 기준일 2026-12-06, Asia/Seoul.

**목적:** 감시 검사 파일의 이전 비정상 종료를 상세 종료 기록과 Worker 정리 단계로 좁혀 확인한다. 원인을 입증하지 못하면 미확정으로 남긴다.

**구조:** 이전 묶음의 선택 파일을 별도 폴더에 바이트 그대로 보관한다. 원본 candidate는 변경하지 않고, 진단용 사본에서만 단계 기록을 추가한다. 외부 진단 실행기는 각 실행의 명령·시각·종료 코드·신호·stdout·stderr·TAP·단계 기록과 코드 해시를 새 경로에 보존한다. 동작 변경과 전체 회귀 실행은 이번 범위가 아니다.

**도구:** 설치된 Node.js 및 표준 라이브러리, 로컬 파일·Worker·작성된 가상 자료. 실제 모델·환경·전송 사전검사 및 네트워크 호출은 하지 않는다.

## 확정된 관찰과 가설

- 최초 전체 검사는 monitor 파일에서 16개 개별 통과 후 파일 단위 실패가 발생했다. 다음 10개 개별 결과가 없었다. 전체 프로세스 exit 1과 signal null은 검사 파일 자식의 값이 아니다.
- 기존 spec 보고기는 파일 자식 오류의 exitCode·signal을 표시하지 않는다. 뒤의 분리 TAP 검사와 전체 상세 진단은 통과했지만 최초 원인을 해결한 증거는 아니다.
- 인접한 두 invalid_worker 감사 기록은 응답 거부까지 진행된 사실을 보여 준다. 모드가 없으므로 stale/mixed의 정확한 대응은 추론이다.
- H1: 거부 응답 뒤 body finally → monitor.dispose → Worker.terminate → after-hook 사이에서 종료 또는 미완료가 생길 수 있다. 단계 기록으로 확인한다.
- H2: 종료 코드/신호를 보고기가 누락해 설명이 불가능하다. 의도적 자식 exit 7과 정상 종료를 통해 기록 경로를 확인한다. 이는 최초 종료의 원인 검사가 아니다.
- H3: 중복 정리 요청 자체가 문제라는 추정은 미입증이다. 실제 terminate 횟수·시작/완료·Worker exit와 after-hook 순서를 기록한다. 원인 없이 중복 소유·5초 정리 보호 규칙을 변경하지 않는다.

## 선택과 한계

전체 검사를 다시 실행하면 이전 부하와 가까워지지만 진단 범위가 넓고 재현 여부가 불확실하다. 소스 없이 종료 정보만 기록하면 정리 위치는 알 수 없다. 따라서 원본과 동일한 파일 검사 1회와 별도 추적 사본의 좁은 검사로 진행한다. 추적 I/O와 폴더 이동은 일정에 영향을 줄 수 있으며, 비재현을 해결·안정성 보장으로 해석하지 않는다.

## 수행 단계

- [ ] 1. 원본 manifest를 기준으로 선택 파일 복사·해시 확인. 큰 임시 검사 트리는 원위치에 보존하고 제외 범위를 명시한다. 과거 실패와 두 인접 Worker 감사 기록을 따로 고정한다.
- [ ] 2. 진단 실행기와 추적 사본을 작성한다. 종료 기록은 의도적 exit 7 / 정상 종료로 먼저 검사한다. 원본 candidate와 별도 추적 사본의 변경점을 저장한다.
- [ ] 3. 사전 고정한 로컬 진단만 실행한다. U01 원본 monitor 파일 26개 1회; T01 추적 monitor 파일 26개 1회; T02 stale·mixed의 좁은 2개 검사 5회(고정된 관측 횟수, 성공 시까지 반복하지 않음). 각 실패·누락·중단을 그대로 저장한다. 오류가 발견되면 해당 기록을 분석하고 추가 범위를 먼저 기록한다.
- [ ] 4. 원본 및 사본 보존, R3-B/승인 상태를 재확인하고 결과·남은 문제·재개 지점을 새 MD에 작성한다. 실제 평가 준비 완료로 승격하지 않는다.

## 추적 계약

Worker 생성 시 mode·test 이름·threadId·fixture를 연결한다. 메시지 관찰, gate 거부, body finally/정리, terminate 호출·완료, Worker error/exit, scope abort, after-hook 시작·body quiescence·모든 cleanup 완료·끝을 저장한다. 파일 자식의 uncaughtExceptionMonitor·beforeExit·exit 및 상위 프로세스 close 코드·신호를 기록한다. 예외를 삼키는 uncaughtException/unhandledRejection 처리기, process.exit 강제 종료, 운영 시간 제한, 자동 재시도는 넣지 않는다. 추적 방식 때문에 Promise/이벤트 일정이 바뀔 가능성을 명시한다.

## 완료 조건과 보호 조건

완료는 진단 범위의 수행·기록·해석·보존 검사가 끝났다는 뜻이다. 원인 해결과 M1 완료를 뜻하지 않는다. 최초 실패의 자식 종료 코드를 나중 검사로 소급 확정하지 않는다.

R3-B의 explicit_future_comparison_proposal=undetermined, intent=recognized, preparation_only, identity=open/nonblocking/no_merge_no_delete, actual_execution=not_run/unverified를 유지한다. 기존 B의 정확한 해시·승인 범위만 보존한다. C·새 other·U01/U02·M07 전체·사용자 최종 의미 판정은 승인하지 않는다. 과거 실제 평가 18계획/2실행/1유효/1실패/16미실행을 보존한다.

결과 파일: `results-and-remaining-monitor-exit-v01.md`, 재개 파일: `START-HERE-monitor-exit-v01.md`. 상세 증거는 `records/monitor-exit-v01/`에 둔다. 이번 진단의 U01/T01 등의 식별자는 기존 의미 승인 항목 U01/U02와 무관하다.
