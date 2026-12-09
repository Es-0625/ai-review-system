"""Independent read-only audit of saved runs; standard library only.

No service/application imports, dispatch, searches, trial reruns, or edits to
source, gold, inputs, or original responses. Only new audit reports are written.
"""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path
import sqlite3
import textwrap
import unicodedata

ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')
CHECKS = {}
FAILURES = []


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def sha(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def check(name, condition, detail=None):
    value = {'passed': bool(condition)}
    if detail is not None:
        value['detail'] = detail
    CHECKS[name] = value
    if not condition:
        FAILURES.append({'check': name, 'detail': detail})
    return bool(condition)


def exact_close(actual, expected):
    if isinstance(actual, bool) or isinstance(expected, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(actual, expected, rel_tol=0, abs_tol=1e-12)
    if isinstance(actual, dict) and isinstance(expected, dict):
        return set(actual) == set(expected) and all(exact_close(actual[key], expected[key]) for key in actual)
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(exact_close(a, b) for a, b in zip(actual, expected))
    return actual == expected


def token_list(text):
    return [part for part in unicodedata.normalize('NFKC', text).lower().split() if part != '문서']


def verify_manifest(label, path, expected_paths=None):
    manifest = read(path)
    paths = [row['path'] for row in manifest['files']]
    check(label + '.unique_paths', len(paths) == len(set(paths)), {'files': len(paths)})
    if expected_paths is not None:
        check(label + '.complete_file_set', set(paths) == set(expected_paths),
              {'missing': sorted(set(expected_paths) - set(paths)), 'extra': sorted(set(paths) - set(expected_paths))})
    wrong = []
    for row in manifest['files']:
        target = (ROOT / row['path']).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            wrong.append({'path': row['path'], 'reason': 'missing_or_outside_root'})
            continue
        if sha(target) != row['sha256'] or ('bytes' in row and target.stat().st_size != row['bytes']):
            wrong.append({'path': row['path'], 'reason': 'hash_or_size_mismatch'})
    check(label + '.hashes_and_sizes', not wrong, wrong)
    return manifest


def recursive_diff(old, new, path=''):
    if type(old) is not type(new):
        return [{'path': path, 'before': old, 'after': new}]
    if isinstance(old, dict):
        changes = []
        for key in sorted(set(old) | set(new)):
            child = path + '/' + str(key)
            if key not in old:
                changes.append({'path': child, 'added': new[key]})
            elif key not in new:
                changes.append({'path': child, 'removed': old[key]})
            else:
                changes.extend(recursive_diff(old[key], new[key], child))
        return changes
    if isinstance(old, list):
        if len(old) != len(new):
            return [{'path': path, 'reason': 'list_length_changed'}]
        return [change for index, (a, b) in enumerate(zip(old, new)) for change in recursive_diff(a, b, path + '/' + str(index))]
    return [] if old == new else [{'path': path, 'before': old, 'after': new}]


def derive_result(task, response):
    ok = response['ok'] is True
    results = response['data']['results'] if ok else []
    gold = set(task['accepted_document_ids'])
    positive = task['answerability'] == 'answerable'
    ranks = [index + 1 for index, result in enumerate(results) if result['doc_id'] in gold]
    rank = min(ranks) if ranks else None
    top = [result['doc_id'] for result in results if result['score'] == results[0]['score']] if results else []
    return {'execution_ok': ok, 'rank': rank, 'hit1': bool(ok and rank == 1) if positive else None,
            'hit3': bool(ok and rank is not None and rank <= 3) if positive else None,
            'rr': 1 / rank if rank else 0, 'result_count': len(results),
            'correct_empty': bool(ok and not results) if not positive else None,
            'false_positive': bool(ok and results) if not positive else None,
            'top_tie_ids': top, 'gold_in_top_tie': bool(gold.intersection(top))}


def aggregate(rows):
    positive = [row for row in rows if row['answerability'] == 'answerable']
    negative = [row for row in rows if row['answerability'] == 'unanswerable']
    count = len(positive)
    output = {'answerable_total': count, 'unanswerable_total': len(negative), 'arms': {}, 'pairs': {}}
    for arm in ARMS:
        hit1 = sum(row[arm]['rank'] == 1 for row in positive)
        hit3 = sum(row[arm]['rank'] is not None and row[arm]['rank'] <= 3 for row in positive)
        output['arms'][arm] = {
            'hit1_correct': hit1, 'hit3_correct': hit3,
            'mrr': sum(1 / row[arm]['rank'] if row[arm]['rank'] else 0 for row in positive) / count if count else None,
            'gold_retrieved': sum(row[arm]['rank'] is not None for row in positive),
            'correct_empty': sum(bool(row[arm]['correct_empty']) for row in negative),
            'false_positive': sum(bool(row[arm]['false_positive']) for row in negative),
            'execution_failures': sum(not row[arm]['execution_ok'] for row in rows),
            'top_tie_count': sum(len(row[arm]['top_tie_ids']) > 1 for row in positive),
            'gold_in_top_tie': sum(row[arm]['gold_in_top_tie'] for row in positive),
            'hit1_rate': hit1 / count if count else None, 'hit3_rate': hit3 / count if count else None}
    for first, last in (('body', 'metadata'), ('body', 'improved'), ('metadata', 'improved')):
        gained = [row['task_id'] for row in positive if row[first]['rank'] != 1 and row[last]['rank'] == 1]
        lost = [row['task_id'] for row in positive if row[first]['rank'] == 1 and row[last]['rank'] != 1]
        output['pairs'][first + '_to_' + last] = {
            'gained_ids': gained, 'lost_ids': lost, 'gained': len(gained), 'lost': len(lost),
            'unchanged': count - len(gained) - len(lost),
            'delta_percentage_points': 100 * (len(gained) - len(lost)) / count if count else None,
            'rank_improved': [row['task_id'] for row in positive if row[last]['rr'] > row[first]['rr']],
            'rank_worsened': [row['task_id'] for row in positive if row[last]['rr'] < row[first]['rr']]}
    return output


def audit_adapter():
    raw_path = ROOT / 'holdout/authoring/metadata-raw.json'
    adapted_path = ROOT / 'holdout/authoring/metadata-service.json'
    raw, adapted = read(raw_path), read(adapted_path)
    categories_ast = ast.parse((ROOT / 'service/doc_service/provider.py').read_text(encoding='utf-8'))
    categories = next(ast.literal_eval(node.value) for node in categories_ast.body if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == 'CATEGORIES' for target in node.targets))
    audit_record = adapted.get('service_adapter')
    stripped = {key: value for key, value in adapted.items() if key != 'service_adapter'}
    changes = recursive_diff(raw, stripped)
    row_changes = []
    for change in changes:
        parts = change['path'].split('/')
        if len(parts) == 5 and parts[1] == 'rows' and parts[3:] == ['recorded_ai_response', 'category']:
            row_changes.append({'doc_id': raw['rows'][int(parts[2])]['doc_id'], 'field': 'recorded_ai_response.category',
                                'before': change['before'], 'after': change['after']})
    check('adapter.only_six_category_fields', len(changes) == len(row_changes) == 6 and all(
          change['before'] == '계약서' and change['after'] == '미분류' for change in row_changes), row_changes)
    check('adapter.only_added_top_level_audit_record', set(adapted) == set(raw) | {'service_adapter'})
    check('adapter.original_rows_and_order_preserved', len(raw['rows']) == len(adapted['rows']) == 36
          and [row['doc_id'] for row in raw['rows']] == [row['doc_id'] for row in adapted['rows']])
    check('adapter.all_rows_valid_category_after', all(row['recorded_ai_response']['category'] in categories for row in adapted['rows']))
    check('adapter.six_invalid_original_categories', sum(row['recorded_ai_response']['category'] not in categories for row in raw['rows']) == 6)
    check('adapter.audit_record_matches_diff', audit_record['changes'] == row_changes and audit_record['raw_sha256'] == sha(raw_path))
    exported = read(ROOT / 'holdout/bundle/assets/metadata.json')
    check('adapter.bundle_export_is_exact_projection', exported == [{key: row[key] for key in ('doc_id', 'version', 'recorded_ai_response')} for row in adapted['rows']])
    source_tasks = read(ROOT / 'holdout/authoring/queries-reviewed.json')['rows']
    check('adapter.queries_and_gold_copied_exactly', source_tasks == read(ROOT / 'holdout/bundle/tasks.json'))
    source_docs = read(ROOT / 'holdout/authoring/documents-raw.json')['documents']
    bundle_docs = read(ROOT / 'holdout/bundle/assets/documents.json')
    rebuilt_text = {doc['doc_id']: '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False))
                                               for line in doc['text'].splitlines()) for doc in source_docs}
    check('adapter.document_text_only_expected_wrapping', len(source_docs) == len(bundle_docs) == 36 and all(
          doc['expected_text'] == rebuilt_text[doc['doc_id']] for doc in bundle_docs))
    token_preserved = all(token_list(doc['text']) == token_list(rebuilt_text[doc['doc_id']]) for doc in source_docs)
    check('adapter.original_author_tokens_preserved', token_preserved)
    wrapped_document_count = sum(doc['text'] != rebuilt_text[doc['doc_id']] for doc in source_docs)
    materialization = verify_manifest('materialization', ROOT / 'reports/materialization-manifest.json',
                                      ['materialize_holdout_v2.py', 'holdout/authoring/metadata-raw.json', 'holdout/authoring/metadata-service.json'])
    failure = read(ROOT / 'reports/holdout-materialization-01-failure.json')
    validation = read(ROOT / 'reports/holdout-input-validation.json')
    check('adapter.failure_record_matches_changes', failure['affected_rows'] == row_changes and failure['stage'] == 'validate_metadata'
          and failure['status'] == 'failed_before_pdf_or_search' and failure['error_code'] == 'INVALID_METADATA')
    check('adapter.materialization_success_record_matches', validation['passed'] and validation['materialization_attempt'] == 2
          and validation['category_adapter_changes'] == row_changes and validation['search_trials_so_far'] == 0)
    adapter_ast = ast.parse((ROOT / 'materialize_holdout_v2.py').read_text(encoding='utf-8'))
    main = next(node for node in adapter_ast.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
    transform = next(node for node in main.body if isinstance(node, ast.For))
    decision = ast.unparse(transform)
    check('adapter.transformation_not_label_or_score_driven',
          'category not in CATEGORIES' in decision and "category == '계약서'" in decision
          and not any(word in decision for word in ('accepted_document_ids', 'query', 'intent', 'rank', 'score', 'response[')), decision)
    calls = [ast.unparse(node.func) for node in ast.walk(adapter_ast) if isinstance(node, ast.Call)]
    check('adapter.no_service_or_search_execution', not any(name in ('Service', 'Trial') or name.endswith('.dispatch') or name.endswith('.execute') for name in calls))
    dev_runtime, held_runtime = read(ROOT / 'dev/bundle/runtime-contract.json'), read(ROOT / 'holdout/bundle/runtime-contract.json')
    check('adapter.same_runtime_contract', {k: v for k, v in dev_runtime.items() if k not in ('runtime_id', 'scope')}
          == {k: v for k, v in held_runtime.items() if k not in ('runtime_id', 'scope')})
    return {'category_changes': row_changes, 'service_input_field_changes': 6, 'top_level_audit_record_added': 'service_adapter',
            'original_sha256': sha(raw_path), 'adapted_sha256': sha(adapted_path), 'adapter_sha256': sha(ROOT / 'materialize_holdout_v2.py'),
            'metadata_titles_tags_grounding_and_order_unchanged': len(changes) == 6, 'manifest_timestamp': materialization['sealed_at_utc'],
            'original_author_tokens_preserved': token_preserved, 'documents_with_layout_text_different_from_author_text': wrapped_document_count,
            'finding': 'Only the unsupported enum is transformed; no query/gold/scoring decision is used by this transformation.',
            'limits': ['The category token changes, so zero ranking effect is not claimed.',
                       'Layout wrapping preserves tokens but not necessarily original line boundaries; search clause segmentation treats newlines as boundaries.',
                       'Unlogged earlier activity cannot be excluded by saved artifacts alone.',
                       'This review completed after the single recorded evaluation, not before it.']}


def audit_run(run_name, dataset, expected_n, expected_positive):
    run = ROOT / 'reports' / run_name
    bundle = ROOT / dataset / 'bundle'
    docs, tasks = read(bundle / 'assets/documents.json'), read(bundle / 'tasks.json')
    metadata = {row['doc_id']: row['recorded_ai_response'] for row in read(bundle / 'assets/metadata.json')}
    runtime = read(bundle / 'runtime-contract.json')
    requests, responses, paired = lines(run / 'requests.jsonl'), lines(run / 'responses.jsonl'), lines(run / 'paired-results.jsonl')
    summary, controls, usage = read(run / 'summary.json'), read(run / 'controls.json'), read(run / 'usage.json')
    check(run_name + '.task_counts_unique', len(tasks) == expected_n and len({task['task_id'] for task in tasks}) == expected_n
          and Counter(task['answerability'] for task in tasks) == {'answerable': expected_positive, 'unanswerable': 12})
    check(run_name + '.doc_counts_unique', len(docs) == len({doc['doc_id'] for doc in docs}) == 36)
    candidates = {owner: sorted(doc['doc_id'] for doc in docs if doc['owner'] == owner) for owner in sorted({doc['owner'] for doc in docs})}
    check(run_name + '.candidate_sets', candidates == controls['candidate_sets'] and all(len(ids) == len(set(ids)) == 12 for ids in candidates.values()))
    count = 216 + expected_n * 3
    check(run_name + '.request_response_counts', len(requests) == len(responses) == count == summary['public_requests'])
    check(run_name + '.continuous_sequences', [row['sequence'] for row in requests] == [row['sequence'] for row in responses] == list(range(1, count + 1)))
    raw, request_lookup = {}, {}
    correspondence = True
    for request, response in zip(requests, responses):
        req = request['request']
        correspondence &= (request['arm'], req['request_id']) == (response['arm'], response['request_id'])
        correspondence &= set(req) == {'request_id', 'token', 'op', 'args'}
        correspondence &= response['response']['request_id'] == req['request_id']
        correspondence &= set(response['response']) == {'request_id', 'ok', 'state', 'data', 'error'}
        key = (request['arm'], req['request_id'])
        correspondence &= key not in raw
        raw[key] = response
        request_lookup[key] = request
    check(run_name + '.request_response_identity_and_envelopes', correspondence)
    setup = [row for row in requests if row['request']['op'] != 'search']
    expected_setup = {(arm, op + '-' + doc['doc_id']) for arm in ARMS for doc in docs for op in ('ingest', 'process')}
    check(run_name + '.setup_exactly_once', len(setup) == 216 and {(row['arm'], row['request']['request_id']) for row in setup} == expected_setup
          and all(raw[row['arm'], row['request']['request_id']]['response']['ok'] for row in setup))
    check(run_name + '.all_setup_before_search', max(row['sequence'] for row in setup) < min(row['sequence'] for row in requests if row['request']['op'] == 'search'))
    paired_by_id = {row['task_id']: row for row in paired}
    check(run_name + '.all_queries_paired_once', len(paired) == len(paired_by_id) == expected_n and set(paired_by_id) == {task['task_id'] for task in tasks})
    derived, row_mismatches, response_mismatches, candidate_errors, request_errors = [], [], [], [], []
    orders, positions = Counter(), {arm: Counter() for arm in ARMS}
    for task in tasks:
        record = {'task_id': task['task_id'], 'actor': task['actor'], 'kind': task['kind'], 'answerability': task['answerability']}
        saved = paired_by_id[task['task_id']]
        if not all(saved.get(key) == value for key, value in task.items()):
            row_mismatches.append({'task_id': task['task_id'], 'reason': 'task_or_gold_changed'})
        search_rows = [request_lookup[arm, 'query-' + task['task_id']] for arm in ARMS]
        search_rows.sort(key=lambda row: row['sequence'])
        order = tuple(row['arm'] for row in search_rows)
        orders[order] += 1
        if list(order) != saved['order']:
            request_errors.append({'task_id': task['task_id'], 'reason': 'saved_order_mismatch'})
        for position, arm in enumerate(order, 1):
            positions[arm][position] += 1
        if not (all(row['request'] == search_rows[0]['request'] for row in search_rows)
                and search_rows[0]['request']['op'] == 'search'
                and search_rows[0]['request']['args'] == {'query': task['query'], 'limit': 20}
                and runtime['token_map'].get(search_rows[0]['request']['token']) == task['actor']):
            request_errors.append({'task_id': task['task_id'], 'reason': 'query_args_or_actor_or_arm_identity'})
        if not bool(task['accepted_document_ids']) == (task['answerability'] == 'answerable') or not set(task['accepted_document_ids']).issubset(candidates[task['actor']]):
            row_mismatches.append({'task_id': task['task_id'], 'reason': 'gold_owner_or_answerability'})
        for arm in ARMS:
            original = raw[arm, 'query-' + task['task_id']]
            response = original['response']
            result = response['data']['results'] if response['ok'] else []
            if response != saved[arm]['response'] or original['elapsed_ms'] != saved[arm]['elapsed_ms']:
                response_mismatches.append({'arm': arm, 'task_id': task['task_id']})
            valid = len(result) <= 20 and len(result) == len({row['doc_id'] for row in result})
            valid &= all(row['doc_id'] in candidates[task['actor']] and row['version'] == row['indexed_version'] == 1
                         and isinstance(row['score'], (int, float)) and math.isfinite(row['score']) and row['score'] > 0
                         and row['metadata'] == metadata[row['doc_id']] for row in result)
            valid &= result == sorted(result, key=lambda row: (-row['score'], row['doc_id']))
            if not valid:
                candidate_errors.append({'arm': arm, 'task_id': task['task_id']})
            record[arm] = derive_result(task, response)
            record[arm]['elapsed_ms'] = original['elapsed_ms']
            mismatches = [key for key, value in record[arm].items() if not exact_close(value, saved[arm].get(key))]
            if mismatches:
                row_mismatches.append({'arm': arm, 'task_id': task['task_id'], 'fields': mismatches})
        derived.append(record)
    check(run_name + '.raw_response_equals_paired', not response_mismatches, response_mismatches)
    check(run_name + '.rank_rr_hits_ties_and_task_gold', not row_mismatches, row_mismatches)
    check(run_name + '.no_gold_intent_kind_in_search_args_and_same_requests', not request_errors, request_errors)
    check(run_name + '.owner_version_ready_candidate_scores_limits_and_sort', not candidate_errors, candidate_errors)
    check(run_name + '.six_orders_balanced', orders == Counter({order: expected_n // 6 for order in permutations(ARMS)}), {'>'.join(k): v for k, v in orders.items()})
    check(run_name + '.each_arm_position_balanced', all(counts == Counter({1: expected_n // 3, 2: expected_n // 3, 3: expected_n // 3}) for counts in positions.values()))
    calculated = aggregate(derived)
    check(run_name + '.aggregate_and_pairs', exact_close(calculated, {key: summary[key] for key in calculated}))
    by_kind = {kind: aggregate([row for row in derived if row['kind'] == kind]) for kind in sorted({task['kind'] for task in tasks})}
    by_actor = {owner: aggregate([row for row in derived if row['actor'] == owner]) for owner in candidates}
    check(run_name + '.by_kind_all_metrics_and_pairs', exact_close(by_kind, summary['by_kind']))
    check(run_name + '.by_actor_all_metrics_and_pairs', exact_close(by_actor, summary['by_actor']))
    p95 = {arm: sorted(row[arm]['elapsed_ms'] for row in derived)[math.ceil(.95 * expected_n) - 1] for arm in ARMS}
    check(run_name + '.p95_nearest_rank_from_raw', all(exact_close(p95[arm], summary['latency'][arm]['p95_ms'])
          and summary['latency'][arm]['samples'] == expected_n for arm in ARMS), p95)
    before = {arm: read(run / (arm + '-before.json')) for arm in ARMS}
    for arm in ARMS:
        check(run_name + '.' + arm + '.before_after_state_equal', before[arm] == read(run / (arm + '-after.json')))
        actual_docs = before[arm]['documents']
        expected_docs = {doc['doc_id']: doc for doc in docs}
        correct = len(actual_docs) == len({doc['doc_id'] for doc in actual_docs}) == 36
        correct &= all(doc['owner_id'] == expected_docs[doc['doc_id']]['owner'] and doc['state'] == 'ready' and doc['version'] == 1
                       and doc['text'] == expected_docs[doc['doc_id']]['expected_text'] and doc['metadata'] == metadata[doc['doc_id']]
                       and doc['original_sha256'] == expected_docs[doc['doc_id']]['sha256'] for doc in actual_docs)
        check(run_name + '.' + arm + '.same_input_ready_v1_text_metadata', correct)
        index = {row['doc_id']: row for row in before[arm]['index']}
        valid_index = len(index) == len(before[arm]['index']) == 36
        for doc in actual_docs:
            content = doc['text'] if arm == 'body' else ' '.join([doc['text'], doc['metadata']['title'], doc['metadata']['category'], *doc['metadata']['tags']])
            valid_index &= index[doc['doc_id']] == {'owner_id': doc['owner_id'], 'doc_id': doc['doc_id'], 'version': 1, 'tokens': dict(Counter(token_list(content)))}
            blob = run / 'states' / arm / 'blobs' / doc['owner_id'] / (doc['original_sha256'] + '.pdf')
            valid_index &= sha(blob) == doc['original_sha256']
        check(run_name + '.' + arm + '.independent_index_and_original_blob_hash', valid_index)
        database = run / 'states' / arm / 'service.sqlite3'
        connection = sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)
        try:
            database_docs = [json.loads(row[0]) for row in connection.execute('SELECT data FROM documents ORDER BY rowid')]
            database_index = [json.loads(row[0]) for row in connection.execute('SELECT data FROM search_index ORDER BY rowid')]
            settings = dict(connection.execute('SELECT key,value FROM settings'))
            database_usage = list(connection.execute('SELECT owner_id,month,documents,queries FROM usage'))
            receipts = set(connection.execute('SELECT owner_id,request_id FROM query_receipts'))
        finally:
            connection.close()
        check(run_name + '.' + arm + '.readonly_sqlite_matches_snapshots', database_docs == actual_docs and database_index == before[arm]['index'])
        check(run_name + '.' + arm + '.sqlite_mode_clock_pin', settings['search_mode'] == arm and int(settings['clock']) == before[arm]['clock'])
        expected_receipts = {(row['actor'], 'query-' + row['task_id']) for row in derived if row[arm]['execution_ok']}
        check(run_name + '.' + arm + '.sqlite_query_receipts_once', receipts == expected_receipts)
        expected_usage = {owner: (12, sum(row['actor'] == owner and row[arm]['execution_ok'] for row in derived)) for owner in candidates}
        check(run_name + '.' + arm + '.sqlite_usage_matches_successful_unique_requests', len(database_usage) == 3
              and {owner: (doc_count, query_count) for owner, _, doc_count, query_count in database_usage} == expected_usage
              and all(usage[arm][owner]['monthly_documents'] == value[0] and usage[arm][owner]['monthly_queries'] == value[1] for owner, value in expected_usage.items()))
    check(run_name + '.same_documents_clock_metadata_across_arms', before['body']['documents'] == before['metadata']['documents'] == before['improved']['documents']
          and len({before[arm]['clock'] for arm in ARMS}) == 1 and before['metadata']['index'] == before['improved']['index'])
    check(run_name + '.same_usage_across_arms', usage['body'] == usage['metadata'] == usage['improved'])
    expected_run_files = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'service/doc_service').rglob('*.py')}
    expected_run_files |= {'metrics.py', 'run_comparison.py'} | {p.relative_to(ROOT).as_posix() for p in (ROOT / 'tests').glob('*.py')}
    code_paths = set(expected_run_files)
    expected_run_files |= {p.relative_to(ROOT).as_posix() for p in bundle.rglob('*') if p.is_file()}
    manifest = verify_manifest(run_name + '.run_manifest', run / 'run-input-manifest.json', expected_run_files)
    check(run_name + '.manifest_digest_in_summary', sha(run / 'run-input-manifest.json') == summary['run_input_manifest_sha256'])
    check(run_name + '.snapshot_code_set_and_hashes', {p.relative_to(run / 'code-snapshot').as_posix() for p in (run / 'code-snapshot').rglob('*') if p.is_file()} == code_paths
          and all(sha(run / 'code-snapshot' / path) == sha(ROOT / path) for path in code_paths))
    if dataset == 'dev':
        previous = {row['task_id']: row for row in lines(ROOT.parent / '2026-11-11-07/reports/run-01/paired-results.jsonl')}
        check(run_name + '.07_baselines_120_exact_responses', all(raw[arm, 'query-' + task['task_id']]['response'] == previous[task['task_id']][arm]['response'] for task in tasks for arm in ('body', 'metadata')))
    return {'recomputed': calculated, 'by_kind': by_kind, 'by_actor': by_actor, 'p95_ms': p95,
            'orders': {'>'.join(order): count for order, count in orders.items()},
            'per_query': [{'task_id': row['task_id'], 'actor': row['actor'], 'kind': row['kind'], 'answerability': row['answerability'],
                           **{arm: row[arm] for arm in ARMS}} for row in derived],
            'queries': expected_n, 'public_requests': count, 'run_started_at_utc': manifest['created_before_search_utc'],
            'run_completed_at_utc': summary['executed_at_utc']}


def main():
    existing = [ROOT / 'reports' / name for name in ('input-adapter-review.json', 'input-adapter-review.md', 'post-run-audit.json', 'post-run-audit.md')]
    if any(path.exists() for path in existing):
        raise FileExistsError('Audit outputs already exist; preserve them and choose a new revision')
    code_review = read(ROOT / 'reports/code-final-review.json')
    code = verify_manifest('code_seal', ROOT / 'code-manifest.json', code_review['reviewed_source_sha256'])
    check('code_seal.matches_independent_review_22', len(code['files']) == 22 and {row['path']: row['sha256'] for row in code['files']} == code_review['reviewed_source_sha256'])
    check('code_seal.review_document_hash', code['code_review_sha256'] == sha(ROOT / 'reports/code-final-review.json'))
    inputs = verify_manifest('heldout_input_seal', ROOT / 'holdout-manifest.json',
                             {p.relative_to(ROOT).as_posix() for folder in ('holdout/authoring', 'holdout/bundle')
                              for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts})
    raw = read(ROOT / 'reports/raw-output-manifest.json')
    raw_roots = {'/'.join(Path(row['path']).parts[:2]) for row in raw['files']}
    raw_expected = {p.relative_to(ROOT).as_posix() for root in raw_roots for p in (ROOT / root).rglob('*') if p.is_file()}
    raw = verify_manifest('raw_output_seal', ROOT / 'reports/raw-output-manifest.json', raw_expected)
    check('raw_output_seal.877_files', len(raw['files']) == 877)
    adapter = audit_adapter()
    runs = {name: audit_run(name, dataset, total, positive) for name, dataset, total, positive in (
        ('dev-03', 'dev', 60, 48), ('holdout-01', 'holdout', 72, 60))}
    first_open = read(ROOT / 'reports/holdout-first-open.json')
    materialization = read(ROOT / 'reports/materialization-manifest.json')
    code_digest = sha(ROOT / 'code-manifest.json')
    check('seal_chain.same_code_manifest', first_open['code_manifest_sha256'] == materialization['code_manifest_sha256'] == inputs['code_manifest_sha256'] == code_digest)
    times = {'development_completed': runs['dev-03']['run_completed_at_utc'], 'code_review': code_review['reviewed_at_utc'],
             'code_sealed': code['sealed_at_utc'], 'first_content_open': first_open['opened_at_utc'],
             'adapter_manifest': materialization['sealed_at_utc'], 'input_sealed': inputs['sealed_at_utc'],
             'heldout_run_started': runs['holdout-01']['run_started_at_utc'], 'heldout_run_completed': runs['holdout-01']['run_completed_at_utc'],
             'raw_output_sealed': raw['sealed_at_utc']}
    ordered_times = [datetime.fromisoformat(value.replace('Z', '+00:00')) for value in times.values()]
    check('seal_chain.recorded_timestamps_in_order', ordered_times == sorted(ordered_times), times)
    recorded_runs = [(path.parent.name, read(path)['dataset']) for path in (ROOT / 'reports').glob('*/run-input-manifest.json')]
    heldout_runs = [name for name, dataset in recorded_runs if dataset == 'holdout']
    check('single_recorded_heldout_trial', heldout_runs == ['holdout-01'], {'runs': recorded_runs, 'heldout': heldout_runs})
    check('adapter.same_adapted_metadata_in_three_actual_states', all(
          [doc['metadata'] for doc in read(ROOT / 'reports/holdout-01' / (arm + '-before.json'))['documents']]
          == [doc['metadata'] for doc in read(ROOT / 'reports/holdout-01/body-before.json')['documents']] for arm in ARMS))
    # Recheck seals after all read-only DB/response analysis to detect concurrent edits.
    check('end_of_audit.code_inputs_adapter_and_raw_hashes_still_match', all(sha(ROOT / row['path']) == row['sha256']
          for row in code['files'] + inputs['files'] + materialization['files'] + raw['files']))
    adapter_checks = {key: value for key, value in CHECKS.items() if key.startswith(('adapter.', 'materialization.', 'code_seal.', 'seal_chain.'))}
    adapter_report = {'passed': all(value['passed'] for value in adapter_checks.values()), 'service_calls': 0,
                      'reviewed_at_utc': datetime.now(timezone.utc).isoformat(), 'stage': 'post_run_read_only_review',
                      'checks': adapter_checks, 'details': adapter, 'frozen_code_files': 22,
                      'scope': 'Enum adapter only; source/metadata/gold export differences and sealed implementation. No semantic gold review.'}
    report = {'passed': not FAILURES, 'service_calls': 0, 'failures': FAILURES,
              'audited_at_utc': datetime.now(timezone.utc).isoformat(), 'audit_script_sha256': sha(Path(__file__).resolve()),
              'checks': CHECKS, 'runs': runs, 'adapter': adapter, 'timestamps': times,
              'independent_calculation': 'Standard-library implementation from raw responses and sealed task lists. No metrics.py/evaluate/summarize imports or calls.',
              'scope_limits': ['Single trial means one recorded heldout run in this workspace; unlogged external executions cannot be ruled out.',
                               'Input adapter review finished after the recorded evaluation; it is not a prior approval.',
                               'Gold semantics and real-world/statistical utility are outside this arithmetic/control audit.',
                               'gold_in_top_tie counts a gold in the highest-score group including a singleton; top_tie_count requires more than one item.']}
    for name, value in (('input-adapter-review.json', adapter_report), ('post-run-audit.json', report)):
        with (ROOT / 'reports' / name).open('x', encoding='utf-8') as file:
            json.dump(value, file, ensure_ascii=False, indent=2)
            file.write('\n')
    adapter_md = ['# 입력 어댑터 독립 검토', '', f"판정: {'통과' if adapter_report['passed'] else '불일치 발견'}. 서비스 호출 0회. 실제 검토 완료 시점은 단일 평가 실행 후이며 사전 승인으로 기록하지 않는다.", '',
                  '서비스 입력으로 전달되는 변경은 6개 문서의 `recorded_ai_response.category`가 `계약서`에서 `미분류`로 바뀐 것뿐이다. 원본은 보존되어 있고, 서비스용 사본에는 별도의 최상위 `service_adapter` 감사 기록도 추가되어 있다. 제목·태그·근거·문서 순서의 변경은 없으며 질의와 정답 목록은 reviewed 원본에서 그대로 복사됐다.', '',
                  '변경 문서: ' + ', '.join(change['doc_id'] for change in adapter['category_changes']) + '.', '',
                  '동결된 22개 구현 파일과 독립 코드 검토 해시가 일치한다. 어댑터는 기존 허용 enum에 없는 값 중 확인된 `계약서`만 `미분류`로 바꾸며, 이 결정에 질의·정답·점수·순위를 사용하지 않는다. 세 실제 비교군의 저장 상태에서 동일한 변환 메타데이터를 확인했다.', '',
                  f"원작성문과 조판문은 동일 문자열이라고 주장하지 않는다. {adapter['documents_with_layout_text_different_from_author_text']}개 문서는 조판 줄바꿈으로 문자열이 달라졌으며, 원작성문 토큰 보존과 조판 예상문 일치를 별도로 확인했다. 실제 서비스에 저장된 추출문은 조판 예상문과 비교했다. 줄바꿈을 절 경계로 쓰는 검색 규칙에는 조판 줄바꿈도 영향을 줄 수 있다.", '',
                  '기록 시각은 코드 동결 → 최초 내용 열람 → 어댑터 manifest → 입력 동결 → 단일 평가 → 원출력 봉인 순서와 일치한다. 분류 토큰 자체는 달라지므로 검색 결과에 영향이 전혀 없었다고 주장하지 않는다. 저장된 자료만으로 기록되지 않은 과거 활동까지 배제할 수는 없다.', '',
                  '상세 근거와 해시: `input-adapter-review.json`. 서비스·검색·입력 생성 재실행과 기존 파일 수정은 하지 않았다.', '']
    (ROOT / 'reports/input-adapter-review.md').write_text('\n'.join(adapter_md), encoding='utf-8')
    text = ['# 저장된 개발·평가 결과 독립 사후 감사', '', f"판정: {'통과' if report['passed'] else '불일치 발견'}. 서비스 호출 0회. {len(CHECKS)}개 확인 항목 중 {len(FAILURES)}개 불일치.", '',
            '동결된 tasks와 원 `responses.jsonl`에서 별도 계산했다. 생산 `metrics.py`, `evaluate`, `summarize` 함수는 가져오거나 호출하지 않았다. 서비스/검색 재실행, 코드·원응답·원정답 수정은 하지 않았다.', '',
            '| 실행 | 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 |', '|---|---|---:|---:|---:|---:|']
    for name, run in runs.items():
        result = run['recomputed']
        for arm, value in result['arms'].items():
            text.append(f"| {name} | {arm} | {value['hit1_correct']}/{result['answerable_total']} | {value['hit3_correct']}/{result['answerable_total']} | {value['mrr']:.10f} | {value['false_positive']}/{result['unanswerable_total']} |")
    text += ['', '전체·유형·계정별 Hit@1/Hit@3/MRR/회수/오탐/오류/동점, 질의별 순위, 방식 간 개선·악화·동일 및 p95를 대조했다. 요청의 정답·intent·kind 비전달, 같은 후보·owner·ready/v1·본문/메타데이터·clock·usage, 여섯 순열의 균등 배치도 확인했다.', '',
             '저장된 SQLite를 읽기 전용으로 열어 문서/색인 상태, 모드·clock, 성공 질의 사용량과 요청별 영수증을 별도로 대조했다. 동결 구현 22개, 입력 파일 목록, 실행 코드 사본, 원출력 877개 파일의 해시·범위와 시각 순서를 확인했다. 기록된 새 평가 실행은 holdout-01 한 번이다.', '',
             '세 방식 모두 무정답 12개에서 오탐 12개였다. 새 평가에서는 improved Hit@1이 metadata보다 1개 적고 Hit@3은 같았다. 이 감사는 계산/실험 통제의 일치 판정이며 성능 우위나 정답 의미의 타당성 판정이 아니다.', '',
             '입력 enum 6개 보정은 `input-adapter-review.md`와 JSON에 별도로 남겼다. 해당 검토 완료 시점은 평가 후다. 최고점 집합의 정답 포함 수(`gold_in_top_tie`)는 단독 최고점도 포함하고, 실제 동점 건수(`top_tie_count`)는 2개 이상인 경우만 센다.', '']
    text += ['원작성문·조판 예상문·서비스에 저장된 PDF 추출문을 구분했다. 조판 줄바꿈을 반영한 예상문과 저장 추출문은 일치하고 원작성문의 토큰은 보존된다. 원작성문과 추출문이 바이트/줄 경계까지 같다는 판정은 하지 않는다. 줄바꿈을 절 경계로 사용하는 검색 규칙의 영향은 성능 해석의 한계다.', '']
    if FAILURES:
        text += ['불일치:', *['- ' + failure['check'] + ': ' + json.dumps(failure['detail'], ensure_ascii=False) for failure in FAILURES], '']
    text += ['전체 세부 수치·질의별 재계산·해시 확인 결과: `post-run-audit.json`.', '']
    (ROOT / 'reports/post-run-audit.md').write_text('\n'.join(text), encoding='utf-8')
    print(json.dumps({'passed': report['passed'], 'service_calls': 0, 'checks': len(CHECKS), 'failures': FAILURES,
                      'adapter_passed': adapter_report['passed'], 'runs': {name: run['recomputed']['arms'] for name, run in runs.items()}}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
