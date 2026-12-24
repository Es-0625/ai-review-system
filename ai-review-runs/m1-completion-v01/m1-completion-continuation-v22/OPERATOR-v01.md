# 새 사전검사 경로의 재개 절차

**현재: 준비만 완료 · 사전검사/모델 평가 미실시 · R3-B 미확정 유지**

작업 위치는 `<WORKSPACE>`이다. 새 패키지는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01`이다. 이전 실제 시험 폴더의 실행 명령이나 권한 기록을 재사용하지 않는다.

## 현재 준비물 읽기

- [준비 좌표](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01/run-v01/coordinates.json)
- [현재 제어](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01/run-v01/control.json)
- [사전검사 승인 양식](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01/run-v01/records/000003-authorization-template.json)
- [검사 근거 요약](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01/local-proof/summary.json)

준비 작업은 이미 끝났다. `entrypoint/prepare.mjs`를 같은 폴더에서 다시 호출하면 덮어쓰기 방지를 위해 거부한다.

## 다음 실제 사전검사

1. 사용자가 다음 범위를 요청했는지 확인한다: **새 폴더의 환경·전송 사전검사, 모델 턴 0, 156건 모델 평가는 제외**. 이번 준비 요청을 해당 승인으로 사용하지 않는다. 사용자가 이 권고대로 실행을 요청하면 그 요청을 보존해 연결하며 같은 승인을 다시 묻지 않는다.
2. 새 요청 원문과 현재 좌표·계획·소스·로컬 검사 지문에 결합한 `M1-STAGE-PREFLIGHT-AUTHORIZATION-0.1` 기록을 `run-v01/authorization.json`에 새로 저장한다. 상태는 `APPROVED_FOR_NEW_PREFLIGHT`, scope는 `environment_transport_preflight_only`, `environment_probe=true`, `live_evaluation=false`, `model_turn_permitted=false`다. 비활성 양식 자체는 승인이 아니다.
3. 현재 제어의 `authorization_ref`에 그 정확한 기록을 연결하고, 사용자 중단·취소·조건 변경이 없는 경우에만 `action=none`, `authorized=true`로 전환한다. 원래 제어는 `records/000002-initial-control.json`에 보존돼 있다. 다른 경로·스키마·확대된 루트나 실제 모델 권한을 끼워 넣으면 거부한다.
4. 아래 명령을 한 번 실행한다. 명령은 고정 경로를 사용하며 덮어쓰기나 자동 재시도를 하지 않는다. 현재 상태에서는 승인 파일이 없으므로 실행이 차단된다.

```powershell
node ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01/entrypoint/probe.mjs
```

진입점은 계획·소스·검사·기존 의미/형식 근거와 현재 제어를 확인한 뒤, 선택된 실행 파일의 해시/버전, 인증 스냅샷 격리, 전송 초기화, 프로세스 종료와 임시 환경 정리를 확인한다. 기존 런타임 선택의 실행 파일이 현재 없거나 바뀌었으면 실패로 보존하며 다른 런타임으로 자동 전환하지 않는다.

## 확인할 결과

성공하려면 새 `environment/records/`의 결과가 passed이고, 연결된 전송·런타임 원기록에서 모델 턴 0, 종료 관측, 격리 정리와 원 인증 자료 보존을 확인해야 한다. 카운트를 관측하지 못하면 `null`로 유지한다. 준비 좌표나 과거 환경 검사의 passed를 새 성공으로 사용하지 않는다.

중단·취소·권한 철회가 있으면 진행을 막는다. 사전검사 실패 결과는 보존하고 같은 환경 폴더를 덮어쓰거나 성공할 때까지 재호출하지 않는다. 새 시도가 필요하면 실패 원인과 새 실행 폴더를 별도로 준비한다.

이 사전검사 결과는 `M1-STAGE-PROBE-PROOF-0.1`이며 모델 평가 제어기의 전체 실행 권한·환경 근거 형식으로 자동 변환하지 않는다. 실제 156건 평가에는 그 범위에 대한 실행 조건·권한·환경 근거를 따로 결합해야 한다. 이번에 고정한 자료·순서·기대값은 그때도 유지한다.

R3_B=undetermined · 전체 user_final=not_run · approval_expanded=false · M1_complete=false.
