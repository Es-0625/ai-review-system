"""Verify copied-run evidence and immutable review inputs without search calls."""
from pathlib import Path
import ast
import hashlib
import json
import re
import sys
import unittest

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
OLD = ROOT.parent / '2026-11-13-02'
sys.path[:0] = [str(ROOT), str(ROOT / 'service')]
from run_comparison import protected_code_files
from doc_service.search_intent import query_constraints, target_evidence


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(name, value):
    with (OUT / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def flattened(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flattened(item)
        else:
            yield item.id()


def main():
    full_path = ROOT / 'reports/impl-target-report-regression-02'
    full = read(full_path / 'result.json')
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
    ids = list(flattened(suite))
    stdout = (full_path / 'stdout.txt').read_text(encoding='utf8')
    stdout_ids = re.findall(r'^\w+ \(([^\n]+)\) \.\.\. ok$', stdout, re.M)
    source_claim = read(ROOT / 'reports/impl-verification-01/change-boundary.json')
    claim_rows = source_claim['service'] + [
        {'path': row['path'].replace('\\', '/'), 'new_sha256': row['sha256']}
        for row in source_claim['new_tests']]
    claim_hashes = {row['path']: row['new_sha256'] for row in claim_rows}
    source_matches = {name: sha(ROOT / name) == digest for name, digest in claim_hashes.items()}
    full_check = {
        'rerun_by_reviewer': False,
        'source_directory': str(full_path),
        'result_path': str(full_path / 'result.json'),
        'result_sha256': sha(full_path / 'result.json'),
        'stdout_path': str(full_path / 'stdout.txt'),
        'stdout_sha256': sha(full_path / 'stdout.txt'),
        'actual_report': {key: full[key] for key in ('executed', 'passed', 'success', 'pattern', 'finished_at_utc')},
        'failures': len(full['failures']), 'errors': len(full['errors']), 'skipped': len(full['skipped']),
        'discovered_test_ids': ids,
        'discovered_count': len(ids),
        'result_ids_unique': len(set(full['successful_tests'])) == len(full['successful_tests']),
        'stdout_test_count': len(stdout_ids),
        'result_ids_match_discovery': set(ids) == set(full['successful_tests']),
        'stdout_ids_match_result': set(stdout_ids) == set(full['successful_tests']),
        'matching_service_and_added_test_hashes': source_matches,
        'hash_claim_source': str(ROOT / 'reports/impl-verification-01/change-boundary.json'),
        'hash_claim_source_sha256': sha(ROOT / 'reports/impl-verification-01/change-boundary.json'),
        'note': 'The existing actual run was inspected, not rerun or copied as new execution. Current hashes match its implementer source inventory; the result itself has no embedded source manifest.',
    }
    write('full-suite-evidence.json', full_check)

    boundary = []
    for old in sorted((OLD / 'tests').glob('*.py')):
        current = ROOT / 'tests' / old.name
        old_text, new_text = old.read_text(encoding='utf8'), current.read_text(encoding='utf8')
        old_tree, new_tree = ast.parse(old_text), ast.parse(new_text)
        if old.name in ('test_evidence_recall.py', 'test_evidence_recall_review.py'):
            for node in ast.walk(old_tree):
                if isinstance(node, ast.Constant) and node.value == 'dev':
                    node.value = 'recall-dev'
        normalized_ast_matches = ast.dump(old_tree) == ast.dump(new_tree)
        boundary.append({'path': f'tests/{old.name}', 'byte_identical': sha(old) == sha(current),
                         'only_dev_to_recall_dev_ast_change': normalized_ast_matches,
                         'old_sha256': sha(old), 'new_sha256': sha(current)})
    unchanged_paths = ['service/doc_service/completion_scope.py', 'service/doc_service/search.py',
                       'service/doc_service/search_intent.py', 'service/doc_service/evidence_links.py',
                       'metrics.py', 'evidence_validation.py', 'scope_validation.py']
    write('boundary-audit.json', {
        'existing_test_files': boundary,
        'production_py_changed': [p.relative_to(ROOT).as_posix()
            for p in sorted((ROOT / 'service').rglob('*.py'))
            if sha(p) != sha(OLD / p.relative_to(ROOT))],
        'protected_unchanged': {path: sha(ROOT / path) == sha(OLD / path) for path in unchanged_paths},
    })

    tasks = {row['task_id']: row for row in read(ROOT / 'dev/bundle/tasks.json')}
    docs = {row['doc_id']: row for row in read(ROOT / 'dev/bundle/assets/documents.json')}
    actual = []
    for task_id, doc_id in [('AD004', 'AC006'), ('AD040', 'AC024'), ('AD043', 'AC021'),
                            ('AD054', 'AC030'), ('AD066', 'AC036'), ('AD037', 'AC020'),
                            ('AD037', 'AC023'), ('AD037', 'AC024')]:
        query = tasks[task_id]['query']
        requirements = query_constraints(query)
        actual.append({'task_id': task_id, 'doc_id': doc_id, 'query': query,
                       'requirements': requirements,
                       'evidence': target_evidence(requirements, docs[doc_id]['expected_text'])})
    write('actual-development-functions.json', actual)

    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in protected_code_files()}
    before = read(OUT / 'source-before.json')
    write('source-after.json', snapshot)
    write('source-stability.json', {'same_inventory': set(snapshot) == set(before),
          'changed': [name for name in snapshot if before.get(name) != snapshot[name]],
          'file_count': len(snapshot)})
    print(json.dumps({'existing_full_run': full_check['actual_report'],
                      'full_run_ids_match': full_check['result_ids_match_discovery'] and full_check['stdout_ids_match_result'],
                      'claim_hashes_match': all(source_matches.values()),
                      'review_source_changed': [name for name in snapshot if before.get(name) != snapshot[name]],
                      'inventory_count': len(snapshot)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
