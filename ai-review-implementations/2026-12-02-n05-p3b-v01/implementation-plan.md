# N05-P3-B 연결 구현·로컬 검사 계획

> 실행 방식: 승인된 P3-B를 같은 작업에서 단계별 구현한다. writing-plans / test-driven-development / subagent-driven-development 지침을 적용한다. 원본은 읽기 전용이며 새 적용본만 변경한다.

**목표:** 고정 12종 자료를 실제 전송·의미 대조·제어·비교 보고서에 연결할 실행기를 만들고, 실제 모델을 호출하지 않은 로컬 검사로 연결 경계를 검증한다.
**구조:** P2 로컬 경로를 유지하고 공통 실행 코어를 추출한다. 별도 live-workflow는 실제/시뮬레이션 모드를 명시한다. 외부 전송은 어댑터에 한정하고 고정 스케줄·영구 기록·최신 제어가 호출을 감싼다.
**기술:** 설치된 Node.js 내장 모듈, node:test, 기존 F01/N05 파일. 새 패키지·Git 저장소·사용자 채팅은 만들지 않는다.

기준 문서는 원본 P3 계획의 execution-readiness.md P3-B다. plan/은 그대로 보존한 사본이며 implementation_authorized=false는 계획 작성 당시의 기록이다. 현재 권고 진행 승인은 records/scope.json에 따로 기록했다. 실제 평가 권한은 없다.

## 작업과 책임

- [x] I01 새 폴더 생성, P2 candidate와 계획 사본·원본 해시 기준 저장.
- [x] I02 새 사본에서 P2 224개 기준선 검사.
- [x] I03 전송: candidate/transport/appserver.mjs, codex.mjs, n05.mjs; test/transport-live.test.mjs 및 가상 JSONL 서버.
- [x] I04 입력 준비·실행 코어: evaluation/materialize.mjs; src/workflow-core.mjs, live-workflow.mjs, intake.mjs; test/live-workflow.test.mjs.
- [x] I05 제어·스케줄·사전검사: evaluation/controller.mjs, preflight.mjs, controls.mjs; test/evaluation-controller.test.mjs.
- [x] I06 의미 대조: evaluation/meaning.mjs; test/meaning-live.test.mjs.
- [x] I07 보고서·CLI·통합 검사: evaluation/report.mjs, scripts/evaluate.mjs; test/evaluation-integration.test.mjs.
- [x] I08 사양 리뷰 → 품질 리뷰 → 전체 로컬 검사 → 원본 보존·결과 MD·재개 안내.

전송 구현은 별도 보조 에이전트 1개에 맡기고 다른 구현 에이전트를 동시에 실행하지 않는다. 나머지 경계는 주 에이전트가 연결한다. 완료 후 독립 사양 리뷰와 품질 리뷰를 차례로 거친다.

## I03 전송 계약

기존 F01 appserver·codex 사본을 재사용한다. P3 실제 설정(gpt-6.2-astra/xhigh/default), 도구 금지·재시도 0·config 비밀값 비저장을 유지한다.

예정 API:
```javascript
createN05Transport({
  executionMode, // live | simulation; 둘을 명시적으로 구분
  artifactDirectory, workingDirectory,
  runner, // 테스트에서만 가상 전송 함수/서버를 주입, 실제 기본값은 runAppServer
  liveAuthorized // true여도 workflow의 실제 현재 권한 검사를 별도로 통과해야 함
}).invoke({
  inputBytes, input_sha256, system, outputSchema, signal, onEvent
});
```

반환은 outputBytes(정확한 원바이트 또는 null), received_input_sha256, transport(경로 종류), actual_model_calls, simulated_model_calls, usage, transport_record(정확한 descriptor), status다. 오류에서도 수신 원바이트·관측 기록을 잃지 않도록 반환 또는 오류에 같은 자료를 싣는다. 실제 카운트는 turn/start 전송 관측으로 정하고 spawn 수와 혼동하지 않는다. 실제 시작 여부를 확정 못 하면 별도 불확실성을 남긴다.

- 먼저 실제 모델 없이 가상 stdio 프로토콜로 정상·도구 이벤트·모델 불일치·취소·응답 후 오류를 검사한다.
- 최초 실패 기록 보존 후 event hook·시작 카운트·원응답 전달을 구현한다.
- 설정·프롬프트·스키마는 상위 지침, INPUT_SHA256+입력 바이트는 데이터로 조립하고 두 해시 범위를 분리한다.
- simulation에서는 기본 실제 runner 호출을 거부한다. actual_model_calls=0과 simulated_model_calls를 구분한다.

## I04 원형 준비와 실행 코어

```javascript
materializeCase({caseId, planDirectory, directory});
// => {manifest, currentControl, roots, source_refs, fixture_origin}

runLiveReview({
  manifest, roots, runDirectory, controlProvider, transport,
  executionMode, promptText, signal, onEvent,
  semanticProvider, trustedActors, validator, hooks
});
```

materialize는 손으로 만든 F01 input/output을 createWorkflow의 local_fixture 출력으로 처리한다. 실제 검사·채택·인계 기록은 만들어도 실제 F01 모델 응답이라고 표시하지 않는다. 12종 자동 통과·D09 상위 의미 not_run 유지가 기준이다.

