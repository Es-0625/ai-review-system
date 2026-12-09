"""Read-only independent reconstruction of dev-01 from public request/response logs.

Never opens a holdout file and never dispatches a service request.
"""
import ast
from collections import Counter
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'reports/dev-01'
ARMS = ('body', 'metadata', 'improved')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) < 1e-12
    return a == b


requests = lines(RUN / 'requests.jsonl')
responses = lines(RUN / 'responses.jsonl')
paired = lines(RUN / 'paired-results.jsonl')
tasks = read(ROOT / 'dev/bundle/tasks.json')
summary = read(RUN / 'summary.json')
controls = read(RUN / 'controls.json')
usage = read(RUN / 'usage.json')
assert len(tasks) == len(paired) == 60
assert len(requests) == len(responses) == 396
assert [r['sequence'] for r in requests] == list(range(1, 397))
assert [r['sequence'] for r in responses] == list(range(1, 397))
raw = {}
for request, response in zip(requests, responses):
    assert (request['sequence'], request['arm'], request['request']['request_id']) == (
        response['sequence'], response['arm'], response['request_id'])
    raw[request['arm'], request['request']['request_id']] = response

independent = []
for task, record in zip(tasks, paired):
    assert all(record[key] == value for key, value in task.items())
    row = {**task}
    for arm in ARMS:
        source = raw[arm, 'query-' + task['task_id']]
        response = source['response']
        assert response == record[arm]['response']
        assert source['elapsed_ms'] == record[arm]['elapsed_ms']
        ok = response['ok'] is True
        results = response['data']['results'] if ok else []
        assert len(results) <= 20
        assert len({r['doc_id'] for r in results}) == len(results)
        assert all(r['doc_id'] in controls['candidate_sets'][task['actor']] and r['version'] == r['indexed_version'] == 1 for r in results)
        assert results == sorted(results, key=lambda r: (-r['score'], r['doc_id']))
        gold = set(task['accepted_document_ids'])
        ranks = [position + 1 for position, result in enumerate(results) if result['doc_id'] in gold]
        rank = min(ranks) if ranks else None
        is_positive = task['answerability'] == 'answerable'
        ties = [result['doc_id'] for result in results if result['score'] == results[0]['score']] if results else []
        derived = {'execution_ok': ok, 'rank': rank, 'hit1': (rank == 1) if is_positive else None,
                   'hit3': (rank is not None and rank <= 3) if is_positive else None,
                   'rr': (1.0 / rank) if rank else 0,
                   'result_count': len(results),
                   'correct_empty': (ok and not results) if not is_positive else None,
                   'false_positive': (ok and bool(results)) if not is_positive else None,
                   'top_tie_ids': ties, 'gold_in_top_tie': bool(gold.intersection(ties))}
        assert all(close(value, record[arm][key]) for key, value in derived.items())
        row[arm] = derived
    independent.append(row)


def independently_summarize(rows):
    positive = [r for r in rows if r['answerability'] == 'answerable']
    negative = [r for r in rows if r['answerability'] == 'unanswerable']
    out = {'answerable_total': len(positive), 'unanswerable_total': len(negative), 'arms': {}, 'pairs': {}}
    for arm in ARMS:
        values = {
            'hit1_correct': sum(r[arm]['rank'] == 1 for r in positive),
            'hit3_correct': sum(r[arm]['rank'] is not None and r[arm]['rank'] <= 3 for r in positive),
            'mrr': sum(1.0 / r[arm]['rank'] if r[arm]['rank'] else 0 for r in positive) / len(positive) if positive else None,
            'gold_retrieved': sum(r[arm]['rank'] is not None for r in positive),
            'correct_empty': sum(r[arm]['correct_empty'] for r in negative),
            'false_positive': sum(r[arm]['false_positive'] for r in negative),
            'execution_failures': sum(not r[arm]['execution_ok'] for r in rows),
            'top_tie_count': sum(len(r[arm]['top_tie_ids']) > 1 for r in positive),
            'gold_in_top_tie': sum(r[arm]['gold_in_top_tie'] for r in positive),
        }
        values['hit1_rate'] = values['hit1_correct'] / len(positive) if positive else None
        values['hit3_rate'] = values['hit3_correct'] / len(positive) if positive else None
        out['arms'][arm] = values
    for first, last in (('body', 'metadata'), ('body', 'improved'), ('metadata', 'improved')):
        gained = [r['task_id'] for r in positive if r[first]['rank'] != 1 and r[last]['rank'] == 1]
        lost = [r['task_id'] for r in positive if r[first]['rank'] == 1 and r[last]['rank'] != 1]
        out['pairs'][first + '_to_' + last] = {
            'gained_ids': gained, 'lost_ids': lost, 'gained': len(gained), 'lost': len(lost),
            'unchanged': len(positive) - len(gained) - len(lost),
            'delta_percentage_points': 100 * (len(gained) - len(lost)) / len(positive) if positive else None,
            'rank_improved': [r['task_id'] for r in positive if r[last]['rr'] > r[first]['rr']],
            'rank_worsened': [r['task_id'] for r in positive if r[last]['rr'] < r[first]['rr']],
        }
    return out


