# M07 0.3 제어기 구현 인계

2026-12-04 · Asia/Seoul. 구현자 범위: 새 사본 수정과 로컬 합성 검사. 실제 환경 프로브는 조정 에이전트가 코드 검토 후 실행한다. 이 문서는 실제 환경 준비나 모델 정확성 확인을 주장하지 않는다.

## 구현 결과

기존 `candidate/evaluation/comparison-runner.mjs`의 `runMeaningComparison`에서 `protocol: "m07-0.3"`을 명시하면 새 제어기로 연결된다. 기본 0.1/0.2 비교 경로는 유지하며, 알 수 없는 명시 protocol은 거부한다. 새 경로는 기존 `runSchedule`, `createControlMonitor`, `createN05Transport`와 실제 live 어댑터를 사용한다. 로컬 작성 답변 전용 `runLocalV03`를 모델 출력 인계에 사용하지 않는다.

새 계획은 원래 D11 B/C 입력·출력 여섯 쌍을 각각 한 번씩 연결한다. 이 일정은 구현 확인용이며 실제 여섯 번의 평가 허가는 아니다. 새 요청은 실행 문맥에 맞춘 프롬프트·루브릭과 기존 0.3 스키마, 원래 입력·출력, 정확한 전송 입력을 묶는다. 응답은 raw·어댑터 영수증·실제 래퍼/지침 바이트·전송 dispatch/ack/완료·검사 기록을 재검사한 후에만 채택한다. 실제 경로는 별도 현재 실행 허가, 현재 제어, 전체 로컬 통과 근거, 실제 환경 근거가 모두 필요하고 주입한 live factory를 거부한다.

R3-B의 준비 aligned, 비교 의도 recognized, 제안 명확성 undetermined와 blocking=false를 유지한다. 기존 0.3 관계 검사와 승인 엔진은 수정하지 않았다. 승인된 원문/출력 쌍은 null 또는 옵션 생략으로 승인 제약을 제거할 수 없다. C·새 자료·다른 기준·전체 M07·전체 보고서 승인을 올리지 않고, 전체 M07의 단일 적합 점수도 만들지 않는다. N001은 현재 병합·삭제 없는 범위에서만 비차단이며 계속 open이다.

새 D11 fixture는 기존 F01 workflow/materializeCase → N05 receive → buildModelInput 경로로 실제 로컬 인계한다. 생성된 산출물은 새 N05 입력뿐이며 `not_authorized_for_live_use: true`, 새 출력 not_run, 기존 출력 재결합 false를 기록한다. 기존 출력과 새 입력을 붙이는 음성 검사가 실패하는 것도 확인했다.

캐시는 코드·계획·모드·권한·환경·로컬 근거·현재 제어 파일의 해시에 묶인다. 시작만 남거나 바인딩이 바뀌면 자동 호출하지 않는다. 저장된 행의 판정·승인·호출 수도 raw/전송 근거와 일치해야 한다. 대기 중 pause/cancel/change/권한 철회와 제어 파일 유실·오류, 공개 직전 제어 변경을 반영한다. raw·검사·보고서 저장 오류가 기존 전송/JSON 오류를 덮지 않으며, 불명확한 호출 수는 null을 유지한다.

## 파일 변경과 보존

기존 파일 변경은 네 개다.

| 파일 | 변경 |
|---|---|
| `candidate/evaluation/comparison-runner.mjs` | 명시적 새 분기와 알 수 없는 protocol 거부 |
| `candidate/transport/runtime.mjs` | 관찰한 절대 경로·버전·해시를 별도 고정 selection에서 로드; 기존 검증 API 유지 |
| `comparison-plan/plan.json` | NEW 변형의 runtime.mjs 해시만 갱신 |
| `comparison-plan/bundle-manifest.json` | 해당 새 계획 바이트 해시 갱신 |

네 파일의 수정 전 바이트는 `records/pre-implementation/`에 보존했다. `records/pre-implementation/manifest.json`과 `records/controller-implementation-files.json`이 이전/현재 바이트 길이와 SHA-256, 보존 경로를 제공한다. 비교 계획의 OLD 변형·기존 의미 기대·판정은 변경하지 않았다. runtime-selection.json은 runtime 코드에서 해시로 고정하므로 임의 다른 실행 파일로 대체되지 않는다.

추가한 제품 파일은 `candidate/controller-v03/`의 plan/provider/evidence/preflight/runner/report/materialize/environment 모듈, `candidate/scripts/m07-controller.mjs`, `candidate/transport/runtime-selection.json`, `candidate/test/m07-controller-v03.test.mjs`, `controller-plan-v03/` 계획·프롬프트·README다. 관련 파일별 최종 해시는 위 파일 목록에 기록했다. 원본 전체 보존 감사와 최종 봉인은 조정 에이전트 책임이다.

고정한 실행 파일:

```text
C:/Program Files/WindowsApps/OpenAI.Codex_26.1123.13983.0_x64__2p2nqsd0c76g0/app/resources/codex.exe
codex-cli 0.173.0-alpha.4.1
SHA-256 6c6b97a54db72d435dad217f7a428add2b40318f4cb077409ad1945bd7923541
```

이는 `records/runtime-selection-observation.json`의 기존 관찰을 사용한 경로 보완이다. 구현자는 실제 인증/서버 검사를 실행하지 않았다.

## TDD·검증 기록

실패 기록은 삭제하거나 성공 기록으로 덮지 않았다.

