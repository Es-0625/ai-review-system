"""Independent quality evidence; excludes all current holdout content."""
import ast
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / '2026-11-14-01'
sys.dont_write_bytecode = True


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_new(name, value):
    with (ROOT / 'reports' / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def inventory():
    tree = ast.parse((ROOT / 'run_comparison.py').read_text(encoding='utf8'))
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name in ('code_files', 'protected_code_files')]
    namespace = {'ROOT': ROOT}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(ROOT / 'run_comparison.py'), 'exec'), namespace)
    paths = namespace['protected_code_files']()
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def load_module(name, path, package=False):
    kwargs = {'submodule_search_locations': [str(path.parent)]} if package else {}
    spec = importlib.util.spec_from_file_location(name, path, **kwargs)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if __name__ == '__main__':
    started = datetime.now(timezone.utc).isoformat()
    source = inventory()
    write_new('code-quality-source-before.json', {'captured_at_utc': started, 'sha256': source})
    audit = load_module('quality_audit', ROOT / 'post_run_audit.py')
    spec_review = read(ROOT / 'reports/spec-review-01/review.json')
    facts = {
        'protected_source_count': len(source),
        'complete_inventory_unique': len(source) == 63,
        'auditor_inventory_parity': set(source) == audit.protected_paths(ROOT),
        'current_matches_spec_review': source == spec_review['reviewed_source_sha256'],
        'spec_review_passed': spec_review['passed'] is True and spec_review['known_blockers'] == [],
        'service_changed_paths': [name for name in source if name.startswith('service/')
                                  and digest(BASE / name) != source[name]],
        'semantic_evaluator_unchanged': all(digest(BASE / name) == source[name]
                                           for name in ('metrics.py', 'evidence_validation.py', 'scope_validation.py')),
        'stored_test_artifacts': {},
        'new_holdout_content_read': False,
        'actual_audit_executions': 0,
        'full_suite_reexecutions': 0,
        'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0,
    }
    baseline_ids = set()
    for run in ('baseline-01', 'full-tests-01'):
        value = read(ROOT / 'reports' / run / 'result.json')
        log = (ROOT / 'reports' / run / 'stdout.txt').read_text(encoding='utf8')
        logged = re.findall(r'^\w+ \(([^)]+)\) \.\.\. ok$', log, re.M)
        ids = value['successful_tests']
        facts['stored_test_artifacts'][run] = {
            'executed': value['executed'], 'passed': value['passed'],
            'successful_ids': len(ids), 'logged_ids': len(logged),
            'ids_equal_stdout': set(ids) == set(logged) and len(ids) == len(logged),
            'unique_ids': len(ids) == len(set(ids)),
            'no_failures_errors_skips': not any(value[k] for k in ('failures', 'errors', 'skipped')),
            'result_sha256': digest(ROOT / 'reports' / run / 'result.json'),
            'stdout_sha256': digest(ROOT / 'reports' / run / 'stdout.txt'),
        }
        if run == 'baseline-01':
            baseline_ids = set(ids)
        else:
            facts['baseline_ids_preserved'] = baseline_ids.issubset(ids)
            new_ids = set(ids) - baseline_ids
            facts['new_test_counts'] = {
                'audit': sum('test_audit_review_reference.' in item for item in new_ids),
                'service': sum('test_recall_report_' in item for item in new_ids),
                'total': len(new_ids),
            }
    for alias, root in (('quality_base', BASE), ('quality_current', ROOT)):
        load_module(alias, root / 'service/doc_service/__init__.py', package=True)
    import quality_base.search_intent as base_intent
    import quality_current.search_intent as current_intent
    probes = []
    for noun in ('상자', '선반', '원반', '전시실', '교실'):
        query = f'푸른 {noun} 배포를 완료한 자료'
        text = f'푸른 {noun}은 배포를 마쳤다고 보고했다.'
        row = {'kind': 'existing_same_target_factual_report', 'query': query, 'text': text}
        for label, module in (('base', base_intent), ('current', current_intent)):
            constraints = module.query_constraints(query)
            row[label] = {'constraints': constraints, 'evidence': module.target_evidence(constraints, text)}
        probes.append(row)
    facts['initial_probes'] = probes
    facts['source_unchanged'] = source == inventory()
    write_new('code-quality-initial-verification.json', facts)
    print(json.dumps({key: value for key, value in facts.items() if key != 'initial_probes'}, ensure_ascii=False, indent=2))
    print(json.dumps([{'text': row['text'], 'base': [x['state'] for x in row['base']['evidence']['observations']],
                      'current': [x['state'] for x in row['current']['evidence']['observations']]}
                     for row in probes], ensure_ascii=False, indent=2))
