# N03 평가 제어기 명세 검토

2026-11-27 · Asia/Seoul · 독립 명세 검토 에이전트

**판정: PASS — 검토한 제어기 구현에서 미해결 Critical / Important / Minor 문제를 발견하지 않았다.** 이 판정은 평가 제어 경로의 명세 충족에 관한 것이다. 실제 N03 모델 성능이나 사용자 최종 의미 확인의 통과 판정이 아니다. 본 검토의 실제 F01 모델 호출은 0회다.

## 범위와 기준

`basis/docs/evaluation-protocol.md`, `basis/docs/execution-handoff.md`, `implementation-plan.md`를 기준으로 실제 `controller/session.mjs`, `controller/run.mjs`, `tests/controller.test.mjs`, `docs/controller-interface.md`를 확인했다. 고정 후보의 `src/workflow.mjs`, `src/contract.mjs`, `src/artifacts.mjs`, `transport/appserver.mjs`, `transport/codex.mjs`와 실제 연결도 확인했다. 구현자의 완료 보고만으로 판정하지 않았다.

| 중요도 | 미해결 발견 사항 |
|---|---|
| Critical | 없음 |
| Important | 없음 |
| Minor | 없음 |

## 요구사항 확인

| 요구사항 | 코드 근거 및 결과 |
|---|---|
| 고정 후보 재사용 | `controller/session.mjs:5`, `controller/run.mjs:8`에서 실제 ArtifactStore, validateModelOutput, createWorkflow, runAppServer를 가져온다. 검토 중 basis 파일을 수정하지 않았다. |
| 30개 순서·독립 상태·동일 최초 바이트 | `controller/session.mjs:57`, `controller/session.mjs:165`에서 고정 manifest를 읽고 각 슬롯의 새 store/workflow를 만든다. 최초 입력은 Buffer로 보존한다. 30개 슬롯·60개 시점의 합성 경로 검사로 반복 간 격리를 확인했다. |
| 답변 공개 순서·정확 Source·실제 previous | `controller/session.mjs:78`, `controller/session.mjs:121`, `controller/session.mjs:253`에서 이미 제공한 answer ID와 선행 조건, 현재 request/turn의 sent 영수증, 채택 질문·상태를 확인한 뒤 원장 Source 전체를 복제한다. 누적 원문과 실제 채택 previous를 유지한다. |
| 채택 전 비동기 AI 의미 검토 | `controller/session.mjs:185`에서 실제 검증 결과·원출력·현재 원문·기대 시점으로 요청을 만들고 응답을 기다린다. `controller/session.mjs:211`에서 알려진 위반을 실제 semantic failed로 연결한다. 불명확·잘못된 응답은 `controller/session.mjs:177`의 runtime 관측 거부로 ready 출력까지 채택하지 않는다. |
| 실제 V 검사와 의미 판정 분리 | `controller/session.mjs:150`의 automaticStatuses가 최종 model_output 보고서를 우선하며 원래 검증기의 상태를 별도 보존한다. AI 잠정 적합은 사용자 passed로 바꾸지 않는다. |
| 실패·중단 및 분모 보존 | `controller/session.mjs:238` 이후에서 형식/알려진 의미 실패, 검토 미완료, 전송 실패·취소를 구분한다. 앞선 실패를 보존하고 독립 슬롯 진행 또는 전체 중단을 적용한다. `controller/session.mjs:272`에서 원래 30개 대화·60개 시점과 passed=0을 유지한다. |
| 원본·원출력·기록 보존 | `controller/session.mjs:25`, `controller/session.mjs:160`, `controller/run.mjs:19`에서 배타 생성, 기존 실행 디렉터리 거부, 응답 byte snapshot, 실패 전송의 부분 출력·사용량 보존을 확인했다. |
| 실제 전송 경계·고정 설정 | `controller/run.mjs:13`에서 전송 인자를 inputBytes·instructions·빈 임시 작업 폴더·signal·artifact 경로로 한정한다. 고정 App Server는 실제 model/effort/tier를 확인하고 도구 호출·fallback·기술 재시도를 허용하지 않는다. 원장·평가 slot·검토 요청을 모델 입력에 넣지 않는다. |
| 실행 준비·지문 고정 | `controller/run.mjs:31`에서 성공한 현재 사전 점검, 정확 프롬프트, 빈 도구·작업 폴더 관측, 환경 기록과 현재 외부 파일 지문을 확인한다. `controller/run.mjs:56`에서 시작 freeze SHA를 고정하며 `controller/session.mjs:43`에서 매 호출의 freeze 교체 및 대상 파일 변경을 거부한다. 실제 사전 점검/환경 기록도 freeze의 필수 항목이다. |

## 검토 중 해소된 사항

- Important — 초기 `step.automatic` 집계가 최종 workflow V 보고서보다 순수 검증기 보고서를 먼저 읽었다. 현재 `controller/session.mjs:150`과 `tests/controller.test.mjs:171`에서 최종 model_output 실패/불가 상태가 우선하며 control_notice의 통과로 덮이지 않음을 확인했다.
- Minor — 초기 CLI는 사전 점검/환경 기록의 JSON 파싱만 확인했고 실행 중 freeze 자체의 교체를 고정하지 않았다. 현재 `controller/run.mjs:31`, `controller/run.mjs:57`, `controller/session.mjs:45` 및 추가 검사로 해소됐다.

## 직접 검증한 증거

