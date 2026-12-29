"""Write versioned preflight findings from verified observations; never run evaluation."""
from pathlib import Path
import json

D = Path(__file__).resolve().parent
H = D.parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
probe = read(D / 'preflight-result-v01.json')
check = read(D / 'verification-result-v01.json')
ready = read(D / 'readiness-result-v01.json')
assert probe['status'] == 'passed_zero_turn_preflight' and check['status'] == 'passed'
assert check['checks_passed'] == check['checks_total'] == 25
assert probe['actual_model_calls'] == check['actual_model_calls'] == 0
assert check['changed_original_records'] == 0
assert not probe['evaluation_authorized'] and not probe['probe_authorized']
assert ready['prior_suite_rerun'] is False
assert ready['source_closure_files'] == 615 and ready['prior_local_tests'] == 158
assert ready['user_review_item']['status'] == 'pending'
n = check['original_records_checked']
e = probe['environment_checks']
cfg = e['effective']

def put(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)

result = {
    'schema_version': 'MEANING-SCOPE-PREFLIGHT-RESULT-0.1',
    'status': 'passed_preflight_only', 'run_id': probe['run_id'],
    'attribute_policy_version': ready['attribute_policy_version'],
    'meaning_policy_version': ready['meaning_policy_version'],
    'meaning_policy_source': ready['meaning_policy_source'],
    'meaning_policy_module': ready['meaning_policy_module'],
    'meaning_policy_document': ready['meaning_policy_document'],
    'host_instruction_source': ready['host_instruction_source'],
    'probe_attempts': 1, 'completed_probe_calls': 1, 'automatic_retries': 0,
    'actual_model_calls': 0, 'actual_evaluation': 'not_run',
    'verification_checks': {'passed': 25, 'total': 25},
    'original_records_checked': n, 'changed_original_records': 0,
    'source_closure_files': 615, 'prior_local_tests': 158, 'prior_suite_rerun': False,
    'source_and_full_log_revalidated': True,
    'preparation': ready['preparation'], 'source_manifest': ready['source_manifest'],
    'local_proof': ready['local_proof'], 'runtime_selection': ready['runtime_selection'],
    'environment': probe['environment'], 'evaluation_authorized': False,
    'probe_authorized': False, 'evaluation_action': 'pause', 'probe_action': 'pause',
    'evaluation_directory_created': False, 'source_auth_unchanged': True,
    'isolated_home_removed': True, 'semantic_accuracy': 'not_evaluated',
    'repeat_consistency': 'not_evaluated', 'environment_checks': e,
    'request_method_counts': check['request_method_counts'],
    'prior_actual_observations': 18, 'prior_actual_counts': check['prior_actual_counts'],
    'old_counts': check['old_counts'], 'user_review_item': ready['user_review_item'],
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'M1_complete': False, 'closed_trial_resume': False,
}
put(D / 'results-v01.json', json.dumps(result, ensure_ascii=False, indent=2) + '\n')
put(D / 'RESULT.md', f"""# 의미 판정 규칙 적용본 실행 근거 연결·사전검사 결과 0.1

**진행 상태: 실행 근거 연결·사전검사 완료 · 저장 근거 검사 25/25 통과 · 실제 평가 보류 · M1 미완료**

C37의 `wholeflow-attribution-regression-live-v03`를 변경하지 않고 새 실행 ID `{probe['run_id']}`와 `prepared-c38-v01`에 근거를 연결했다. 환경·전송 사전검사를 1회 수행했고 모델 평가 요청 `turn/start`는 0회였다. 현재 프로브와 평가 제어는 모두 중지 상태다.

## 연결한 근거

[실행 준비 기록](readiness-result-v01.json)에 소스·의존 자료 615개, C37의 전체 로컬 검사 158/158 원본 로그·검사 목록, 실행 파일 선택과 이번 사전검사 요청을 연결했다. 소스와 기존 검사 증빙의 일치를 다시 검사했다. 이전 158개 검사를 이번에 다시 실행한 것으로 집계하지 않는다.

새 의미 규칙 `F01-MEANING-JUDGMENT-SCOPE-0.1`의 원본·모듈·생성 문서·전달 본문과 호스트 지침 소스가 같은 소스 목록에 연결됨을 확인했다. 기존 속성 규칙 `F01-ATTRIBUTION-STATES-0.2`와 스키마도 유지했다. 사실이 미확인이라는 상태와 원문·출력 대응을 평가할 수 없다는 상태를 구분하는 C37 규칙을 그대로 사용한다.

실행기는 C35의 확인된 사전검사 실행기에서 v03 소스 경로만 바꿨다. 단일 실행·로그 보존 래퍼는 동일하다. 이 차이도 저장 근거 검사에 포함했다. 실제 평가 권한은 부여하지 않았다.

## 이번 실제 관측

| 항목 | 결과 |
|---|---|
| 실행 파일 | 선택 파일의 지문·관측 CLI 버전 일치 |
| 계정 상태 | 계정 존재 확인, 인증 갱신 요청 없음, 원본 인증 파일 변경 없음 |
| 관측 설정 | {cfg['model']} · {cfg['effort']} · {cfg['service_tier']} · {cfg['provider']} |
| 지침·도구 | 추가 지침 {e['instruction_source_count']}개, 연결 MCP 서버 {e['mcp_server_count']}개, 메타데이터 경고 없음 |
| 전송 | 앱 서버 1회 기동, 임시 스레드 1회 생성·해제 |
| 모델 평가 | turn/start 0회, 생성 출력 없음, 평가 디렉터리 없음 |
| 종료·정리 | 소유 프로세스 종료·닫힘 확인, 임시 격리 폴더 제거 확인 |
| 재시도 | 0회 |
| 현재 제어 | 프로브·평가 모두 pause/authorized=false, 평가 grant=null |

[사전검사 원결과](preflight-result-v01.json) · [저장 근거 검사 25항목](verification-result-v01.json) · [결과 JSON](results-v01.json)

이 결과는 실행 환경과 프로토콜 연결 확인이다. 실제 생성 성공·새 규칙의 의미 정확성·반복 일관성은 아직 미검증이다. 모델 평가 요청 0회를 전체 도구 사용량이나 총비용 0으로 해석하지 않는다.

준비 원본의 `environment_status=unavailable`, `probe_status=not_run`은 생성 당시 상태를 보존한다. 완료 상태는 새 환경 증빙에서, 현재 권한 상태는 중지된 제어 파일에서 확인한다. 준비 당시 상태·실행 결과·현재 제어 상태를 구분한다.

## 원본·실패·확인 범위

저장 근거 검사에서 기존 소스·검사·실패·승인 자료 **{n:,}개 변경 0건**을 확인했다. 기록 재검사는 모델·네트워크·인증 읽기를 차단한 상태로 수행했고 금지 시도는 0건이었다. 실제 프로브 1회와 이 읽기 전용 검사를 별도로 집계한다.

C36 실제 결과는 **18/57 관측 · 유효 17 · 실패 1 · 미실행 39 · unavailable 0**으로 보존한다. AC08-R2의 기존 응답·판정·호스트 불일치를 고치거나 실패를 통과로 바꾸지 않았다. C33의 실패와 기존 156건 집계(valid 108 / invalid 1 / unavailable 0 / not_run 47)도 유지한다.

`C36-AC08-U01`의 원출력 M06 한 필드 사용자 최종 의미 확인은 계속 **대기(pending)**다. 공통 규칙 보완이나 이번 사전검사 요청을 그 출력의 최종 의미 승인으로 확대하지 않았다. R3-B 미확정도 유지했다.

[직전 규칙 보완·로컬 결과](../m1-completion-continuation-v37/RESULT.md) · [C36 실제 실패·한정 확인 대기](../m1-completion-continuation-v36/FAILURE-ANALYSIS-v01.md)

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.

## 남은 작업과 재개 조건

다음 권고는 새 규칙을 적용한 고정 57개 관측의 실제 평가다. 이번 요청은 실제 평가 보류이므로 실행하지 않았다. 후속 실제 평가 요청이 오면 소스·검사·실행 파일·환경 증빙·제어 상태를 재확인하고 그 요청에만 평가 권한을 연결한다. 소스나 실행 조건이 달라지면 해당 근거를 갱신하며, 단순 경과 시간만으로 임의 만료를 추가하지 않는다.

현행 계획은 A 의미 대조 30개가 모두 유효할 때 B 생성·의미 대조 27개로 진입하며, 모델 역할 호출은 최대 84개다. 호스트 대조는 별도다. 과거 C36의 미실행 39개를 이어 채우거나 기대값·실패 기록을 사후 변경하지 않는다. 기존 57개 입력·기대표·반복 범위와 차단 규칙은 그대로다.

새 규칙의 실제 모델·호스트 판단, B 27개와 3회 반복 일관성은 여전히 미검증이다. A 내부 독립 관측 진행과 B 진입 차단의 분리, 수용 분모 17/17과 전체 파싱 응답 분모 17/18의 집계 표시, AC07 별도 검토 조건 누락, 새 독립 자료 검증, 사용자 최종 의미 확인도 남는다. 이번 사전검사 통과로 이 항목이나 M1을 완료 처리하지 않는다.

## 공개·재개 위치

계획·실행/검사 스크립트·결과 요약을 GitHub 공개 사본에 반영한다. 원시 전송 로그·인증 자료·사용자 승인 원문·실행 권한 원본·중복 검사 자료는 로컬에 보존한다. 공개 사본은 실행 권한 자료가 아니다. 공개 완료 후 커밋과 파일 일치는 로컬 `PUBLICATION-v01.md`에 별도 기록한다.

다음 시작점은 [START-HERE-v137.md](../START-HERE-v137.md)다. 재검사 시 기존 결과를 덮어쓰지 않도록 새 출력 버전·경로를 사용한다.
""")
put(H / 'START-HERE-v137.md', f"""# M1 재개 안내 137

**M1 미완료 · 의미 규칙 적용본 실행 근거 연결·사전검사 통과 · 실제 평가 보류**

C37 v03의 의미 규칙 `F01-MEANING-JUDGMENT-SCOPE-0.1`와 기존 속성 규칙 0.2를 소스 615개·기존 전체 로컬 검사 158/158 증빙·실행 파일에 연결했다. 새 실행 ID로 환경·전송 사전검사를 1회 수행하고 저장 근거 검사 25/25를 통과했다. 기존 전체 검사를 다시 실행한 것은 아니다.

- [결과·근거·남은 작업](m1-completion-continuation-v38/RESULT.md)
- [새 실행 준비](m1-completion-continuation-v38/readiness-result-v01.json)
- [사전검사 관측](m1-completion-continuation-v38/preflight-result-v01.json)
- [원본·권한·전송 검사](m1-completion-continuation-v38/verification-result-v01.json)
- [직전 의미 규칙·로컬 검사](START-HERE-v136.md)
- [기존 실제 실패·한정 의미 확인](m1-completion-continuation-v36/FAILURE-ANALYSIS-v01.md)

모델 평가 요청 0회, 원본 {n:,}개 변경 0건, 인증 원본 보존과 임시 환경 정리를 확인했다. 프로브·평가 제어는 모두 중지했고 평가 권한과 평가 디렉터리는 없다. 사전검사 통과는 모델 의미 정확성이나 반복 일관성 통과가 아니다.

후속 실제 평가 요청이 오면 현재 근거를 재확인하고 고정 A 30개→B 27개를 새 실행에서 평가한다. 현재 실제 평가는 보류한다. C36의 18/57 관측·유효 17·실패 1·미실행 39와 C36-AC08-U01 pending은 그대로 보존한다. A 내부 진행 규칙·집계 분모 표시·AC07 누락·독립 자료 검증·최종 의미 확인도 남아 있다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
""")
print(json.dumps({'status': result['status'], 'checks': 25, 'originals': n, 'actual_model_calls': 0}))
