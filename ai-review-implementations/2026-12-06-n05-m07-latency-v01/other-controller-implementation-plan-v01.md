# M07 other 실제 제어기 연결 실행 계획 0.1

> For agentic workers: REQUIRED SUB-SKILL: subagent-driven-development 또는 executing-plans. 사용자가 연결·사전검사 실행을 승인했다. 단계별 재승인을 요구하지 않는다.

**Goal:** 의미 규약 0.4를 실제 평가 제어기의 요청·전송·검증·제어·보고서 경로에 연결하고, 실제 평가는 하지 않은 채 로컬 및 pre-inference 환경·전송 사전검사를 수행한다.

**Architecture:** 기존 v03의 공통 전송기·실행 순서·취소 감시·저장 기능을 재사용하고 controller-v04 접합부를 확장한다. 의미 판단은 v04 검증기와 정책 기대 대조를 함께 사용한다. 모델에게 전달하는 공개 본문과 실행 측 기대표·승인 근거를 별도 artifact로 저장한다.

**Tech Stack:** 기존 Node.js ESM·node:test·설치된 Codex app-server. 새 설치, 원본 수정, 실제 평가 모델 호출, 사용자 채팅 생성은 없다.

## 승인된 범위와 설계 선택

사용자는 앞 결과의 후속 제어기 연결·사전검사를 요청했다. 필요한 의미 규약·후보·기대표·승인 범위는 이미 고정돼 있다. 새 목표·기능을 확장하지 않고 같은 세부 설계를 연결한다.

| 대안 | 판단 |
|---|---|
| v03 제어기를 그대로 호출 | 새 catalog·items·정책 검사와 버전이 없어 부적합 |
| 로컬 작성 예시 워크플로를 실제 평가로 표시 | source_kind·호출 수가 달라 부적합 |
| 공통 transport/control/schedule + 새 v04 controller 접합부 | 선택. 실제 경로와 로컬 시뮬레이션을 같은 요청·검증 경로로 시험 |

실제 환경 사전검사는 기존 isolated runtime으로 initialize·환경 메타데이터·ephemeral thread/start까지 관측한다. turn/start는 금지하고 실제 평가 호출은 0이어야 한다. 실제 응답 판단 성공은 이번 검사로 증명하지 않는다. 사용자 요청은 records/other-controller-v04/current-user-request.md에 보존한다.

## 1. 사본과 기존 자료

- [x] 원본 manifest 2,164파일의 hash·bytes를 대조하고 별도 폴더에 복사.
- [x] 두 복사 준비 메타데이터만 새 경로로 연결. 변경 전 바이트 별도 보존.
- [ ] 변경 전 로컬 핵심·검사 경로 회귀 결과 저장.
- 원본 후보204, other21 items, v04 의미 자산·스키마·승인 bridge, v03 코드는 그대로 유지.
- 새로운 controller-v04 변경 전 plan.mjs와 controller-plan-v04/README.md는 별도 reference에 보관.

## 2. controller-v04 구현 계약

변경/생성 위치는 이 사본의 candidate/controller-v04/{plan,evidence,provider,preflight,runner,environment,report}.mjs, controller-plan-v04/{plan.json,bundle-manifest.json,README.md}, candidate/scripts/m07-other-controller.mjs, candidate/test/m07-other-controller*.test.mjs다. 기존 candidate/v04와 controller-v03는 변경하지 않는다. prepareLocalAttempt의 기존 공개 동작은 유지한다.

- loadControllerPlan(): 고정 6쌍·회차1·retry0·generation0, m07-0.4, model settings, source+catalog+expected+schema/prompt/policy의 현재 핀을 읽는다. 계획은 실행 승인이 아니며 live_evaluation_authorized=false다.
- 공개 model_request: 기존 buildModelRequest(source)와 정확히 일치. payloadBytes=공개 payload의 JSON, instructions=공개 system+출력 스키마. 전체 실행 문맥을 전송하지 않는다.
- 실행 request: 별도 model_request artifact, 실제 data artifact, source+catalog+expected descriptor, plan·asset pin, 제한 승인 binding을 가진다. expectedRef는 controller 계획에서만 가져온다.
- evidence: 원문 N05 구조·hash binding, 실제 전송 bytes/hash, current v04 관계 검증+정책 대조, 제한 승인, 전체 미승인 상태를 재검사한다. 실패/미검증은 원raw와 diagnostic에 남기고 채택하지 않는다.
- provider: 기존 전송기를 한 번만 호출. outputBytes와 transport 기록을 오류 후에도 보존하고 관계·정책 결과를 별도 필드로 저장한다. 자동 재시도 없음.
- runner: 기존 runSchedule/control monitor/cache를 사용한다. 코드·계획·현재 제어·local/environment proof를 dispatch 전후와 publication 직전에 재검사한다. pause/cancel/change/승인 철회/미검증/종료 불명은 진행을 막고 기록을 보존한다. simulation은 local_transport, live는 model_transport로 표시한다.
- report: 고정 후보 사실·결정·각 item의 인용·blocking·미결과 기존 5종, R3-B, 승인 범위를 표시한다. 관계/정책 상태를 분리하고 comparisonVector에는 공개 model_request의 hash와 private expected hash를 조건으로 준다. 실행 문맥의 경로별 해시를 모델 본문 해시로 오인하지 않는다.
- preflight: 연결 준비 결과와 실제 실행 권한 결과를 분리한다. 현재 명시적 평가 승인이 없으므로 live 실행 gate는 반드시 차단되어야 한다. 현재 요청을 임의 live authorization으로 재사용하지 않는다.
- environment: 실제 프로브는 위 current request, 현재 전체 로컬 증명, 새 controller plan에 결속한다. injectable runner/live authority/자동 retry를 허용하지 않는다. 기존 probeOnly=true 전송기를 사용해 turn/start 0을 원시 sent messages로 확인한다.

