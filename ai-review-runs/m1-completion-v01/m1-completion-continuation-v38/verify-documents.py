"""Check current report facts against saved evidence without runtime/model access."""
from pathlib import Path
import hashlib, json, re

D = Path(__file__).resolve().parent
H = D.parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
r = read(D / 'results-v01.json')
p = read(D / 'preflight-result-v01.json')
v = read(D / 'verification-result-v01.json')
q = read(D / 'readiness-result-v01.json')
before = read(D / 'preservation-before.json')
report = (D / 'RESULT.md').read_text(encoding='utf-8')
start = (H / 'START-HERE-v137.md').read_text(encoding='utf-8')
checks = []

def check(name, value):
    assert value, name
    checks.append({'id': name, 'status': 'passed'})

check('result status', r['status'] == 'passed_preflight_only' and p['status'] == 'passed_zero_turn_preflight' and v['status'] == 'passed')
check('evidence check counts', r['verification_checks']['passed'] == r['verification_checks']['total'] == v['checks_passed'] == len(v['checks']) == 25)
check('one attempt no retries', r['probe_attempts'] == p['probe_attempts'] == r['completed_probe_calls'] == p['completed_probe_calls'] == 1 and r['automatic_retries'] == p['automatic_retries'] == 0)
check('zero model turns', r['actual_model_calls'] == p['actual_model_calls'] == v['actual_model_calls'] == 0 and 'turn/start' not in v['request_method_counts'])
check('old suite not rerun', r['prior_suite_rerun'] is q['prior_suite_rerun'] is False and r['prior_local_tests'] == q['prior_local_tests'] == 158)
check('source closure', r['source_closure_files'] == q['source_closure_files'] == v['source_closure_files'] == 615)
check('attribute policy', r['attribute_policy_version'] == q['attribute_policy_version'] == 'F01-ATTRIBUTION-STATES-0.2')
check('meaning policy', r['meaning_policy_version'] == q['meaning_policy_version'] == 'F01-MEANING-JUDGMENT-SCOPE-0.1')
check('meaning policy source binding', all(r[k] == q[k] for k in ['meaning_policy_source', 'meaning_policy_module', 'meaning_policy_document', 'host_instruction_source']))
check('new preparation and environment', r['preparation'] == q['preparation'] and r['environment'] == p['environment'] and r['run_id'] == 'C38-meaning-scope-preflight-v01')
check('paused and unauthorized', r['evaluation_action'] == r['probe_action'] == p['evaluation_action'] == p['probe_action'] == 'pause' and not any([r['evaluation_authorized'], r['probe_authorized'], p['evaluation_authorized'], p['probe_authorized'], r['evaluation_directory_created']]))
check('auth and cleanup', r['source_auth_unchanged'] and r['isolated_home_removed'] and v['source_auth_unchanged'] and v['isolated_home_removed'])
check('observed environment fields', r['environment_checks'] == p['environment_checks'])
check('preservation counts', r['original_records_checked'] == v['original_records_checked'] == len(before['records']) == 25121 and r['changed_original_records'] == v['changed_original_records'] == 0)
check('C36 counts retained', r['prior_actual_counts'] == v['prior_actual_counts'] == {'valid': 17, 'failed': 1, 'unavailable': 0, 'not_run': 39} and r['prior_actual_observations'] == 18)
check('old156 counts retained', r['old_counts'] == {'valid': 108, 'invalid': 1, 'unavailable': 0, 'not_run': 47})
check('scoped meaning confirmation pending', r['user_review_item'] == before['user_review_item'] and r['user_review_item']['id'] == 'C36-AC08-U01' and r['user_review_item']['status'] == 'pending')
for name, content in [('report', report), ('start', start)]:
    check(name + ' current totals', all(t in content for t in ['25/25', '615', '158/158', '25,121', '18/57', '실패 1', '미실행 39']))
    check(name + ' held invariants', '실제 평가 보류' in content and all(k + '=' + str(value).lower() in content for k, value in {'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}.items()))
check('semantic limits', r['semantic_accuracy'] == r['repeat_consistency'] == 'not_evaluated' and '의미 정확성·반복 일관성은 아직 미검증' in report)
check('initial evidence versus current control', '생성 당시 상태' in report and '현재 권한 상태' in report)
docs = [D / 'PLAN-v01.md', D / 'RESULT.md', H / 'START-HERE-v137.md']
links = 0
for file in docs:
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
        if target.startswith(('https://', 'http://', '#')):
            continue
        assert (file.parent / target.split('#')[0]).resolve().is_file(), (file, target)
        links += 1
check('local report links', links > 0)
out = {'schema_version': 'MEANING-SCOPE-PREFLIGHT-DOC-CHECK-0.1', 'status': 'passed', 'checks': checks,
       'checks_passed': len(checks), 'documents_checked': len(docs), 'links_checked': links,
       'result_sha256': hashlib.sha256((D / 'results-v01.json').read_bytes()).hexdigest(),
       'actual_model_calls': 0, 'actual_evaluation': 'not_run', 'M1_complete': False,
       'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False}
with (D / 'document-verification-v01.json').open('x', encoding='utf-8', newline='\n') as f:
    f.write(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': out['status'], 'checks': len(checks), 'documents': len(docs), 'links': links}))