작업 위치는 이 실행 폴더이며 설치된 `<USER_HOME>/AppData/Local/Programs/nodejs/node.exe`를 사용했다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/controller.test.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test --test-name-pattern 'live preflight|pinned execution-freeze' tests/controller.test.mjs
```

첫 명령은 마지막 guard 추가 전 17/17, exit 0이었다. 마지막 guard 코드와 추가 테스트 두 개를 독립 확인한 뒤 두 번째 명령은 2/2, exit 0이었다. 변경되지 않은 17개 검사를 반복하지 않았다. 최종 전체 실행 기록 `records/controller-tests-green-04.txt`도 19/19, 실패 0임을 읽어 확인했다.

또한 CLI를 실행하지 않고 실제 `loadEvaluation`과 `validateLivePrerequisites`를 호출했다. 현재 `records/preflight-acceptance.json` 및 `records/environment-before-live.json`의 검증이 passed였으며 외부 Node/Codex/global AGENTS 파일의 현재 SHA 비교까지 수행했다. 이 확인에서도 F01 호출은 0회다. 기존 고정 후보 102개 회귀와 localhost 사전 점검 전체는 이 검토에서 중복 실행하지 않았다.

## 검토한 최종 파일 지문

| 파일 | SHA-256 |
|---|---|
| `controller/session.mjs` | `2b6d97ee7ece2f0d3b5f03c4bf7bcbc508ec3272c7327dc68e660cb72f1ee2df` |
| `controller/run.mjs` | `aaf2e04fad6f5a5e216f10bbee931a8850782a6fca753ac5c4ba37f92f8a4e3d` |
| `tests/controller.test.mjs` | `2076ed2d1efd765197520db1d45118db3e5346d47722e86b3e7cb53ce52e0dd5` |
| `docs/controller-interface.md` | `93a4a2358a50372fb2db0ecd1d2007eba1cb1e680f6c6a7b95a9c4c2a74b02bc` |

의미 자체는 운영자가 실제 원문·출력과 M01–M08을 대조해야 한다. 구조 검사는 근거 위치와 응답 결합만 확인한다. 현재 외부 실행 파일 지문 확인은 CLI 시작 시점이며 모델·effort·tier 확인은 각 전송 시점이다. 실제 서비스 가용성, 실제 30개 대화의 출력, 비교 결과, 사용자 최종 의미 확인은 이 명세 검토가 검증한 범위에 포함하지 않는다.

## 추가 검토 — 검토 응답 수신과 취소의 경합

2026-11-27 · 최초 보고서 이후 품질 검토자가 발견한 취소 경합 수정만 추가 확인했다. 위 최초 검토 기록과 당시 지문은 이력으로 보존하며, 아래 변경 파일의 지문이 현재 검토본이다.

**추가 판정: PASS.** 미해결 Critical / Important / Minor 문제는 없다. 발견된 Important 문제와 수정 근거는 다음과 같다.

- 수정 전 문제: 유효한 AI 응답에서 의미 위반을 확인한 직후 취소가 들어오면 `gate.error`가 설정되어, 이미 알려진 위반을 `incomplete`로 낮췄다. 보존된 `records/quality-cancel-before-fix/batch-summary.json`에는 `ai_semantic=violation`인데 `known_semantic_violation=false`, `failed=0`, `incomplete=1`, `not_run=29`가 기록돼 있다. 이는 확인된 실패를 취소와 함께 보존해야 한다는 규약을 충족하지 못했다.
- 현재 `controller/session.mjs:201`에서 응답의 slot/turn/output SHA와 M01–M08 구조를 먼저 검증하고, `controller/session.mjs:205`에서 `known_violation`을 별도로 고정한다. 이후 취소 오류가 생겨도 `controller/session.mjs:213`의 실제 semantic failed 보고서와 `controller/session.mjs:233`, `controller/session.mjs:240`의 슬롯 실패 집계가 이 값을 유지한다. 취소는 별도로 전체 후속 호출을 중지한다.
- 잘못된 output SHA의 응답은 검증이 끝나지 않으므로 위반을 고정하지 않는다. `undetermined`도 고정하지 않는다. 두 경우 모두 채택·전달 없이 incomplete를 유지한다. 이미 알려진 위반과 확인되지 않은 검토를 구분하며 사용자 최종 상태는 여전히 not_run이다.

`tests/controller.test.mjs:203`의 새 회귀 검사를 읽고 독립 실행했다. 응답 bytes를 읽은 직후 취소를 주입하여 유효한 위반, 잘못된 SHA, 판단 불가의 세 분기를 실제 고정 workflow로 확인한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test --test-name-pattern 'cancellation after review bytes arrive' tests/controller.test.mjs
```

직접 실행 결과는 1/1, 실패 0, exit 0이다. 유효한 위반 분기는 failed 1 + not_run 29, 나머지 두 분기는 incomplete 1 + not_run 29이며 모든 분기의 채택 revision은 0이다. 기존 19개 검사는 중복 실행하지 않았다. 보존된 `records/controller-tests-red-05.txt`의 수정 전 실패, `records/controller-tests-green-05-targeted.txt`의 수정 후 통과, `records/controller-tests-green-05.txt`의 최종 전체 20/20 통과도 확인했다. 본 추가 검토의 실제 F01 호출은 0회이며 source/basis 수정은 하지 않았다.

| 변경 파일 | 추가 검토본 SHA-256 |
|---|---|
| `controller/session.mjs` | `7a38cd5d5a42c4496a4398a51f1615cdcbb9e8e9d07bc03d2165cfbde76d0fd0` |
| `tests/controller.test.mjs` | `007c72efe252807518720a98cf9f23b7051f44882e5a22441572ebdc87b326cf` |

`controller/run.mjs`와 `docs/controller-interface.md`는 최초 보고서의 SHA-256과 동일함을 확인했다.
