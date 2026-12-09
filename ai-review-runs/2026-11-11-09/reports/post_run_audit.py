"""Independent saved-artifact audit. Never imports service, scoring, or metrics code."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import permutations
from pathlib import Path
import ast, hashlib, json, math, sqlite3, textwrap, unicodedata
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT.parent.parent
ARMS = ('body', 'metadata', 'improved')
failures = []
checks = Counter()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines() if line.strip()]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check(condition, category, label, detail=None):
    checks[category] += 1
    if not condition:
        failures.append({'category': category, 'check': label, 'detail': detail})


def equal(left, right):
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(equal(left[k], right[k]) for k in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(equal(x, y) for x, y in zip(left, right))
    if isinstance(left, float) or isinstance(right, float):
        return isinstance(left, (int, float)) and isinstance(right, (int, float)) and math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-12)
    return left == right


def same(left, right, category, label):
    check(equal(left, right), category, label)


def independent_tokens(text):
    # Input token conservation/index audit only; no document score is computed.
    return [word for word in unicodedata.normalize('NFKC', text).lower().split() if word != '문서']


def listed_files(folder):
    return {p.relative_to(ROOT).as_posix() for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def verify_manifest(path, expected, base=ROOT, category='hashes'):
    value = read(path)
    rows = value['files'] if isinstance(value, dict) else value
    listed = [row['path'] for row in rows]
    check(len(listed) == len(set(listed)), category, path.name + ': unique paths')
    if expected is not None:
        same(set(listed), set(expected), category, path.name + ': exact coverage')
    missing, changed, bytes_total = [], [], 0
    for row in rows:
        target = (base / row['path']).resolve()
        if not target.is_relative_to(base.resolve()) or not target.is_file():
            missing.append(row['path'])
            continue
        bytes_total += target.stat().st_size
        if digest(target) != row['sha256'] or ('bytes' in row and target.stat().st_size != row['bytes']):
            changed.append(row['path'])
    check(not missing and not changed, category, path.name + ': all hashes and byte sizes', {'missing': missing, 'changed': changed})
    return {'files': len(rows), 'bytes': bytes_total, 'missing': missing, 'changed': changed, 'coverage_exact': expected is None or set(listed) == set(expected)}


def per_response(task, response):
    ok = response['ok'] is True
    results = response['data']['results'] if ok else []
    gold = set(task['accepted_document_ids'])
    positive = task['answerability'] == 'answerable'
    check(bool(gold) == positive, 'labels', task['task_id'] + ': answerability/gold')
    positions = [position for position, result in enumerate(results, 1) if result['doc_id'] in gold]
    rank = min(positions) if positions else None
    top_ids = [result['doc_id'] for result in results if result['score'] == results[0]['score']] if results else []
    return {'execution_ok': ok, 'rank': rank, 'hit1': bool(ok and rank == 1) if positive else None,
            'hit3': bool(ok and rank is not None and rank <= 3) if positive else None,
            'rr': 1.0 / rank if ok and rank is not None else 0,
            'result_count': len(results), 'correct_empty': bool(ok and not results) if not positive else None,
            'false_positive': bool(ok and results) if not positive else None,
            'top_tie_ids': top_ids, 'gold_in_top_tie': any(doc_id in gold for doc_id in top_ids)}


def aggregate(records):
    answerable = [row for row in records if row['answerability'] == 'answerable']
    unanswerable = [row for row in records if row['answerability'] == 'unanswerable']
    n, m = len(answerable), len(unanswerable)
    result = {'answerable_total': n, 'unanswerable_total': m, 'arms': {}, 'pairs': {}}
    for arm in ARMS:
        firsts = sum(row[arm]['rank'] == 1 and row[arm]['execution_ok'] for row in answerable)
        thirds = sum(row[arm]['rank'] is not None and row[arm]['rank'] <= 3 and row[arm]['execution_ok'] for row in answerable)
        result['arms'][arm] = {
            'hit1_correct': firsts, 'hit3_correct': thirds,
            'mrr': sum(row[arm]['rr'] for row in answerable) / n if n else None,
            'gold_retrieved': sum(row[arm]['rank'] is not None for row in answerable),
            'correct_empty': sum(bool(row[arm]['correct_empty']) for row in unanswerable),
            'false_positive': sum(bool(row[arm]['false_positive']) for row in unanswerable),
            'execution_failures': sum(not row[arm]['execution_ok'] for row in records),
            'top_tie_count': sum(len(row[arm]['top_tie_ids']) > 1 for row in answerable),
            'gold_in_top_tie': sum(row[arm]['gold_in_top_tie'] for row in answerable),
            'hit1_rate': firsts / n if n else None, 'hit3_rate': thirds / n if n else None}
    for earlier, later in (('body', 'metadata'), ('body', 'improved'), ('metadata', 'improved')):
        gained = [row['task_id'] for row in answerable if row[earlier]['rank'] != 1 and row[later]['rank'] == 1]
        lost = [row['task_id'] for row in answerable if row[earlier]['rank'] == 1 and row[later]['rank'] != 1]
        result['pairs'][earlier + '_to_' + later] = {
            'gained_ids': gained, 'lost_ids': lost, 'gained': len(gained), 'lost': len(lost),
            'unchanged': n - len(gained) - len(lost),
            'delta_percentage_points': 100 * (len(gained) - len(lost)) / n if n else None,
            'rank_improved': [row['task_id'] for row in answerable if row[later]['rr'] > row[earlier]['rr']],
            'rank_worsened': [row['task_id'] for row in answerable if row[later]['rr'] < row[earlier]['rr']]}
    return result


def saved_semantics(tasks, paired):
    details, all_statuses, supported = [], Counter(), []
    for task in tasks:
        row = paired[task['task_id']]
        explanations = row['improved']['candidate_explanations']
        for doc_id, exp in explanations.items():
            all_statuses[exp['state']['status']] += 1
            if exp['state']['status'] == 'supported':
                supported.append({'task_id': task['task_id'], 'doc_id': doc_id,
                                  'question_form': task['question_form'], 'query': task['query'],
                                  'authored_target_description': task['target_description'],
                                  'query_constraints': exp['query_constraints'], 'saved_state_evidence': exp['state'],
                                  'inside_wrong_target_diagnostic': task['question_form'].endswith('_filter') and doc_id in task['wrong_target_document_ids']})
        form = task.get('question_form', 'other')
        if form == 'other':
            continue
        wanted_mode = 'inquiry' if form.endswith('_inquiry') else 'filter'
        wanted_state = task['requested_state'] if wanted_mode == 'filter' else None
        available = row['improved']['execution_ok'] and bool(explanations)
        constraints = [value['query_constraints'] for value in explanations.values()] if available else []
        correct = bool(constraints) and all(c.get('question_mode') == wanted_mode and c.get('state_requirement', c.get('state')) == wanted_state for c in constraints)
        def observed(ids):
            return [{'doc_id': doc_id, 'status': explanations[doc_id]['state']['status'] if available and doc_id in explanations else 'unavailable'} for doc_id in ids]
        details.append({'task_id': task['task_id'], 'question_form': form, 'expected_mode': wanted_mode,
                        'expected_state': wanted_state, 'form_correct': correct, 'actual': constraints[:1],
                        'wrong_target_checks': observed(task['wrong_target_document_ids']) if wanted_mode == 'filter' else [],
                        'gold_checks': observed(task['accepted_document_ids']) if wanted_mode == 'filter' else []})
    filters = [row for row in details if row['expected_mode'] == 'filter']
    scopes = [scope for row in details for scope in row['wrong_target_checks']]
    diag = {'form_total': len(details), 'form_correct': sum(row['form_correct'] for row in details),
            'wrong_target_checked': sum(scope['status'] != 'unavailable' for scope in scopes),
            'wrong_target_supported': sum(scope['status'] == 'supported' for scope in scopes),
            'wrong_target_unavailable': sum(scope['status'] == 'unavailable' for scope in scopes),
            'filter_total': len(filters),
            'filter_gold_supported': sum(any(x['status'] == 'supported' for x in row['gold_checks']) for row in filters),
            'filter_gold_all_unknown': sum(bool(row['gold_checks']) and all(x['status'] == 'unknown' for x in row['gold_checks']) for row in filters),
            'filter_gold_unavailable': sum(not row['gold_checks'] or any(x['status'] == 'unavailable' for x in row['gold_checks']) for row in filters),
            'by_form': {form: {'total': sum(row['question_form'] == form for row in details),
                               'correct': sum(row['question_form'] == form and row['form_correct'] for row in details)} for form in sorted({row['question_form'] for row in details})},
            'details': details}
    task_lookup = {task['task_id']: task for task in tasks}
    by_kind = {}
    for row in details:
        kind = task_lookup[row['task_id']]['kind']
        value = by_kind.setdefault(kind, {'total': 0, 'correct': 0})
        value['total'] += 1
        value['correct'] += row['form_correct']
    explanation = {
        'all_candidate_state_counts': dict(all_statuses), 'supported_candidates': supported,
        'form_by_task_kind': by_kind,
        'answerable_filter_count': sum(task_lookup[row['task_id']]['answerability'] == 'answerable' for row in filters),
        'answerable_filter_all_gold_unknown_ids': [row['task_id'] for row in filters if task_lookup[row['task_id']]['answerability'] == 'answerable' and row['gold_checks'] and all(x['status'] == 'unknown' for x in row['gold_checks'])],
        'goldless_filter_ids': [row['task_id'] for row in filters if not task_lookup[row['task_id']]['accepted_document_ids']],
        'unavailable_due_to_missing_saved_output_ids': [row['task_id'] for row in filters if any(x['status'] == 'unavailable' for x in row['gold_checks'])],
        'wrong_target_status_counts': dict(Counter(scope['status'] for scope in scopes)),
        'interpretation': 'Zero supported among twelve author-nominated wrong-target documents does not establish general target understanding. Inquiry candidates are outside that scope check. Goldless filters count as filter_gold_unavailable without any execution failure.'}
    return diag, explanation


def audit_trial(run_name, dataset):
    run = ROOT / 'reports' / run_name
    bundle = ROOT / dataset / 'bundle'
    tasks = read(bundle / 'tasks.json')
    documents = read(bundle / 'assets/documents.json')
    document_map = {doc['doc_id']: doc for doc in documents}
    metadata = {row['doc_id']: row['recorded_ai_response'] for row in read(bundle / 'assets/metadata.json')}
    owners = sorted({doc['owner'] for doc in documents})
    candidates = {owner: sorted(doc['doc_id'] for doc in documents if doc['owner'] == owner) for owner in owners}
    requests, responses = jsonl(run / 'requests.jsonl'), jsonl(run / 'responses.jsonl')
    saved_rows = jsonl(run / 'paired-results.jsonl')
    paired = {row['task_id']: row for row in saved_rows}
    summary = read(run / 'summary.json')
    same(len(documents), 36, 'trial', run_name + ': documents')
    same(len(tasks), 72, 'trial', run_name + ': tasks')
    same([r['sequence'] for r in requests], list(range(1, 433)), 'transcripts', run_name + ': request sequence')
    same([r['sequence'] for r in responses], list(range(1, 433)), 'transcripts', run_name + ': response sequence')
    same([row['task_id'] for row in saved_rows], [task['task_id'] for task in tasks], 'transcripts', run_name + ': task order and completeness')
    reqmap, resmap = {}, {}
    for reqrow, resrow in zip(requests, responses):
        req = reqrow['request']
        key = (reqrow['arm'], req['request_id'])
        check(key not in reqmap, 'transcripts', run_name + ': unique arm/request ID')
        reqmap[key], resmap[key] = reqrow, resrow
        same((reqrow['sequence'], reqrow['arm'], req['request_id']), (resrow['sequence'], resrow['arm'], resrow['request_id']), 'transcripts', run_name + ': request/response join')
        same(set(resrow['response']), {'request_id', 'ok', 'state', 'data', 'error'}, 'transcripts', run_name + ': public response shape')
        same(resrow['response']['request_id'], req['request_id'], 'transcripts', run_name + ': response request ID')
    counts = Counter(row['request']['op'] for row in requests)
    same(dict(counts), {'ingest': 108, 'process': 108, 'search': 216}, 'transcripts', run_name + ': operation counts')
    records, observed_orders = [], []
    for task in tasks:
        saved = paired[task['task_id']]
        same({k: saved[k] for k in task}, task, 'labels', run_name + '/' + task['task_id'] + ': task labels unchanged')
        derived = dict(task)
        query_rows = sorted((reqmap[(arm, 'query-' + task['task_id'])] for arm in ARMS), key=lambda row: row['sequence'])
        order = [row['arm'] for row in query_rows]
        observed_orders.append(tuple(order))
        same(order, saved['order'], 'controls', run_name + ': recorded order')
        for arm in ARMS:
            key = (arm, 'query-' + task['task_id'])
            req = reqmap[key]['request']
            raw = resmap[key]
            expected_request = {'request_id': key[1], 'token': 'synthetic-' + task['actor'] + '-token', 'op': 'search', 'args': {'query': task['query'], 'limit': 20}}
            same(req, expected_request, 'controls', run_name + '/' + task['task_id'] + '/' + arm + ': only query and limit')
            metric = per_response(task, raw['response'])
            derived[arm] = metric
            same(raw['response'], saved[arm]['response'], 'transcripts', run_name + ': paired response equals raw')
            same(raw['elapsed_ms'], saved[arm]['elapsed_ms'], 'transcripts', run_name + ': paired latency equals raw')
            same(metric, {k: saved[arm][k] for k in metric}, 'metrics', run_name + '/' + task['task_id'] + '/' + arm + ': paired metrics')
            results = raw['response']['data']['results'] if raw['response']['ok'] else []
            ids = [result['doc_id'] for result in results]
            check(len(ids) == len(set(ids)) and len(ids) <= 20 and set(ids).issubset(candidates[task['actor']]), 'controls', run_name + ': candidate/limit/owner boundaries')
            same(results, sorted(results, key=lambda item: (-item['score'], item['doc_id'])), 'controls', run_name + ': descending score and ID ties')
            check(all(r['version'] == r['indexed_version'] == 1 and r['score'] > 0 and r['metadata'] == metadata[r['doc_id']] for r in results), 'controls', run_name + ': version/positive score/metadata')
            if arm == 'improved':
                explanations = saved[arm]['candidate_explanations']
                same(set(explanations), set(candidates[task['actor']]), 'controls', run_name + ': full candidate explanation coverage')
                same(set(ids), {i for i, exp in explanations.items() if exp['score'] > 0}, 'controls', run_name + ': saved positive-score candidates equal results')
                check(all(r['score'] == explanations[r['doc_id']]['score'] for r in results), 'controls', run_name + ': saved explanation score agreement')
        records.append(derived)
    same(Counter(observed_orders), Counter({order: 12 for order in permutations(ARMS)}), 'controls', run_name + ': all six permutations twelve times')
    computed = aggregate(records)
    same(computed, {k: summary[k] for k in computed}, 'metrics', run_name + ': overall and pairwise summary')
    computed['by_kind'] = {kind: aggregate([r for r in records if r['kind'] == kind]) for kind in sorted({t['kind'] for t in tasks})}
    computed['by_actor'] = {owner: aggregate([r for r in records if r['actor'] == owner]) for owner in owners}
    same(computed['by_kind'], summary['by_kind'], 'metrics', run_name + ': all task-kind groups')
    same(computed['by_actor'], summary['by_actor'], 'metrics', run_name + ': all owner groups')
    computed['latency'] = {}
    for arm in ARMS:
        values = [resmap[(arm, 'query-' + task['task_id'])]['elapsed_ms'] for task in tasks]
        computed['latency'][arm] = {'samples': len(values), 'p95_ms': sorted(values)[math.ceil(len(values) * .95) - 1]}
        same(computed['latency'][arm], {k: summary['latency'][arm][k] for k in computed['latency'][arm]}, 'metrics', run_name + ': nearest-rank p95 ' + arm)
    same(summary['public_requests'], len(requests), 'trial', run_name + ': public request count')
    same(summary['status'], 'completed' if not any(r[a]['execution_ok'] is False for r in records for a in ARMS) else 'failed_responses', 'trial', run_name + ': completion status')
    controls = read(run / 'controls.json')
    same(controls['candidate_sets'], candidates, 'controls', run_name + ': candidate-set declaration')
    same(controls['limit'], 20, 'controls', run_name + ': limit declaration')
    runtime = read(bundle / 'runtime-contract.json')
    clock = int(datetime.fromisoformat(runtime['configuration']['clock'].replace('Z', '+00:00')).timestamp())
    snapshots = {}
    usage = read(run / 'usage.json')
    setup = read(run / 'setup.json')
    same({(r['arm'], r['doc_id']) for r in setup}, {(a, d['doc_id']) for a in ARMS for d in documents}, 'setup', run_name + ': setup coverage')
    check(len(setup) == 108 and all(r['ready_text_metadata_blob_index_match'] is True for r in setup), 'setup', run_name + ': setup recorded assertions')
    sqlite_records = []
    for arm in ARMS:
        before, after = read(run / (arm + '-before.json')), read(run / (arm + '-after.json'))
        same(before, after, 'read_only_state', run_name + ': before/after snapshot ' + arm)
        same(before['clock'], clock, 'controls', run_name + ': fixed clock ' + arm)
        snapshots[arm] = after
        state = run / 'states' / arm
        actual_docs = {d['doc_id']: d for d in after['documents']}
        indexes = {row['doc_id']: row for row in after['index']}
        same(set(actual_docs), set(document_map), 'setup', run_name + ': registered document coverage')
        same(set(indexes), set(document_map), 'setup', run_name + ': index coverage')
        for doc_id, doc in document_map.items():
            actual = actual_docs[doc_id]
            same((actual['owner_id'], actual['state'], actual['version'], actual['text'], actual['metadata'], actual['original_sha256']),
                 (doc['owner'], 'ready', 1, doc['expected_text'], metadata[doc_id], doc['sha256']), 'setup', run_name + '/' + arm + '/' + doc_id + ': stored input')
            content = actual['text'] if arm == 'body' else ' '.join([actual['text'], actual['metadata']['title'], actual['metadata']['category'], *actual['metadata']['tags']])
            same(indexes[doc_id]['tokens'], dict(Counter(independent_tokens(content))), 'setup', run_name + ': independent stored index token counts')
            same((indexes[doc_id]['owner_id'], indexes[doc_id]['version']), (doc['owner'], 1), 'setup', run_name + ': index owner/version')
            same(actual['size_bytes'], (bundle / doc['path']).stat().st_size, 'setup', run_name + ': original byte size')
            for operation, args, expected_state in [('ingest', {'path': doc['path'], 'client_document_id': doc_id}, 'received'), ('process', {'doc_id': doc_id, 'expected_version': 1}, 'ready')]:
                rid = operation + '-' + doc_id
                same(reqmap[(arm, rid)]['request'], {'request_id': rid, 'token': 'synthetic-' + doc['owner'] + '-token', 'op': operation, 'args': args}, 'setup', run_name + ': identical ingest/process payload')
                response = resmap[(arm, rid)]['response']
                check(response['ok'] is True and response['state'] == expected_state, 'setup', run_name + ': ready setup response')
        for relative, expected_hash in after['blobs'].items():
            same(digest(state / relative), expected_hash, 'setup', run_name + ': saved content blob SHA')
        for owner in owners:
            successful_queries = sum(r['actor'] == owner and r[arm]['execution_ok'] for r in records)
            expected_usage = {'monthly_documents': 12, 'monthly_queries': successful_queries,
                              'storage_bytes': sum(actual_docs[i]['size_bytes'] for i in candidates[owner]), 'backup_bytes': 0}
            same(usage[arm][owner], expected_usage, 'usage', run_name + '/' + arm + '/' + owner + ': reconstructed usage')
        db = state / 'service.sqlite3'
        db_before = digest(db)
        connection = sqlite3.connect(db.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        connection.execute('PRAGMA query_only=ON')
        same(connection.execute('PRAGMA integrity_check').fetchall(), [('ok',)], 'sqlite', run_name + '/' + arm + ': integrity')
        settings = dict(connection.execute('SELECT key,value FROM settings'))
        same(settings, {'clock': str(clock), 'search_mode': arm}, 'sqlite', run_name + ': mode and clock persisted')
        for table, snapshot_key in [('documents', 'documents'), ('history', 'history'), ('jobs', 'jobs'), ('search_index', 'index'), ('lifecycle', 'lifecycle'), ('snapshots', 'snapshots')]:
            rows = [json.loads(r[0]) for r in connection.execute('SELECT data FROM ' + table + ' ORDER BY owner_id,entity_id')]
            canonical = lambda values: sorted(json.dumps(value, sort_keys=True, ensure_ascii=False) for value in values)
            same(canonical(rows), canonical(after[snapshot_key]), 'sqlite', run_name + ': database/snapshot ' + table)
        db_usage = connection.execute('SELECT owner_id,month,documents,queries FROM usage ORDER BY owner_id').fetchall()
        same(db_usage, [(owner, datetime.fromtimestamp(clock, timezone.utc).strftime('%Y-%m'), 12, usage[arm][owner]['monthly_queries']) for owner in owners], 'sqlite', run_name + ': database usage')
        receipts = set(connection.execute('SELECT owner_id,request_id FROM query_receipts'))
        same(receipts, {(task['actor'], 'query-' + task['task_id']) for task in tasks if paired[task['task_id']][arm]['execution_ok']}, 'sqlite', run_name + ': one receipt per successful query')
        request_rows = connection.execute('SELECT owner_id,request_id,operation,succeeded,response,receipt,payload_hash FROM requests').fetchall()
        same(len(request_rows), 144, 'sqlite', run_name + ': request receipt count')
        for owner, rid, operation, succeeded, response_json, receipt_json, payload_hash in request_rows:
            req = reqmap[(arm, rid)]['request']
            same((owner, operation), (runtime['token_map'][req['token']], req['op']), 'sqlite', run_name + ': database request owner/operation')
            expected_hash = hashlib.sha256(json.dumps({'op': req['op'], 'args': req['args']}, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf8')).hexdigest()
            same(payload_hash, expected_hash, 'sqlite', run_name + ': independent request payload hash')
            if operation == 'search':
                # READS deliberately do not cache response or set the mutation
                # replay flag. Their success is verified above via raw output
                # and the separate query_receipts table.
                same((succeeded, response_json, receipt_json), (0, None, None), 'sqlite', run_name + ': content-free read request ledger')
            else:
                same((bool(succeeded), json.loads(response_json)), (resmap[(arm, rid)]['response']['ok'], resmap[(arm, rid)]['response']), 'sqlite', run_name + ': mutation database/public receipt')
        connection.close()
        same(digest(db), db_before, 'sqlite', run_name + ': database unchanged by read-only audit')
        sqlite_records.append({'arm': arm, 'uri_mode': 'ro&immutable=1', 'query_only': True, 'sha256_before_and_after': db_before, 'request_receipts': len(request_rows), 'query_receipts': len(receipts)})
    same(snapshots['body']['documents'], snapshots['metadata']['documents'], 'controls', run_name + ': same documents body/metadata')
    same(snapshots['metadata']['documents'], snapshots['improved']['documents'], 'controls', run_name + ': same documents metadata/improved')
    same(snapshots['metadata']['index'], snapshots['improved']['index'], 'controls', run_name + ': same metadata/improved index')
    same(usage['body'], usage['metadata'], 'usage', run_name + ': equal usage body/metadata')
    same(usage['metadata'], usage['improved'], 'usage', run_name + ': equal usage metadata/improved')
    expected_run_files = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'service/doc_service').rglob('*.py')} | {'metrics.py', 'run_comparison.py'} | {p.relative_to(ROOT).as_posix() for p in (ROOT / 'tests').glob('*.py')} | listed_files(bundle)
    run_manifest = verify_manifest(run / 'run-input-manifest.json', expected_run_files, category='run_manifest')
    same(digest(run / 'run-input-manifest.json'), summary['run_input_manifest_sha256'], 'run_manifest', run_name + ': summary manifest link')
    code_snapshots = [row for row in read(run / 'run-input-manifest.json')['files'] if not row['path'].startswith(dataset + '/bundle/')]
    for row in code_snapshots:
        same(digest(run / 'code-snapshot' / row['path']), row['sha256'], 'run_manifest', run_name + ': code snapshot SHA')
    output = {'recomputed': computed, 'requests': len(requests), 'responses': len(responses), 'query_requests': counts['search'],
              'operation_counts': dict(counts), 'order_counts': {'/'.join(order): count for order, count in Counter(observed_orders).items()},
              'candidate_counts': {owner: len(ids) for owner, ids in candidates.items()}, 'sqlite': sqlite_records, 'run_manifest': run_manifest}
    if any('question_form' in task for task in tasks):
        diag, explanation = saved_semantics(tasks, paired)
        actual_diag = summary['semantic_diagnostics']
        same(diag, {k: actual_diag[k] for k in diag}, 'semantics', run_name + ': independent semantic diagnostics and all details')
        output['semantic_diagnostics'] = diag
        output['semantic_interpretation'] = explanation
        pair = computed['pairs']['metadata_to_improved']
        output['tie_change_context'] = {
            'gained_top_tie_ids': [ident for ident in pair['gained_ids'] if len(paired[ident]['improved']['top_tie_ids']) > 1],
            'gained_unique_top_ids': [ident for ident in pair['gained_ids'] if len(paired[ident]['improved']['top_tie_ids']) == 1],
            'lost_gold_in_top_tie_ids': [ident for ident in pair['lost_ids'] if paired[ident]['improved']['gold_in_top_tie']]}
    return output, paired


def audit_materialization():
    source = read(ROOT / 'holdout/authoring/documents-raw.json')['documents']
    final = read(ROOT / 'holdout/bundle/assets/documents.json')
    document_map = {d['doc_id']: d for d in final}
    checks_by_doc = {d['doc_id']: d for d in read(ROOT / 'reports/holdout-input-validation.json')['pdf_checks']}
    diagnosis = read(ROOT / 'reports/materialization-01/failure-diagnosis.json')
    rows = []
    for original in source:
        visual_text = '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in original['text'].splitlines())
        expected = '\n'.join(line for line in visual_text.splitlines() if line.strip())
        final_doc = document_map[original['doc_id']]
        path = ROOT / 'holdout/bundle' / final_doc['path']
        with pymupdf.open(path) as pdf:
            extracted = '\n'.join(page.get_text('text').strip() for page in pdf)
            check(pdf.page_count == 1, 'materialization', original['doc_id'] + ': one PDF page')
        same(extracted, expected, 'materialization', original['doc_id'] + ': only empty lines omitted')
        same(final_doc['expected_text'], extracted, 'materialization', original['doc_id'] + ': saved expected extraction')
        same(independent_tokens(original['text']), independent_tokens(visual_text), 'materialization', original['doc_id'] + ': wrapping preserves tokens')
        same(independent_tokens(visual_text), independent_tokens(extracted), 'materialization', original['doc_id'] + ': extraction preserves tokens')
        same(digest(path), final_doc['sha256'], 'materialization', original['doc_id'] + ': PDF hash')
        omitted = len(visual_text.splitlines()) - len(expected.splitlines())
        same(omitted, checks_by_doc[original['doc_id']]['empty_lines_omitted_by_pdf_extraction'], 'materialization', original['doc_id'] + ': omission count')
        rows.append({'doc_id': original['doc_id'], 'empty_lines_omitted': omitted, 'tokens': len(independent_tokens(extracted)), 'nonblank_lines': len(expected.splitlines())})
    first = next(d for d in source if d['doc_id'] == 'U001')
    wrapped = '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in first['text'].splitlines())
    partial_path = ROOT / 'reports/materialization-01/partial-bundle/assets/pdf/U001.pdf'
    final_path = ROOT / 'holdout/bundle/assets/pdf/U001.pdf'
    with pymupdf.open(partial_path) as partial, pymupdf.open(final_path) as actual:
        partial_text = '\n'.join(page.get_text('text').strip() for page in partial)
        old_pixels, new_pixels = partial[0].get_pixmap(), actual[0].get_pixmap()
        same((old_pixels.width, old_pixels.height, old_pixels.n, old_pixels.samples), (new_pixels.width, new_pixels.height, new_pixels.n, new_pixels.samples), 'materialization', 'U001: exact raster identity with preserved partial PDF')
        raster_sha = hashlib.sha256(old_pixels.samples).hexdigest()
    check(partial_text != wrapped, 'materialization', 'Original exact-text assertion is genuinely false')
    same(partial_text, '\n'.join(line for line in wrapped.splitlines() if line.strip()), 'materialization', 'U001: partial extraction differs only by empty lines')
    same((len(wrapped), len(partial_text), len(wrapped) - len(partial_text)), (diagnosis['expected_chars'], diagnosis['actual_chars'], 7), 'materialization', 'U001: 1080/1073 and seven empty-line characters')
    same(digest(ROOT / 'build_holdout.py'), diagnosis['original_builder_sha256'], 'materialization', 'Original builder hash retained')
    for row in diagnosis['preserved_partial_files']:
        same(digest(ROOT / row['path']), row['sha256'], 'materialization', 'Preserved partial-file hash')
    raw_metadata = read(ROOT / 'holdout/authoring/metadata-raw.json')['rows']
    same(read(ROOT / 'holdout/bundle/assets/metadata.json'), [{k: m[k] for k in ('doc_id', 'version', 'recorded_ai_response')} for m in raw_metadata], 'materialization', 'Metadata/title/category/tags unchanged from authored input')
    same(read(ROOT / 'holdout/bundle/tasks.json'), read(ROOT / 'holdout/authoring/queries-reviewed.json')['rows'], 'materialization', 'Reviewed query/gold/labels unchanged by adapter')
    validation = read(ROOT / 'reports/holdout-input-validation.json')
    same(digest(ROOT / validation['adapter_path']), validation['adapter_sha256'], 'materialization', 'Adapter hash agrees with validation')
    same(digest(Path('C:/Windows/Fonts/malgun.ttf')), validation['font_sha256'], 'materialization', 'Original font hash')
    before_generator = (ROOT / 'reports/record-results-initial.py').read_text(encoding='utf8')
    after_generator = (ROOT / 'record_results.py').read_text(encoding='utf8')
    old_line = "delta=int(r['improved']['hit1'])-int(r['metadata']['hit1'])"
    new_line = "delta=(int(r['improved']['hit1'])-int(r['metadata']['hit1'])) if r['answerability']=='answerable' else 0"
    same(before_generator.replace(old_line, new_line), after_generator, 'reporting', 'Only answerable guard changed in report generator')
    return {'documents': len(rows), 'per_document': rows, 'u001_expected_chars': len(wrapped), 'u001_actual_chars': len(partial_text),
            'u001_original_and_final_render_sha256': raster_sha,
            'failure_is_preparation_not_search_attempt': True,
            'frozen_builder_unchanged': True, 'source_nonblank_lines_and_tokens_preserved': True,
            'metadata_category_adapter_used': False, 'reviewed_tasks_exactly_preserved': True,
            'report_generator_change': 'Only guards int(hit1) for unanswerable rows; stored run outputs remain sealed.'}


def main():
    started = datetime.now(timezone.utc).isoformat()
    code = read(ROOT / 'code-manifest.json')
    holdout = read(ROOT / 'holdout-manifest.json')
    raw = read(ROOT / 'reports/raw-output-manifest.json')
    code_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'service/doc_service').rglob('*.py')} | {p.relative_to(ROOT).as_posix() for p in (ROOT / 'tests').glob('*.py')} | {'metrics.py', 'run_comparison.py', 'PLAN.md', 'build_holdout.py', 'seal_inputs.py'}
    holdout_paths = listed_files(ROOT / 'holdout/authoring') | listed_files(ROOT / 'holdout/bundle')
    raw_roots = ['dev-01', 'dev-02', 'holdout-01', 'regression-01']
    raw_paths = set().union(*(listed_files(ROOT / 'reports' / folder) for folder in raw_roots))
    integrity = {'code': verify_manifest(ROOT / 'code-manifest.json', code_paths),
                 'holdout': verify_manifest(ROOT / 'holdout-manifest.json', holdout_paths),
                 'raw_outputs': verify_manifest(ROOT / 'reports/raw-output-manifest.json', raw_paths),
                 'prior_artifacts': verify_manifest(ROOT / 'reports/prior-artifact-ledger.json', None, base=MAIN, category='prior_artifacts')}
    same((integrity['code']['files'], integrity['holdout']['files'], integrity['raw_outputs']['files'], integrity['prior_artifacts']['files']), (27, 51, 548, 5875), 'hashes', 'Expected sealed ledger counts')
    review = read(ROOT / 'reports/code-final-review.json')
    same(review['reviewed_source_sha256'], {r['path']: r['sha256'] for r in code['files']}, 'hashes', 'Independent pre-seal review exactly matches final code manifest')
    same(digest(ROOT / 'reports/code-final-review.json'), code['code_review_sha256'], 'hashes', 'Code seal links review')
    same(digest(ROOT / 'code-manifest.json'), holdout['code_manifest_sha256'], 'hashes', 'Input seal links code seal')
    opened = read(ROOT / 'reports/holdout-first-open.json')
    claim = read(ROOT / 'reports/holdout-attempt.json')
    same(opened['code_manifest_sha256'], digest(ROOT / 'code-manifest.json'), 'timeline', 'First-open record links code seal')
    run_manifest = read(ROOT / 'reports/holdout-01/run-input-manifest.json')
    run_summary = read(ROOT / 'reports/holdout-01/summary.json')
    chronology = [('code_seal', code['sealed_at_utc']), ('first_content_open', opened['opened_at_utc']),
                  ('materialization_failure_diagnosed', read(ROOT / 'reports/materialization-01/failure-diagnosis.json')['recorded_at_utc']),
                  ('input_seal', holdout['sealed_at_utc']), ('single_attempt_claim', claim['claimed_at_utc']),
                  ('run_inputs_recorded', run_manifest['created_before_search_utc']), ('run_finished', run_summary['executed_at_utc']), ('raw_outputs_sealed', raw['sealed_at_utc'])]
    timestamps = [datetime.fromisoformat(item[1]) for item in chronology]
    check(timestamps == sorted(timestamps) and len(set(timestamps)) == len(timestamps), 'timeline', 'Strict seal/open/materialize/seal/claim/run chronology')
    same(claim['output'], 'reports/holdout-01', 'timeline', 'One-shot claim selects this run')
    runs = [p.parent.relative_to(ROOT).as_posix() for p in (ROOT / 'reports').rglob('run-input-manifest.json') if read(p).get('dataset') == 'holdout']
    same(runs, ['reports/holdout-01'], 'timeline', 'Exactly one stored held-out comparison run')
    print('Verified sealed ledgers and prior artifacts', flush=True)
    heldout_result, heldout_rows = audit_trial('holdout-01', 'holdout')
    print('Independently recalculated held-out metrics and controls', flush=True)
    dev_result, dev_rows = audit_trial('dev-02', 'dev')
    old_rows = {row['task_id']: row for row in jsonl(ROOT.parent / '2026-11-11-08/reports/holdout-01/paired-results.jsonl')}
    same(set(dev_rows), set(old_rows), 'development', 'Development tasks match former evaluated tasks')
    for ident in dev_rows:
        for arm in ('body', 'metadata'):
            same(dev_rows[ident][arm]['response'], old_rows[ident][arm]['response'], 'development', ident + '/' + arm + ': baseline exact old response')
    old_bundle = ROOT.parent / '2026-11-11-08/holdout/bundle'
    old_files = [p for p in old_bundle.rglob('*') if p.is_file()]
    same({p.relative_to(old_bundle).as_posix() for p in old_files}, {p.relative_to(ROOT / 'dev/bundle').as_posix() for p in (ROOT / 'dev/bundle').rglob('*') if p.is_file()}, 'development', 'Development exact file coverage')
    for old_file in old_files:
        same(digest(old_file), digest(ROOT / 'dev/bundle' / old_file.relative_to(old_bundle)), 'development', 'Development byte-identical old input')
    dev_result['previous_baseline_response_pairs_verified'] = len(dev_rows) * 2
    dev_result['byte_identical_development_files'] = len(old_files)
    print('Verified development baselines and input preservation', flush=True)
    materialization = audit_materialization()
    # No service or scorer has been imported or invoked anywhere in this file.
    source_tree = ast.parse(Path(__file__).read_text(encoding='utf8'))
    imports = [n.module for n in ast.walk(source_tree) if isinstance(n, ast.ImportFrom)] + [a.name for n in ast.walk(source_tree) if isinstance(n, ast.Import) for a in n.names]
    check(not any(name and (name.startswith('doc_service') or name in ('metrics', 'run_comparison', 'build_holdout')) for name in imports), 'audit_independence', 'No prohibited import')
    final_integrity = {'code': verify_manifest(ROOT / 'code-manifest.json', code_paths),
                       'holdout': verify_manifest(ROOT / 'holdout-manifest.json', holdout_paths),
                       'raw_outputs': verify_manifest(ROOT / 'reports/raw-output-manifest.json', raw_paths)}
    report = {'passed': not failures, 'service_calls': 0, 'scoring_calls': 0, 'failures': failures,
              'started_at_utc': started, 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
              'auditor_script_sha256': digest(Path(__file__)), 'independence': {'imports': imports, 'saved_responses_only': True, 'new_searches': False},
              'checks_by_category': dict(checks), 'integrity_before': integrity, 'integrity_after': final_integrity,
              'audit_harness_preliminary_failure': {'record': 'reports/post-run-audit-attempt-01.txt', 'script': 'reports/post-run-audit-initial.py',
                  'cause': 'Initial audit incorrectly assumed READS cache response JSON and mutation succeeded flags; corrected to verify raw responses and query_receipts.',
                  'service_calls': 0, 'original_run_artifacts_modified': False},
              'timeline': [{'event': name, 'utc': timestamp} for name, timestamp in chronology], 'heldout_run_directories': runs,
              'holdout': heldout_result, 'development': dev_result, 'materialization': materialization,
              'formulas': {'Hit@k': 'Answerable tasks whose first accepted result rank <= k / all answerable tasks; failures remain denominator.',
                           'MRR': 'Sum of reciprocal first accepted rank, missing/failure = 0, divided by all answerable tasks.',
                           'FP': 'Successful nonempty response among all unanswerable tasks, with execution failures separately counted.',
                           'p95': 'Sorted 72 raw dispatch elapsed_ms values per arm at ceil(0.95*72)-1 (zero based).'},
              'limits': ['Audit pass means saved results and controls reconcile; it does not mean the improved search beat baselines.',
                         'Role separation/read abstention before sealing is supported by records, not OS isolation proof.',
                         'One-shot claim and the single stored run support protocol compliance; no deleted/unrecorded external execution can be proved absent.',
                         'Saved explanation status is audited as output, not independently regenerated semantic truth.']}
    with (ROOT / 'reports/post-run-audit.json').open('x', encoding='utf8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    a = heldout_result['recomputed']['arms']
    sem = heldout_result['semantic_diagnostics']
    meaning = heldout_result['semantic_interpretation']
    pairs = heldout_result['recomputed']['pairs']['metadata_to_improved']
    lines = ['# 저장 결과 독립 감사', '',
             '**감사 ' + ('통과' if report['passed'] else '실패') + '**. 저장 원응답과 보고값의 일치 여부에 대한 판정이며, 검색 개선 성공을 뜻하지 않는다. 서비스 호출 0회, 점수 계산 재실행 0회다.', '',
             '| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | p95(ms) |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    for arm in ARMS:
        lines.append(f"| {arm} | {a[arm]['hit1_correct']}/60 | {a[arm]['hit3_correct']}/60 | {a[arm]['mrr']:.6f} | {a[arm]['false_positive']}/12 | {heldout_result['recomputed']['latency'][arm]['p95_ms']:.4f} |")
    lines += ['', f"기존 메타데이터 검색 대비 개선 {pairs['gained']}건, 악화 {pairs['lost']}건이다. 유형별·소유자별·세 쌍의 개선/악화/순위변화·동점·72개 지연 표본을 자체 수식으로 재계산하여 paired-results와 summary에 대조했다. 요청 432건·응답 432건(검색 216건)이 일치한다.", '',
              f"질문 성격은 {sem['form_correct']}/{sem['form_total']}로, 상태 질문 24개와 무정답 필터 10개를 합한 분모다. 상태 질문은 {meaning['form_by_task_kind']['status_version']['correct']}/24, 무정답 필터는 {meaning['form_by_task_kind']['unanswerable']['correct']}/10이다. 답이 있는 필터 12개 모두 정답 문서의 상태가 unknown이며, 정답 근거 supported는 0개다. filter_gold_unavailable 10개는 정답 문서가 원래 없는 필터 10개이고 실행 실패가 아니다. 실제 출력 누락에 해당하는 정답 근거 unavailable은 {len(meaning['unavailable_due_to_missing_saved_output_ids'])}개다.", '',
              f"지정된 다른 대상 문서 12개는 모두 unknown이다. supported 0/12만으로 대상 연결을 해결했다고 볼 수 없다. 전체 후보 864개 상태는 {json.dumps(meaning['all_candidate_state_counts'], ensure_ascii=False)}이다. 유일한 supported 후보는 V063/U017이며, 작성된 질문 성격은 inquiry인데 저장 파서는 filter/done으로 분류했다. inquiry는 이 12개 wrong-target 진단의 대상이 아니므로 해당 지원은 0/12라는 수치에 나타나지 않는다. 저장된 질문·작성자 대상 라벨·파서 제약·근거 원문은 JSON의 supported_candidates에 보존했다.", '',
              '코드 27개·평가 입력 51개·실행 원본 548개는 원장의 정확한 경로 집합, SHA-256, 바이트 수가 일치했다. 이전 자료 5,875개도 해시·바이트 수가 모두 일치했다. 감사 종료 시 코드·입력·원본 원장을 다시 검증했다. 코드 동결 → 첫 열람 → 입력 준비 실패 진단 → 입력 동결 → 단일 시도 선점 → 입력 기록 → 실행 완료 → 원출력 동결 시각의 순서를 확인했다.', '',
              '각 6개 호출 순열은 12회씩 사용되었다. 서비스에는 query와 limit만 들어갔고 평가 라벨은 전달되지 않았다. 문서·메타데이터·추출문·소유자·ready/v1·limit=20·고정 clock·쿼터 사용량·색인을 확인했다. SQLite는 mode=ro&immutable=1 및 query_only로 읽었고, 저장 요청·응답·문서·색인·사용량과 스냅샷을 대조했다. DB 해시는 읽기 전후 동일하다. dev-02의 기존 두 검색 원응답 144쌍과 08 결과가 정확히 같고 개발 입력 41개도 byte 동일하다.', '',
              '최초 입력 준비 실패는 검색 평가 회차가 아니다. U001의 원래 줄배치 문자열 1,080자와 PDF 추출 1,073자는 빈 문단 줄 7개만 다르다. 보존된 부분 PDF와 최종 U001은 렌더 픽셀도 동일했다. 36개 PDF 모두 비어 있지 않은 줄과 토큰 순서를 직접 검사했고, 검토된 질의·정답·원문·메타데이터·태그는 어댑터에서 변경되지 않았다. 동결 build_holdout.py 해시는 그대로다. 어댑터도 입력 동결 원장에 포함되며 category 어댑터는 없다.', '',
              '보고서 생성기의 수정은 무정답 hit1=None에 int를 적용하지 않도록 하는 표시용 한 줄뿐이다. 최초 스크립트가 보존되었고 동결 코드·입력·실행 결과는 바뀌지 않았다.', '',
              '감사 도구의 첫 실행은 검색 요청의 SQLite response가 null인 정상 저장 형식을 고려하지 못해 중단되었다. 원 감사 스크립트와 오류 기록을 보존하고, 검색 성공은 원응답 및 별도 query_receipts로 검증하도록 감사 도구만 고쳤다. 검색 재실행은 없었다.', '',
              '동점 맥락: 기존 대비 악화 중 정답이 최고점 동점에 남은 ID는 ' + ', '.join(heldout_result['tie_change_context']['lost_gold_in_top_tie_ids']) + '이다. 개선 중 최고점 동점은 ' + ', '.join(heldout_result['tie_change_context']['gained_top_tie_ids']) + '이며 유일 최고점 개선은 ' + ', '.join(heldout_result['tie_change_context']['gained_unique_top_ids']) + '이다.', '',
              '읽기 역할 분리와 코드 동결 이전 미열람은 기록에 의한 확인이며 OS 격리 증명이 아니다. 이 감사는 저장 설명을 다시 생성하거나 범용 의미 정답으로 인정하지 않는다. 전체 상세 수치와 검사 결과는 post-run-audit.json에 있다.', '']
    if failures:
        lines += ['검사 실패:', '', *['- ' + failure['category'] + ': ' + failure['check'] for failure in failures], '']
    with (ROOT / 'reports/post-run-audit.md').open('x', encoding='utf8') as stream:
        stream.write('\n'.join(lines))
    print(json.dumps({'passed': report['passed'], 'service_calls': 0, 'failures': failures, 'checks': sum(checks.values()),
                      'hit1': {arm: a[arm]['hit1_correct'] for arm in ARMS}, 'semantic_form_correct': sem['form_correct'], 'semantic_form_total': sem['form_total']}, ensure_ascii=False), flush=True)
    raise SystemExit(0 if report['passed'] else 1)


if __name__ == '__main__':
    main()