def verify(actual, expected):
    assert actual['answerable_total'] == expected['answerable_total']
    assert actual['unanswerable_total'] == expected['unanswerable_total']
    for arm in ARMS:
        assert all(close(value, expected['arms'][arm][key]) for key, value in actual['arms'][arm].items())
    for pair, values in actual['pairs'].items():
        assert all(close(value, expected['pairs'][pair][key]) for key, value in values.items())


derived_summary = independently_summarize(independent)
verify(derived_summary, summary)
for kind in {task['kind'] for task in tasks}:
    verify(independently_summarize([r for r in independent if r['kind'] == kind]), summary['by_kind'][kind])
for actor in controls['candidate_sets']:
    verify(independently_summarize([r for r in independent if r['actor'] == actor]), summary['by_actor'][actor])
for arm in ARMS:
    latencies = sorted(raw[arm, 'query-' + task['task_id']]['elapsed_ms'] for task in tasks)
    assert summary['latency'][arm]['p95_ms'] == latencies[math.ceil(.95 * len(tasks)) - 1]

orders = Counter()
positions = {arm: Counter() for arm in ARMS}
for task, pair in zip(tasks, paired):
    rows = [r for r in requests if r['request']['request_id'] == 'query-' + task['task_id']]
    arms = tuple(r['arm'] for r in rows)
    assert list(arms) == pair['order']
    assert {r['request']['op'] for r in rows} == {'search'}
    assert all(r['request'] == rows[0]['request'] for r in rows)
    assert rows[0]['request']['args'] == {'query': task['query'], 'limit': 20}
    orders[arms] += 1
    for position, arm in enumerate(arms, 1):
        positions[arm][position] += 1
assert orders == Counter({order: 10 for order in permutations(ARMS)})
assert all(position == Counter({1: 20, 2: 20, 3: 20}) for position in positions.values())

before = {arm: read(RUN / (arm + '-before.json')) for arm in ARMS}
for arm in ARMS:
    assert before[arm] == read(RUN / (arm + '-after.json'))
    docs = before[arm]['documents']
    assert len(docs) == len({d['doc_id'] for d in docs}) == 36
    assert all(d['state'] == 'ready' and d['version'] == 1 for d in docs)
    for owner, ids in controls['candidate_sets'].items():
        assert len(ids) == len(set(ids)) == 12
        assert set(ids) == {d['doc_id'] for d in docs if d['owner_id'] == owner}
    assert {(d['owner_id'], d['doc_id'], d['version']) for d in docs} == {
        (i['owner_id'], i['doc_id'], i['version']) for i in before[arm]['index']}
assert before['body']['documents'] == before['metadata']['documents'] == before['improved']['documents']
assert before['metadata']['index'] == before['improved']['index']
assert len({before[arm]['clock'] for arm in ARMS}) == 1
assert usage['body'] == usage['metadata'] == usage['improved']
assert all(v['monthly_documents'] == 12 and v['monthly_queries'] == 20 for v in usage['body'].values())