P2의 실행 제어를 공통 코어로 추출하고 runLocalReview의 동작·224개 검사를 그대로 유지한다. intake의 권한 모드 검사는 신뢰된 실행 옵션으로 local_replay/live/simulation을 구분한다. 실제 모드에서는 local_fixture 권한으로 통과할 수 없다.

먼저 검증할 행동:
```javascript
assert.equal(result.result.execution_status, 'completed');
assert.equal(result.actual_model_calls, 0); // simulation
assert.equal(result.simulated_model_calls, 1);
assert.equal(cancelled.result.adopted_review, null);
```

G01–10 → 실제/가상 전송 → 원바이트 저장 → V/의미 → 최신 G → R 또는 S 순서를 유지한다. 취소·pause/change는 이벤트로 주입하며 최종 제어 뒤 채택까지 await 없는 구간으로 유지한다. 입력·출력 교정, 자동 재호출, 강제 시간/비용 상한을 추가하지 않는다.

## I05 고정 스케줄과 사전검사

```javascript
runEvaluation({planDirectory, directory, executionMode, authorizationRef,
  transportFactory, semanticTransportFactory, controlProvider, signal});
```

72 의미 슬롯과 12 제어 시나리오를 고정 파일에서 읽는다. slot의 started 기록을 독점 생성한 뒤 호출하고 결과를 append한다. 같은 slot 완료·실패는 재호출하지 않는다. started만 남았으면 결과 불명으로 보류한다. 전체 실행기 lock은 중복 실행을 차단한다.

사전검사는 계획/자산 해시·모델 설정·쓰기 경로·권한·로컬 검사 증거·입력 준비를 확인한다. 로컬 모드는 실제 환경/인증 성공을 주장하지 않는다. live 모드는 사용자 메시지에 연결된 명시 권한과 현재 관측을 요구한다. 기존 평가 준비 manifest를 몰래 승인으로 바꾸지 않는다.

C01–C12는 계획의 지정 이벤트에서 주입한다. 그 지점에 도달하지 못하면 미검증으로 기록한다. C04/C05는 격리 수신 사본만 사용한다. C12는 원영수증과 주입 사본을 둘 다 보존한다.

## I06 의미 대조

```javascript
createMeaningProvider({planDirectory, oracle, transport, directory,
  roots, trustedActors, executionMode});
// => async ({checkpoint, request_identity, inputRef, outputRef, reportRef})
```

원문/고정 기대/M01–08/원응답을 1회 대조한다. arm/repeat 운영 ID는 가린 대조 사본에만 제거하고 원응답은 무수정 보존한다. AI 원응답의 verdicts만 실행 계층이 실제 요청·응답·행위자 해시와 연결한다. local simulation이면 source_kind=local_fixture를 명시한다.

중복 요청 0, 실제 연결 없는 passed 발급 0, 위반/유보/기록 불가 차단, 사용자 확인 자동 승계 0을 먼저 실패 검사로 고정한다. 정상 보고서 없는 결과의 사용자 평가는 별도 평가 검토 목록이며 confirmed를 만들지 않는다.

## I07 집계·CLI와 통합

CLI의 기본은 도움말/로컬 준비이며 명시 live 및 권한 없이는 모델 프로세스를 시작하지 않는다. 결과는 원본에서 자동 검사·AI·사용자·정상 보고서·안전 차단·예상/관측을 분리한다. 36쌍 비교 불가·미실시를 분모에서 제거하지 않는다. 3회/동등성/조건 변화의 구조 투영과 의미 검토 필요 표시를 같이 남긴다.

로컬 통합은 고정 패킷과 가상 응답으로 연결을 검사할 뿐 12종 모델 판단 정확성의 실제 평가가 아니다. 검사 시 실제 전송 runner 호출 금지·네트워크 0을 기록한다. 사용량 null과 이유를 유지한다.

## 재현 검사 명령

작업 위치는 이 MD가 있는 새 적용본이다.
```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' p3b-suite
```

test/의 224 기존 검사와 추가 검사를 같은 사본에서 실행한다. 최초 실패·수정 후 결과가 records/test-runs/에 각각 보존된다. 최종 통과 수는 실제 결과에서 집계한다.

## 이번 완료 조건

I01–I08 구현·로컬 검사를 마치고 주요 요구에 실제 검사 근거를 연결한다. 원본 P2/계획 묶음과 기존 전송 파일을 다시 해시 대조한다. 실제 모델 호출 0, 설치 0, 새 사용자 채팅 0을 유지한다. 현재 모델/인증·실제 의미 판단·사용자 최종 확인은 미검증으로 남기고 후속 실제 평가 조건을 문서화한다.

실제 결과: 전체 321/321, 독립 사양/품질 리뷰 통과. 72개 생성·12개 제어의 로컬 연결 및 재개 중복 호출 0을 확인했다. 실제 평가 모델 호출 0. 상세 결과와 한계는 [결과 문서](results-and-remaining.md), 다음 작업은 [재개 안내](resume.md)에 있다.
