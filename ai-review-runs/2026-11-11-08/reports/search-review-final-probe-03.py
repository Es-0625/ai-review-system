"""Final independent verification; no holdout reads and no comparison rerun."""
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_comparison as runner
from metrics import ARMS, evaluate


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in runner.protected_code_files()}
buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    runpy.run_path(str(ROOT / 'reports/search-review-probe-01.py'), run_name='__main__')
original_cases = json.loads(buffer.getvalue())
from doc_service.search_intent import explain

extra_inputs = json.loads((ROOT / 'reports/search-review-recheck-02.json').read_text(encoding='utf-8'))['additional_probes']
extra = {}
for name, item in extra_inputs.items():
    result = explain(item['query'], {'text': item['text'], 'metadata': {'title': item['text'].splitlines()[0], 'category': '업무', 'tags': []}})
    extra[name] = {'score': result['score'], 'state': result['state']['status'], 'time': result['time']['status']}
for name in ('approval_future_heading', 'approval_contradicted_body', 'payment_future_heading', 'payment_future_body', 'same_clause_other_action', 'regex_name_boundary'):
    assert original_cases['semantic'][name]['state']['status'] != 'supported', name
assert original_cases['semantic']['partial_all']['state']['status'] == 'contradicted'
assert original_cases['semantic']['nonnegative_completion']['state']['status'] == 'supported'
for name in ('question_done', 'question_pending'):
    assert original_cases['semantic'][name]['constraints']['state'] is None
for name in ('foreign_event_date', 'future_event_date', 'year_not_matched'):
    assert original_cases['semantic'][name]['time']['status'] == 'contradicted', name
assert original_cases['semantic']['same_event_date']['time']['status'] == 'supported'
assert all(item['restore']['ok'] for item in original_cases['service'].values())
assert original_cases['body_duplicate_role_window'][0]['score'] == original_cases['body_duplicate_role_window'][1]['score']
assert len(set(original_cases['duplicate_same_evidence_scores'])) == len(set(original_cases['normalization_scores'])) == 1
for name in ('approval_mixed', 'approval_topic_is_not_assertion', 'completion_percentage', 'completion_target'):
    assert extra[name]['state'] != 'supported', name
assert extra['cross_year_binding']['time'] == 'contradicted'
assert extra['matching_year_binding']['time'] == 'supported'

guard_results = {}
with tempfile.TemporaryDirectory(prefix='p1r-final-manifest-') as temp:
    scratch = Path(temp)
    files = [scratch / 'first.py', scratch / 'second.py']
    for index, file in enumerate(files):
        file.write_text(str(index), encoding='utf-8')
    rows = [{'path': file.name, 'sha256': sha(file)} for file in files]
    for case, entries in [('omitted', rows[:1]), ('complete', rows), ('duplicate', rows + rows[:1])]:
        manifest = scratch / (case + '.json')
        manifest.write_text(json.dumps({'files': entries}), encoding='utf-8')
        with patch.object(runner, 'ROOT', scratch):
            try:
                runner.check_manifest(manifest, files)
            except AssertionError:
                guard_results[case] = False
            else:
                guard_results[case] = True
assert guard_results == {'omitted': False, 'complete': True, 'duplicate': False}

# Execute all actual post-query AST statements through return summary, including
# usage collection, equality guards, metrics, manifest hashes and writing files.
# Only service state is replaced with tiny fixtures; Trial.execute is not called.
source = ROOT / 'run_comparison.py'
tree = ast.parse(source.read_text(encoding='utf-8'))
trial = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Trial')
execute = next(node for node in trial.body if isinstance(node, ast.FunctionDef) and node.name == 'execute')
start = next(index for index, node in enumerate(execute.body) if isinstance(node, ast.For) and isinstance(node.target, ast.Tuple)
             and [name.id for name in node.target.elts] == ['arm', 'svc'])
tail = ast.FunctionDef(name='review_post_query_tail', args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]),
                       body=execute.body[start:], decorator_list=[], type_params=[])
