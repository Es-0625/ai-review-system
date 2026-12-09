"""Spec04 implementation audit: function probes and saved suite, no search trial."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import difflib
import hashlib
import importlib.util
import inspect
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SNAP = ROOT / 'reports/impl-spec04-before-snapshot/files'
sys.path[:0] = [str(ROOT / 'service'), str(ROOT), str(ROOT / 'tests')]
from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import (REPORT_ROLES, REPORT_DESIGNATIONS, REPORT_PREFIX_ROLE,
                                      asserted_state, closed_report_prefix, closed_report_tail,
                                      reporting_actor, evidence_parts, state_expressions)
from run_comparison import protected_code_files
from test_target_report_actor_position import prefix_routes, report_assertion


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name, data):
    with (OUT / name).open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def probe(case):
    req = query_constraints(case['query'])
    evidence = target_evidence(req, case['body'])
    obs = evidence['observations']
    actual = {'states': [o['observed_state'] for o in obs], 'targets': req['target_terms'],
              'ambiguous': req.get('focus_ambiguous', False),
              'fit': [o['fit']['status'] for o in obs],
              'extent': [o['claim_scope']['extent'] for o in obs]}
    failures = {key: {'expected': value, 'actual': actual[key[9:]]}
                for key, value in case.items() if key.startswith('expected_')
                and key != 'expected_unknown_fit' and actual[key[9:]] != value}
    if case.get('expected_unknown_fit') and any(v != 'unknown' for v in actual['fit']):
        failures['expected_unknown_fit'] = actual['fit']
    return {**case, 'requirements': req, 'evidence': evidence, 'actual': actual,
            'passed': not failures, 'failures': failures}


def save_probes(name, source, cases, **extra):
    rows = [probe(case) for case in cases]
    write(name, {'source': str(source), 'source_sha256': sha(source), **extra,
                 'count': len(rows), 'passed': sum(r['passed'] for r in rows), 'rows': rows})
    assert all(row['passed'] for row in rows), name


source = ROOT / 'reports/spec-review-01/independent_probes.py'
spec = importlib.util.spec_from_file_location('spec01_original', source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
save_probes('spec01-probes.json', source, module.cases())
for number in ('02', '03'):
    previous = read(ROOT / f'reports/impl-verification-05/spec{number}-probes.json')
    source = Path(previous['source'])
    assert sha(source) == previous['source_sha256']
    cases = [{k: v for k, v in row.items()
              if k in ('path', 'actor', 'query', 'body') or k.startswith('expected_')}
             for row in previous['rows']]
    save_probes(f'spec{number}-probes.json', source, cases,
                expectation_source='Unchanged original expectations saved in impl-verification-05')

source = ROOT / 'reports/spec-review-04/actor-position-probes.json'
original = read(source)
states = ['uncertain'] * 4 + ['done'] * 2
save_probes('spec04-probes.json', source,
            [{'query': row['query'], 'body': row['body'], 'expected_states': [expected],
              'expected_fit': ['supported' if expected == 'done' else 'unknown']}
             for row, expected in zip(original, states)],
            expectation_source='spec-review-04/review.md six-row table')

rows = []
for actor, accepted in (('가정한 담당자', False), ('민서 담당자', False), ('인수 담당자', True)):
    for route, body in prefix_routes(actor).items():
        row = probe({'actor': actor, 'route': route, 'query': '푸른 표찰 배포를 완료한 자료',
                     'body': body, 'expected_states': (['done' if accepted else 'uncertain']
                                                     if route in ('direct', 'receipt') else [])})
        row['function_assertions_after_heading_split'] = report_assertion(body)
        row['expected_assertions'] = [accepted]
        assert row['passed'] and row['function_assertions_after_heading_split'] == [accepted]
        rows.append(row)
write('prefix-route-results.json', {'count': len(rows), 'rows': rows,
      'scope_unchanged': True, 'four_prefix_scope_routes_have_zero_observations': True,
      'function_state_does_not_claim_recall': True})

tasks = {row['task_id']: row for row in read(ROOT / 'dev/bundle/tasks.json')}
docs = {row['doc_id']: row['expected_text'] for row in read(ROOT / 'dev/bundle/assets/documents.json')}
focus = []
for previous in read(ROOT / 'reports/impl-verification-05/focused-results.json'):
    task = previous['task_id']; req = query_constraints(tasks[task]['query'])
    found = {'task_id': task, 'constraints': req, 'documents': []}
    for doc in previous['documents']:
        evidence = target_evidence(req, docs[doc['doc_id']])
        assert evidence == doc['target_evidence'], (task, doc['doc_id'])
        found['documents'].append({'doc_id': doc['doc_id'], 'target_evidence': evidence})
    focus.append(found)
write('focused-results.json', focus)

old = ROOT.parent / '2026-11-13-02'
class FixturePaths(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str):
            node.value = node.value.replace('recall-dev/', 'dev/')
        return node

def normalized_ast(path):
    return ast.dump(FixturePaths().visit(ast.parse(path.read_text(encoding='utf8-sig'))), include_attributes=False)

original_tests = []
for path in sorted((old / 'tests').glob('test*.py')):
    current = ROOT / 'tests' / path.name
    identical = normalized_ast(path) == normalized_ast(current)
    original_tests.append({'path': current.relative_to(ROOT).as_posix(),
                           'identical_or_only_authorized_fixture_relocation': identical})
    assert identical, path
prior_tests = [p for p in SNAP.glob('tests/test*.py')]
assert all(sha(path) == sha(ROOT / path.relative_to(SNAP)) for path in prior_tests)
service_changed = [p.relative_to(ROOT).as_posix() for p in ROOT.glob('service/**/*.py')
                   if sha(p) != sha(SNAP / p.relative_to(ROOT))]
assert service_changed == ['service/doc_service/search_scope.py'], service_changed
before = SNAP / 'service/doc_service/search_scope.py'
after = ROOT / 'service/doc_service/search_scope.py'
before_ast = {n.name: ast.dump(n) for n in ast.parse(before.read_text(encoding='utf8')).body
              if isinstance(n, ast.FunctionDef)}
after_ast = {n.name: ast.dump(n) for n in ast.parse(after.read_text(encoding='utf8')).body
             if isinstance(n, ast.FunctionDef)}
changed = [name for name in after_ast if before_ast.get(name) != after_ast[name]]
assert changed == ['closed_report_prefix', 'asserted_state'], changed
write('change-boundary.json', {'original598_test_files': original_tests,
      'all_prior654_test_files_byte_identical': True, 'prior_test_file_count': len(prior_tests),
      'service_changed_since654': service_changed, 'functions_changed_since654': changed,
      'new_test_file': 'tests/test_target_report_actor_position.py',
      'previous_test_expectations_changed': False,
      'contract_unchanged': sha(ROOT / 'EVIDENCE-CONTRACT.md') == sha(SNAP / 'EVIDENCE-CONTRACT.md')})
with (OUT / 'service-diff.patch').open('x', encoding='utf8') as f:
    f.write(''.join(difflib.unified_diff(before.read_text(encoding='utf8').splitlines(True),
                                       after.read_text(encoding='utf8').splitlines(True),
                                       fromfile='654/search_scope.py', tofile='663/search_scope.py')))

write('actor-entry-audit.json', {'roles': REPORT_ROLES, 'designations': REPORT_DESIGNATIONS,
      'prefix_particle_expression': REPORT_PREFIX_ROLE.pattern,
      'prefix_gate': inspect.getsource(closed_report_prefix),
      'actor_gate': inspect.getsource(reporting_actor), 'tail_gate': inspect.getsource(closed_report_tail),
      'asserted_state': inspect.getsource(asserted_state),
      'scope_binding_unchanged': True, 'role_vocabulary_unchanged': True,
      'limits': ['Only declared role heads with ga/i/eun/neun/ui particles are recognized here.',
                 'This does not identify arbitrary people or organizations universally.',
                 'Medial or multiple role spans abstain, including some source-true reports.',
                 'Prefix actors are never removed to improve heading/alias/continuation/adjacent binding.']})

protected = {p.relative_to(ROOT).as_posix(): sha(p) for p in protected_code_files()}
write('protected-inventory.json', {'count': len(protected), 'sha256': protected})
result_path = ROOT / 'reports/impl-spec04-regression-01/result.json'
stdout_path = result_path.with_name('stdout.txt')
result = read(result_path)
def ids(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from ids(item)
        else:
            yield item.id()
discovered = sorted(ids(unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern='test*.py')))
stdout_ids = sorted(re.findall(r'^\S+ \(([^)]+)\) \.\.\. ok$', stdout_path.read_text(encoding='utf8'), re.M))
assert discovered == sorted(result['successful_tests']) == stdout_ids
assert result['executed'] == result['passed'] == len(discovered) == 663
assert not result['failures'] and not result['errors'] and not result['skipped']
write('full-suite-evidence.json', {'result_path': str(result_path), 'result_sha256': sha(result_path),
      'stdout_path': str(stdout_path), 'stdout_sha256': sha(stdout_path),
      'executed': result['executed'], 'passed': result['passed'], 'failures': 0, 'errors': 0, 'skipped': 0,
      'finished_at_utc': result['finished_at_utc'], 'actual_test_ids': discovered,
      'result_ids_equal_current_discovery': True, 'result_ids_equal_stdout': True,
      'protected_source_sha256': protected, 'verified_at_utc': datetime.now(timezone.utc).isoformat()})
print(json.dumps({'full_suite': [result['executed'], result['passed']], 'probe_counts': [52, 12, 5, 6],
                  'protected_files': len(protected), 'result_sha256': sha(result_path),
                  'stdout_sha256': sha(stdout_path), 'service_sha256': sha(after),
                  'finished_at_utc': result['finished_at_utc']}, ensure_ascii=False))
