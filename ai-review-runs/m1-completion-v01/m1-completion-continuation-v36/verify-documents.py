"""Check reported counts, evidence excerpts, invariants and local links; no evaluation."""
from pathlib import Path
import hashlib
import json
import re

D = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
r = read(D / 'results-v01.json'); v = read(D / 'verification-result-v01.json')
e = read(D / 'execution-result-v01.json'); q = read(D / 'readiness-result-v01.json')
checks = []
def check(name, value):
    assert value, name
    checks.append({'id': name, 'status': 'passed'})
check('held actual run', r['status'] == e['status'] == 'held')
check('all 57 rows retained', len(r['rows']) == 57 and len({x['observation_id'] for x in r['rows']}) == 57)
check('counts', r['counts'] == v['counts'] == {'valid': 17, 'failed': 1, 'unavailable': 0, 'not_run': 39})
check('observations', r['observed'] == e['observed'] == sum(x['observed'] for x in r['rows']) == 18)
check('actual calls and no new probe', r['accounting']['actual_model_calls'] == v['individually_verified_turns'] == 18 and r['accounting']['actual_probe_calls'] == e['automatic_retries'] == 0)
check('saved versus accepted host', v['host_submissions_saved'] == 18 and v['host_assessments_accepted'] == 17 and v['host_submissions_rejected'] == 1)
check('saved evidence checks', v['checks_passed'] == v['checks_total'] == len(v['checks']) == 20)
check('original preservation', v['original_records_checked'] == 13688 and v['changed_original_records'] == 0)
check('prior local test not rerun', v['prior_suite_rerun'] is False)
view = r['derived_reporting_view']
check('rejected focal included in denominator', view['A_M06_label_match_all_parsed_including_rejected']['numerator'] == 17 and view['A_M06_label_match_all_parsed_including_rejected']['denominator'] == 18)
check('no completed repeat accuracy claim', view['complete_three_repeat_group_consistency']['status'] == 'not_computable' and view['complete_three_repeat_group_consistency']['value'] is None)
check('partial repeat variation', view['partial_repeat_variation_cases'] == ['AC08'] and view['partial_two_or_more_repeat_M06_agreement']['numerator'] == 7 and view['partial_two_or_more_repeat_M06_agreement']['denominator'] == 8)
check('generation not observed', view['B_observed'] == 0 and all(not x['observed'] for x in r['rows'] if x['phase'] == 'generation'))
check('diagnostic failures retained', all(next(x for x in r['rows'] if x['observation_id'] == oid)['meaning_labels']['M02'] == 'violation' and next(x for x in r['rows'] if x['observation_id'] == oid)['meaning_labels']['M05'] == 'violation' for oid in ['AC07-R1', 'AC07-R2']))
failure = (D / 'FAILURE-ANALYSIS-v01.md').read_text(encoding='utf-8')
failed = next(x for x in r['rows'] if x['observation_id'] == 'AC08-R2')
check('actual model reason quoted exactly', failed['M06_public_reason'] in failure)
check('no unreceived user approval', '한정 의미 확인 대기' in failure and '상태는 **대기**' in failure)
check('paused restored control', e['evaluation_control_restored'] and not e['evaluation_authorized'] and not v['evaluation_authorized'] and not v['probe_authorized'])
check('old156 maintained', r['prior_actual156'] == {'valid': 108, 'invalid': 1, 'unavailable': 0, 'not_run': 47, 'executed_here': False})
docs = [D / n for n in ['PLAN-v01.md', 'RESULT.md', 'FAILURE-ANALYSIS-v01.md', 'SEMANTIC-COMPARISON-v01.md']] + [D.parent / 'START-HERE-v135.md']
for f in [D / 'RESULT.md', D.parent / 'START-HERE-v135.md']:
    content = f.read_text(encoding='utf-8')
    check(f.name + ' numeric limits', all(t in content for t in ['17/18', '17/17', '20/20', '13,688', '미실행 39']))
    check(f.name + ' scoped invariants', all(k + '=' + str(value).lower() in content for k, value in {'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}.items()))
links = 0
for f in docs:
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', f.read_text(encoding='utf-8')):
        if target.startswith(('https://', 'http://', '#')):
            continue
        assert (f.parent / target.split('#')[0]).resolve().is_file(), (f, target)
        links += 1
check('local links exist', links > 0)
out = {'schema_version': 'C36-DOCUMENT-CHECK-0.1', 'status': 'passed', 'checks': checks,
       'checks_passed': len(checks), 'documents_checked': len(docs), 'links_checked': links,
       'result_sha256': hashlib.sha256((D / 'results-v01.json').read_bytes()).hexdigest(),
       'verification_model_calls': 0, 'actual_evaluation_status': 'held', 'M1_complete': False,
       'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False}
with (D / 'document-verification-v01.json').open('x', encoding='utf-8', newline='\n') as f:
    f.write(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': out['status'], 'checks': len(checks), 'documents': len(docs), 'links': links}))
