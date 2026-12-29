"""Write the preflight result from verified records; does not activate evaluation."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;H=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
probe=read(D/'preflight-result-v01.json');check=read(D/'verification-result-v01.json');ready=read(D/'readiness-result-v01.json')
assert probe['status']=='passed_zero_turn_preflight' and check['status']=='passed'
assert check['checks_passed']==check['checks_total']==23
assert probe['actual_model_calls']==check['actual_model_calls']==0
assert check['changed_original_records']==0 and not probe['evaluation_authorized'] and not probe['probe_authorized']
assert ready['prior_suite_rerun'] is False
n=check['original_records_checked'];e=probe['environment_checks'];cfg=e['effective']
def put(path,value):
 with path.open('x',encoding='utf-8',newline='\n') as f:f.write(value)
result={
 'schema_version':'ATTRIBUTION-POLICY02-PREFLIGHT-RESULT-0.1','status':'passed_preflight_only',
 'run_id':probe['run_id'],'attribute_policy_version':ready['attribute_policy_version'],
 'probe_attempts':1,'completed_probe_calls':1,'automatic_retries':0,'actual_model_calls':0,'actual_evaluation':'not_run',
 'verification_checks':{'passed':23,'total':23},'original_records_checked':n,'changed_original_records':0,
 'source_closure_files':606,'prior_local_tests':141,'prior_suite_rerun':False,'source_and_full_log_revalidated':True,
 'preparation':ready['preparation'],'source_manifest':ready['source_manifest'],'local_proof':ready['local_proof'],
 'runtime_selection':ready['runtime_selection'],'environment':probe['environment'],
 'evaluation_authorized':False,'probe_authorized':False,'evaluation_action':'pause','probe_action':'pause','evaluation_directory_created':False,
 'source_auth_unchanged':True,'isolated_home_removed':True,'semantic_accuracy':'not_evaluated','environment_checks':e,
 'request_method_counts':check['request_method_counts'],'prior_actual_observations':31,'prior_actual_counts':check['prior_actual_counts'],'old_counts':check['old_counts'],
 'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False
}
put(D/'results-v01.json',json.dumps(result,ensure_ascii=False,indent=2)+'\n')
report=f"""# 속성 규약 0.2 실행 근거 연결·환경 사전검사 결과 0.1

**진행 상태: 실행 근거 연결·사전검사 완료 · 근거 검사 23/23 통과 · 실제 평가 보류 · M1 미완료**

C34의 wholeflow-attribution-regression-live-v02를 변경하지 않고 새 실행 ID {probe['run_id']}와 prepared-c35-v01에 실행 근거를 연결했다. 현재 사용자 요청을 사전검사 한정 권한에 연결하고 실제 앱 서버 경로를 한 번 확인했다. 모델 평가 요청(turn/start)은 0회였다.

## 근거 연결

[현재 소스·전체 검사 증빙](readiness-result-v01.json)에 C34의 소스·의존 자료 606개, 기존 전체 로컬 검사 141/141의 원본 로그·검사 목록, 현재 실행 파일 선택을 연결했다. 현재 파일과 증빙의 일치를 다시 검사했으며, 이전 141개 검사를 이번에 다시 실행한 것으로 집계하지 않는다.

속성 정책 F01-ATTRIBUTION-STATES-0.2와 그 부분 스키마·호스트 지침 소스도 같은 소스 지문에 포함되어 있음을 확인했다. 신규 준비 자료는 실행 ID·소스·검사·런타임·사전검사 권한·환경 결과를 함께 연결한다. 평가 권한은 부여하지 않았다.

사전검사 실행기는 기존에 확인한 C32 실행기에서 v02 소스 가져오기 경로만 바꿨다. 단일 실행·로그 저장 래퍼의 원문은 동일하다. 이 차이와 저장 근거는 새 검사기로 다시 확인했다.

## 실제 관측

| 항목 | 결과 |
|---|---|
| 실행 파일 | 선택한 실행 파일의 지문·CLI 버전 일치 |
| 계정 상태 | 계정 존재 확인, 인증 갱신 요청 없음, 원본 인증 파일 변경 없음 |
| 관측된 설정 | {cfg['model']} · {cfg['effort']} · {cfg['service_tier']} · {cfg['provider']} |
| 지침·도구 | 추가 지침 {e['instruction_source_count']}개, 연결 MCP 서버 {e['mcp_server_count']}개, 메타데이터 경고 없음 |
| 전송 연결 | 앱 서버 1회 기동, 임시 스레드 1회 생성·해제 |
| 모델 요청 | turn/start 0회, 평가 출력 생성 없음 |
| 종료·정리 | 소유 프로세스 종료·닫힘 확인, 임시 격리 폴더 제거 확인 |
| 재시도 | 0회 |
| 현재 제어 | 프로브·평가 모두 pause/authorized=false, 평가 grant=null |

[실제 사전검사 결과](preflight-result-v01.json) · [저장 근거 검사](verification-result-v01.json) · [요약 JSON](results-v01.json)

이는 실행 환경과 프로토콜 연결 확인이다. 실제 생성 성공·새 호스트의 상태 선택 정확성·AI 의미 정확성·반복 일관성은 아직 미검증이다. 모델 평가 요청 0회를 전체 도구 사용량이나 총비용 0으로 해석하지 않는다.

