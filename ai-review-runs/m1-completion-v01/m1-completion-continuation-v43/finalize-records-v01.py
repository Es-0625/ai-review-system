"""Verify saved failure and preservation, then write bounded outcome documents."""
from pathlib import Path
import hashlib
import json

C=Path(__file__).resolve().parent
H=C.parent
W=C.parents[2]

def pin(file):
    file=Path(file).resolve();raw=file.read_bytes()
    return dict(record_ref=str(file),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))

def verify(ref):
    actual=pin(ref['record_ref'])
    assert actual['sha256']==ref['sha256'] and actual['bytes']==ref['bytes'],ref['record_ref']

def read(value):
    if isinstance(value,dict):verify(value);value=value['record_ref']
    return json.loads(Path(value).read_text(encoding='utf-8'))

def put(file,text):
    with Path(file).open('x',encoding='utf-8',newline='\n') as out:out.write(text)

before=read(C/'PRESERVATION-BEFORE-v01.json')
context=read(C/'RUN-CONTEXT-v01.json')
coordinates=read(context['preparationRef'])
run=Path(context['runDirectory'])
assert run.name=='c43-fixed156-v01'
for ref in before['current_sources']+before['source_bindings']+before['original_task07_preparation']:
    verify(ref)
verify(before['pins']);verify(before['closure'])
probe_process=read(C/'actual-preflight-v01/process-result.json')
assert probe_process['exit_code']==0 and probe_process['probe_control_restored'] is True
assert probe_process['evaluation_control_unchanged'] is True and probe_process['failures']==[]
probe_raw=read(probe_process['stdout']);probe=read(probe_raw['artifact'])
assert probe_raw['result']==probe
assert probe['status']=='passed' and probe['actual_model_calls']==0 and probe['error'] is None
transport=read(probe['transport']);runtime=read(probe['runtime_observation'])
assert transport['status']=='completed' and transport['probe_only'] is True
assert transport['spawn_count']==1 and transport['turn_start_dispatch_count']==0
assert transport['owned_process']['exit_observed'] and transport['owned_process']['close_observed']
assert runtime['isolation']['source_auth_unchanged'] is True
assert runtime['isolation']['cleanup_status']=='passed'
activation=read(C/'actual-live-preparation-v01/process-result.json')
assert activation['exit_code']==0 and activation['accepted'] is True
records=run/'runtime-records'
process=read(records/'process-result-v01.json')
assert process['exit_code']==1 and process['automatic_retries']==0
stdout=read(process['stdout']);stderr=read(process['stderr'])
execution=read(records/'execution-result-v01.json')
assert stdout==execution==stderr['execution_result']
assert stderr['errors']==execution['errors']
assert execution['status']=='failed_execution_wrapper'
assert execution['planned_conversations']==156 and execution['evaluation_invocations']==1
assert execution['report_status'] is None and execution['evaluation'] is None
assert execution['actual_model_calls'] is None
assert execution['evaluation_control_restored'] is True and execution['evaluation_authorized'] is False
assert len(execution['errors'])==1 and execution['errors'][0]['phase']=='evaluation'
message=execution['errors'][0]['message']
assert 'M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0.1' in message
assert 'M1-STAGE-EVALUATION-AUTHORIZATION-0.1' in message
for name,key in [('probe-control.json','initial_control'),('evaluation-control.json','evaluation_initial_control')]:
    verify(coordinates[key])
    assert (run/name).read_bytes()==Path(coordinates[key]['record_ref']).read_bytes()
    value=read(run/name);assert value['action']=='pause' and value['authorized'] is False
assert not (run/'evaluation').exists() and not (run/'report').exists()
replay=read(C/'AUTHORIZATION-BOUNDARY-REPLAY-v01.json')
assert replay['status']=='confirmed_saved_boundary_mismatch'
assert replay['current_validator']=='passed' and replay['legacy_policy_validator']=='rejected'
assert replay['forbidden_attempts']==[] and replay['original_execution_retried'] is False
assert replay['actual_model_calls_in_this_replay']==replay['actual_probe_calls_in_this_replay']==0
limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False)
for value in [before,context,coordinates,probe,execution,replay]:
    for key,expected in limits.items():assert value[key]==expected,key

verification=dict(schema_version='M1-C43-SAVED-RESULT-VERIFICATION-0.1',status='passed_saved_failure_and_preservation_verification',
    preparation=context['preparationRef'],previous_closure=before['closure'],
    probe=probe_raw['artifact'],probe_process=pin(C/'actual-preflight-v01/process-result.json'),
    live_preparation_process=pin(C/'actual-live-preparation-v01/process-result.json'),
    execution_process=pin(records/'process-result-v01.json'),execution_result=pin(records/'execution-result-v01.json'),
    raw_stdout=process['stdout'],raw_stderr=process['stderr'],diagnostic=pin(C/'AUTHORIZATION-BOUNDARY-REPLAY-v01.json'),
    source_files_unchanged=88,final_source_bindings_unchanged=629,old_preparation_files_unchanged=9,
    planned_conversations=156,observed_conversations=0,evaluator_invocations=1,
    model_call_count_in_execution_receipt=None,probe_model_calls=0,
    diagnostic_model_calls=0,diagnostic_scope='Separate guarded read-only checker replay',
    actual_execution_status='blocked_before_first_slot',quality_comparison='not_run',consistency_comparison='not_run',
    probe_control_restored=True,evaluation_control_restored=True,evaluation_authorized=False,
    model_directory_created=False,report_directory_created=False,
    original_failure_modified=False,product_sources_modified=False,automatic_retries=0,
    closed_trial_resume=False,**limits)
