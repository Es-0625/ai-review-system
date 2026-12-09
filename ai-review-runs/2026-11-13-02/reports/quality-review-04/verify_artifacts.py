"""Verify final source/test evidence without searches, sealing, or holdout reads."""
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json
import shutil
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-13-01'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
from run_comparison import protected_code_files

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name, value):
    with (OUT / name).open('x', encoding='utf8') as target:
        json.dump(value, target, ensure_ascii=False, indent=2)
        target.write('\n')

paths = protected_code_files()
hashes = {path.relative_to(ROOT).as_posix(): sha(path) for path in paths}
assert len(paths) == len(hashes) == 50
assert hashes == read(ROOT / 'reports/spec-review-07/source-hashes.json')

def symbols(path):
    tree = ast.parse(path.read_text(encoding='utf8'))
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            result[node.name] = ast.dump(node, include_attributes=False)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    result[target.id] = ast.dump(node, include_attributes=False)
    return result

names = ['normalize', 'terms', 'clauses', 'is_negative', 'action_set', 'query_constraints',
         'primary_role', 'scoped_state_fit', 'state_fit', 'time_fit', 'explain',
         'ACTIONS', 'TIME_PATTERNS', 'ROLE_DOCUMENTS', 'FUTURE', 'DONE']
current = symbols(ROOT / 'service/doc_service/search_intent.py')
previous = symbols(OLD / 'service/doc_service/search_intent.py')
symbol_checks = {name: current[name] == previous[name] for name in names}
assert all(symbol_checks.values())
service_changes = [path.name for path in (ROOT / 'service/doc_service').glob('*.py')
                   if not (OLD / 'service/doc_service' / path.name).exists()
                   or path.read_bytes() != (OLD / 'service/doc_service' / path.name).read_bytes()]
assert set(service_changes) == {'completion_scope.py', 'evidence_links.py', 'search_intent.py', 'search_scope.py'}
old_tests = {}
for path in (OLD / 'tests').glob('*.py'):
    before = path.read_text(encoding='utf8')
    after = (ROOT / 'tests' / path.name).read_text(encoding='utf8')
    old_tests[path.name] = before == after or before.replace("'dev/", "'scope-dev/").replace('"dev/', '"scope-dev/') == after
assert all(old_tests.values())

def without_authorized_method(path):
    tree = ast.parse(path.read_text(encoding='utf8'))
    method_names = {'test_development_each_observation_quotes_only_its_own_extent',
                    'test_development_local_quotes_stop_at_unsupported_donor_afterthought'}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            node.body = [child for child in node.body if not isinstance(child, ast.FunctionDef) or child.name not in method_names]
    return ast.dump(tree, include_attributes=False)

review_test = Path('tests/test_evidence_recall_review.py')
assert without_authorized_method(ROOT / review_test) == without_authorized_method(ROOT / 'reports/quality-review-03/code-snapshot' / review_test)

def test_ids(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from test_ids(item)
        else:
            yield item.id()

ids = sorted(test_ids(unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern='test*.py')))
full_folder = ROOT / 'reports/impl-positive-donor-regression-01'
full = read(full_folder / 'result.json')
assert full['success'] and full['executed'] == full['passed'] == len(ids) == 598
assert len(set(ids)) == len(ids) and sorted(full['successful_tests']) == ids
assert not full['failures'] and not full['errors'] and not full['skipped']
full_log = (full_folder / 'stdout.txt').read_text(encoding='utf8')
assert 'Ran 598 tests' in full_log and full_log.rstrip().endswith('OK')
spec_artifact = read(ROOT / 'reports/spec-review-07/artifact-verification.json')
assert sha(full_folder / 'result.json') == spec_artifact['result_sha256']
assert sha(full_folder / 'stdout.txt') == spec_artifact['stdout_sha256']
implementation = read(ROOT / 'reports/impl-verification-06/change-boundary.json')
service_hash_checks = {name.replace('\\', '/'): sha(ROOT / name) == digest
                       for name, digest in implementation['service_hashes'].items()}
assert all(service_hash_checks.values())

service_result = read(ROOT / 'reports/regression-03/result.json')
assert service_result['executed'] == service_result['passed'] == 61
assert not service_result['failures'] and not service_result['errors'] and service_result['skipped'] == 0
service_log = (ROOT / 'reports/regression-03/unittest.log').read_text(encoding='utf8')
assert 'Ran 61 tests' in service_log and service_log.rstrip().endswith('OK')
dev_summary = read(ROOT / 'reports/dev-06/summary.json')
assert dev_summary['status'] == 'completed' and dev_summary['old_baselines_exact_response_match']
dev_manifest = {row['path']: row['sha256'] for row in read(ROOT / 'reports/dev-06/run-input-manifest.json')['files']}
comparison_code = {name: digest for name, digest in hashes.items()
                   if name.startswith(('service/doc_service/', 'tests/'))
                   or name in {'metrics.py', 'run_comparison.py', 'evidence_validation.py', 'scope_validation.py'}}