previous = {r['task_id']: r for r in lines(ROOT.parent / '2026-11-11-07/reports/run-01/paired-results.jsonl')}
assert all(raw[arm, 'query-' + task['task_id']]['response'] == previous[task['task_id']][arm]['response']
           for task in tasks for arm in ('body', 'metadata'))

manifest = read(RUN / 'run-input-manifest.json')
assert sha(RUN / 'run-input-manifest.json') == summary['run_input_manifest_sha256']
for row in manifest['files']:
    relative = Path(row['path'])
    assert relative.parts[0] in ('dev', 'service', 'tests') or str(relative) in ('metrics.py', 'run_comparison.py')
    target = ROOT / relative if relative.parts[0] == 'dev' else RUN / 'code-snapshot' / relative
    assert sha(target) == row['sha256']
    assert target.stat().st_size == row['bytes']

# Probe only the exact old manifest checker function, with our own two temporary
# files. No production manifests or evaluation inputs are opened.
old_source = RUN / 'code-snapshot/run_comparison.py'
parsed = ast.parse(old_source.read_text(encoding='utf-8'))
checker = next(node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == 'check_manifest')
with tempfile.TemporaryDirectory(prefix='p1r-review-manifest-') as temp:
    scratch = Path(temp)
    (scratch / 'a.py').write_text('a = 1\n', encoding='utf-8')
    (scratch / 'b.py').write_text('b = 2\n', encoding='utf-8')
    one_file_manifest = scratch / 'manifest.json'
    one_file_manifest.write_text(json.dumps({'files': [{'path': 'a.py', 'sha256': sha(scratch / 'a.py')}]}), encoding='utf-8')
    namespace = {'ROOT': scratch, 'read': read, 'sha': sha}
    exec(compile(ast.Module(body=[checker], type_ignores=[]), str(old_source), 'exec'), namespace)
    accepted = namespace['check_manifest'](one_file_manifest)
    assert len(accepted['files']) == 1
    old_checker_accepted_unlisted_file = True

# Metrics remain a small pure function; explicitly check the failure denominator.
sys.path.insert(0, str(ROOT))
import metrics
synthetic = []
for ident, golds, response in (
    ('one', ['b', 'c'], {'ok': True, 'data': {'results': [{'doc_id': 'a', 'score': 2}, {'doc_id': 'c', 'score': 1}]}}),
    ('two', ['b'], {'ok': False, 'data': None}),
    ('three', [], {'ok': False, 'data': None}),
):
    task = {'task_id': ident, 'accepted_document_ids': golds, 'answerability': 'answerable' if golds else 'unanswerable'}
    synthetic.append({**task, **{arm: metrics.evaluate(task, response) for arm in ARMS}})
synthetic_summary = metrics.summarize(synthetic)
assert all(v['mrr'] == .25 and v['hit3_rate'] == .5 and v['correct_empty'] == 0 and v['execution_failures'] == 2
           for v in synthetic_summary['arms'].values())

output = {
    'status': 'independent_read_only_audit_passed',
    'dev_run': 'dev-01', 'queries': 60, 'public_requests': 396,
    'recomputed_summary': derived_summary,
    'by_kind_actor_and_p95_match': True,
    'order_counts': {'>'.join(order): count for order, count in orders.items()},
    'position_counts': {arm: dict(counts) for arm, counts in positions.items()},
    'same_documents_clock_ready_v1_candidates_and_usage': True,
    'old_baseline_exact_response_matches': 120,
    'all_snapshot_and_development_input_hashes_match': True,
    'initial_manifest_checker_accepts_unlisted_file': old_checker_accepted_unlisted_file,
    'failure_denominator_probe': synthetic_summary,
    'reviewed_snapshot_source_sha256': {'run_comparison.py': sha(old_source), 'metrics.py': sha(RUN / 'code-snapshot/metrics.py')},
}
with (ROOT / 'reports/search-comparison-review-probe-01.json').open('x', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps(output, ensure_ascii=False, indent=2))