put(C/'RESULT-VERIFICATION-v01.json',json.dumps(verification,ensure_ascii=False,indent=2)+'\n')

report='''# Task 7 이후 사전검사와 고정 156건 실행 시도 결과

**M1 미완료 · Task 7 로컬 준비 7/7 완료 이력 유지 · 사전검사 통과 · 실제 평가 0/156건에서 진입 차단**

새 실행 폴더에서 환경·전송 사전검사와 실제 평가 준비는 통과했다. 이어 고정 156건 제어기를 한 번 호출했으나 첫 사례 전에 권한 형식 불일치로 종료됐다. 이번 실행은 평가 완료나 의미 정확성 검증 성공이 아니다. 실패 원본을 보존했고 두 제어 파일은 원래의 `pause·authorized=false` 상태로 복원됐다.

| 단계 | 실제 결과 | 판단 범위 |
| --- | --- | --- |
| 동결 자료 확인·별도 준비 | 통과 | 소스 88개·최종 연결 629개·이전 준비 파일 9개 불변 |
| 환경·전송 사전검사 | 통과, 약 70.281초 | 프로세스 1회, 모델 턴 전송 0회, 지정 모델·설정 확인 |
| 실제 평가 조건 연결 | 통과, 약 27.469초 | 새 권한과 준비 근거 연결, 이 시점까지 모델 평가는 미실행 |
| 고정 156건 제어기 | 1회 호출 후 종료 코드 1 | 첫 사례 전에 차단, 관측된 대화 결과 0개 |
| 원인 확인 | 현재 권한 검증은 통과, 기존 보류 정책 검증은 같은 오류로 거부 | 별도 읽기 전용 재생, 모델·네트워크·인증 접근 차단 감시 적용 |
| 일관성·정확성 비교 | 미실행 | 후보/기준선·반복 결과를 얻지 못해 비율 산출 불가 |

사전검사의 지정 모델과 실행 설정은 기존 동결 조건을 유지했다. 임시 인증 상태 정리와 원본 인증 자료 불변이 관측됐다. 원시 전송 자료와 인증 관련 비공개 자료는 GitHub 공개 대상에 넣지 않는다.

## 확인된 중단 원인

새 경로의 `preparation.mjs`와 `evaluation-binding.mjs`는 `M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0.1` 권한을 발급·검사한다. 이 권한으로 준비 완료까지 통과했다. 실제 제어기의 실행 전 검사는 `controller/routing-hold-policy.mjs`로 이어지는데, 이 파일은 이전 `wholeflow-stage-execution-binding-v02/binding.mjs`의 `inspectGrant`를 호출한다. 이전 검증기는 `M1-STAGE-EVALUATION-AUTHORIZATION-0.1`만 받아 거부했다.

```mermaid
flowchart LR
  A[새 권한 발급] --> B[새 준비 검사 통과]
  B --> C[실제 제어기 실행 전 검사]
  C --> D[보류 정책의 이전 권한 검증기]
  D --> E[형식 불일치로 차단]
  E --> F[실패 보존과 비활성 복원]
```

읽기 전용 재생에서 같은 저장 권한은 현재 검증기에 통과하고, 실제 보류 정책 검증기에 같은 오류로 거부됐다. 오류 위치는 새 보류 정책 파일 32행 → 이전 binding 파일 44행이다. 모델 답변의 오류가 아니라 호스트 실행 연결 오류다.

추가로 두 좌표 형식의 차이도 확인했다. 현재 준비 좌표의 계획 필드는 `plan`이며, 사전검사 결과는 별도 파일로 연결된다. 이전 `authorizationBindings`는 좌표의 `plan_template`와 `probe_result`를 직접 읽으므로 현재 좌표에서는 두 값이 `undefined`가 된다. 따라서 이름 검사만 느슨하게 바꾸는 것으로 충분하다고 볼 수 없다. 이 두 필드의 차이는 정적 대조 결과이며, 첫 오류를 우회해 후속 실행을 시험한 결과는 아니다.

## 기존 검사 통과와 이번 실패의 관계

Task 7의 Node 199/199·Python 32/32·오류 복원 6/6 통과 원기록은 그대로다. 해당 검사는 로컬 동작·보호·근거 연결을 확인했지만, 새 실권한을 발급한 뒤 실제 제어기의 모든 실행 전 검사까지 통과하는 연결을 충분히 확인하지 못했다. 전체 흐름 검사는 합성 실행을 사용하고, 복원 검사는 준비·배정 경계를 대체한 사례를 포함한다. 이번에 누락된 실제 권한 형식 연결이 드러났다. 이전 검사의 성공을 실제 모델 평가 성공으로 확대하지 않는다.

## 집계와 보존

- 계획은 26종 × 3회 × 후보/기준선 = 156건 그대로다. 실제 관측 대화 결과는 0건이다. 평가 폴더와 최종 비교 보고서는 만들어지지 않았다.
- 실제 제어기의 원기록에는 `evaluation_invocations=1`, `actual_model_calls=null`이 남았다. 호출 집계가 없다는 뜻이며 임의로 0으로 바꾸지 않았다. 사전검사에서 관측한 0회, 별도 읽기 전용 재생의 0회와 구분한다.
- 제어기·프로세스의 원시 stdout/stderr와 실패 결과를 함께 보존했다. 동일 실행 재호출·자동 재시도·모델 교체는 없었다.
- 기존 제품 소스 88개·최종 연결 629개·Task 7 준비 원본 9개를 다시 대조했다. 기존 원문·실패·판정·기대값은 수정하지 않았다. 수치는 서로 겹치므로 합산하지 않는다.
- `R3_B=undetermined`, 전체 `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다. 이번에 새로 사용자 의미 판단을 요청하거나 승인하지 않았다.

## 다음 권고

별도 버전에서 보류 정책 검증을 현재 준비·권한·사전검사 형식에 맞춰 연결한다. 현재 준비 좌표, 계획, 소스, 로컬 검사, 사전검사 결과, 사용자 실행 승인 근거가 동일한 실행을 가리키는지 검사해야 한다. 이전 형식은 별도로 보존하고, 스키마 이름만 바꾸거나 검사를 생략하지 않는다.

이번 저장 실패를 회귀 입력으로 삼아, 모델 호출을 차단한 상태에서 **실제 권한 생성 → 준비 완료 → 실제 제어기의 실행 전 검사**를 연결하는 검사를 먼저 추가한다. 정상 현재 권한의 통과와 잘못된 계획·근거·이전 좌표·누락 승인·취소의 차단을 함께 확인한다. 그 검사가 통과하고 새 소스와 근거를 동결한 뒤에만 새 폴더의 사전검사와 156건 평가를 진행한다. 이 실패 폴더는 닫힌 기록으로 남긴다.

근거: [저장 결과 검증](RESULT-VERIFICATION-v01.json), [읽기 전용 원인 재생](AUTHORIZATION-BOUNDARY-REPLAY-v01.json), [이번 요청 범위](REQUEST-v01.md), [Task 7 결과](../m1-completion-continuation-v42/TASK07-FINAL-v01.md).
'''
put(C/'RESULT-v01.md',report)
resume='''# M1 재개 지점 149

**M1 미완료 · Task 7 로컬 준비 7/7 완료 이력 · 새 사전검사 통과 · 156건 평가는 첫 사례 전 차단**

[이번 실행 결과](m1-completion-continuation-v43/RESULT-v01.md)를 먼저 읽는다. Task 7의 기존 코드·근거·준비 원본은 보존했고, `wholeflow-meaning-boundary-v01/execution-runs/c43-fixed156-v01`에서 사전검사 후 제어기를 한 번 실행했다. 사전검사는 통과했지만 새 권한 형식과 이전 보류 정책 검증기의 요구 형식이 달라 실제 대화 결과는 0/156건이다. 모델 호출 집계 원문은 `null`로 유지한다.

현재 probe와 evaluation 제어는 모두 원래의 `pause·authorized=false`로 복원됐다. 이 실행 폴더는 재호출하지 않는다. 원시 기록·실패·기대값과 Task 7 성공 기록을 각각 보존한다. R3-B는 미확정이며 전체 사용자 의미 확인과 M1 완료를 승인하지 않는다.

다음 권고는 별도 버전에서 `controller/routing-hold-policy.mjs`의 권한 검사 연결을 현재 준비·권한·사전검사 형식으로 맞추고, 모델 호출 없이 실제 권한→준비→제어기 실행 전 검사 연결을 확인하는 것이다. 스키마 이름만 허용해 우회하지 말고 `plan`/`plan_template`와 별도 사전검사 결과 연결까지 확인한다. 이번 실패는 회귀 입력으로 쓰되 원본을 변경하지 않는다. 수정·로컬 검사 이후 새 근거 동결과 새 사전검사를 거쳐 실제 156건 평가로 돌아간다.

[이전 재개 지점 148](START-HERE-v148.md)과 당시 로컬 완료 판정은 이력으로 남긴다. 공개본에는 보고서·지원 코드·검증 요약을 반영하고 승인 원문·실행 권한 파일·원시 로그·인증 자료·중복 사본은 제외한다.
'''
put(H/'START-HERE-v149.md',resume)
print(json.dumps(dict(status=verification['status'],observed_conversations=0,planned_conversations=156,
    evaluation_control_restored=True,product_sources_unchanged=88,final_source_bindings_unchanged=629,
    original_preparation_files_unchanged=9,result=pin(C/'RESULT-v01.md'),resume=pin(H/'START-HERE-v149.md')),ensure_ascii=False))
