# N03 평가 제어기 품질 검토

2026-11-27 · Asia/Seoul · 품질 검토 에이전트

**최종 판정: PASS.** 초기 검토에서 발견한 Important Q01은 구현 담당자의 최소 수정과 독립 재검증으로 해소됐다. 현재 미해결 Critical / Important / Minor 문제는 발견하지 않았다. 이는 평가 제어기의 품질 판정이며 실제 N03 모델 성능의 통과 판정은 아니다. 이번 검토의 실제 F01 호출은 0회다. 검토자는 이 보고서만 작성했으며 고정 후보·평가 원본은 변경되지 않았다.

| 중요도 | 미해결 | 검토 중 해소 |
|---|---|---|
| Critical | 없음 | 없음 |
| Important | 없음 | Q01 |
| Minor | 없음 | 없음 |

## Q01 — 취소가 검증 완료된 의미 위반을 집계에서 제거함: 해소

**초기 중요도: Important · 현재 해소.** 아래 결함 설명의 위치는 초기 지문 `2b6d97ee…`인 `controller/session.mjs:201`, `:205`, `:207`, `:211`, `:231`이다.

검토 응답을 읽는 비동기 작업 중 취소가 도착하면, 응답 바이트는 정상적으로 반환될 수 있다. 제어기는 이 응답을 검증하고 `ai_result=violation`을 `ai-review-decision`에 저장한 다음 `assertNotAborted`에서 예외를 낸다. 이 예외가 응답 자체의 오류와 같은 `gate.error`에 저장된다. 이후 `!gate.error` 조건 때문에 이미 확인한 위반이 실제 core의 `semantic=failed`로 연결되지 않으며 `known_semantic_violation=false`가 된다.

수정 전 재현에서는 다음 상태가 동시에 존재했다.

| 관측 항목 | 실제 결과 | 필요한 결과 |
|---|---|---|
| 보존된 AI 검토 | `ai_result=violation` | 그대로 보존 |
| 자동 검사 | `passed` | 그대로 보존 |
| turn의 AI 의미 | `violation` | 그대로 보존 |
| `known_semantic_violation` | `false` | `true` |
| core 의미 검사 | `unavailable` | `failed` |
| 해당 slot 상태 | `incomplete / batch_aborted` | `failed`와 알려진 위반 사유 |
| batch 상태 / 실패 수 | `incomplete / 0` | `failed / 1` |
| 이후 슬롯 | `not_run` 29개 | 그대로 보존, 중단 사유는 `batch_aborted` |

채택·실제 전달이 발생한 결함은 아니다. 원출력도 보존됐다. 그러나 운영 규약의 “확인된 필수 의미 위반은 failed이며 이후 미실행으로 실패를 숨기지 않는다”는 판정 규칙을 어긴다. 실패 수가 왜곡되므로 실제 실행 전 수정이 필요하다.

재현은 소스를 바꾸지 않고 별도 Node 프로세스에서 `node:fs/promises.readFile`을 감싸, 첫 `.response.json` 읽기가 실제로 끝난 직후 바이트를 반환하기 전에 실제 `AbortController`를 중단했다. `syncBuiltinESMExports()` 후 `runBatch`를 동적 import했다. 모델은 실제 고정 workflow에 합성 ready JSON을 반환했고, 검토는 정상 결합된 M01 위반 + 나머지 잠정 적합의 8행을 반환했다. 실제 서비스 호출·재시도는 없었다. 이는 `await readFile` 경계의 취소 순서를 결정적으로 제어하는 검사이며, 검토 내용이나 core 결과를 임의로 변경한 검사가 아니다.

