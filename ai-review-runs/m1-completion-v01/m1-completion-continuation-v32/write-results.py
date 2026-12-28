"""Write a report from the observed preflight and independent verification."""
from pathlib import Path
import json, re

H = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
probe = read(H / 'preflight-result-v01.json')
check = read(H / 'verification-result-v01.json')
ready = read(H / 'readiness-result-v01.json')
assert probe['status'] == 'passed_zero_turn_preflight'
assert check['status'] == 'passed'
assert check['checks_passed'] == check['checks_total'] == 20
assert check['changed_original_records'] == 0
assert probe['actual_model_calls'] == check['actual_model_calls'] == 0
assert probe['evaluation_authorized'] is False
assert probe['probe_authorized'] is False
assert ready['prior_suite_rerun'] is False

def put(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        f.write(text)

summary = {'status': 'passed_preflight_only', 'probe_attempts': 1, 'completed_probe_calls': 1,
           'automatic_retries': 0, 'actual_model_calls': 0, 'actual_evaluation': 'not_run',
           'verification_checks': {'passed': 20, 'total': 20},
           'original_records_checked': check['original_records_checked'], 'changed_original_records': 0,
           'prior_local_tests': 113, 'prior_suite_rerun': False, 'source_closure_files': 599,
           'evaluation_authorized': False, 'probe_authorized': False,
           'source_auth_unchanged': True, 'isolated_home_removed': True,
           'semantic_accuracy': 'not_evaluated', 'environment_checks': probe['environment_checks'],
           'old_counts': check['old_counts'],
           'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
           'M1_complete': False, 'closed_trial_resume': False}
put(H / 'results-v01.json', json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
report = f'''# 새 환경·전송 사전검사 결과 0.1

**진행 상태: 사전검사 1회 통과 · 실제 평가 보류 · M1 미완료**

C31의 실제 연결본을 변경하지 않고 새 실행 ID `C32-attribution-preflight-v01`로 환경·전송 사전검사를 한 번 수행했다. 저장된 기록의 재검사 **20/20개**가 통과했고, 실제 평가 모델 요청(`turn/start`)은 **0회**였다. 사전검사 종료 후 프로브 제어도 중지했다. 고정 57개 관측과 호스트 AI 의미 대조는 실행하지 않았다.

## 확인한 내용

| 항목 | 이번 관측 |
|---|---|
| 실행 파일 | 고정 실행 파일의 지문·CLI 버전 일치 |
| 로그인 | 계정 존재 확인, 인증 갱신 요청 없음, 원본 인증 파일 변경 없음 |
| 실제 설정 | gpt-6.2-astra · xhigh · default · n02_openai |
| 지침·도구 | 추가 지침 0개, 연결된 MCP 서버 0개, 모델 메타데이터 경고 없음 |
| 전송 | 앱 서버 1회 기동, 임시 스레드 생성·해제 확인, 모델 턴 0회 |
| 종료·정리 | 소유 프로세스의 종료·닫힘 확인, 임시 격리 폴더 삭제 확인 |
| 재시도 | 0회 |
| 현재 제어 | 프로브·평가 모두 pause/authorized=false, 평가 승인 없음 |

이는 실제 실행 경로의 환경과 프로토콜 연결을 확인한 결과다. 모델에 평가 입력을 보내 응답을 받은 시험이 아니므로 **실제 생성 성공·AI 의미 정확성·반복 일관성은 아직 미검증**이다. 모델 요청 0회를 전체 도구·호스트 사용량 또는 총비용 0으로 해석하지 않는다.

## 근거와 원본 보존

- [준비 조건 확인](readiness-result-v01.json): C31의 통과 로그와 현재 의존 자료 599개의 연결을 재검사했다. 이전 113/113 검사를 이번에 다시 실행한 것으로 집계하지 않았다.
- [실제 사전검사 결과](preflight-result-v01.json): 새 준비·사전검사 한정 권한·실제 전송·런타임 기록을 연결했다.
- [저장 기록 재검사](verification-result-v01.json): 원본·실패·이전 준비 자료 **{check['original_records_checked']:,}개 변경 0건**, 사전검사 원시 요청의 모델 턴 0회, 격리 폴더 제거, 평가 권한 차단을 확인했다. 검증 중 네트워크·모델 실행·인증 파일 읽기는 차단했고 금지 시도는 없었다.
- [요약 JSON](results-v01.json): 보고서 수치와 미검증 범위를 별도로 저장했다.

기존 `prepared-v01`은 그대로 두고 별도 `prepared-c32-v01`을 사용했다. 사용자 원문·권한·원시 전송 기록은 로컬에 보존한다. 이번 지시를 사전검사에만 연결했으며 실제 평가 승인으로 확대하지 않았다. 이전 156건의 valid 108 / invalid 1 / unavailable 0 / not_run 47과 기존 사용자 의미 확인 대기 5항목을 유지한다.

## 남은 작업과 재개 조건

다음 권고는 이 사전검사 근거를 사용한 **고정 57개 관측의 실제 평가**다. 사용자가 실제 평가를 요청하면 소스·로컬 검사·런타임·환경 근거가 그대로인지 다시 확인하고, 해당 요청을 새 평가 승인에 연결한다. 소스나 실행 조건이 바뀌면 그 변화에 필요한 검사와 근거를 다시 준비한다. 경과 시간만으로 임의의 만료 시점을 추가하지 않는다.

실행 순서는 A 의미 검토 30개 → 모두 통과할 때 B 생성·의미 대조 27개이며, 최대 역할 호출은 84개다. 관측별 호스트 AI 대조를 별도로 남기고 기존 중단·미확정 규칙을 따른다. 이번에는 이 단계를 실행하지 않았다. 독립 자료 검증, 사용자 최종 의미 확인, N05 전체 결과와 M1 최종 판단도 남아 있다.

C31에서 남긴 중지 사유 코드의 표시 차이와 실행 모드·현재 권한 표시의 구분은 이번 사전검사로 수정되지 않았다. 새 평가를 진행하더라도 R3-B 미확정이나 기존 승인 범위가 자동으로 해소되지 않는다.

공개 범위는 준비·검사 스크립트와 결과 요약이다. 원시 로그·인증·사용자 승인 원문·실행 권한 원본은 제외하며, 공개 사본만으로 실행 승인이나 전체 독립 재현을 주장하지 않는다. 게시 커밋은 게시 후 로컬 `PUBLICATION-v01.md`에 기록한다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
'''
put(H / 'RESULT.md', report)
put(H.parent / 'START-HERE-v131.md', '''# M1 재개 안내 131

**M1 미완료 · 새 환경·전송 사전검사 통과 · 실제 평가 보류**

새 실행 ID의 사전검사를 1회 수행했다. 저장 기록 검사 20/20 통과, 평가 모델 요청 0회, 프로브·평가 권한 모두 비활성이다. 기존 113개 로컬 시험의 통과 근거와 소스 일치를 재확인했으며 그 시험을 새로 실행하지 않았다.

- [이번 결과와 남은 작업](m1-completion-continuation-v32/RESULT.md)
- [실제 사전검사 기록](m1-completion-continuation-v32/preflight-result-v01.json)
- [원본·전송·권한 재검사](m1-completion-continuation-v32/verification-result-v01.json)
- [실제 연결과 후속 실행 순서](m1-completion-continuation-v31/EXECUTION-ORDER-v01.md)
- [기존 사용자 의미 확인 대기](m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)
- [이전 단계](START-HERE-v130.md)

다음은 사용자 실제 평가 요청에 따라 새 환경 근거와 평가 승인을 연결하고 A 30개→B 27개를 실행하는 단계다. 최대 역할 호출 84개이며, 호스트 의미 대조는 별도다. 이번 사전검사는 생성·의미 정확성·반복 일관성의 통과를 뜻하지 않는다.

원본 1,171개 변경 0건과 기존 실패·156건 집계·의미 확인 범위를 유지한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
''')
links = 0
documents = [H / 'PLAN-v01.md', H / 'RESULT.md', H.parent / 'START-HERE-v131.md']
for p in documents:
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
        if target.startswith(('https://', 'http://', '#')):
            continue
        assert (p.parent / target).resolve().is_file(), (p, target)
        links += 1
assert summary['original_records_checked'] == 1171
doc_check = {'status': 'passed', 'documents_checked': len(documents), 'links_checked': links,
             'counts_match_observed_records': True, 'actual_evaluation': 'not_run', 'M1_complete': False}
put(H / 'document-verification-v01.json', json.dumps(doc_check, indent=2) + '\n')
print(json.dumps({'status': summary['status'], 'documents': len(documents), 'links': links,
                  'verification_checks': 20, 'actual_model_calls': 0, 'original_records': summary['original_records_checked']}))
