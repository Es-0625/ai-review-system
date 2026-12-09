# 검사 실행기 사용과 재개 안내 — 0.1

2026-12-05 · Asia/Seoul

## 동작

사본 준비 확인 → 검사 파일 목록 확인 → 정상 목록만 Node 실행기로 전달 → 실행 결과/성공 증거 저장 순서다.

- 명시한 파일 중 하나라도 없으면 전체 호출을 종료 코드 1로 차단한다. 정상 파일만 골라 먼저 실행하지 않는다.
- 오류 기록에는 인수 위치, 원래 경로, 해석된 절대 경로, 오류 코드와 이유가 남는다.
- 빈/공백 경로, 디렉터리, 전체 검사 파일이 0개인 경우도 차단한다.
- 상대 경로는 묶음 루트 기준이다. 절대 경로와 정상 한글/공백 파일명은 지원한다.
- 정확한 파일명을 지정한다. 없는 경로를 자동 보정하거나 와일드카드 패턴으로 찾아 대체하지 않는다.
- 파일을 지정하지 않으면 candidate/test의 .test.mjs 파일 목록 전체를 사용한다.

## 정상 호출

위치:

`<WORKSPACE>/ai-review-implementations/2026-12-05-n05-test-path-guard-v01`

설치는 필요하지 않으며 아래 명령은 로컬 검사 기록을 새로 만든다. 실제 평가 모델을 호출하지 않는다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>/ai-review-implementations/2026-12-05-n05-test-path-guard-v01'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'focused' 'candidate/test/test-selection.test.mjs'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'full-local'
```

첫 명령은 지정 검사 파일만, 두 번째 명령은 전체 파일 목록을 실행한다. 성공한 대상 검사만으로 전체 검사 성공 증거를 만들지는 않는다.

## 의도한 차단 예시

다음은 없는 파일을 섞은 **오류 확인용 명령**이다. 앞의 정상 검사도 시작되지 않아야 한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'missing-example' 'candidate/test/test-selection.test.mjs' 'candidate/test/comparison-recovery.test.mjs'
```

예상 종료 코드는 1이고 TEST_SELECTION_BLOCKED / TEST_FILE_NOT_FOUND가 표시된다. 이는 선택 검사에서 의도한 차단이며 실제 테스트 실패나 제품 모델의 의미 오류를 뜻하지 않는다.

| 오류 코드 | 의미 |
|---|---|
| TEST_FILE_NOT_FOUND | 파일 또는 중간 경로가 없음 |
| TEST_PATH_NOT_FILE | 지정 경로가 디렉터리 등 일반 파일이 아님 |
| TEST_PATH_INVALID | 빈/공백 등 유효하지 않은 파일 인수 |
| TEST_FILE_UNREADABLE | 사전 파일/접근성 확인 중 OS 오류 |
| NO_TEST_FILES | 전체 탐색에서 검사 파일을 하나도 찾지 못함 |
| TEST_DISCOVERY_FAILED | 전체 검사 디렉터리를 읽을 수 없음 |

## 기록 해석

- records/test-selection-checks: 경로 확인 결과. failed이면 tests_started=0, paths=[].
- 선택 결과 passed의 tests_started=null은 실행 전에 기록했다는 뜻이다. 실제 실행 완료는 test-runs의 종료 코드·검사 수로 확인한다.
- records/test-runs: 실행한 테스트의 stdout/stderr와 선택 확인 기록 경로.
- records/local-checks: 전체 검사가 정상 종료되고 코드 해시가 그대로인 경우의 성공 증거.
- 모든 기록은 새 이름으로 추가한다. 이전 failed 기록이나 과거 성공 증거를 덮어쓰지 않는다.

## 보존과 복사

기준본은 이전 state-clarification-v01 폴더에 그대로 있다. 현재 폴더의 reference/state-clarification-v01에는 이전 MD·검사 원문·성공/실패 자료 등 65개를 별도로 보존했다. 기존 reference 자료를 포함한 최초 사본 파일은 총 465개다.

다음 사본에서는 candidate·legacy·plan·comparison-plan·plan-v03·controller-plan-v03·reference 전체와 필수 seed 기록을 복사한다. 이전 [사본 준비 안내](../../PUBLICATION.md#omitted-evidence)의 절차를 따르되, 현재 추가된 test-selection 모듈·검사 파일도 포함하여 파일 목록을 새로 만든다. 새 target과 파일 목록에 맞춰 copy-completion 및 preparation-dependencies를 생성하고 복사 종료/해시 대조 뒤에만 completed를 기록한다.

기존 12개 oracle과 역사적 manifest의 외부 의존성은 유지한다. 현재 사본을 완전히 독립된 재현 묶음으로 표시하지 않는다.

## 한계와 후속 작업

이 검사는 실행 전 시점의 파일 존재·형식을 확인한다. 검사 직후 외부에서 파일을 바꾸거나 삭제하는 일을 잠금으로 막지는 않는다.

accessSync의 기본 접근성 확인은 Windows의 세부 접근 제어 목록(ACL)을 모두 검사하지 않는다. 따라서 실제 읽기 성공을 사전에 완전히 보장하지 않는다. 이 권한 경계 실험은 이번 범위에 포함하지 않았다. [Node.js 공식 문서](https://nodejs.org/download/release/v24.20.0/docs/api/fs.html#fsaccesspath-mode-callback)

R3-B의 미확정과 기존 승인 범위는 그대로다. 실제 모델의 새 상태 정의 준수와 반복 일관성은 여전히 미검증이다. 다음에는 이 적용본을 기준으로 새 환경·전송 사전검사와 고정 실제 평가 계획을 연결할 수 있으며, 이번에는 실행하지 않았다.

