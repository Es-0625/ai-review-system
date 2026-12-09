"""Read-only source/evidence checks; never loads the new evaluation inputs."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-14-03'
OUTPUT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


checks = []


def check(name, passed, detail):
    checks.append({'name': name, 'passed': bool(passed), 'detail': detail})


# Execute only the two file-list definitions, without importing the trial runner.
tree = ast.parse((ROOT / 'run_comparison.py').read_text(encoding='utf-8'))
nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
         and node.name in ('code_files', 'protected_code_files')]
namespace = {'ROOT': ROOT}
exec(compile(ast.Module(body=nodes, type_ignores=[]), 'run_comparison file-list definitions', 'exec'), namespace)
protected = namespace['protected_code_files']()
code_files = namespace['code_files']()
source = {path.relative_to(ROOT).as_posix(): sha(path) for path in protected}
before = read(ROOT / 'reports/candidate-02-before.json')
after = read(ROOT / 'reports/candidate-02-after.json')
spec = read(ROOT / 'reports/spec-review-02/review.json')
check('protected_files_exact_coverage', len(protected) == len(source) == 72, len(source))
check('candidate_and_spec_source_maps_match_current',
      source == before['source_sha256'] == after['source_sha256'] == spec['reviewed_source_sha256'],
      {'files': len(source), 'spec_passed': spec['passed'], 'known_blockers': spec['known_blockers']})
check('candidate_full_test_evidence_hashes',
      sha(ROOT / 'reports/candidate-02-before.json') == after['before_sha256']
      and sha(ROOT / 'reports/full-tests-02/result.json') == after['result_sha256']
      and sha(ROOT / 'reports/full-tests-02/stdout.txt') == after['stdout_sha256'],
      {'source_unchanged': after['source_unchanged'], 'test_success': after['test_success']})

manifest = read(ROOT / 'reports/dev-02/run-input-manifest.json')
manifest_map = {row['path']: row['sha256'] for row in manifest['files']}
snapshot_mismatches = []
for path in code_files:
    relative = path.relative_to(ROOT).as_posix()
    snapshot = ROOT / 'reports/dev-02/code-snapshot' / relative
    if manifest_map.get(relative) != sha(path) or not snapshot.is_file() or sha(snapshot) != sha(path):
        snapshot_mismatches.append(relative)
check('development_snapshot_and_manifest_match_current_code', not snapshot_mismatches,
      {'code_files': len(code_files), 'mismatches': snapshot_mismatches})

owned_path = ROOT / 'reports/approval-green-03/source-hashes.json'
owned = read(owned_path)['files']
owned_mismatches = [relative for relative, digest in owned.items() if sha(ROOT / relative) != digest]
check('owned_source_manifest_matches_current_including_helper', not owned_mismatches,
      {'manifest_sha256': sha(owned_path), 'files': owned, 'mismatches': owned_mismatches})
helper = 'approval_query_diagnostics.py'
check('helper_scope_is_explicitly_separate', helper not in source and helper not in manifest_map,
      {'helper_sha256': sha(ROOT / helper), 'in_protected_map': helper in source,
       'in_trial_manifest': helper in manifest_map,
       'in_trial_snapshot': (ROOT / 'reports/dev-02/code-snapshot' / helper).exists()})
helper_tree = ast.parse((ROOT / helper).read_text(encoding='utf-8'))
imports = sorted({alias.name for node in ast.walk(helper_tree) if isinstance(node, ast.Import)
                  for alias in node.names} | {node.module for node in ast.walk(helper_tree)
                                              if isinstance(node, ast.ImportFrom)})
check('helper_has_only_standard_library_imports',
      imports == ['argparse', 'collections', 'datetime', 'hashlib', 'json', 'pathlib'], imports)

service_changes = []
for current in sorted((ROOT / 'service/doc_service').glob('*.py')):
    previous = OLD / current.relative_to(ROOT)
    if not previous.exists() or current.read_bytes() != previous.read_bytes():
        service_changes.append(current.relative_to(ROOT).as_posix())
check('service_change_scope_is_two_question_files',
      service_changes == ['service/doc_service/approval_query.py', 'service/doc_service/search_scope.py'],
      service_changes)
parsed = [ast.parse((folder / 'service/doc_service/search_scope.py').read_text(encoding='utf-8'))
          for folder in (OLD, ROOT)]
functions = [{node.name: ast.dump(node, include_attributes=False) for node in tree.body
              if isinstance(node, ast.FunctionDef)} for tree in parsed]
changed_functions = sorted(name for name in functions[0] if functions[0][name] != functions[1].get(name))
check('only_question_state_and_query_scope_functions_changed',
      changed_functions == ['query_scope', 'question_state'], changed_functions)
stable_paths = ['service/doc_service/search.py', 'service/doc_service/search_intent.py',
                'service/doc_service/report_grammar.py', 'service/doc_service/completion_scope.py',
                'metrics.py', 'evidence_validation.py', 'scope_validation.py']
stable = {relative: sha(ROOT / relative) == sha(OLD / relative) for relative in stable_paths}
check('scores_source_parser_and_official_semantics_preserved', all(stable.values()), stable)

# Apply only the reviewed exact fixture migrations, then compare all original bytes.
migration_tree = ast.parse((ROOT / 'verify_change_boundaries.py').read_text(encoding='utf-8'))
fixture_edits = next(ast.literal_eval(node.value) for node in migration_tree.body
                     if isinstance(node, ast.Assign)
                     and any(isinstance(target, ast.Name) and target.id == 'FIXTURE_EDITS'
                             for target in node.targets))
test_files = []
for previous in sorted((OLD / 'tests').glob('*.py')):
    expected = previous.read_bytes()
    counts_ok = True
    for old_bytes, new_bytes, count in fixture_edits.get(previous.name, ()):
        counts_ok = counts_ok and expected.count(old_bytes) == count
        expected = expected.replace(old_bytes, new_bytes)
    current = ROOT / 'tests' / previous.name
    test_files.append({'path': current.relative_to(ROOT).as_posix(),
                       'preserved': counts_ok and current.read_bytes() == expected,
                       'previous_sha256': sha(previous), 'current_sha256': sha(current)})
check('original_test_bytes_preserved_after_declared_fixture_migrations',
      len(test_files) == 34 and all(item['preserved'] for item in test_files), test_files)

results = {}
for folder, expected_count in [('baseline-02', 765), ('full-tests-02', 793),
                               ('regression-02', 61), ('approval-green-03', 28)]:
    path = ROOT / 'reports' / folder / 'result.json'
    result = read(path)
    identifiers = result['successful_tests']
    okay = (result['executed'] == result['passed'] == len(identifiers) == len(set(identifiers)) == expected_count
            and result['errors'] == result['failures'] == []
            and result['skipped'] in (0, [])
            and (result.get('success') is True or result.get('exit_code') == 0))
    logfile = ROOT / 'reports' / folder / ('unittest.log' if folder == 'regression-02' else 'stdout.txt')
    log = logfile.read_text(encoding='utf-8')
    check('stored_result_and_log_' + folder, okay and bool(re.search(r'Ran ' + str(expected_count) + r' tests? in ', log))
          and bool(re.search(r'^OK\s*$', log, re.M)),
          {'executed': result['executed'], 'passed': result['passed'], 'result_sha256': sha(path),
           'log_sha256': sha(logfile), 'fresh_test_execution': False})
    results[folder] = result
old_seal = read(OLD / 'code-manifest.json')
old_results = read(OLD / old_seal['new_tests_run'] / 'result.json')
baseline_ids = set(results['baseline-02']['successful_tests'])
full_ids = set(results['full-tests-02']['successful_tests'])
new_ids = set(results['approval-green-03']['successful_tests'])
check('original_765_identifiers_and_28_additions_exact',
      set(old_results['successful_tests']) == baseline_ids
      and full_ids == baseline_ids | new_ids and not baseline_ids & new_ids,
      {'original': len(baseline_ids), 'new': len(new_ids), 'final': len(full_ids),
       'helper_tests_in_final': sorted(name for name in full_ids if name.startswith('test_approval_query_diagnostics.'))})

report = {'verified_at_utc': datetime.now(timezone.utc).isoformat(),
          'passed': all(item['passed'] for item in checks), 'checks': checks,
          'reviewed_source_sha256': source, 'owned_source_sha256': owned,
          'full_tests_rerun': False, 'new_holdout_or_source_staging_content_read': False}
with (OUTPUT / 'verification-evidence.json').open('x', encoding='utf-8') as stream:
    json.dump(report, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'passed': report['passed'], 'checks': len(checks),
                  'failed_checks': [item['name'] for item in checks if not item['passed']],
                  'protected_files': len(source), 'helper_sha256': sha(ROOT / helper)}, ensure_ascii=False))
raise SystemExit(not report['passed'])