예정 공개 API:

```js
loadControllerPlan(planDirectory);
prepareLocalAttempt(sourceId); // 기존 요청 준비 API 유지
runControllerV04({protocol:'m07-0.4', executionMode:'simulation'|'live', directory,
  planDirectory, localCheckRef, environmentEvidenceRef, controlFile, authorizationRef,
  transportFactory, signal, onEvent});
probeControllerEnvironment({directory, planDirectory, localCheckRef, requestRef,
  probeOnly:true, signal});
preflightController(options);
```

transportFactory는 simulation에만 허용한다. live에는 설치된 현재 runtime을 쓰며 주입 전송기를 금지한다. 현재 연결 설정의 authorizationRef는 null, current control.authorized는 false다.

## 3. 로컬 검사의 구체적 조건

- [ ] 구현 전 assertion 기반 RED를 저장한다. 모듈 import 오류만으로 통과 증거를 대신하지 않는다.
- [ ] 6쌍 simulation에서 공개 본문만 실제 전달되고 raw·wire·관계·정책·보고서가 연결된다. actual_model_calls=0, simulated_model_calls=6.
- [ ] R3-B undetermined/recognized/preparation_only/open·false, 정확한 제한 적용7 관찰, 새 의미 승인0.
- [ ] relation failed와 policy failed/unavailable, 유효 catalog gap, 없는/변조된 expected, 다른 source/catalog/버전, 0.3 응답 혼입은 adoption 차단.
- [ ] 후보 누락·잘못된 묶음·가짜 인용·실물 동일성 해결·전체 승인 과장을 거절한다.
- [ ] pause/cancel/change·missing/malformed control·code/plan/proof 변조·unknown terminal에서 후속 호출·publication 차단과 late raw 보존.
- [ ] 현재 요청으로 live authorization을 만들거나 준비 통과를 실행 권한으로 사용할 수 없다. 실행 gate를 실제 호출해도 provider dispatch 0.
- [ ] 정상 캐시가 재호출을 만들지 않고 조작된 캐시가 다음 슬롯 진행을 막는다.
- [ ] raw/validation/report/result 저장 오류의 이전 기록·descriptor를 보존한다.
- [ ] 공개 요청·상위 보고서에 기대표/승인 내용이 모델 입력으로 섞이지 않는다. 보고서에는 실행 측으로 필요한 상태를 분리 표시한다.
- [ ] 기존995와 새 검사를 전체 실행해 현재 candidate hash 전후 동일·필수 제어검사 출력 존재를 확인한다.

예시 RED→GREEN 호출:

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs other-controller-red candidate/test/m07-other-controller.test.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs other-controller-full
```

파일 이름이 분리되면 새 고정 test plan에 모두 명시하며, 지정 파일 누락 시 실행 전에 차단한다. 자동으로 성공할 때까지 모델을 재호출하지 않는다. 로컬 테스트 수정 후 재실행은 실패 기록을 보존한다.

## 4. 실제 환경·전송 사전검사

- [ ] 코드 동결과 전체 로컬 통과 증명을 얻은 뒤 실제 probe를 정확히1회 시도한다.
- [ ] 설치 executable path/version/SHA, 로그인 유형, 현재 model/effort/provider/tier·fallback금지, 빈 도구/추가 지침, 권한이 제한된 임시 인증 snapshot과 정리/원본 인증 불변을 관측한다. 토큰 원문은 출력·평가 artifact에 저장하지 않는다.
- [ ] 실제 wire의 thread/start 지침을 새 공개 요청 준비와 대조하고, turn/start 부재·호출0·프로세스/정리 상태를 확인한다.
- [ ] 환경 passed 뒤 proof 재독해와 최종 연결 preflight를 실행한다. local/environment/transport 준비는 각각 기록하고, LIVE_AUTHORIZATION/LIVE_CONTROL 차단은 예상된 안전한 비실행 결과로 구분한다.
- [ ] 환경 실패/부재/미확인은 실제 관측 그대로 기록한다. 인증 만료 등 외부 조치가 필요한 사항은 다음 작업으로 남기고 평가를 강행하지 않는다.

## 5. 검토·인계와 완료 조건

- [ ] 구현 후 spec 검토 → 품질 검토. 발견은 재현·수정하고 원기록을 보존한다.
- [ ] 실제 source manifest와 과거 실패·승인 범위 보존을 다시 대조한다.
- [ ] 새 결과 MD에 구현, 로컬 증거, 실제 환경·전송 관측, 권한 차단, 미검증·남은 과제를 구분한다.
- [ ] 원본 모델 평가18/18·일관성4/6은 그대로 둔다. 이번 local/probe 결과로 수치를 대체하지 않는다.

현재 작업의 완료는 연결 코드·로컬 검사·실제 사전검사 수행과 결과 보존이다. 환경 관측이 unavailable이면 그 사실을 완료 보고에 포함하고, 환경 통과나 실모델 정확성 통과라고 표시하지 않는다. 실제6×3, 새 독립 자료, 전체72건·제어12개 모델 평가는 실행하지 않는다.