초기 재현의 원래 위치는 `<USER_HOME>/AppData/Local/Temp/n03-quality-cancel-review-ydvjgH/execution`이다. root가 이를 [quality-cancel-before-fix](../../../PUBLICATION.md#omitted-evidence)로 보존했으며 검토자가 [보존 기록](../../../PUBLICATION.md#omitted-evidence)의 57개 SHA를 모두 다시 확인했다. 특히 [위반 결정](../../../PUBLICATION.md#omitted-evidence), [turn 결과](../../../PUBLICATION.md#omitted-evidence), [slot 결과](../../../PUBLICATION.md#omitted-evidence), [batch 요약](../../../PUBLICATION.md#omitted-evidence)에 위 모순이 함께 남아 있다. 복사한 JSON 내부의 원래 참조는 변경하지 않았다. 이 자료는 합성 재현이며 실제 F01 관측 수에 포함하지 않는다.

최소 수정 기준은 응답의 검증 성공과 그 뒤 발생한 실행 중단을 분리하는 것이다. 정상 검증된 알려진 위반은 취소 이후에도 실제 semantic failed와 slot failed로 남기되, 추가 모델 호출은 멈춰야 한다. 검토 응답 자체가 불명확하거나 잘못된 경우를 의미 실패로 승격하면 안 된다. 고정 `basis`의 변경은 필요하지 않다.

최종 `session.mjs:188`에서 `known_violation=false`로 시작하고, `:201`의 전체 응답 검증이 성공한 뒤 `:205`에서만 위반을 확정한다. `:213`과 `:233`은 이후 취소 오류와 별개로 이 사실을 사용한다. `:240`은 slot의 실패를 유지하면서 batch 중단 사유를 `batch_aborted`로 남긴다. 수정 범위는 이 위반 보존 경로와 회귀 검사다.

추가된 `tests/controller.test.mjs:203`은 같은 읽기 경계에서 정상 위반·잘못된 출력 SHA·판단 불가의 세 경우를 실행한다. 정상 위반만 failed로 남고 나머지는 incomplete이며, 모두 revision 0·채택 없음·전달 없음·이후 29개 not_run을 검사한다. [red-05](../../../PUBLICATION.md#omitted-evidence)의 `false !== true` 실패와 [green-05-targeted](../../../PUBLICATION.md#omitted-evidence)의 통과를 읽고, 검토자도 아래 명령을 직접 실행해 **4/4 통과, exit 0**을 확인했다. 이 명령은 기존 일반 위반·취소·불명확/잘못된 ready 차단 경로까지 함께 확인한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test --test-name-pattern 'known semantic violation|cancellation during review|ready output with unknown|cancellation after review bytes' tests/controller.test.mjs
```

## 실제로 확인한 범위

명세 검토의 PASS를 근거로 대신 판단하지 않고 `controller/session.mjs`, `controller/run.mjs`, 전체 `tests/controller.test.mjs`, `docs/controller-interface.md`, `basis/docs/evaluation-protocol.md`를 읽었다. 호출되는 고정 workflow, 검증기, ArtifactStore 및 App Server 경계도 대조했다. 이 변경은 기존 제품 판단 로직을 대체하지 않는 평가 제어기로 검토했다.

| 경로 | 확인 내용 |
|---|---|
| 순서·격리·입력 | `session.mjs:57`, `:165`, `:173`의 고정 30개 schedule, 슬롯별 새 store/workflow, 재직렬화하지 않은 최초 Buffer를 확인했다. 현재 frozen manifest의 관측 수는 60이며 각 `output_ref`는 명시적 null로 시작한다. |
| 실제 후속 상태 | `session.mjs:121` 이후에서 실제 accepted waiting state, 현재 요청/회차의 sent 영수증, 아직 답하지 않은 질문 전체, 현재 accepted output의 질문을 확인한다. 누적 Source는 보존하고 원장 Source 전체·실제 revision·accepted_output으로 후속 입력을 만든다. |
| 원장 공개 | 현재 10개 사례의 실제 원장·checkpoint 선행 관계를 읽었다. `eligibleAnswers`는 사용한 답과 미충족 선행 답을 제외한다. 의미 대응은 AI의 명시적 routing에 의존하며, 코드가 의미를 판정했다고 간주하지 않는다. |
| 비동기 검토·자동 검사 | 실제 `validateModelOutput` 결과와 원출력에 결합된 8개 M 행을 사용한다. 불명확/잘못된 응답은 runtime 관측 거부로 ready 채택까지 차단한다. 최종 `modelReport`의 automatic을 우선하고 원래 validator 상태를 따로 저장한다. Q01 수정 후 확인된 의미 위반은 취소와 겹쳐도 실제 failed로 남는다. |
| 파일·원출력 | 실행 폴더 신규 생성, `wx`, 응답의 같은 파일시스템 내 배타 hard link, 응답 byte snapshot을 확인했다. live adapter는 실패 transport의 관측 usage와 partial bytes를 core로 전달한다. |
| 전송 경계 | `run.mjs:13`은 고정 instructions·정확 inputBytes·빈 임시 working directory·signal·기록 경로만 전송한다. 실제 전송은 새 ephemeral thread, 비활성 도구, 고정 모델/effort/tier 확인을 사용한다. private oracle·slot metadata·검토 요청이 모델 입력에 포함되는 경로를 발견하지 않았다. |
| 중단·분모 | 일반 형식/의미 실패 후 다음 독립 slot, 전송/사용자 중단 후 나머지 not_run 경로를 확인했다. 정상 완료도 사용자 의미 확인 전 incomplete이며 passed는 0이다. 전체 30개/60개 분모가 유지된다. 취소와 알려진 의미 실패의 교차 경로는 Q01 재검증에 포함됐다. |
| 실행 준비·지문 | 성공한 preflight 상태, 정확 prompt, 빈 도구/작업 폴더 관측, 환경 종류/버전·현재 외부 파일 SHA를 검사한다. 시작 freeze SHA를 고정하고 매 adapter 호출 직전 재검증한다. 자동 재시도, fallback, 평가 밖 추가 모델 호출 경로를 발견하지 않았다. |

## 검증 근거

`verification-before-completion` 원칙에 따라 주장과 실행 증거를 구분했다. 관련 경로만 다음 명령으로 새로 실행했으며 **7/7 통과, exit 0**이었다. 위 Q01은 이 기존 검사들의 교차 경계에 빠져 있어 별도 재현했다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test --test-name-pattern 'known semantic violation|cancellation during review|ready output with unknown|transport failure|live adapter|live preflight|pinned execution-freeze' tests/controller.test.mjs
```

기존 기록도 실제로 읽었다. `controller-tests-red-01.txt`는 14개 실패, red-02는 1개 실패, red-03은 1개 실패, red-04는 2개 실패를 포함한다. `controller-tests-green-04.txt`는 19/19 통과이고 `candidate-regression-01.txt`는 102/102 통과다. 이것은 기록 확인이며, 이 품질 검토에서 전체 두 suite를 다시 실행했다고 주장하지 않는다.

수정 후 전체 제어기 기록 [green-05](../../../PUBLICATION.md#omitted-evidence)는 **20/20 통과, 실패 0**이었다. 이를 읽어 확인했으며 검토자의 별도 실행 범위는 위 두 번의 집중 검사와 결정적 취소 재현이다.

`basis`의 실제 71개 파일을 `records/originals-before.json`에 있는 준비본의 같은 상대 경로 지문과 비교했다. 변경 0개, baseline 누락 0개였다. 준비 freeze의 31개 항목과 candidate binding의 38개 항목도 직접 SHA 검증했다. Q01 수정 후에도 전체 71개 파일을 재대조해 변경 0개를 확인했다.

초기 검토 대상 지문:

| 파일 | SHA-256 |
|---|---|
| `controller/session.mjs` | `2b6d97ee7ece2f0d3b5f03c4bf7bcbc508ec3272c7327dc68e660cb72f1ee2df` |
| `controller/run.mjs` | `aaf2e04fad6f5a5e216f10bbee931a8850782a6fca753ac5c4ba37f92f8a4e3d` |
| `tests/controller.test.mjs` | `2076ed2d1efd765197520db1d45118db3e5346d47722e86b3e7cb53ce52e0dd5` |
| `docs/controller-interface.md` | `93a4a2358a50372fb2db0ecd1d2007eba1cb1e680f6c6a7b95a9c4c2a74b02bc` |

최종 재검토 지문:

| 파일 | SHA-256 |
|---|---|
| `controller/session.mjs` | `7a38cd5d5a42c4496a4398a51f1615cdcbb9e8e9d07bc03d2165cfbde76d0fd0` |
| `controller/run.mjs` | `aaf2e04fad6f5a5e216f10bbee931a8850782a6fca753ac5c4ba37f92f8a4e3d` |
| `tests/controller.test.mjs` | `007c72efe252807518720a98cf9f23b7051f44882e5a22441572ebdc87b326cf` |
| `docs/controller-interface.md` | `93a4a2358a50372fb2db0ecd1d2007eba1cb1e680f6c6a7b95a9c4c2a74b02bc` |

## 한계

본 검토는 실제 서비스 가용성, 실제 30개 대화의 의미 정확성·일관성, 사용자 최종 의미 확인을 검증하지 않았다. 외부 실행 파일 SHA는 CLI 시작 시점에 확인되고, 모델/effort/tier는 전송마다 확인되는 범위다. 응답 형식·참조 검사는 의미 자체를 증명하지 않는다. 강제 프로세스 종료·저장 장치 실패에도 최종 summary 기록을 보장한다는 주장은 하지 않는다.
