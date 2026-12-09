# 의미 0.6·정책 0.3 지연 제어 고정 계획

이 계획은 의미 판단 `N05-M07-JUDGMENT-0.6` / `N05-M07-MEANING-0.6`과 other 정책 `N05-M07-OTHER-POLICY-0.3`을 기존 flow 0.6 지연 제어에 연결한다. 기존 `controller-v06`의 0.6은 실행 흐름 버전이며, 의미 버전과 구분된다.

배치 결과의 `schema_version`은 공통 finalization 계약에 맞춰 `N05-M07-LIVE18-RUN-0.6`을 유지한다. 새 `controller_version`, `flow_version`, `semantic_criteria_version`, `meaning_version`, `other_policy_version`은 별도로 기록하고, 영수증이 가리키는 결과를 다시 읽을 때 모두 검사한다. 공유 finalization 검증기의 허용 범위는 넓히지 않는다.

`base/plan.json`은 변경하지 않은 원본 입력·출력, `plan-v06` 후보·스키마·정책·private expected와 6개 authored sample을 묶는다. `plan.json`은 이 6개 슬롯을 EP01·EP02·EP03의 세 명시적 배치로 고정한다. 원본 B의 정확한 입력/출력 해시에 연결된 기존 결정만 계승한다. C, new other, U01, U02, 전체 출력/M07 최종 승인은 `not_run`이다.

고정 lock SHA-256:

- base: `770a291a6c399e1717df48611e18e08ba48b99e1c79c0b4536c9c95959bcd726`
- outer: `cbd38a87e5997c63387184969cab7574b1ee8759d72267c7ab3de8e659e2f095`

`candidate/controller-s06-latency-v01/`만 새 연결부다. 공개 요청은 기존 `candidate/v06/model-request.mjs`를 사용한다. private expected/audit와 승인 연결은 공개 payload에 포함하지 않는다. provider와 저장 결과 재검증 모두 같은 v0.6 검증기를 사용한다. 새 Worker는 매 필수/주기 검사마다 코드에 고정된 계획 lock, 현재 자료, expected와 audit의 파생 관계, 기존 B 승인 증거를 다시 검사한다. 시작 시 로드한 계획 객체를 현재 검사 결과로 재사용하지 않는다.

지연 monitor의 25ms 작은 제어/요청/권한 검사, 중단 latch, 최대 1개 heavy 작업, 정확한 generation/checkpoint/inspection-kind/tuple 확인, 필수 `full:true`와 periodic `full:false`, deep dispatch gate, 마지막 quick check는 기존 구현을 유지했다. 코드 변경은 `records/s06-latency-v01/fork-diff-v02.patch`와 `fork-provenance-v02.json`에 기록하고 v01 기록도 보존한다. job 계약, finalization, 저장 보호, transport, lifecycle, 원본 control/permission 검증기는 기존 모듈을 재사용한다.

출력은 기존 저장 보호 계층 안의 전용 `records/live-connection-v01/s06-latency-tests/<실행명>/` 아래로 제한한다. 분석·변조 fixture와 연결 이력은 `records/s06-latency-v01/`에 보존한다. 회귀 검사 실행기의 원기록은 기존 append-only `records/test-runs/`에 남긴다. 새 runtime 옵션으로 Worker·정책·계획을 선택하거나 바꿀 수 없다. live/probe는 기존 `LIVE_SCOPE_NOT_ENABLED` 경계로 차단되어 있다.

로컬 명령은 `candidate/scripts/m07-s06-latency-local.mjs`의 `--inspect` 또는 `--run-batch`이다. config는 `directory`, `batchId`, `requestRef`, `controlFile` 네 필드만 허용한다. request/control은 실제 로컬 요청과 현재 코드·계획에 연결되어 있어야 하며 이 CLI는 승인이나 control 파일을 자동 발급하지 않는다. 한 번의 `--run-batch`는 지정된 EP01/EP02/EP03 하나만 수행한다. 내장 전송기는 고정 authored sample을 사용하고 실제 모델을 호출하지 않는다.

```powershell
# 이 사본의 루트에서 실행. config는 위 네 필드의 기존 로컬 실행 설정이다.
node candidate/scripts/m07-s06-latency-local.mjs --inspect <local-config.json>
node candidate/scripts/m07-s06-latency-local.mjs --run-batch <local-config.json>
```

실패·미상·중단 후 자동 재시도나 다음 배치 진행은 없다. 원시 응답, 원래 transport 실패와 usage, 관측 가능한 호출 수 0/1/null은 보존하고 실패한 결과는 채택하지 않는다. cache와 선행 배치는 원시 요청/응답·wire·검증·승인과 finalization 영수증을 독립적으로 다시 읽어야 한다. 이미 완료된 배치의 cache 검사도 새 finalization 거래를 필요로 한다.

204개 기대 결정은 99 existing / 81 excluded / 24 other, 21 groups 그대로다. 이 고정 자료에서 future group은 0개다. R3-B는 제안 명확성 undetermined, 비교 의도 recognized, 변환 preparation_only, 실물 동일성 open·비차단·no_merge_no_delete, 실행 not_run/unverified를 유지한다.

로컬 simulation 통과는 모델 의미 판단의 정확성·일관성, 실제 환경 준비, 전송 준비 지연, 사용자 UI 중단을 입증하지 않는다. L01 비교는 다시 수행하지 않았다. 향후 live 연결은 별도 승인 범위와 해당 변경본의 전체 회귀·현재 운영 증거를 필요로 한다.
