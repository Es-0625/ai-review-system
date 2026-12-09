"""Read-only evidence/immutability audit for the final code quality review."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json
import re
import sys
import unittest

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BASE = ROOT.parent / '2026-11-13-02'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
import run_comparison


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence(path):
    return {'path': str(path), 'sha256': digest(path)}


def write(name, value):
    if (OUT / name).exists():
        assert read(OUT / name) == value, 'Never overwrite a differing review artifact'
        return
    with (OUT / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


before = read(OUT / 'source-before.json')
current = {p.relative_to(ROOT).as_posix(): digest(p) for p in run_comparison.protected_code_files()}
assert current == before and len(current) == 56

# Classify the retained probe failure by observations and assertion decisions,
# not by whole excluded-scope metadata (which intentionally changed).
raw = read(OUT / 'failure-analysis.json')
old_case = raw['results']['BASE']['result'][0]
new_case = raw['results']['NEW']['result'][0]
classification = {
    'raw_analysis': evidence(OUT / 'failure-analysis.json'),
    'original_probe': evidence(OUT / 'independent-probes.json'),
    'same_assertion_decisions': old_case['assertions'] == new_case['assertions'],
    'same_observations': old_case['evidence']['observations'] == new_case['evidence']['observations'],
    'old_states': [e['observed_state'] for e in old_case['evidence']['observations']],
    'new_states': [e['observed_state'] for e in new_case['evidence']['observations']],
    'second_reference_clause_excluded_in_both':
        len(old_case['evidence']['excluded_evidence']) == len(new_case['evidence']['excluded_evidence']) == 1,
    'supported_approval_control_passed': raw['supported_approval_control_passed'],
    'classification': 'Unchanged approval-suffix support limitation, outside completion-report changes; no introduced blocker.',
    'raw_comparator_note': 'The first whole-result comparator correctly returned false because NEW adds reference-role diagnostics. It was too broad to isolate the state regression question; the original output remains preserved.',
    'reviewer_expectation_note': 'The original expected approved was unsupported by BASE and NEW. The original run remains23/24; no expected result or source was changed.',
}
assert classification['same_assertion_decisions'] and classification['same_observations']
assert classification['second_reference_clause_excluded_in_both'] and classification['supported_approval_control_passed']
write('failure-classification.json', classification)

# Direct file comparisons establish the change boundary, independently of prior reports.
service_files = sorted((BASE / 'service/doc_service').glob('*.py'))
service_changes = [p.relative_to(BASE).as_posix() for p in service_files
                   if p.read_bytes() != (ROOT / p.relative_to(BASE)).read_bytes()]
assert service_changes == ['service/doc_service/search_focus.py', 'service/doc_service/search_scope.py']
original_tests = []
original_method_count = 0
for path in sorted((BASE / 'tests').glob('*.py')):
    rel = path.relative_to(BASE)
    old_tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    text = (ROOT / rel).read_text(encoding='utf-8-sig')
    if path.name in ('test_evidence_recall.py', 'test_evidence_recall_review.py'):
        text = text.replace('recall-dev/', 'dev/')
    new_tree = ast.parse(text)
    same = ast.dump(old_tree) == ast.dump(new_tree)
    original_method_count += sum(isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
                                 for node in ast.walk(old_tree))
    original_tests.append({'path': rel.as_posix(), 'allowed_ast_equal': same,
                           'base_sha256': digest(path), 'current_sha256': digest(ROOT / rel)})
assert len(original_tests) == 21
assert all(row['allowed_ast_equal'] for row in original_tests)
unchanged = {}
for rel in ('service/doc_service/search.py', 'service/doc_service/search_intent.py',
            'service/doc_service/evidence_links.py', 'service/doc_service/completion_scope.py',
            'metrics.py', 'evidence_validation.py', 'scope_validation.py'):
    unchanged[rel] = digest(ROOT / rel) == digest(BASE / rel)
assert all(unchanged.values())
snapshot = ROOT / 'reports/impl-spec04-before-snapshot'
manifest = read(snapshot / 'manifest.json')
snapshot_checks = {row['path']: digest(snapshot / 'files' / row['path']) == row['sha256']
                   for row in manifest['files']}
assert len(snapshot_checks) == 66 and all(snapshot_checks.values())
prior_tests = {row['path']: digest(ROOT / row['path']) == row['sha256']
               for row in manifest['files'] if row['path'].startswith('tests/')}
assert len(prior_tests) == 26 and all(prior_tests.values())
boundary = {'service_changes': service_changes, 'original_static_test_definitions': original_method_count,
            'original_test_files': original_tests, 'unchanged_semantics': unchanged,
            'snapshot_manifest': evidence(snapshot / 'manifest.json'),
            'snapshot_checks': snapshot_checks, 'prior654_test_file_checks': prior_tests}
write('boundary-audit.json', boundary)

# Discover IDs only; do not run the full suite or any search/holdout tests.
def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test.id()

discovered = sorted(flatten(unittest.defaultTestLoader.discover(str(ROOT / 'tests'))))
original_modules = {p.stem for p in (BASE / 'tests').glob('*.py')}
original_ids = [test_id for test_id in discovered if test_id.split('.')[0] in original_modules]
original_method_count = len(original_ids)
assert original_method_count == 598
result_path = ROOT / 'reports/impl-spec04-regression-01/result.json'
stdout_path = ROOT / 'reports/impl-spec04-regression-01/stdout.txt'
result = read(result_path)
success_ids = result['successful_tests']
stdout_ids = re.findall(r'^test[^\n]*\(([^()]+)\) \.\.\. ok$', stdout_path.read_text(encoding='utf8'), re.M)
source_claim_path = ROOT / 'reports/impl-verification-06/full-suite-evidence.json'
source_claim = read(source_claim_path)
assert digest(result_path) == 'cf696f1fe56aba7f096845141a8525ebd65ed5314384a3b6df1a0eb0a9c94c7a'
assert digest(stdout_path) == source_claim['stdout_sha256']
assert len(discovered) == result['executed'] == result['passed'] == 663
assert len(set(success_ids)) == len(success_ids) == 663
assert discovered == sorted(success_ids) == sorted(stdout_ids)
assert not result['errors'] and not result['failures'] and not result['skipped']
assert current == source_claim['protected_source_sha256']
suite = {'result': evidence(result_path), 'stdout': evidence(stdout_path),
         'source_claim': evidence(source_claim_path), 'executed': 663, 'passed': 663,
         'errors': 0, 'failures': 0, 'skipped': 0, 'discovery_matches_result_and_stdout': True,
         'current56_sources_match_saved_run_claim': True, 'original_discovered_tests': original_method_count, 'reviewer_reran_full_suite': False,
         'actual_finished_at_utc': result['finished_at_utc']}
write('full-suite-audit.json', suite)

# Recount the disclosed90 support losses from saved raw before/after evidence.
support_before_path = ROOT / 'reports/impl-support-reduction-01/cases-before-v2.json'
support_after_path = ROOT / 'reports/impl-support-reduction-01/cases-after.json'
support_before = read(support_before_path)['cases']
support_after = read(support_after_path)['cases']
assert len(support_before) == len(support_after) == 90
assert all(all(after[key] == value for key, value in before_case.items())
           for before_case, after in zip(support_before, support_after))
def support_counts(cases, field):
    observations = [item for case in cases for item in case[field]['observations']]
    return {'observations': len(observations),
            'done': sum(item['observed_state'] == 'done' for item in observations),
            'supported': sum(item['fit']['status'] == 'supported' for item in observations)}
support = {'before': evidence(support_before_path), 'after': evidence(support_after_path),
           'cases': 90, 'inputs_and_before_records_preserved': True,
           'before_counts': support_counts(support_before, 'before_evidence'),
           'after_counts': support_counts(support_after, 'after_evidence'),
           'interpretation': 'Parser-support losses; overlapping assertions, not90 independent documents or an accuracy gain.',
           'reviewer_reexecuted_saved_cases': False}
assert support['before_counts'] == {'observations': 90, 'done': 90, 'supported': 72}
assert support['after_counts'] == {'observations': 90, 'done': 0, 'supported': 0}
write('support-reduction-audit.json', support)

# Audit saved development results only. NEW holdout is never opened.
dev_path = ROOT / 'reports/dev-04'
summary = read(dev_path / 'summary.json')
dev_manifest = read(dev_path / 'run-input-manifest.json')
dev_hashes = {row['path']: row['sha256'] for row in dev_manifest['files']}
assert all(dev_hashes[p.relative_to(ROOT).as_posix()] == digest(p) for p in run_comparison.code_files())
assert digest(dev_path / 'run-input-manifest.json') == summary['run_input_manifest_sha256']
records = [json.loads(line) for line in (dev_path / 'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
old_path = BASE / 'reports/holdout-01/paired-results.jsonl'
old_records = {row['task_id']: row for row in map(json.loads, old_path.read_text(encoding='utf8').splitlines())}
assert len(records) == len(old_records) == 72 and summary['status'] == 'completed'
response_comparisons = [row[arm]['response'] == old_records[row['task_id']][arm]['response']
                        for row in records for arm in ('body', 'metadata')]
assert len(response_comparisons) == 144 and all(response_comparisons)
arms = {arm: {'hit1': sum(bool(row[arm]['hit1']) for row in records),
              'hit3': sum(bool(row[arm]['hit3']) for row in records),
              'execution_failures': sum(not row[arm]['execution_ok'] for row in records)}
        for arm in ('body', 'metadata', 'improved')}
assert [(value['hit1'], value['hit3']) for value in arms.values()] == [(32, 50), (34, 53), (44, 52)]
reg_path = ROOT / 'reports/regression-04'
reg = read(reg_path / 'result.json')
reg_log = (reg_path / 'unittest.log').read_text(encoding='utf8')
reg_ids = re.findall(r'^test[^\n]*\(([^()]+)\) \.\.\. ok$', reg_log, re.M)
assert reg['executed'] == reg['passed'] == 61 and reg['exit_code'] == 0
assert not reg['errors'] and not reg['failures'] and not reg['skipped']
assert set(reg['successful_tests']) == set(reg_ids) and len(reg_ids) == 61
saved = {'development_summary': evidence(dev_path / 'summary.json'),
         'development_manifest': evidence(dev_path / 'run-input-manifest.json'),
         'paired_results': evidence(dev_path / 'paired-results.jsonl'),
         'old_promoted_results': evidence(old_path), 'records': 72, 'arms': arms,
         'baseline_response_objects_equal': 144, 'code_snapshot_matches_current': True,
         'service_regression_result': evidence(reg_path / 'result.json'),
         'service_regression_log': evidence(reg_path / 'unittest.log'),
         'service_regression_executed': 61, 'service_regression_passed': 61,
         'service_regression_ids_match': True, 'reviewer_reran_search_or_service_suite': False}
write('saved-results-audit.json', saved)

after = {p.relative_to(ROOT).as_posix(): digest(p) for p in run_comparison.protected_code_files()}
assert after == before
write('source-after.json', after)
write('audit-summary.json', {
    'passed': True, 'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'source_count': 56, 'source_unchanged': True, 'original598_expectations_preserved': True,
    'prior654_test_files_preserved': True, 'saved_full_suite_verified': '663/663',
    'saved_service_regression_verified': '61/61', 'saved_development_baselines_identical': 144,
    'new_holdout_contents_read': False, 'search_calls': 0,
    'reviewer_errors_preserved': [
        'audit_evidence_v2.py initially summed nullable hit flags for unanswerable tasks; audit-execution-02.json preserves the TypeError, and v3 counts true flags with null excluded.',
        'audit_evidence.py first compared287 static test definitions to598 dynamically discovered tests; audit-execution-01.json preserves the error and v2 checks the598 discovered IDs.',
        'The first failure_analysis whole-object comparator was overbroad; failure-classification.json isolates the unchanged state result.',
        'An initial read tried regression-04/stdout.txt; the actual log unittest.log was discovered and verified without changing artifacts.'
    ]})
print(json.dumps({'passed': True, 'source_count': 56, 'original_methods': original_method_count,
                  'full_suite_saved': '663/663', 'service_suite_saved': '61/61',
                  'fresh_probes_original': '23/24', 'preexisting_failure_classified': True,
                  'search_calls': 0, 'holdout_reads': 0}))