준비 원본의 environment_status=unavailable, probe_status=not_run은 생성 당시 상태를 보존한다. 완료 상태는 새 환경 증빙과 이번 결과에서 확인한다. 현재 권한 상태는 중지된 제어 파일에서 확인하며, 이 세 기록을 혼동하지 않는다.

## 원본과 승인 범위

저장 근거 검사 23/23에서 기존 소스·로컬 검사·실패·승인 자료 **{n:,}개 변경 0건**을 확인했다. 새 실행 폴더만 사용했으며 이전 실행·실패를 수정하지 않았다. 사전검사 원시 요청에서 turn/start가 없고 평가 디렉터리가 생성되지 않았음을 대조했다. 기록 재검사에서는 네트워크·모델 실행·인증 읽기를 차단했고 금지 시도는 0건이었다.

C33 실제 결과는 **31/57 관측 · 유효 30 · 실패 1 · 미실행 26 · unavailable 0**으로 유지한다. 이전 실제 역할 호출 32회와 이번 사전검사는 별도다. 기존 156건 집계도 valid 108 / invalid 1 / unavailable 0 / not_run 47로 보존한다.

[직전 속성 보완 결과](../m1-completion-continuation-v34/RESULT.md) · [이전 실제 평가 실패](../m1-completion-continuation-v33/FAILURE-ANALYSIS-v01.md) · [기존 사용자 의미 확인 대기](../m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)

이번 요청을 실제 평가나 사용자 최종 의미 승인으로 확대하지 않았다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.

## 다음 단계와 남은 한계

다음 권고는 이 새 근거를 사용한 고정 57개 관측의 실제 평가다. 실제 평가 요청이 오면 소스·검사·런타임·환경 증빙과 제어 상태를 재확인하고 그 요청에만 평가 권한을 연결한다. 현재는 실행을 보류한다.

A 의미 대조 30개가 모두 유효할 때 B 생성·의미 대조 27개로 진행하며 최대 모델 역할 호출은 84개다. 호스트 대조는 별도다. 과거 C33의 실패를 고쳐 통과 처리하거나 미실행 26개를 이어 채우지 않고, 이번 새 실행에서 원출력과 실패를 보존한다. 소스·실행 조건이 달라지면 해당 변화에 필요한 근거를 갱신한다. 단순 경과 시간만으로 임의 만료를 추가하지 않는다.

새 상태 규약의 실제 호스트 선택, 미언급·가정·미확인의 의미 구분은 실제 평가 전까지 확인되지 않았다. 현재 어휘 밖 상태의 보류, 기존 B 반복 집계 표시의 한계, 사용자 최종 의미 확인과 M1 전체 완료 조건도 그대로 남는다. 이번 연결 검사로 이를 해결했다고 판정하지 않는다.

## 공개와 재개 위치

공개 대상은 계획·실행/검사 스크립트·결과 요약이다. 원시 전송 로그·인증 자료·사용자 승인 원문·실행 권한 원본·중복 모의 자료는 로컬에 보존한다. 공개 사본은 실행 권한 자료가 아니다. 게시 후 커밋·파일 일치 확인을 로컬 PUBLICATION-v01.md에 기록한다.

재개 기준 문서는 [START-HERE-v134.md](../START-HERE-v134.md)다. 저장 기록 재검사기는 모델 접근 차단 아래 실행했으며, 재검사 시 기존 결과를 덮어쓰지 않도록 새 출력 버전/경로를 사용해야 한다.

"""
put(D/'RESULT.md',report)
start=f"""# M1 재개 안내 134

**M1 미완료 · 새 적용본 실행 근거 연결·사전검사 통과 · 실제 평가 보류**

C34 속성 규약 0.2 적용본에 소스 606개·기존 전체 검사 141/141 증빙·런타임·현재 사전검사 권한을 연결했다. 새 실행 ID로 환경·전송 사전검사를 1회 수행했고 저장 근거 검사 23/23이 통과했다. 이전 전체 검사를 이번에 다시 실행한 것은 아니다.

- [결과·근거 연결·남은 작업](m1-completion-continuation-v35/RESULT.md)
- [현재 실행 준비](m1-completion-continuation-v35/readiness-result-v01.json)
- [실제 사전검사 기록](m1-completion-continuation-v35/preflight-result-v01.json)
- [원본·전송·권한 검사](m1-completion-continuation-v35/verification-result-v01.json)
- [기존 속성 규약 보완](START-HERE-v133.md)
- [기존 실제 평가와 실패](START-HERE-v132.md)
- [기존 사용자 의미 확인 대기](m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)

모델 평가 요청 0회, 원본 {n:,}개 변경 0건, 원본 인증 변경 없음, 임시 환경 정리를 확인했다. 프로브·평가 제어는 모두 중지했고 평가 승인과 평가 실행 디렉터리는 없다. 사전검사 통과는 실제 호스트의 정확성·일관성 통과가 아니다.

다음은 실제 평가 요청에 따라 현재 근거를 재확인하고 고정 A 30개→B 27개를 새 실행에서 평가하는 단계다. 현재는 보류한다. C33의 31/57 관측(유효 30·실패 1·미실행 26)은 보존한다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
"""
put(H/'START-HERE-v134.md',start)
print(json.dumps({'status':result['status'],'checks':23,'originals':n,'actual_model_calls':0}))

