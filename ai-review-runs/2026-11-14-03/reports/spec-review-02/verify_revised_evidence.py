"""Focused read-only reconciliation of candidate02, without executing suites/search."""
from pathlib import Path
from collections import Counter
import difflib
import hashlib
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

def forbid_new_holdout(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes)) and Path(args[0]).resolve().is_relative_to(ROOT / 'holdout'):
        raise RuntimeError('New holdout content is excluded from this review')

sys.addaudithook(forbid_new_holdout)
sys.path[:0] = [str(ROOT / 'service'), str(ROOT)]

def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name, value):
    with (OUT / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

def logged_ids(log):
    return [identity if identity.endswith('.' + method) else identity + '.' + method
            for method, identity in re.findall(r'^(test\S+)\s+\(([^)\r\n]+)\).*?\.\.\. ok$', log, re.M)]

result = {'new_holdout_read': False, 'new_test_executions': 0, 'new_search_executions': 0}
start = read('reports/spec-review-02/start.json')
old_review = read('reports/spec-review-01/review.json')
quality = read('reports/quality-review-01/review.json')
old_map = old_review['reviewed_source_sha256']
current_map = start['source_sha256']
changed = sorted(k for k in current_map if current_map[k] != old_map.get(k))
result['changed_protected_sources_from_candidate01'] = changed
result['protected_path_set_unchanged'] = set(current_map) == set(old_map)
result['prior_review_artifacts'] = {}
for label, review in [('spec01', old_review), ('quality01', quality)]:
    result['prior_review_artifacts'][label] = {'files': len(review['evidence_artifacts']),
        'mismatches': [p for p, h in review['evidence_artifacts'].items() if sha(ROOT / p) != h]}
result['prior_spec_json_unchanged'] = sha(ROOT / 'reports/spec-review-01/review.json') == quality['spec_review_sha256']
diffs = {}
for path in changed:
    original = ROOT / 'reports/dev-01/code-snapshot' / path
    diffs[path] = ''.join(difflib.unified_diff(original.read_text(encoding='utf8').splitlines(True),
        (ROOT / path).read_text(encoding='utf8').splitlines(True), fromfile='candidate01/' + path, tofile='candidate02/' + path))
write('source-diff.json', diffs)

test_rows = {}
for run in ('full-tests-01', 'full-tests-02', 'baseline-02', 'regression-02'):
    value = read('reports/' + run + '/result.json')
    filename = 'unittest.log' if run.startswith('regression') else 'stdout.txt'
    log = (ROOT / 'reports' / run / filename).read_text(encoding='utf8')
    ids = value['successful_tests']
    test_rows[run] = {'executed': value['executed'], 'passed': value['passed'],
        'success': value.get('success', value.get('exit_code') == 0), 'failures': value['failures'],
        'errors': value['errors'], 'skipped': value['skipped'], 'unique_id_count': len(set(ids)),
        'stdout_id_count': len(logged_ids(log)), 'ids_exact_stdout': Counter(ids) == Counter(logged_ids(log)),
        'stdout_count': re.findall(r'^Ran (\d+) tests? in ', log, re.M), 'stdout_final': log.splitlines()[-1],
        'result_sha256': sha(ROOT / 'reports' / run / 'result.json'), 'stdout_sha256': sha(ROOT / 'reports' / run / filename)}
result['actual_test_artifacts'] = test_rows
ids01 = set(read('reports/full-tests-01/result.json')['successful_tests'])
ids02 = set(read('reports/full-tests-02/result.json')['successful_tests'])
base_ids = set(read('reports/baseline-02/result.json')['successful_tests'])
suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern='test*.py')
def flatten(node):
    if isinstance(node, unittest.TestSuite):
        for child in node:
            yield from flatten(child)
    else:
        yield node.id()
discovered = list(flatten(suite))
result['id_validation'] = {'discovered_count': len(discovered), 'discovery_exact_actual': set(discovered)==ids02 and len(discovered)==len(ids02),
    'missing_prior_762': sorted(ids01-ids02), 'added_ids': sorted(ids02-ids01), 'missing_original_720': sorted(base_ids-ids02)}
prior_boundaries = read('reports/spec-review-01/saved-evidence-validation.json')['original_tests']['files']
result['original_test_semantics_preserved'] = {'count': len(prior_boundaries),
    'changed_since_spec01': [r['path'] for r in prior_boundaries if sha(ROOT / r['path']) != r['current_sha256']]}

revision = read('reports/impl-revision-02-verification.json')
result['revision_hashes'] = {'owned_match': all(sha(ROOT / p)==h for p,h in revision['owned_hashes'].items()),
    'preserved_match': all(sha(ROOT / p)==h for p,h in revision['preserved_hashes'].items())}
