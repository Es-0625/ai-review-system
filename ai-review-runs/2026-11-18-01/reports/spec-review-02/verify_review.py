"""Read-only candidate evidence checks and small independent parser probes.

Never reads the new holdout/source-staging and never executes full test suites.
All outputs are exclusive writes inside this review's own directory.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BASE = ROOT.parent / '2026-11-14-03'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def write(name, value):
    with (OUT / name).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


parser = argparse.ArgumentParser()
parser.add_argument('--candidate', required=True)
parser.add_argument('--dev', required=True)
parser.add_argument('--tests', required=True)
parser.add_argument('--regression', required=True)
args = parser.parse_args()
snapshot = ROOT / 'reports' / args.dev / 'code-snapshot'
before_path = ROOT / 'reports' / f'candidate-{args.candidate}-before.json'
after_path = ROOT / 'reports' / f'candidate-{args.candidate}-after.json'
before, after = read(before_path), read(after_path)
source_map = before['source_sha256']
source_check = {}
for path, expected in source_map.items():
    actual_path = snapshot / path
    if not actual_path.is_file():
        actual_path = ROOT / path
    source_check[path] = {'expected_sha256': expected, 'actual_sha256': sha(actual_path),
                          'read_from': str(actual_path), 'matched': sha(actual_path) == expected}
candidate = {'candidate': args.candidate, 'protected_count': len(source_map),
             'before_after_source_maps_identical': source_map == after['source_sha256'],
             'before_digest_matches_after': sha(before_path) == after['before_sha256'],
             'all_reviewed_sources_match': all(row['matched'] for row in source_check.values()),
             'sources': source_check}

test_reports = {}
for folder in ['baseline-02', args.tests, 'approval-red-01', 'approval-red-02',
               'approval-red-03', 'approval-green-01', 'approval-green-02',
               'approval-red-04', 'approval-green-03', args.regression]:
    run = ROOT / 'reports' / folder
    data = read(run / 'result.json')
    log = run / ('unittest.log' if folder == args.regression else 'stdout.txt')
    test_reports[folder] = {
        'executed': data['executed'], 'passed': data['passed'],
        'failures': len(data['failures']), 'errors': len(data['errors']),
        'result_sha256': sha(run / 'result.json'), 'stdout_sha256': sha(log),
        'log_tail': log.read_text(encoding='utf-8').splitlines()[-6:],
        'successful_ids_unique': len(data['successful_tests']) == len(set(data['successful_tests']))}
baseline = read(ROOT / 'reports/baseline-02/result.json')
full = read(ROOT / 'reports' / args.tests / 'result.json')
prior = read(BASE / 'reports/new-tests-final-02/result.json')
test_reports['preservation'] = {
    'prior_baseline_ids_exact': set(prior['successful_tests']) == set(baseline['successful_tests']),
    'all_765_baseline_ids_in_candidate': set(baseline['successful_tests']) <= set(full['successful_tests']),
    'new_test_ids': sorted(set(full['successful_tests']) - set(baseline['successful_tests'])),
    'candidate_result_hash_matches': sha(ROOT / 'reports' / args.tests / 'result.json') == after['result_sha256'],
    'candidate_stdout_hash_matches': sha(ROOT / 'reports' / args.tests / 'stdout.txt') == after['stdout_sha256']}

boundary = read(ROOT / 'reports/change-boundaries-01.json')
inherited = []
for item in boundary['original_test_files']:
    source = (BASE / item['path']).read_bytes()
    exact_counts = True
    for edit in item['mechanical_fixture_edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        exact_counts = exact_counts and source.count(old) == edit['expected_occurrences']
        source = source.replace(old, new)
    inherited.append({'path': item['path'], 'declared_substitution_counts_match': exact_counts,
                      'actual_bytes_match_declared_migration': source == (snapshot / item['path']).read_bytes()})

gold_checks = {}
for relative in ['bundle/tasks.json', 'bundle/assets/documents.json',
                 'annotations/task-focus.json', 'annotations/evidence-catalog.json']:
    current, prior_path = ROOT / 'dev' / relative, BASE / 'holdout' / relative
    gold_checks[relative] = {'current_sha256': sha(current), 'previous_sha256': sha(prior_path),
                             'byte_identical': current.read_bytes() == prior_path.read_bytes()}
new_rows = rows(ROOT / 'reports' / args.dev / 'paired-results.jsonl')
old_rows = {row['task_id']: row for row in rows(BASE / 'reports/holdout-01/paired-results.jsonl')}
summary = read(ROOT / 'reports' / args.dev / 'summary.json')
development = {
    'tasks': len(new_rows), 'answerability': dict(Counter(row['answerability'] for row in new_rows)),
    'all_body_metadata_responses_identical': all(row[arm]['response'] == old_rows[row['task_id']][arm]['response']
                                                for row in new_rows for arm in ('body', 'metadata')),
    'hit1_by_arm_independently_counted': {arm: sum(row['answerability'] == 'answerable' and row[arm]['rank'] == 1
                                                  for row in new_rows) for arm in ('body', 'metadata', 'improved')},
    'summary_arms': summary['arms'],
    'semantic_diagnostics': {k: v for k, v in summary['semantic_diagnostics'].items() if k != 'details'},
    'evidence_diagnostics': summary['evidence_diagnostics'],
    'gold_checks': gold_checks}
fixed_ids = ['AJ028', 'AJ055', 'AJ056', 'AJ057', 'AJ070']
audit = {row['task_id']: row for row in read(ROOT / 'reports' / args.dev / 'evidence-audit.json')['details']}
development['fixed_cases'] = []
for row in new_rows:
    if row['task_id'] not in fixed_ids:
        continue
    explanations = row['improved']['candidate_explanations']
    reqs = [value['query_constraints'] for value in explanations.values()]
    item = audit[row['task_id']]
    development['fixed_cases'].append({
        'task_id': row['task_id'], 'legacy_question_form': row['question_form'],
        'legacy_requested_state': row['requested_state'], 'constraints': reqs[0],
        'constraints_identical_across_candidates': all(req == reqs[0] for req in reqs),
        'improved_rank': row['improved']['rank'],
        'business_counts': dict(Counter(value['status'] for value in item.get('used_evidence', []))),
        'polarity_counts': item.get('polarity_counts'), 'requirement_fit_counts': item.get('requirement_fit_counts'),
        'gold_polarity_mismatched': item.get('gold_polarity_mismatched')})

probe_cases = [
    {'id': 'document_particle_substring', 'query': '승인을 받은 보라 자료만족도 이관 기록을 찾아줘.',
     'text': '보라 기록함 이관은 승인됐다.'},
    {'id': 'document_particle_substring_full_name', 'query': '승인을 받은 보라 자료만족 이관 기록을 찾아줘.',
     'text': '보라 기록함 이관은 승인됐다.'},
    {'id': 'document_particle_compound', 'query': '승인을 얻은 보라 자료만들기 도구 이관 기록을 찾아줘.',
     'text': '보라 기록함 이관은 승인됐다.'},
    {'id': 'document_only_object_particle', 'query': '시행 승인이 내려진 보라 보존함 이관에 관한 회의록만을 찾아줘.'},
    {'id': 'document_only_end', 'query': '시행 승인을 얻은 보라 보존함 이관 자료만.'},
    {'id': 'document_only', 'query': '시행 승인을 얻은 보라 보존함 이관 자료만 찾아줘.'},
    {'id': 'topic_connector', 'query': '시행 승인이 내려진 보라 보존함 이관에 관한 회의록만 찾아줘.'},
    {'id': 'neutral_prefix', 'query': '최종 승인을 받은 보라 보존함 이관 기록을 찾아줘.'},
    {'id': 'name_internal_execution', 'query': '보라 시행 보존함 이관의 승인을 처음 받지 못한 이유를 알려줘.'},
    {'id': 'separate_subject', 'query': '자주 기록함 이관이 시행 승인을 얻은 보라 보존함 이관에 관한 자료를 찾아줘.'},
    {'id': 'independent_requests', 'query': '시행 승인을 얻은 보라 보존함 이관 자료를 찾아줘, 시행 승인이 내려진 자주 기록함 이관 자료도 찾아줘.'},
    {'id': 'positive_filter', 'query': '시행 승인을 얻은 보라 보존함 이관 자료를 찾아줘.',
     'text': '보라 보존함 이관은 시행 승인을 받지 못했다.'},
    {'id': 'negative_filter', 'query': '보라 보존함 이관이 시행 승인을 얻지 못한 상태의 자료를 찾아줘.',
     'text': '보라 보존함 이관은 시행 승인을 받지 못했다.'},
    {'id': 'reason_inquiry', 'query': '보라 보존함 이관의 시행 승인을 처음 받지 못한 이유를 알려줘.',
     'text': '보라 보존함 이관은 시행 승인을 받지 못했다.'},
    {'id': 'hypothesis', 'query': '시행 승인이 내려진 보라 보존함 이관 자료를 찾아줘.',
     'text': '보라 보존함 이관의 시행 승인이 내려졌다고 가정한다.'},
    {'id': 'future', 'query': '시행 승인이 내려진 보라 보존함 이관 자료를 찾아줘.',
     'text': '보라 보존함 이관의 시행 승인이 내려질 예정이다.'},
    {'id': 'unverified', 'query': '시행 승인이 내려진 보라 보존함 이관 자료를 찾아줘.',
     'text': '미확인 보고에 따르면 보라 보존함 이관의 시행 승인이 없었다.'},
]
worker = '''import json,sys
sys.path.insert(0,sys.argv[1])
from doc_service.search_intent import query_constraints,target_evidence
cases=json.load(sys.stdin)
result=[]
for case in cases:
    req=query_constraints(case['query'])
    result.append(dict(case,constraints=req,evidence=target_evidence(req,case['text']) if 'text' in case else None))
print(json.dumps(result,ensure_ascii=False))
'''
probes = {}
for label, location in [('base', BASE / 'service'), ('candidate', snapshot / 'service')]:
    proc = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', worker, str(location)],
                          input=json.dumps(probe_cases, ensure_ascii=False), capture_output=True, encoding='utf-8', check=True)
    probes[label] = json.loads(proc.stdout)
probes.update(candidate_id=args.candidate, source_snapshot=str(snapshot), full_test_suite_rerun=False,
              service_dispatch_calls=0, search_calls=0, scoring_calls=0, cases_per_version=len(probe_cases))
write('probes.json', probes)
write('evidence.json', {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'candidate': candidate,
                       'test_reports': test_reports, 'inherited_tests': inherited, 'development': development,
                       'holdout_content_read': False, 'source_staging_content_read': False,
                       'full_test_suite_rerun': False})
print(json.dumps({'protected_count': len(source_map), 'all_candidate_hashes_match': candidate['all_reviewed_sources_match'],
                  'baseline_ids_preserved': test_reports['preservation']['all_765_baseline_ids_in_candidate'],
                  'inherited_test_files_verified': len(inherited), 'gold_byte_identical': all(row['byte_identical'] for row in gold_checks.values()),
                  'hit1': development['hit1_by_arm_independently_counted'],
                  'probe_outputs': {label: {row['id']: {'target_terms': row['constraints']['target_terms'],
                    'mode': row['constraints']['question_mode'], 'requirement': row['constraints']['state_requirement'],
                    'observations': [(item['observed_state'], item['fit']['status']) for item in (row['evidence'] or {}).get('observations', [])]}
                    for row in probes[label]} for label in ['base', 'candidate']}}, ensure_ascii=False))