compiled_tail = compile(ast.fix_missing_locations(ast.Module(body=[tail], type_ignores=[])), str(source), 'exec')
with tempfile.TemporaryDirectory(prefix='p1r-final-failure-summary-') as temp:
    scratch = Path(temp)
    records = []
    for index, owner in enumerate(('P01', 'P02', 'P03')):
        task = {'task_id': 'review-' + owner, 'actor': owner, 'kind': 'review_probe', 'answerability': 'answerable', 'accepted_document_ids': ['answer']}
        record = dict(task)
        for arm in ARMS:
            response = {'ok': False, 'data': None} if arm == 'body' and index == 0 else {'ok': True, 'data': {'results': [{'doc_id': 'answer', 'score': 1}]}}
            record[arm] = {**evaluate(task, response), 'response': response, 'elapsed_ms': 1.0}
        records.append(record)
    stable = {'unchanged': True}
    services = {arm: SimpleNamespace(repo=SimpleNamespace(inspect=lambda: stable,
                usage=lambda owner, arm=arm: {'monthly_documents': 12, 'monthly_queries': sum(r['actor'] == owner and r[arm]['execution_ok'] for r in records)}))
                for arm in ARMS}
    runner.write(scratch / 'run-input-manifest.json', {'review_probe': True})
    namespace = {**runner.__dict__, 'self': SimpleNamespace(services=services, output=scratch, records=records, dataset='dev', sequence=9),
                 'before': {arm: stable for arm in ARMS}, 'usage': {}, 'candidates': {owner: [] for owner in ('P01', 'P02', 'P03')},
                 'tasks': records, 'docs': [None] * 36, 'manifest': [{'path': 'metrics.py', 'sha256': sha(ROOT / 'metrics.py')}]}
    exec(compiled_tail, namespace)
    result = namespace['review_post_query_tail']()
    saved = json.loads((scratch / 'summary.json').read_text(encoding='utf-8'))
    usage_validation = json.loads((scratch / 'usage-validation.json').read_text(encoding='utf-8'))
    assert result == saved and saved['status'] == 'failed_responses'
    assert saved['answerable_total'] == 3 and saved['arms']['body']['execution_failures'] == 1
    assert saved['arms']['body']['mrr'] == 2 / 3 and saved['arms']['metadata']['mrr'] == 1
    assert usage_validation['same_observed_usage'] is False
    assert usage_validation['expected_queries']['body']['P01'] == 0
    assert usage_validation['expected_queries']['metadata']['P01'] == 1
    cli_status = next(node for node in tree.body[-1].body if isinstance(node, ast.If) and isinstance(node.test, ast.Compare))
    # Use the final exact exit-code branch (other comparisons are within try).
    try:
        exec(compile(ast.Module(body=[cli_status], type_ignores=[]), str(source), 'exec'), {'report': saved})
    except SystemExit as exc:
        assert exc.code == 2
        exit_code = exc.code
    else:
        raise AssertionError('Failure report did not cause exit code 2')
    failure_path = {'summary_written': True, 'status': saved['status'], 'answerable_total': saved['answerable_total'],
                    'body_failures': saved['arms']['body']['execution_failures'], 'body_mrr': saved['arms']['body']['mrr'],
                    'usage_validation': usage_validation, 'cli_exit_code': exit_code}

test = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                      cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=60)
test_output = test.stdout + test.stderr
with (ROOT / 'reports/search-review-tests-03.txt').open('x', encoding='utf-8') as file:
    file.write(test_output)
assert test.returncode == 0, test_output
count = int(re.search(r'Ran (\d+) tests', test_output).group(1))
assert hashes == {p.relative_to(ROOT).as_posix(): sha(p) for p in runner.protected_code_files()}, 'Code changed during final review'
output = {'status': 'reviewed_fixes_and_guards_passed', 'source_sha256': hashes,
          'initial_cases_and_restore_passed': True, 'additional_cases': extra, 'manifest_acceptance': guard_results,
          'actual_post_query_tail_failure_case': failure_path, 'test_count': count, 'test_exit_code': test.returncode,
          'no_holdout_reads': True, 'no_comparison_rerun': True}
with (ROOT / 'reports/search-review-final-probe-03.json').open('x', encoding='utf-8') as file:
    json.dump(output, file, ensure_ascii=False, indent=2)
    file.write('\n')
print(json.dumps(output, ensure_ascii=False, indent=2))
