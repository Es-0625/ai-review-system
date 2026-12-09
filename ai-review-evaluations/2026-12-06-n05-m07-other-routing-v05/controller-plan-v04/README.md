# M07 0.4 컨트롤러 연결

이 폴더는 기존 0.4 자료를 실제 평가 컨트롤러에 연결하는 고정 계획이다. 원본 0.3 승인 자료, 0.4 catalog 204개와 `other` 후보 언급 24개와 사실 항목 21개, authored sample 6개를 변경하지 않는다. 실행은 6개 원본 source × 반복 1회, 자동 재시도 0회, 생성 호출 0회로 고정한다.

## API

`candidate/controller-v04/plan.mjs`의 `prepareLocalAttempt(sourceId)`는 기존 공개 API와 반환 본문을 유지한다. `loadControllerPlan(planDirectory)`는 고정 lock·assets·original input/output·catalog·private expected·sample을 재확인한다.

`candidate/controller-v04/runner.mjs`의 `runControllerV04({protocol, executionMode, directory, planDirectory, localCheckRef, environmentEvidenceRef, controlFile, authorizationRef, transportFactory, signal, onEvent})`가 평가 연결점이다. `protocol`은 `m07-0.4`, `executionMode`는 명시적 `simulation` 또는 `live`다. simulation에는 명시적 로컬 factory가 필요하고 live에는 factory 주입을 허용하지 않는다. 잘못되거나 확인 불가인 첫 슬롯에서 남은 슬롯을 `not_run`으로 보존하며 자동 다음 배치·재시도를 하지 않는다.

공개 model-request 전체 본문을 별도로 저장한다. wire에는 그 본문의 `payload` JSON 바이트, `system`, `output_schema`만 전달한다. private expected, 제한 승인 binding, source ID와 실행 문맥은 별도 context에 보관한다. `comparisonVector`의 request identity는 공개 본문 SHA/bytes이며 private expected identity는 별도다.

## CLI 로컬 실행

작업 위치는 이 격리 구현 폴더다. 다음은 `simulation-config.json`의 형식이다. 아래 폴더 이름은 새 실행 예시이므로 기존 결과를 덮어쓰지 않는다.

```json
{
  "protocol": "m07-0.4",
  "executionMode": "simulation",
  "directory": "records/other-controller-v04/local-example",
  "planDirectory": "controller-plan-v04"
}
```

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-other-controller.mjs --run simulation-config.json
```

로컬 CLI는 pinned authored sample을 기존 N05 transport의 synthetic runner에 넣는다. 실제 모델 호출은 0, 시뮬레이션 dispatch는 정상 완료 시 6이다. 모델 성능이나 실제 의미 평가 결과로 해석할 수 없다.

## 연결 준비와 실행 권한

`preflightController(options)`와 `--inspect <config.json>`은 연결 준비 `connection_readiness`와 실제 평가 권한 `evaluation_authorization`을 분리한다. 환경 검사가 통과해도 권한이 생성되지 않는다. 현재 요청은 연결 구현과 pre-inference probe만 승인하며 실제 평가 권한은 발급하지 않는다. 현재 control은 `authorized:false`로 두어야 한다.

```json
{
  "schema_version": "N05-M07-CONTROLLER-CONTROL-0.4",
  "action": "none",
  "authorized": false,
  "plan_sha256": "78e1324bcf1ce98670f732be59c5055ab8a56b85bb6aace42124a44f266663a7",
  "revision": 1
}
```

`probeControllerEnvironment({directory, planDirectory, localCheckRef, requestRef, probeOnly:true, signal})`는 현재 전체 local proof 및 `records/other-controller-v04/current-user-request.md`의 exact descriptor를 요구한다. CLI는 `--probe <probe-config.json>`이다. probe 설정에는 protocol/run/live authority/transportFactory를 넣지 않는다. root가 최종 코드 전체 검증 후 이 API로 실제 환경을 확인한다. 실제 설치 런타임·인증 메타데이터·모델/effort/tier/provider·추가 instruction/tool 없음·격리·원 인증 유지·cleanup을 관측하며 ephemeral thread/start까지만 수행한다. turn/start는 하지 않는다.

전체 proof는 현재 candidate SHA, full suite, 최소 995개, 0 실패, 실제 호출 0, 필수 pending-control 및 새 0.4 테스트의 통과 원출력을 요구한다. 이전 0.3 또는 복사 전 코드 proof를 사용할 수 없다. 예외·late raw·wire·관계/정책 검사·독립 저장 오류를 보존하며 null dispatch를 0으로 바꾸지 않는다.

## 해석 범위

관계 검증과 private policy coverage를 모두 재계산한 경우에만 채택한다. 유효한 `catalog_gaps`는 관계 통과와 정책 확인 불가를 함께 기록한다. 저장된 passed label만으로 보고서를 발행하지 않는다. 보고서는 후보 사실/결정 전체, other item/quote/relation/blocking, 기존 차원과 R3-B의 proposal `undetermined` 및 `open`/`blocking=false`를 표시한다.

R1-B·R2-B의 DEC-01/03과 R3-B의 DEC-01/02/03만 기존 정확한 원본 쌍에 적용한다. C 및 whole output/whole M07/other criteria의 사용자 승인은 `not_run`이다. 자동 검사는 일반 의미 진실·catalog 완전성·성능 향상·제안된 실제 작업 수행을 입증하지 않는다.

실제 평가를 별도로 명시 승인하는 미래 요청이 있을 때만 `N05-M07-CONTROLLER-AUTHORIZATION-0.4` 기록을 사용할 수 있다. 그 기록은 scope=`fixed_output_m07_details_and_other_only`, planned=6, generation_calls=0과 현재 plan/candidate/directory/control file, exact `local_check` 및 `environment` descriptor를 결속해야 한다. 현재 preflight-only 요청이나 역사적 준비 요청의 해시를 live 사용자 메시지로 재사용하면 거부한다. 이 구현 작업은 해당 권한 기록을 생성하지 않는다.