result['revision_logs'] = []
for name, expected in revision['test_runs'].items():
    path = ROOT / 'reports' / name
    log = path.read_text(encoding='utf8')
    result['revision_logs'].append({'path':'reports/'+name,'sha256':sha(path),'recorded_hash_match':sha(path)==expected['sha256'],
        'reported_tests':re.findall(r'^Ran (\d+) tests? in ',log,re.M), 'status':log.splitlines()[-1],
        'failed_assertion_blocks':len(re.findall(r'^FAIL:',log,re.M)), 'error_blocks':len(re.findall(r'^ERROR:',log,re.M))})
result['change_boundaries_03'] = {'sha256':sha(ROOT/'reports/change-boundaries-03.json'),
    **{k:v for k,v in read('reports/change-boundaries-03.json').items() if k not in ('original_test_files','unchanged_semantics')}}

def paired(run):
    return {r['task_id']:r for r in map(json.loads,(ROOT/'reports'/run/'paired-results.jsonl').read_text(encoding='utf8').splitlines())}
dev01, dev02 = paired('dev-01'), paired('dev-02')
changed_responses = {arm:[k for k in dev02 if dev01[k][arm]['response']!=dev02[k][arm]['response']] for arm in ('body','metadata','improved')}
changed_explanations = [k for k in dev02 if dev01[k]['improved']['candidate_explanations']!=dev02[k]['improved']['candidate_explanations']]
result['development'] = {'tasks':len(dev02),'changed_response_ids_from_dev01':changed_responses,
    'changed_candidate_explanation_ids_from_dev01':changed_explanations,
    'evidence_audit_exact_dev01':read('reports/dev-01/evidence-audit.json')==read('reports/dev-02/evidence-audit.json'),
    'hit1':{arm:sum(bool(r[arm]['hit1']) for r in dev02.values()) for arm in ('body','metadata','improved')}}
old_evidence = read('reports/spec-review-01/saved-evidence-validation.json')
result['required_fact_cases'] = []
for fact in old_evidence['fact_cases']:
    explanation = dev02[fact['task_id']]['improved']['candidate_explanations'][fact['doc_id']]
    observations = [o for o in explanation['target_evidence']['observations'] if o['clause']==fact['quote']]
    result['required_fact_cases'].append({'task_id':fact['task_id'],'ref':fact['reference_id'],'group':fact['group'],
        'expected_state':fact['reference_state'],'actual_states':[o['state'] for o in observations],
        'same_fit': [o['fit'] for o in observations]==fact['actual_dev_fit'],
        'same_scope':[o['claim_scope'] for o in observations]==fact['actual_dev_scopes'],
        'same_time':explanation['time']==fact['actual_dev_time']})
result['required_target_cases'] = []
for target in old_evidence['target_cases']:
    task_id = target['task_id']
    observed = [(doc_id,o['clause'],o['state']) for doc_id,e in dev02[task_id]['improved']['candidate_explanations'].items() for o in e['target_evidence']['observations']]
    result['required_target_cases'].append({'task_id':task_id,'current_observations':observed,
        'same_exact_correct_observations_as_spec01':sorted(observed)==sorted(tuple(row) for row in target['after']['observed'])})
manifest = read('reports/dev-02/run-input-manifest.json')
files = {row['path']:row for row in manifest['files']}
result['dev_inputs_and_snapshot'] = {'manifest_current_hash_mismatches':[p for p,r in files.items() if sha(ROOT/p)!=r['sha256']],
    'code_snapshot_mismatches':[p for p,r in files.items() if (ROOT/'reports/dev-02/code-snapshot'/p).is_file() and sha(ROOT/'reports/dev-02/code-snapshot'/p)!=r['sha256']]}
write('saved-evidence-validation.json',result)
print(json.dumps({'changed_sources':changed,'id_validation':result['id_validation'],
    'test_counts':{k:(v['executed'],v['passed'],v['ids_exact_stdout']) for k,v in test_rows.items()},
    'original_test_semantics':result['original_test_semantics_preserved'],'revision_hashes':result['revision_hashes'],
    'development':result['development'],'all_required_fact_states_match':all(r['actual_states']==[r['expected_state']] and r['same_fit'] and r['same_scope'] and r['same_time'] for r in result['required_fact_cases']),
    'all_required_targets_same':all(r['same_exact_correct_observations_as_spec01'] for r in result['required_target_cases']),
    'dev_inputs_and_snapshot':result['dev_inputs_and_snapshot'], 'prior_review_artifacts':result['prior_review_artifacts']},ensure_ascii=False))