| 기록 (`records/test-runs/`) | 결과·의미 |
|---|---|
| `controller-baseline-1796369343747-51d6391f.json` | 기존 784개: 783 통과, 이전 실행 경로 부재 관련 1 실패 |
| `controller-red-1796369855765-526210a0.json` | 새 경로·런타임·모듈 부재 등 31개 실패 확인 |
| `controller-green-attempt-1796370204425-e49c4d88.json` | 30/31 통과. JSON 파서 오류 문구에 대한 테스트 정규식 1개 보완 |
| `controller-boundary-red-1796370355758-5ea1d172.json` | 35/39 통과. 캐시 판정/횟수 모순 2개, 전송 기본 오류 보존 1개, CLI 구문 1개 실패 재현 |
| `controller-focused-1796370441543-bb316eee.json` | 새 검사·기존 0.3 92개·기존 비교·환경 검사의 161/161 통과 |
| `controller-wire-red-1796370550546-d89691d0.json` | 42/43 통과. 합성 래퍼가 actual-kind 하위 영수증을 받는 모드 경계 실패 재현 |
| `controller-wire-green-1796370638086-e9dedaa3.json` | 새 검사 43/43 통과 |
| `controller-full-1796370726918-f20c6a23.json` | **전체 827/827 통과**, exit 0, 전후 코드 해시 동일, 실제 모델 호출 0 |

전체 검사 명령은 이 적용본 루트에서 다음과 같다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs controller-full
```

전체 로컬 증명: `records/local-checks/000001-local-check.json`.

```text
candidate SHA-256 before/after:
7e4dfb308848a904e2d792583347b2059a096ab419fb1033b7200e91d48fe19e

controller plan lock SHA-256:
38746f9471d35aafd667756dbae5cdb732b6ac92f37b51d2f4ac478d15d78f2e
```

테스트는 로컬 합성 전송 및 거부 경계를 사용했다. 새 환경 프로브 함수의 로컬 테스트도 필수 근거 없이 runtime 접근 전에 거부되는 경우만 실행했다. 실제 모델 평가·생성·실제 turn/start는 0회다.

## 조정 에이전트의 후속 실행

검토 후 사용할 명시적 설정 세 개를 준비했으며 구현자는 실행하지 않았다. 후보 코드가 바뀌면 기존 전체 증명과 프로브 설정은 새 해시에 다시 묶어야 한다.

```powershell
# 실행 위치: 이 적용본 루트
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --prepare records/controller-prepare-config.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --run records/controller-simulation-config.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config.json
```

설정의 대상 디렉터리는 각각 `records/controller-materialization-current`, `records/controller-simulation-current`, `records/controller-environment-current`다. 프로브 설정은 현재 요청과 전체 로컬 증명을 descriptor로 묶는다. API는 다음 함수다.

```javascript
import { probeControllerEnvironment } from './candidate/controller-v03/environment.mjs';
await probeControllerEnvironment({
  directory, planDirectory, localCheckRef, requestRef,
  probeOnly: true, signal,
});
```

프로브는 기존 private 임시 auth snapshot을 사용하고 refresh credential/config를 복사하지 않는다. 고정 모델 설정 gpt-6.2-astra/xhigh/default/n02_openai를 바꾸지 않는다. `inspectEnvironmentBundle`로 실행 파일·인증·모델/설정·지침·도구·격리/정리·전체 제어 검사 근거를 각각 확인한다. 실패나 자료 부재도 기록하고 자동 재시도하지 않는다. 프로브 자체는 실행 권한을 발급하지 않으며 `probeOnly`의 전송 계층은 turn/start를 거부한다. CLI는 SIGINT/SIGTERM을 AbortSignal로 전달해 정리를 진행한다.

## 자가 검토와 남은 범위

승인 기준 C01–C13 및 C17의 구현·로컬 구조 확인을 완료했다. C14–C16의 실제 환경 관찰과 C18의 독립 명세/품질 검토·최종 보존 감사는 조정 에이전트 단계다. 실행 환경 프로브 결과는 성공/실패/불가를 그대로 별도 보고해야 한다.

일반적인 자연어 의미 정확성, 실제 모델의 0.3 형식 준수, 독립 평가 자료 성능, 실제 UI 제어 경험은 아직 검증하지 않았다. 현재 실행 환경 준비가 통과해도 이런 결과나 실제 평가 허가를 뜻하지 않는다. 8개 의미 기준을 한꺼번에 이전하거나 기존 점수를 새 기준으로 변환하지 않았다.

## 명세 검토 후속 기록

중첩 준비 근거 재검사 결함과 수정, 최신 전체 **845/845** 검사, 증명 000002 및 새 프로브 설정은 `implementation-followup-nested-proofs.md`에 기록했다. 이 문서 위쪽의 827개 검사·코드 해시·프로브 설정은 최초 인계 당시 기록이며 현재 실행에는 후속 문서의 증명을 사용한다.

## 품질 검토 후속 기록

기본 전송 오류와 저장된 미채택 보고서 참조 보존 수정은 `implementation-followup-quality-preservation.md`에 기록했다. 현재 동결 코드의 전체 검사는 **850/850**, 증명은 `records/local-checks/000003-local-check.json`, 프로브 설정은 `records/controller-environment-config-after-quality-fix.json`이다. 위쪽의 이전 코드 해시·검사·설정은 당시 기록으로 보존하며 현재 실행에는 최신 품질 후속 문서의 값을 사용한다.