assert all(dev_manifest[name] == digest for name, digest in comparison_code.items())

gate_hashes = read(ROOT / 'reports/spec-review-06/source-hashes.json')
gate_files = ['seal_inputs.py', 'run_comparison.py', 'run_search_tests.py', 'preflight_inputs.py', 'build_holdout.py']
assert all(hashes[name] == gate_hashes[name] for name in gate_files)
gate = read(ROOT / 'reports/spec-review-06/gate-results.json')
assert len(gate['cases']) == 11
assert all(row['manifest_created'] == row['expected_acceptance'] for row in gate['cases'])
assert all((row['failure'] is None) == row['expected_acceptance'] for row in gate['cases'])
assert gate['synthetic_fixtures_only'] and gate['live_manifest_writes'] == gate['holdout_reads'] == 0
assert read(ROOT / 'reports/spec-review-06/review.json')['passed']
selector = read(ROOT / 'reports/spec-review-06/selector-review.json')
assert selector['sha256'] == sha(ROOT / 'select_test_evidence.py')

spec = read(ROOT / 'reports/spec-review-07/probe-results.json')
assert len(spec['checks']) == 80 and all(row['passed'] for row in spec['checks'])
assert len(spec['numeric']) == 17 and all(row['passed'] for row in spec['numeric'])
assert all(row['passed'] for row in spec['dev'])
probes = read(OUT / 'probe-results.json')
assert probes['observation_checks'] == probes['observation_passed'] == 33
assert probes['dev_checks'] == probes['dev_passed'] == 3
focused = read(OUT / 'focused-tests/result.json')
assert focused['executed'] == focused['passed'] == 47 and focused['success']

for path in paths:
    destination = OUT / 'code-snapshot' / path.relative_to(ROOT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, destination)
assert all(sha(ROOT / name) == digest == sha(OUT / 'code-snapshot' / name) for name, digest in hashes.items())
write('source-hashes.json', hashes)
result = {
    'verified_at_utc': datetime.now(timezone.utc).isoformat(),
    'protected_files': len(hashes), 'source_equal_to_spec07': True, 'source_stable': True,
    'protected_symbols': symbol_checks, 'changed_service_files': sorted(service_changes),
    'old_tests_preserved_except_authorized_fixture_path': old_tests,
    'only_authorized_AB041_method_changed_in_existing_review_file': True,
    'fresh_focused_methods': 47, 'fresh_observation_checks': 33, 'fresh_dev_audits': 3,
    'saved_full_suite': {'path': full_folder.relative_to(ROOT).as_posix(), 'executed': 598, 'passed': 598,
                        'current_ids_exact_match': True, 'service_hashes_match': service_hash_checks,
                        'result_sha256': sha(full_folder / 'result.json'), 'stdout_sha256': sha(full_folder / 'stdout.txt'),
                        'rerun_by_this_reviewer': False},
    'saved_service_suite': {'path': 'reports/regression-03', 'executed': 61, 'passed': 61,
                           'result_sha256': sha(ROOT / 'reports/regression-03/result.json'),
                           'log_sha256': sha(ROOT / 'reports/regression-03/unittest.log'), 'rerun_by_this_reviewer': False},
    'saved_dev_comparison': {'path': 'reports/dev-06', 'completed': True, 'body_metadata_exact_previous_baselines': True,
                             'current_comparison_code_matches_manifest': True},
    'gate_evidence': {'path': 'reports/spec-review-06/gate-results.json', 'cases': 11, 'all_expected': True,
                      'gate_dependencies_byte_identical': gate_files, 'rerun_by_this_reviewer': False},
    'reused_spec_evidence': {'observations': 80, 'numeric': 17, 'all_passed': True, 'all_current_protected_hashes_equal': True},
    'supplementary_hashes': {name: sha(ROOT / name) for name in ('IMPLEMENTATION.md', 'select_test_evidence.py', 'verify_delivery.py')},
    'provenance_limit': 'The saved full-suite result has no embedded full source manifest; current IDs, saved log/result hashes, separate implementation service hashes and exact final protected source equality were checked. Changed recall paths were freshly executed.',
    'holdout_content_reads': 0, 'search_dispatch_calls': 0, 'live_seal_calls': 0,
}
write('artifact-verification.json', result)
print(json.dumps({'protected_files': 50, 'source_stable': True, 'full_ids_verified': 598,
                  'saved_service_verified': 61, 'gate_cases_verified': 11, 'fresh_focused': 47}))
