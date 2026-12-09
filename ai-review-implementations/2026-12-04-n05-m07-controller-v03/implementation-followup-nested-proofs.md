# 명세 검토 후속 수정: 현재 준비 근거의 중첩 파일 재검사

2026-12-04 · Asia/Seoul. 이 문서의 코드 해시·전체 증명·프로브 설정이 최초 `implementation-details.md`의 해당 값보다 최신이다. 이전 검사·실패·설정은 그대로 보존했다.

독립 검토에서 C06/C08 결함을 확인했다. 최초 live 사전검사는 전체 로컬·환경 근거를 검증했지만, 이후 제어 감시기는 두 상위 증명 파일의 바이트만 읽었다. 상위 파일이 그대로여도 내부 `raw_test_record`나 환경 관측 파일을 바꾸면 이전 게이트는 통과했다. 원재현은 `records/spec-review-20261204-independent/results.json`과 `nested-proof-gate/`에 남아 있다. 수정 전 runner/preflight 바이트와 검토 결과 사본은 `records/pre-spec-fix-1/`에 보존했다.

## 수정한 동작

`candidate/controller-v03/preflight.mjs`에 현재 환경 근거를 읽는 제한된 경로 검사를 추가했다. 대상은 N05-ENVIRONMENT-0.2의 고정된 8개 관측과 `control.raw_test_record`, `probe.request`, `probe.local_check.raw_test_record`다. 임의 JSON 필드나 경로를 탐색하지 않으며 무한 재귀·순환 참조를 만들지 않는다. 모든 파일은 원래 descriptor의 허용 경로·길이·SHA-256에 맞아야 한다.

`candidate/controller-v03/runner.mjs`의 live 제어 감시는 매번 전체 로컬 증명과 위 중첩 파일의 바이트를 확인한다. 호출·응답 채택·보고서 공개 게이트에서는 `inspectEnvironmentBundle`의 환경 의미 검사와 설치 실행 파일 해시까지 다시 확인한다. 대기 중 짧은 주기의 감시는 실행 파일 전체를 반복해서 읽지 않는다. 이는 성공 상태를 캐시하는 방식이 아니라, 처음 검증한 정확한 근거 바이트가 현재도 같은지 확인하는 방식이다.

현재 pause/cancel/권한 철회는 준비 근거보다 먼저 읽는다. 느린 환경 검사가 끝난 뒤에도 제어를 다시 읽으며, 준비 근거 오류는 기존 감시기의 중단 신호로 연결해 대기 중 전송과 후속 채택을 막는다. 오류가 이미 기록된 뒤 취소가 오더라도 최종 상태는 cancelled다. 환경 검사 도중 제어 파일까지 읽을 수 없게 된 경우에도 최초 환경 오류를 후속 읽기 오류로 덮지 않는다.

기존 0.3 관계·승인 조건, R3-B 미확정, 현재 요청의 실제 평가 금지는 바꾸지 않았다. 이번 후속 수정으로 기존 호환 계획이 고정한 파일은 변경되지 않아 추가 repin은 필요하지 않았다.

## 새 검사와 증거

`candidate/test/m07-controller-v03-readiness.test.mjs`에 18개 회귀를 추가했다. 현재 제품 monitor의 import 위치와 export 가시성만 바꾼 검사 전용 사본을 사용하며 실제 제어기 실행이나 전송을 호출하지 않는다. 합성 환경/권한 자료에는 검사 전용 표시가 있고, child_process 진입점은 호출 시 실패하도록 막았다. 관찰한 프로세스 호출은 0회다.

검사는 다음을 확인한다.

- dispatch와 publication 직전 로컬 raw, 환경 transport, 환경 control raw, probe의 local proof raw 및 요청 원문 변경 거부.
- 대기 중 중첩 로컬/환경 증명 변경에 따른 중단.
- 취소 우선순위와 이미 발생한 준비 오류 이후의 취소 상태 유지.
- 정상 대기 감시에서 실행 파일 재해시 0회, 공개 게이트에서 전체 환경 재검사.
- 환경 기본 오류와 뒤따른 제어 파일 오류의 구분.

| `records/test-runs/` 기록 | 결과 |
|---|---|
| `controller-nested-proof-red-1796371350187-9e6c8260.json` | 최초 중첩 근거 재현: 16개 중 13 실패 |
| `controller-nested-proof-red-complete-1796371393319-b972673e.json` | 독립 요청 근거·오류 후 취소 포함: 17개 중 16 실패 |
| `controller-nested-proof-green-1796371491927-dcf7c134.json` | 당시 새 17개와 기존 43개: 60/60 통과 |
| `controller-nested-primary-red-1796371548993-3a179313.json` | 후속 제어 읽기가 환경 기본 오류를 덮는 추가 재현: 18개 중 1 실패 |
| `controller-nested-proof-focused-1796371600713-7e6408d5.json` | 새 18개·기존 43개·환경 15개: 76/76 통과 |
| `controller-nested-proof-full-1796371686201-173e91d1.json` | **전체 845/845 통과**, exit 0, 실제 모델 호출 0 |

전체 검사 전후 후보 해시는 동일하다.

```text
4f06eea3b872bfb78dadf716ac104837a44169858752f227523794d43ab5e85c
```

새 전체 증명은 `records/local-checks/000002-local-check.json`이다. 최초 `000001-local-check.json`은 이전 코드의 기록으로 유지했다. 파일별 수정 전/후 해시와 새 검사 파일은 `records/controller-spec-fix-1-files.json`에 기록했다.

## 아직 실행하지 않은 실제 환경 프로브

새 설정은 `records/controller-environment-config-after-spec-fix.json`이다. 현재 요청과 새 전체 증명 000002에 묶이며 대상은 `records/controller-environment-after-spec-fix`다. 이전 `records/controller-environment-config.json`은 덮어쓰지 않았다.

```powershell
# 위치: 이 적용본 루트. 조정 에이전트의 명세·품질 재검토 후 실행.
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config-after-spec-fix.json
```

구현자는 실제 환경 프로브, 인증 관측, 실제 모델 평가/생성, 실제 turn/start를 실행하지 않았다. 실제 환경 결과와 최종 독립 검토 상태는 조정 에이전트가 별도로 기록한다. 코드가 다시 바뀌면 이번 증명과 설정도 새 해시에 다시 묶어야 한다.

## 이후 품질 검토에 따른 최신 증명

오류·보고서 참조 보존 수정 후 현재 전체 검사는 **850/850**이며 증명은 `records/local-checks/000003-local-check.json`이다. 최신 코드 해시와 새 프로브 설정 `records/controller-environment-config-after-quality-fix.json`은 `implementation-followup-quality-preservation.md`에 기록했다. 이 문서의 845개 검사·000002 증명·이전 프로브 설정은 당시 기록으로 유지한다.
