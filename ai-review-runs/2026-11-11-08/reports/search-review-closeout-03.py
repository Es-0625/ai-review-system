"""Close out review against final development artifacts, without a new trial."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'reports/dev-03'
ARMS = ('body', 'metadata', 'improved')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


probe = read(ROOT / 'reports/search-review-final-probe-03.json')
assert probe['status'] == 'reviewed_fixes_and_guards_passed' and probe['test_count'] == 40 and probe['test_exit_code'] == 0
assert probe['actual_post_query_tail_failure_case']['summary_written']
assert probe['actual_post_query_tail_failure_case']['status'] == 'failed_responses'
assert probe['actual_post_query_tail_failure_case']['cli_exit_code'] == 2
for name, digest in probe['source_sha256'].items():
    assert sha(ROOT / name) == digest, name

summary = read(RUN / 'summary.json')
assert summary['status'] == 'completed' and summary['dataset'] == 'dev'
manifest = read(RUN / 'run-input-manifest.json')
assert sha(RUN / 'run-input-manifest.json') == summary['run_input_manifest_sha256']
for row in manifest['files']:
    relative = Path(row['path'])
    assert relative.parts[0] in ('service', 'tests', 'dev') or str(relative) in ('metrics.py', 'run_comparison.py')
    assert sha(ROOT / relative) == row['sha256']
    assert (ROOT / relative).stat().st_size == row['bytes']
    if relative.parts[0] != 'dev':
        assert sha(RUN / 'code-snapshot' / relative) == row['sha256'] == probe['source_sha256'][relative.as_posix()]

tasks = read(ROOT / 'dev/bundle/tasks.json')
requests = lines(RUN / 'requests.jsonl')
responses = lines(RUN / 'responses.jsonl')
paired = lines(RUN / 'paired-results.jsonl')
assert len(tasks) == len(paired) == 60 and len(requests) == len(responses) == 396
assert [r['sequence'] for r in requests] == [r['sequence'] for r in responses] == list(range(1, 397))
raw = {}
for request, response in zip(requests, responses):
    assert (request['arm'], request['request']['request_id']) == (response['arm'], response['request_id'])
    raw[request['arm'], request['request']['request_id']] = response['response']
positive = [task for task in tasks if task['answerability'] == 'answerable']
negative = [task for task in tasks if task['answerability'] == 'unanswerable']
assert len(positive) == summary['answerable_total'] == 48
assert len(negative) == summary['unanswerable_total'] == 12
metrics = {}
for arm in ARMS:
    ranks = []
    for task in positive:
        response = raw[arm, 'query-' + task['task_id']]
        result = response['data']['results'] if response['ok'] else []
        matches = [index + 1 for index, row in enumerate(result) if row['doc_id'] in task['accepted_document_ids']]
        ranks.append(min(matches) if matches else None)
    values = {'hit1_correct': sum(rank == 1 for rank in ranks),
              'hit3_correct': sum(rank is not None and rank <= 3 for rank in ranks),
              'mrr': sum(1 / rank if rank else 0 for rank in ranks) / len(positive),
              'gold_retrieved': sum(rank is not None for rank in ranks),
              'correct_empty': sum(response['ok'] and not response['data']['results'] for task in negative
                                   for response in [raw[arm, 'query-' + task['task_id']]]),
              'false_positive': sum(response['ok'] and bool(response['data']['results']) for task in negative
                                    for response in [raw[arm, 'query-' + task['task_id']]]),
              'execution_failures': sum(not raw[arm, 'query-' + task['task_id']]['ok'] for task in tasks)}
    for key, value in values.items():
        assert math.isclose(value, summary['arms'][arm][key], rel_tol=0, abs_tol=1e-12), (arm, key)
    metrics[arm] = values
    assert all(record[arm]['response'] == raw[arm, 'query-' + record['task_id']] for record in paired)

orders = Counter()
for task in tasks:
    rows = [request for request in requests if request['request']['request_id'] == 'query-' + task['task_id']]
    orders[tuple(request['arm'] for request in rows)] += 1
    assert all(request['request'] == rows[0]['request'] for request in rows)
    assert rows[0]['request']['args'] == {'query': task['query'], 'limit': 20}
assert orders == Counter({order: 10 for order in permutations(ARMS)})
before = {arm: read(RUN / (arm + '-before.json')) for arm in ARMS}
for arm in ARMS:
    assert before[arm] == read(RUN / (arm + '-after.json'))
assert before['body']['documents'] == before['metadata']['documents'] == before['improved']['documents']
assert before['metadata']['index'] == before['improved']['index']
assert len({before[arm]['clock'] for arm in ARMS}) == 1
usage = read(RUN / 'usage.json')
assert usage['body'] == usage['metadata'] == usage['improved']
previous = {row['task_id']: row for row in lines(ROOT.parent / '2026-11-11-07/reports/run-01/paired-results.jsonl')}
assert all(raw[arm, 'query-' + task['task_id']] == previous[task['task_id']][arm]['response'] for task in tasks for arm in ('body', 'metadata'))
regression = read(ROOT / 'reports/regression-03/result.json')
assert regression['executed'] == regression['passed'] == 61 and regression['failed'] == regression['skipped'] == 0
assert not regression['errors'] and not regression['failures'] and regression['exit_code'] == 0

report = {'passed': True, 'known_blockers': [], 'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
          'reviewed_source_sha256': probe['source_sha256'],
          'scope': {'meaning': 'Concrete review findings resolved; eligible for the bounded, sealed evaluation. Not universal Korean language correctness.',
                    'code': ['search intent/scoring/indexing', 'default metadata and explicit mode selection', 'owner/version/quota and restore contracts',
                             'comparison metrics/controls', 'manifest completeness and failure-summary path', 'static code/input sealing order'],
                    'verified': ['fresh 40-test run', 'synthetic semantic and dispatcher probes', 'complete post-query AST failure path through summary and exit 2',
                                 'dev-03 raw aggregate recomputation and baseline equality', 'current code equals dev-03 snapshot', '61-test regression-03 log inspected'],
                    'not_verified': ['held-out content or gold', 'held-out execution/results', 'all Korean paraphrases', 'arbitrary full event chronology'],
                    'holdout_contents_read': False, 'comparison_service_rerun_by_reviewer': False},
          'evidence': ['reports/search-code-review-01.md', 'reports/search-code-review-02.md', 'reports/search-code-review-03.md',
                       'reports/search-review-final-probe-03.json', 'reports/search-review-tests-03.txt',
                       'reports/search-comparison-review-01.md', 'reports/dev-03/summary.json', 'reports/regression-03/result.json'],
          'final_development_recomputed': {'answerable_total': 48, 'unanswerable_total': 12, 'arms': metrics,
                                          'old_baseline_exact_response_matches': 120, 'six_orders_each': 10,
                                          'current_code_and_snapshot_hashes_match': True},
          'known_limits': ['Whitespace lexical matching and limited Korean rules', 'Broad action categories and limited clause/role scope',
                           'No universal no-answer detection', 'Single synthetic development/evaluation runs do not establish real-world or statistical superiority']}
with (ROOT / 'reports/code-final-review.json').open('x', encoding='utf-8') as file:
    json.dump(report, file, ensure_ascii=False, indent=2)
    file.write('\n')
print(json.dumps({'passed': report['passed'], 'known_blockers': report['known_blockers'],
                  'reviewed_files': len(report['reviewed_source_sha256']),
                  'final_development_recomputed': report['final_development_recomputed']}, ensure_ascii=False, indent=2))
