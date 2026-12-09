"""Read-only independent audit of recorded run-01; never imports the harness/service.

Writes only post-run-audit.json and post-run-audit.md next to this script.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
RUN = ROOT / 'reports/run-01'
ARMS = ('body', 'metadata')
failures = []
checks = Counter()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check(ok, category, label, **detail):
    checks[category] += 1
    if not ok:
        failures.append({'category': category, 'label': label, **detail})


def compare(expected, observed, path):
    """Compare independent calculations with recorded metrics, tolerating rounding only."""
    if isinstance(expected, dict):
        check(isinstance(observed, dict), 'metric_comparison', path + ': mapping')
        if not isinstance(observed, dict):
            return
        check(set(expected) <= set(observed), 'metric_comparison', path + ': keys')
        for key, value in expected.items():
            if key in observed:
                compare(value, observed[key], path + '.' + key)
        return
    if isinstance(expected, float):
        equal = isinstance(observed, (int, float)) and not isinstance(observed, bool)
        equal = equal and math.isclose(expected, observed, rel_tol=1e-12, abs_tol=1e-12)
    else:
        equal = expected == observed
    check(equal, 'metric_comparison', path, expected=expected, observed=observed)


def split_terms(text):
    # Independent implementation of the frozen scoring specification.
    return [word for word in unicodedata.normalize('NFKC', text).lower().split()
            if word != '\ubb38\uc11c']


def verify_file_rows(base, rows, category):
    seen = set()
    for row in rows:
        relative = row['path']
        path = (base / relative).resolve()
        check(relative not in seen, category, relative + ': unique')
        seen.add(relative)
        inside = path.is_relative_to(base.resolve())
        check(inside and path.is_file(), category, relative + ': exists inside root')
        if not inside or not path.is_file():
            continue
        check(path.stat().st_size == row['bytes'], category, relative + ': bytes')
        check(digest(path) == row['sha256'], category, relative + ': sha256')
    return seen


def inspect_run_artifacts():
    return {p.relative_to(RUN).as_posix(): digest(p)
            for p in sorted(RUN.rglob('*')) if p.is_file()}


def main():
    initial_run_hashes = inspect_run_artifacts()
    frozen_path = ROOT / 'frozen-manifest.json'
    frozen = load(frozen_path)
    frozen_hash = digest(frozen_path)
    frozen_paths = verify_file_rows(ROOT, frozen['files'], 'frozen_files')
    ledger = load(ROOT / 'reports/prior-artifact-ledger.json')
    verify_file_rows(WORKSPACE, ledger, 'prior_artifacts')
    docs = load(ROOT / 'bundle/assets/documents.json')
    tasks = load(ROOT / 'bundle/tasks.json')
    authored_metadata = load(ROOT / 'bundle/assets/metadata.json')
    runtime = load(ROOT / 'bundle/runtime-contract.json')
    summary = load(RUN / 'summary.json')
    controls = load(RUN / 'controls.json')
    requests = lines(RUN / 'requests.jsonl')
    responses = lines(RUN / 'responses.jsonl')
    paired = lines(RUN / 'paired-results.jsonl')
    usage = load(RUN / 'usage.json')
    setup = load(RUN / 'setup.json')
    before = {arm: load(RUN / f'{arm}-state-before-queries.json') for arm in ARMS}
    after = {arm: load(RUN / f'{arm}-state-after-queries.json') for arm in ARMS}

    required_frozen = {'bundle/tasks.json', 'bundle/assets/documents.json',
                       'bundle/assets/metadata.json', 'bundle/assets/unsupported_inputs.json',
                       'bundle/runtime-contract.json', 'comparison.py', 'run_experiment.py',
                       'build_bundle.py', 'freeze_inputs.py', 'tests/test_comparison.py'}
    required_frozen.update('bundle/' + d['path'] for d in docs)
    required_frozen.update(p.relative_to(ROOT).as_posix()
                           for p in (ROOT / 'service/doc_service').glob('*.py'))
    check(required_frozen <= frozen_paths, 'frozen_files', 'required consumed inputs and code covered',
          missing=sorted(required_frozen - frozen_paths))
    check(frozen_hash == summary['frozen_manifest_sha256'] == controls['input_manifest_sha256'],
          'frozen_files', 'manifest hash matches both recorded references')
    check(datetime.fromisoformat(frozen['frozen_at_utc']) <
          datetime.fromisoformat(summary['actual_executed_at_utc']), 'frozen_files',
          'recorded freeze timestamp precedes recorded completion')

    original = ROOT.parent / '2026-11-11-06/p1r-service/doc_service'
    copied = ROOT / 'service/doc_service'
    original_hashes = {p.relative_to(original).as_posix(): digest(p) for p in original.rglob('*.py')}
    copy_hashes = {p.relative_to(copied).as_posix(): digest(p) for p in copied.rglob('*.py')}
    check(original_hashes == copy_hashes, 'source_identity', 'all original/copied Python source bytes')
    provenance = load(ROOT / 'reports/service-source-provenance.json')
    check(len(provenance) == len(copy_hashes), 'source_identity', 'provenance coverage')
    for row in provenance:
        check(original_hashes.get(row['path']) == row['sha256'] ==
              copy_hashes.get(row['path']) == row['copy_sha256'], 'source_identity', row['path'])

    doc_by_id = {d['doc_id']: d for d in docs}
    task_by_id = {t['task_id']: t for t in tasks}
    md_by_id = {m['doc_id']: m['recorded_ai_response'] for m in authored_metadata}
    check(len(docs) == len(doc_by_id) == 36, 'population', '36 unique documents')
    check(len(tasks) == len(task_by_id) == len(paired) == 60, 'population', '60 tasks and paired rows')
    answer_counts = Counter(t['answerability'] for t in tasks)
    check(answer_counts == {'answerable': 48, 'unanswerable': 12}, 'population', '48/12 split')
    check(Counter(t['actor'] for t in tasks) == {'P01': 20, 'P02': 20, 'P03': 20},
          'population', '20 tasks per actor')
    candidate_sets = {owner: sorted(d['doc_id'] for d in docs if d['owner'] == owner)
                      for owner in ('P01', 'P02', 'P03')}
    check(all(len(ids) == 12 for ids in candidate_sets.values()), 'population', '12 candidates per owner')
    check(candidate_sets == controls['same_candidate_sets'], 'population', 'candidate sets match control record')
    for task in tasks:
        gold = task['accepted_document_ids']
        check(len(gold) == len(set(gold)), 'population', task['task_id'] + ': unique gold IDs')
        check(bool(gold) == (task['answerability'] == 'answerable'), 'population',
              task['task_id'] + ': gold and answerability agree')
        check(all(g in candidate_sets[task['actor']] for g in gold), 'population',
              task['task_id'] + ': gold ownership')
        check((task['kind'] == 'unanswerable') == (task['answerability'] == 'unanswerable'),
              'population', task['task_id'] + ': kind agrees')

    states = {arm: {d['doc_id']: d for d in before[arm]['documents']} for arm in ARMS}
    indexes = {arm: {row['doc_id']: row for row in before[arm]['index']} for arm in ARMS}
    check(set(before['body']) == set(before['metadata']), 'state_controls', 'same state snapshot schema')
    for key in before['body']:
        if key not in ('index', 'jobs'):
            check(before['body'][key] == before['metadata'][key], 'state_controls', 'cross-arm ' + key)
    normalized_jobs = {}
    for arm in ARMS:
        normalized_jobs[arm] = sorted(({k: v for k, v in j.items() if k != 'job_id'}
                                      for j in before[arm]['jobs']), key=lambda j: (j['owner_id'], j['doc_id']))
    check(normalized_jobs['body'] == normalized_jobs['metadata'], 'state_controls',
          'jobs equal after excluding opaque job_id only')
    job_uuid_difference_count = sum(a['job_id'] != b['job_id']
                                    for a, b in zip(before['body']['jobs'], before['metadata']['jobs']))
    field_counters = {arm: {} for arm in ARMS}
    for arm in ARMS:
        check(before[arm] == after[arm], 'state_controls', arm + ': before and after business state equal')
        check(set(states[arm]) == set(indexes[arm]) == set(doc_by_id), 'state_controls',
              arm + ': document/index coverage')
        for d in docs:
            ident = d['doc_id']
            state = states[arm][ident]
            index = indexes[arm][ident]
            check(state['owner_id'] == d['owner'] and state['state'] == 'ready' and state['version'] == 1,
                  'state_controls', arm + '/' + ident + ': owner ready v1')
            check(index['owner_id'] == state['owner_id'] and index['version'] == 1,
                  'state_controls', arm + '/' + ident + ': index owner v1')
            check(state['text'] == d['expected_text'] and state['metadata'] == md_by_id[ident],
                  'state_controls', arm + '/' + ident + ': exact text and metadata')
            fields = {'body': state['text'], 'title': state['metadata']['title'],
                      'category': state['metadata']['category'], 'tags': ' '.join(state['metadata']['tags'])}
            counters = {key: Counter(split_terms(value)) for key, value in fields.items()}
            field_counters[arm][ident] = counters
            expected_tokens = dict(counters['body'])
            if arm == 'metadata':
                total = Counter()
                for value in counters.values():
                    total.update(value)
                expected_tokens = dict(total)
            check(index['tokens'] == expected_tokens, 'index_projection', arm + '/' + ident)
            original_pdf = ROOT / 'bundle' / d['path']
            blob_relative = f"blobs/{d['owner']}/{d['sha256']}.pdf"
            blob = RUN / 'states' / arm / blob_relative
            check(digest(original_pdf) == d['sha256'] == state['original_sha256'], 'pdf_identity',
                  arm + '/' + ident + ': bundle PDF')
            check(blob.is_file() and digest(blob) == d['sha256'] == before[arm]['blobs'][blob_relative],
                  'pdf_identity', arm + '/' + ident + ': stored blob')

        db = RUN / 'states' / arm / 'service.sqlite3'
        connection = sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)
        try:
            connection.execute('PRAGMA query_only=ON')
            for table in ('documents', 'history', 'jobs', 'search_index', 'lifecycle', 'snapshots'):
                current = [json.loads(row[0]) for row in connection.execute(f'SELECT data FROM {table} ORDER BY rowid')]
                key = 'index' if table == 'search_index' else table
                check(current == after[arm][key], 'persisted_state', arm + '/' + table)
            clock = int(connection.execute("SELECT value FROM settings WHERE key='clock'").fetchone()[0])
            check(clock == before[arm]['clock'] == 1794355200, 'persisted_state', arm + ': injected clock')
            for owner in candidate_sets:
                receipt_count = connection.execute('SELECT COUNT(*) FROM query_receipts WHERE owner_id=?', (owner,)).fetchone()[0]
                db_usage = connection.execute('SELECT documents,queries FROM usage WHERE owner_id=? AND month=?',
                                              (owner, '2026-11')).fetchone()
                check(receipt_count == 20 and db_usage == (12, 20), 'persisted_state', arm + '/' + owner + ': usage')
                recorded = usage[arm][owner]
                check(recorded['monthly_documents'] == 12 and recorded['monthly_queries'] == 20,
                      'persisted_state', arm + '/' + owner + ': usage JSON')
                check(recorded['storage_bytes'] == sum(d['size_bytes'] for d in states[arm].values()
                                                       if d['owner_id'] == owner) and recorded['backup_bytes'] == 0,
                      'persisted_state', arm + '/' + owner + ': storage usage JSON')
            count = connection.execute('SELECT COUNT(*) FROM requests').fetchone()[0]
            check(count == 132, 'persisted_state', arm + ': 132 request receipts')
        finally:
            connection.close()
    check(usage['body'] == usage['metadata'], 'state_controls', 'equal usage by owner')
    check(len(setup) == 72 and all(all(r[k] is True for k in ('ready', 'text_exact', 'metadata_exact', 'original_hash_exact'))
                                 for r in setup), 'state_controls', '72 successful setup validation rows')
    check({(r['arm'], r['doc_id']) for r in setup} == {(a, d['doc_id']) for a in ARMS for d in docs},
          'state_controls', 'setup coverage')

    expected_requests = []
    for arm in ARMS:
        for d in docs:
            expected_requests.extend([
                (arm, d['owner'], 'ingest-' + d['doc_id'], 'ingest', {'path': d['path'], 'client_document_id': d['doc_id']}),
                (arm, d['owner'], 'process-' + d['doc_id'], 'process', {'doc_id': d['doc_id'], 'expected_version': 1})])
    task_order = {}
    for i, task in enumerate(tasks):
        order = ARMS if i % 2 == 0 else ARMS[::-1]
        task_order[task['task_id']] = list(order)
        expected_requests.extend((arm, task['actor'], 'query-' + task['task_id'], 'search',
                                  {'query': task['query'], 'limit': 20}) for arm in order)
    check(len(requests) == len(responses) == len(expected_requests) == 264, 'request_integrity',
          '264 requests, 264 responses, no missing public calls')
    check([r['sequence'] for r in requests] == list(range(1, 265)), 'request_integrity', 'request sequence complete')
    check([r['sequence'] for r in responses] == list(range(1, 265)), 'request_integrity', 'response sequence complete')
    response_by_sequence = {r['sequence']: r for r in responses}
    search_responses = {}
    search_requests = {}
    for sequence, expected in enumerate(expected_requests, 1):
        arm, owner, ident, operation, args = expected
        request_row = requests[sequence - 1]
        response_row = response_by_sequence[sequence]
        request = request_row['request']
        expected_envelope = {'request_id': ident, 'token': f'synthetic-{owner}-token', 'op': operation, 'args': args}
        check(request_row['arm'] == arm and request == expected_envelope, 'request_integrity',
              f'sequence {sequence}: exact request including actor and args')
        check(runtime['token_map'].get(request['token']) == owner, 'request_integrity',
              f'sequence {sequence}: token authenticates expected owner')
        response = response_row['response']
        check(response_row['arm'] == arm and response_row['request_id'] == ident == response['request_id'],
              'request_integrity', f'sequence {sequence}: response identity')
        check(set(response) == {'request_id', 'ok', 'state', 'data', 'error'} and
              response['ok'] is True and response['error'] is None, 'execution_status',
              f'sequence {sequence}: successful envelope')
        check(isinstance(response_row['elapsed_ms'], (float, int)) and
              math.isfinite(response_row['elapsed_ms']) and response_row['elapsed_ms'] >= 0,
              'latency', f'sequence {sequence}: valid elapsed time')
        if operation == 'search':
            key = (ident.removeprefix('query-'), arm)
            check(key not in search_responses, 'request_integrity', str(key) + ': exactly once')
            search_responses[key] = response_row
            search_requests[key] = request_row
        else:
            d = doc_by_id[args.get('doc_id', args.get('client_document_id'))]
            data = response['data']
            check(data['doc_id'] == d['doc_id'] and data['owner_id'] == owner and data['version'] == 1,
                  'execution_status', f'sequence {sequence}: setup document identity')
            check(response['state'] == ('received' if operation == 'ingest' else 'ready'),
                  'execution_status', f'sequence {sequence}: setup state')
    check(len(search_responses) == 120, 'request_integrity', '60 paired search responses')
    check(not (RUN / 'exceptions.jsonl').exists() and not (RUN / 'run-failure.json').exists(),
          'execution_status', 'no failure artifacts')
    check(controls['limit'] == 20 and controls['id_tie_rule'] == 'ascending doc_id',
          'request_integrity', 'declared limit and tie order')

    pair_by_id = {row['task_id']: row for row in paired}
    check([row['task_id'] for row in paired] == [t['task_id'] for t in tasks], 'paired_records',
          'paired records retain exactly the frozen task order')
    observations = {}
    for task in tasks:
        ident = task['task_id']
        record = pair_by_id[ident]
        for field in ('family_id', 'actor', 'kind', 'query', 'intent', 'answerability',
                      'accepted_document_ids', 'gold_rationale'):
            check(record[field] == task[field], 'paired_records', ident + ': frozen ' + field)
        check(record['order'] == task_order[ident], 'paired_records', ident + ': execution order')
        terms = split_terms(task['query'])
        check(record['query_tokens'] == terms, 'paired_records', ident + ': query tokens')
        check(search_requests[(ident, 'body')]['request'] == search_requests[(ident, 'metadata')]['request'],
              'request_integrity', ident + ': identical public request across arms')
        gold = set(task['accepted_document_ids'])
        observations[ident] = {}
        for arm in ARMS:
            row = search_responses[(ident, arm)]
            response = row['response']
            ok = response['ok'] is True
            returned = response['data']['results'] if ok else []
            ids = [r['doc_id'] for r in returned]
            positions = {doc_id: i + 1 for i, doc_id in enumerate(ids)}
            matching_positions = [positions[g] for g in gold if g in positions]
            first = min(matching_positions, default=None)
            rr = Fraction(1, first) if first is not None and ok else Fraction(0)
            tied = [r['doc_id'] for r in returned if r['score'] == returned[0]['score']] if returned else []
            answerable = bool(gold)
            metric = {
                'execution_ok': ok, 'result_count': len(ids), 'top1': ids[0] if ids else None,
                'first_relevant_rank': first,
                'hit1': bool(ok and ids and ids[0] in gold) if answerable else None,
                'hit3': bool(ok and gold.intersection(ids[:3])) if answerable else None,
                'reciprocal_rank': float(rr),
                'correct_empty': bool(ok and not ids) if not answerable else None,
                'false_positive': bool(ok and ids) if not answerable else None,
                'top_tie_ids': tied, 'top_tie_size': len(tied), 'gold_in_top_tie': bool(gold.intersection(tied))}
            observations[ident][arm] = {**metric, 'rr_exact': rr, 'elapsed_ms': row['elapsed_ms'],
                                       'top1_score': returned[0]['score'] if returned else None,
                                       'all_gold_ranks': {g: positions.get(g) for g in sorted(gold)},
                                       'request_sequence': row['sequence']}
            compare(metric, record[arm], f'paired.{ident}.{arm}')
            check(record[arm]['response'] == response and record[arm]['elapsed_ms'] == row['elapsed_ms'],
                  'paired_records', ident + '/' + arm + ': raw response and elapsed copied exactly')
            check(len(ids) == len(set(ids)) and len(ids) <= 20, 'rankings', ident + '/' + arm + ': unique and bounded')
            check(set(ids) <= set(candidate_sets[task['actor']]), 'rankings', ident + '/' + arm + ': owned candidates')
            check(all(r['version'] == r['indexed_version'] == 1 and type(r['score']) is int and r['score'] > 0
                      for r in returned), 'rankings', ident + '/' + arm + ': versions and positive scores')
            # Reconstruct the full scored ordering from recorded indexes, not from service functions.
            independently_scored = []
            for candidate in candidate_sets[task['actor']]:
                counts = indexes[arm][candidate]['tokens']
                value = sum(counts.get(term, 0) for term in terms)
                if value > 0:
                    independently_scored.append((candidate, value))
            independently_scored.sort(key=lambda item: (-item[1], item[0]))
            check([(r['doc_id'], r['score']) for r in returned] == independently_scored[:20],
                  'rankings', ident + '/' + arm + ': complete ranking, scores, and deterministic ties')
            contributions = record[arm]['contributions']
            check([c['doc_id'] for c in contributions] == ids, 'contributions', ident + '/' + arm + ': coverage')
            for result, contribution in zip(returned, contributions):
                candidate = result['doc_id']
                counters = field_counters[arm][candidate]
                field_scores = {field: sum(counts.get(term, 0) for term in terms)
                                for field, counts in counters.items()}
                actual_score = field_scores['body'] if arm == 'body' else sum(field_scores.values())
                matching_terms = []
                for term in terms:
                    values = {field: counts.get(term, 0) for field, counts in counters.items()}
                    if any(values.values()):
                        matching_terms.append({'token': term, **values})
                check(actual_score == result['score'] == contribution['score'], 'contributions',
                      ident + '/' + arm + '/' + candidate + ': effective score')
                check(contribution['field_scores'] == field_scores and contribution['matching_terms'] == matching_terms,
                      'contributions', ident + '/' + arm + '/' + candidate + ': field/token attribution')
                check(result['metadata'] == contribution['metadata'] == states[arm][candidate]['metadata'],
                      'contributions', ident + '/' + arm + '/' + candidate + ': metadata identity')

    def independent_totals(selected):
        positive = [t['task_id'] for t in selected if t['accepted_document_ids']]
        negative = [t['task_id'] for t in selected if not t['accepted_document_ids']]
        aggregate = {'answerable': {'total': len(positive)}, 'unanswerable': {'total': len(negative)}}
        for arm in ARMS:
            p = [observations[t][arm] for t in positive]
            n = [observations[t][arm] for t in negative]
            hit1_count = sum(v['hit1'] is True for v in p)
            hit3_count = sum(v['hit3'] is True for v in p)
            exact_mrr = sum((v['rr_exact'] for v in p), Fraction(0)) / len(p) if p else None
            aggregate['answerable'][arm] = {
                'hit1_correct': hit1_count, 'hit1_rate': hit1_count / len(p) if p else None,
                'hit3_correct': hit3_count, 'hit3_rate': hit3_count / len(p) if p else None,
                'mrr': float(exact_mrr) if p else None,
                'execution_failures': sum(v['execution_ok'] is not True for v in p),
                'top_tie_count': sum(v['top_tie_size'] > 1 for v in p),
                'gold_in_top_tie_count': sum(v['gold_in_top_tie'] for v in p)}
            empty_count = sum(v['correct_empty'] is True for v in n)
            fp_count = sum(v['false_positive'] is True for v in n)
            aggregate['unanswerable'][arm] = {
                'correct_empty_count': empty_count, 'correct_empty_rate': empty_count / len(n) if n else None,
                'false_positive_count': fp_count, 'false_positive_rate': fp_count / len(n) if n else None,
                'execution_failures': sum(v['execution_ok'] is not True for v in n)}
        gains = [t for t in positive if observations[t]['metadata']['hit1'] and not observations[t]['body']['hit1']]
        losses = [t for t in positive if observations[t]['body']['hit1'] and not observations[t]['metadata']['hit1']]
        aggregate['paired'] = {
            'hit1_gained': len(gains), 'hit1_lost': len(losses), 'hit1_unchanged': len(positive) - len(gains) - len(losses),
            'gained_ids': gains, 'lost_ids': losses,
            'reciprocal_rank_improved': [t for t in positive if observations[t]['metadata']['rr_exact'] > observations[t]['body']['rr_exact']],
            'reciprocal_rank_worsened': [t for t in positive if observations[t]['metadata']['rr_exact'] < observations[t]['body']['rr_exact']],
            'gained_from_body_top_tie': [t for t in gains if observations[t]['body']['gold_in_top_tie']],
            'metadata_correct_but_tied': [t for t in positive if observations[t]['metadata']['hit1'] and observations[t]['metadata']['top_tie_size'] > 1]}
        aggregate['hit1_delta_percentage_points'] = 100 * (len(gains) - len(losses)) / len(positive) if positive else None
        return aggregate

    independent = independent_totals(tasks)
    independent['by_kind'] = {kind: independent_totals([t for t in tasks if t['kind'] == kind])
                              for kind in sorted({t['kind'] for t in tasks})}
    independent['by_actor'] = {owner: independent_totals([t for t in tasks if t['actor'] == owner])
                               for owner in candidate_sets}
    independent['latency'] = {}
    for arm in ARMS:
        samples = sorted(observations[t['task_id']][arm]['elapsed_ms'] for t in tasks)
        p95_index = math.ceil(Fraction(95, 100) * len(samples)) - 1
        independent['latency'][arm] = {'samples': len(samples), 'p95_ms': samples[p95_index]}
    independent.update(task_count=len(tasks), document_count=len(docs), public_requests=len(requests))
    compare(independent, summary, 'summary')
    check(summary['status'] == 'completed', 'execution_status', 'completed summary status')
    positive_ids = [t['task_id'] for t in tasks if t['accepted_document_ids']]
    exact_mrr = {arm: sum((observations[t][arm]['rr_exact'] for t in positive_ids), Fraction(0)) / len(positive_ids)
                 for arm in ARMS}
    additional_paired = {
        'hit3_gained_ids': [t for t in positive_ids if observations[t]['metadata']['hit3'] and not observations[t]['body']['hit3']],
        'hit3_lost_ids': [t for t in positive_ids if observations[t]['body']['hit3'] and not observations[t]['metadata']['hit3']],
        'mrr_exact': {arm: str(value) for arm, value in exact_mrr.items()},
        'mrr_delta_exact': str(exact_mrr['metadata'] - exact_mrr['body'])}
    changed_ids = independent['paired']['gained_ids'] + independent['paired']['lost_ids']
    change_evidence = []
    for ident in changed_ids:
        task = task_by_id[ident]
        change_evidence.append({'task_id': ident, 'kind': task['kind'], 'accepted_document_ids': task['accepted_document_ids'],
                                'direction': 'gained' if ident in independent['paired']['gained_ids'] else 'lost',
                                **{arm: {key: observations[ident][arm][key] for key in
                                         ('request_sequence', 'top1', 'top1_score', 'first_relevant_rank', 'hit1', 'top_tie_ids')}
                                   for arm in ARMS}})
    final_run_hashes = inspect_run_artifacts()
    check(initial_run_hashes == final_run_hashes, 'audit_read_only', 'all run files unchanged during audit')
    check(digest(frozen_path) == frozen_hash, 'audit_read_only', 'frozen manifest unchanged during audit')
    query_rows = []
    for task in tasks:
        ident = task['task_id']
        query_rows.append({'task_id': ident, 'actor': task['actor'], 'kind': task['kind'],
                           'answerability': task['answerability'], 'accepted_document_ids': task['accepted_document_ids'],
                           **{arm: {k: (str(v) if isinstance(v, Fraction) else v)
                                    for k, v in observations[ident][arm].items()} for arm in ARMS}})
    audit = {
        'status': 'PASS' if not failures else 'FAIL', 'audited_at_utc': datetime.now(timezone.utc).isoformat(),
        'method': 'Independent formulas from frozen tasks and raw responses; no harness/service imports or service calls.',
        'comparison_evaluate_or_summarize_called': False, 'service_calls': 0,
        'checks_per_category': dict(checks), 'checks_total': sum(checks.values()), 'failures': failures,
        'input_hashes': {'frozen_manifest_sha256': frozen_hash, 'tasks_sha256': digest(ROOT / 'bundle/tasks.json'),
                         'raw_requests_sha256': digest(RUN / 'requests.jsonl'), 'raw_responses_sha256': digest(RUN / 'responses.jsonl'),
                         'paired_results_sha256': digest(RUN / 'paired-results.jsonl'), 'summary_sha256': digest(RUN / 'summary.json'),
                         'audit_script_sha256': digest(Path(__file__))},
        'preservation': {'frozen_files': len(frozen['files']), 'prior_artifact_files': len(ledger),
                         'original_service_python_files': len(original_hashes), 'copied_service_python_files': len(copy_hashes),
                         'run_artifact_files': len(initial_run_hashes), 'run_artifacts_unchanged_during_audit': initial_run_hashes == final_run_hashes},
        'controls_observed': {'candidate_sets': candidate_sets, 'clock_epoch': before['body']['clock'],
                              'ready_version': 1, 'limit': 20, 'tasks_per_arm': len(tasks),
                              'query_order': 'AB/BA alternating in frozen task order',
                              'body_metadata_document_payloads_equal': before['body']['documents'] == before['metadata']['documents'],
                              'job_uuid_differences': job_uuid_difference_count,
                              'job_payloads_equal_except_opaque_id': normalized_jobs['body'] == normalized_jobs['metadata']},
        'independent_summary': independent, 'additional_paired': additional_paired,
        'changed_hit1_evidence': change_evidence, 'per_query_recalculation': query_rows,
        'run_artifact_sha256': initial_run_hashes,
        'limits': ['Timing values are audited arithmetic over recorded elapsed values, not independently measured durations.',
                   'Gold semantic correctness and real-user generalizability are not established by this audit.',
                   'Distinct process job UUIDs exist in separate repositories; all other job fields agree and search does not consult job IDs.']}
    output = ROOT / 'reports/post-run-audit.json'
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    pos, neg, paired_summary = independent['answerable'], independent['unanswerable'], independent['paired']
    body, meta = pos['body'], pos['metadata']
    report = [
        '# 검색 비교 실행 후 독립 감사', '',
        f"판정: **{audit['status']}**. 독립 검사 {audit['checks_total']:,}건, 불일치 {len(failures)}건.", '',
        '고정된 `bundle/tasks.json`의 정답과 `reports/run-01/responses.jsonl`의 실제 반환 순위에서 직접 계산했다. '
        '`comparison.evaluate`, `comparison.summarize`, 서비스 모듈을 가져오거나 호출하지 않았다. 서비스 재실행은 0회다.', '',
        '| 지표 | 본문 색인 | 본문+metadata 색인 |', '|---|---:|---:|',
        f"| Hit@1 / 답 가능 {pos['total']}개 | {body['hit1_correct']}/{pos['total']} ({body['hit1_rate']:.4%}) | {meta['hit1_correct']}/{pos['total']} ({meta['hit1_rate']:.4%}) |",
        f"| Hit@3 / 답 가능 {pos['total']}개 | {body['hit3_correct']}/{pos['total']} ({body['hit3_rate']:.4%}) | {meta['hit3_correct']}/{pos['total']} ({meta['hit3_rate']:.4%}) |",
        f"| MRR | {body['mrr']:.9f} ({exact_mrr['body']}) | {meta['mrr']:.9f} ({exact_mrr['metadata']}) |",
        f"| 올바른 무결과 / 답 없음 {neg['total']}개 | {neg['body']['correct_empty_count']}/{neg['total']} | {neg['metadata']['correct_empty_count']}/{neg['total']} |",
        f"| 오탐 / 답 없음 {neg['total']}개 | {neg['body']['false_positive_count']}/{neg['total']} | {neg['metadata']['false_positive_count']}/{neg['total']} |",
        f"| 검색 오류 | {body['execution_failures'] + neg['body']['execution_failures']} | {meta['execution_failures'] + neg['metadata']['execution_failures']} |",
        f"| 기록된 요청 시간 p95 / 각 60회 | {independent['latency']['body']['p95_ms']:.4f} ms | {independent['latency']['metadata']['p95_ms']:.4f} ms |", '',
        '각 허용 정답의 실제 순위를 구하고 첫 정답의 역순위를 계산했다. MRR은 Fraction으로 정확히 합산한 뒤 표시값으로 변환했으며 '
        'summary의 부동소수점 표현과는 절대·상대 오차 1e-12만 허용했다. p95는 60개 시간을 오름차순 정렬한 57번째 값이다.', '',
        f"Hit@1은 {paired_summary['hit1_gained']}개 개선, {paired_summary['hit1_lost']}개 악화, {paired_summary['hit1_unchanged']}개 동일이다. "
        f"변화는 {independent['hit1_delta_percentage_points']:.6f}%p이며, MRR 변화는 {float(exact_mrr['metadata'] - exact_mrr['body']):.9f} "
        f"({additional_paired['mrr_delta_exact']})다. Hit@3 개선은 {len(additional_paired['hit3_gained_ids'])}개, 악화는 {len(additional_paired['hit3_lost_ids'])}개다.", '',
        '## 유형별 재계산', '',
        '| 유형 | positive / negative | Hit@1 본문→metadata | Hit@3 본문→metadata | MRR 본문→metadata |',
        '|---|---:|---:|---:|---:|']
    for kind, value in independent['by_kind'].items():
        p, n = value['answerable'], value['unanswerable']
        if p['total']:
            report.append(f"| {kind} | {p['total']} / {n['total']} | {p['body']['hit1_correct']}→{p['metadata']['hit1_correct']} | "
                          f"{p['body']['hit3_correct']}→{p['metadata']['hit3_correct']} | {p['body']['mrr']:.6f}→{p['metadata']['mrr']:.6f} |")
        else:
            report.append(f"| {kind} | {p['total']} / {n['total']} | 해당 없음 | 해당 없음 | 해당 없음 |")
    report.extend(['', '전체·유형별·계정별 요약의 모든 기존 지표와 paired 목록, 60개 질의의 항목별 지표를 대조했다. '
                   '재계산 전체 수치와 질의별 근거는 `post-run-audit.json`에 담았다.', '',
                   '## 개선·악화 원자료', '',
                   '다음 표는 실제 원응답의 첫 결과와 첫 허용 정답 순위다. 원응답 JSONL의 `sequence`가 줄 번호와 동일하므로 그대로 찾을 수 있다.', '',
                   '| 질의 | 방향 | 본문 첫 결과/점수 | metadata 첫 결과/점수 | 첫 정답 순위 본문→metadata | 원응답 줄 본문/metadata |',
                   '|---|---|---|---|---:|---:|'])
    for row in change_evidence:
        b, m = row['body'], row['metadata']
        report.append(f"| {row['task_id']} | {'개선' if row['direction'] == 'gained' else '악화'} | {b['top1']} / {b['top1_score']} | "
                      f"{m['top1']} / {m['top1_score']} | {b['first_relevant_rank']}→{m['first_relevant_rank']} | "
                      f"{b['request_sequence']} / {m['request_sequence']} |")
    report.extend(['',
        f"개선 ID: {', '.join(paired_summary['gained_ids'])}. 악화 ID: {', '.join(paired_summary['lost_ids'])}.", '',
        '## 조건·보존 검사', '',
        '- 원요청 264개 = 준비 144개 + 검색 120개이며, 원응답도 264개다. 60개 task가 양쪽 조건에서 정확히 한 번씩 실행됐다. '
        '동일 query·actor 토큰·limit=20과 AB/BA 순서를 원요청에서 대조했다. 검색 args는 query·limit뿐이다.',
        '- 각 소유자 후보 12개, ready/v1, 주입 시계 1794355200(2026-11-11 00:00:00 UTC), 문서 본문·metadata·PDF 해시가 양쪽에서 같다. '
        '본문 색인은 본문 토큰만, metadata 색인은 본문·제목·분류·태그 토큰의 합과 정확히 같다.',
        '- 모든 검색의 전체 반환 순서와 점수를 기록된 후보 색인에서 독립 재구성했다. 양수 점수·doc_id 동점순서·버전·소유권, '
        '원응답과 paired 결과 일치, 필드별 점수·일치 토큰도 대조했다.',
        f'- 두 저장소의 처리 작업 job_id는 {job_uuid_difference_count}개가 다르다. 별도 실행에서 생성된 불투명 ID이며 이를 제외한 작업 필드는 모두 같다. '
        '검색은 job_id를 참조하지 않는다. 문서·검색 후보에 영향을 주는 조건의 차이는 검증된 색인 토큰뿐이다.',
        '- 질의 전후 관찰 상태가 같고 실제 SQLite 저장소를 mode=ro로 열어 상태 JSON과 대조했다. 각 계정의 문서 사용량 12·질의 사용량 20 및 요청 영수증도 일치했다.',
        f"- 동결 파일 {len(frozen['files'])}개 전부 byte 크기·SHA-256이 일치했다. 소비되는 bundle·PDF·실행 코드·서비스 소스의 manifest 포함도 확인했다. "
        f"manifest 해시 `{frozen_hash}`는 summary와 controls의 기록과 같다.",
        f"- 과거 산출물 원장 {len(ledger):,}개가 크기·SHA-256과 일치했고, 원본/사본 서비스 Python 파일 {len(copy_hashes)}개도 모두 byte 일치했다. "
        f"run-01 파일 {len(initial_run_hashes)}개는 감사 전후 해시가 같았다. 이전 검토 파일은 동결 해시 검사에 포함되어 보존이 확인됐다.", '',
        '## 해석 범위', '',
        '기록된 개선·악화는 원자료에서 그대로 유지된다. 이번 고정 자료에서는 metadata가 Hit@3를 높였지만 Hit@1과 MRR은 낮아졌다. '
        '답 없는 12개는 양쪽 모두 오탐이었다. 따라서 모든 검색 지표가 개선됐다는 결론은 성립하지 않는다.', '',
        'p95는 기록된 시간의 산식을 검증한 값이며 시간을 다시 측정한 결과는 아니다. 작은 합성 자료의 결과를 실제 사용자 효용이나 '
        '실시간 AI 품질로 일반화하지 않는다. 정답 자체의 의미적 타당성은 별도 사전 검토 범위다.', '',
        '재현은 작업 폴더에서 다음 명령으로 수행한다. 원본·입력·실행 결과는 읽기만 하며 감사 JSON·MD만 다시 기록한다.', '',
        '```powershell', f'python -X utf8 -B "{Path(__file__)}"', '```'])
    if failures:
        report.extend(['', '## 불일치', '', '```json', json.dumps(failures, ensure_ascii=False, indent=2), '```'])
    (ROOT / 'reports/post-run-audit.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print(json.dumps({'status': audit['status'], 'checks': audit['checks_total'], 'failures': failures,
                      'answerable': independent['answerable'], 'unanswerable': independent['unanswerable'],
                      'paired': independent['paired'], 'additional_paired': additional_paired,
                      'latency': independent['latency'], 'preservation': audit['preservation']}, ensure_ascii=True))
    return 0 if not failures else 1


if __name__ == '__main__':
    raise SystemExit(main())
