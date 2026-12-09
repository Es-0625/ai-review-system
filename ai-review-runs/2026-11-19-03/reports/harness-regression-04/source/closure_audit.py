"""Recalculate the closure gates from saved artifacts without running search."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
from itertools import permutations
import json
import math
from pathlib import Path, PurePosixPath
from unicodedata import normalize
from closure_continuation import DATASETS


ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')
LIMIT = 20
DISTRIBUTION = {'status_version': 24, 'direct_fact': 12, 'temporal': 12,
                'terse_ambiguous': 6, 'token_variant': 6, 'unanswerable': 12}
KNOWN_CASES = {'AX006', 'AX007', 'AX055', 'AX021', 'AX045', 'AX022', 'AX072'}
METRIC_KEYS = ('answerable_total', 'unanswerable_total', 'arms', 'pairs')


class AuditError(ValueError):
    """The saved artifact lacks required or consistent evidence."""


def require(condition, detail):
    if not condition:
        raise AuditError(detail)


def read_json(path):
    with path.open(encoding='utf-8-sig') as source:
        return json.load(source)


def read_rows(path):
    with path.open(encoding='utf-8-sig') as source:
        return [json.loads(line) for line in source if line.strip()]


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def relative_path(root, name):
    require(isinstance(name, str) and name and '\\' not in name and ':' not in name,
            f'Invalid relative path: {name!r}')
    relative = PurePosixPath(name)
    require(not relative.is_absolute() and '..' not in relative.parts, f'Path escapes root: {name}')
    result = (root / relative).resolve()
    require(result.is_relative_to(root.resolve()), f'Path escapes root: {name}')
    return result


def verify_inventory(root, entries):
    verified = {}
    for entry in entries:
        name = entry['path']
        require(name not in verified, f'Duplicate inventory path: {name}')
        path = relative_path(root, name)
        require(path.is_file(), f'Inventory file is missing: {name}')
        require(path.stat().st_size == entry['bytes'], f'Inventory size mismatch: {name}')
        require(digest(path) == entry['sha256'], f'Inventory hash mismatch: {name}')
        verified[name] = entry
    return verified


def keyed(rows, field, label):
    require(isinstance(rows, list), f'{label} must be a list')
    mapped = {row[field]: row for row in rows}
    require(len(mapped) == len(rows), f'Duplicate {label} {field}')
    return mapped


def evaluate_results(gold, ok, results):
    rank = next((i for i, row in enumerate(results, 1) if row['doc_id'] in gold), None)
    tied = [row['doc_id'] for row in results if row['score'] == results[0]['score']]
    return {
        'execution_ok': ok, 'rank': rank,
        'hit1': ok and rank == 1 if gold else None,
        'hit3': ok and rank is not None and rank <= 3 if gold else None,
        'rr': 1 / rank if ok and rank else 0,
        'result_count': len(results), 'correct_empty': ok and not results if not gold else None,
        'false_positive': ok and bool(results) if not gold else None,
        'top_tie_ids': tied, 'gold_in_top_tie': bool(gold.intersection(tied)),
    }


def aggregate(rows):
    positive = [row for row in rows if row['answerability'] == 'answerable']
    negative = [row for row in rows if row['answerability'] == 'unanswerable']
    total = len(positive)
    arms, pairs = {}, {}
    for arm in ARMS:
        yes = [row[arm] for row in positive]
        no = [row[arm] for row in negative]
        hit1, hit3 = sum(bool(r['hit1']) for r in yes), sum(bool(r['hit3']) for r in yes)
        arms[arm] = {
            'hit1_correct': hit1, 'hit3_correct': hit3,
            'hit1_rate': hit1 / total if total else None,
            'hit3_rate': hit3 / total if total else None,
            'mrr': sum(r['rr'] for r in yes) / total if total else None,
            'gold_retrieved': sum(r['rank'] is not None for r in yes),
            'correct_empty': sum(bool(r['correct_empty']) for r in no),
            'false_positive': sum(bool(r['false_positive']) for r in no),
            'execution_failures': sum(not r['execution_ok'] for r in yes + no),
            'top_tie_count': sum(len(r['top_tie_ids']) > 1 for r in yes),
            'gold_in_top_tie': sum(r['gold_in_top_tie'] for r in yes),
            'nonempty': sum(r['result_count'] > 0 for r in yes + no),
            'answerable_nonempty': sum(r['result_count'] > 0 for r in yes),
            'unanswerable_nonempty': sum(r['result_count'] > 0 for r in no),
        }
    for first, last in (('body', 'metadata'), ('body', 'improved'), ('metadata', 'improved')):
        gain = [r['task_id'] for r in positive if not r[first]['hit1'] and r[last]['hit1']]
        loss = [r['task_id'] for r in positive if r[first]['hit1'] and not r[last]['hit1']]
        pairs[f'{first}_to_{last}'] = {
            'gained_ids': gain, 'lost_ids': loss, 'gained': len(gain), 'lost': len(loss),
            'unchanged': total - len(gain) - len(loss),
            'delta_percentage_points': 100 * (len(gain) - len(loss)) / total if total else None,
            'rank_improved': [r['task_id'] for r in positive if r[last]['rr'] > r[first]['rr']],
            'rank_worsened': [r['task_id'] for r in positive if r[last]['rr'] < r[first]['rr']],
        }
    return dict(answerable_total=total, unanswerable_total=len(negative), arms=arms, pairs=pairs)


def producer_metrics(calculated):
    result = {key: calculated[key] for key in METRIC_KEYS}
    result['arms'] = {
        arm: {k: v for k, v in data.items() if k not in ('nonempty', 'answerable_nonempty', 'unanswerable_nonempty')}
        for arm, data in calculated['arms'].items()
    }
    return result


def check_span(body, evidence):
    start, end, quote = evidence['start'], evidence['end'], evidence['quote']
    require(type(start) is int and type(end) is int and isinstance(quote, str) and quote.strip()
            and 0 <= start < end <= len(body) and body[start:end] == quote,
            f'Invalid source quote or offset: [{start}:{end}]')


def check_body_spans(body, value, label='evidence', *, required=False):
    count = 0
    if isinstance(value, dict):
        span_fields = {'quote', 'start', 'end'}
        if required or span_fields.intersection(value):
            require(span_fields <= value.keys(), f'Incomplete source span: {label}')
            require(value.get('source', 'body') == 'body', f'Invalid nested source: {label}')
            try:
                check_span(body, value)
            except AuditError as error:
                raise AuditError(f'{label}: {error}') from error
            count = 1
        for field, item in value.items():
            count += check_body_spans(body, item, f'{label}.{field}')
    elif isinstance(value, list):
        require(not required, f'Invalid source span: {label}')
        for index, item in enumerate(value):
            count += check_body_spans(body, item, f'{label}[{index}]')
    else:
        require(not required, f'Invalid source span: {label}')
    return count


def check_evidence(task, result, evidence, body, query_mode):
    require(isinstance(evidence, dict), 'Evidence item must be an object')
    source = evidence.get('source', 'body')
    if source == 'body':
        return check_body_spans(body, evidence, required=True)
    require(source == 'metadata.tags' and query_mode == 'browse', 'Invalid evidence source for search mode')
    fields = {'source', 'metadata_index', 'start', 'end', 'quote', 'answer_type'}
    require(set(evidence) <= fields and evidence.get('answer_type', 'browse') == 'browse',
            'Metadata evidence asserts more than a browse label')
    index = evidence['metadata_index']
    tags = result['metadata']['tags']
    require(type(index) is int and 0 <= index < len(tags), 'Invalid metadata tag index')
    tag = tags[index]
    query_text = ' '.join(normalize('NFKC', task['query']).lower().split())
    tag_text = ' '.join(normalize('NFKC', tag).lower().split())
    require(query_text == tag_text and evidence['start'] == 0 and evidence['end'] == len(tag),
            'Metadata evidence requires an exact standalone tag query and full tag interval')
    check_span(tag, evidence)
    return 1


def check_ranked_rows(rows, documents, actor, limit, *, ordered=True):
    require(isinstance(rows, list) and len(rows) <= limit, 'Ranked list exceeds limit or is malformed')
    matched = keyed(rows, 'doc_id', 'ranked documents')
    for doc_id, row in matched.items():
        source = documents.get(doc_id)
        require(source is not None and source['owner'] == actor, f'Ranked document owner mismatch: {doc_id}')
        require(type(row['version']) is int and type(row['indexed_version']) is int
                and row['version'] == row['indexed_version'] == source['version'],
                f'Ranked document version mismatch: {doc_id}')
        score = row['score']
        require(type(score) in (int, float) and math.isfinite(score) and score > 0, f'Invalid score: {doc_id}')
        require(isinstance(row['metadata'], dict), f'Missing result metadata: {doc_id}')
    if ordered:
        require(rows == sorted(rows, key=lambda row: (-row['score'], row['doc_id'])), 'Ranked order mismatch')
    return matched


def check_candidate_scores(candidates, explanations, owner_docs, limit):
    require(set(explanations) == set(owner_docs), 'Candidate explanation ownership or coverage mismatch')
    positive = []
    for doc_id, explanation in explanations.items():
        score = explanation['score']
        require(type(score) in (int, float) and math.isfinite(score) and score >= 0
                and explanation.get('candidate_score', score) == score, f'Invalid explanation score: {doc_id}')
        if score > 0:
            positive.append((doc_id, score))
    expected = sorted(positive, key=lambda row: (-row[1], row[0]))[:limit]
    require([(doc, row['score']) for doc, row in candidates.items()] == expected
            and all(row.get('candidate_score', row['score']) == row['score'] for row in candidates.values()),
            'Candidate rank or score differs from the owner-allowed explanations')


def check_conflicts(data, documents, actor, metadata, candidates):
    conflicts = check_ranked_rows(data.get('conflicts', []), documents, actor, LIMIT, ordered=False)
    if conflicts:
        require(data['answer_status'] == 'ambiguous' and data['results'] == [],
                'Conflicting evidence requires an ambiguous response without supported results')
    checked = 0
    for doc_id, result in conflicts.items():
        candidate = candidates.get(doc_id)
        require(candidate is not None and candidate['score'] == result['score']
                and result.get('candidate_score', result['score']) == result['score']
                and result['metadata'] == metadata[doc_id], f'Conflict has no matching scored candidate: {doc_id}')
        evidence = result.get('evidence')
        require(isinstance(evidence, list) and evidence, f'Conflict has no source evidence: {doc_id}')
        for index, item in enumerate(evidence):
            checked += check_body_spans(documents[doc_id]['expected_text'], item,
                                       label=f'conflicts.{doc_id}.evidence[{index}]', required=True)
    return checked


def check_form(task, explanations):
    form = task['question_form']
    mode = 'inquiry' if form.endswith('_inquiry') else 'filter' if form.endswith('_filter') else None
    wanted_state = task['requested_state'] if mode == 'filter' else None
    constraints = [entry['query_constraints'] for entry in explanations.values()]
    form_correct = mode is not None and bool(constraints) and all(
        entry.get('question_mode') == mode and 'state_requirement' in entry
        and entry['state_requirement'] == wanted_state for entry in constraints)
    presupposes_positive = mode == 'inquiry' and any(
        entry.get('question_mode') == 'filter' or entry.get('state_requirement') is not None
        or explanations[doc_id].get('requirement_fit', {}).get('status') not in (None, 'unknown')
        for doc_id, entry in ((key, value['query_constraints']) for key, value in explanations.items()))
    wrong_target = [{'doc_id': doc_id, 'status': explanations.get(doc_id, {}).get('state', {}).get('status', 'unavailable')}
                    for doc_id in task.get('wrong_target_document_ids', [])]
    return {'task_id': task['task_id'], 'question_form': form, 'expected_mode': mode,
            'expected_state': wanted_state, 'form_correct': form_correct,
            'inquiry_presupposes_positive': presupposes_positive, 'wrong_target_checks': wrong_target}


def review_semantics(dataset, review, bindings, tasks, focus, public_results, public_conflicts=None):
    state_tasks = {tid for tid, task in tasks.items() if task['question_form'].endswith(('_inquiry', '_filter'))}
    answerable_states = {tid for tid in state_tasks if tasks[tid]['answerability'] == 'answerable'}
    filters = {tid for tid in answerable_states if tasks[tid]['question_form'].endswith('_filter')}
    scopes = {tid for tid in tasks if focus[tid].get('requested_scope') is not None}
    result = {'available': False, 'reviewer': None, 'covered_tasks': 0, 'covered_evidence': 0,
              'covered_conflict_evidence': 0,
              'scope_total': len(scopes), 'scope_correct': None,
              'explicit_filter_total': len(filters), 'explicit_filter_correct': None,
              'critical_state_total': len(answerable_states), 'critical_state_correct': None,
              'unsupported_evidence_count': None, 'unsupported_evidence': None}
    if review is None:
        return result
    require(review['schema_version'] == 1 and review['dataset'] == dataset, 'Semantic review schema or dataset mismatch')
    require(review['independent_from_implementation'] is True and bool(review['reviewer'].strip()),
            'Independent semantic reviewer declaration is missing')
    require(review['bindings'] == bindings, 'Semantic review binding mismatch')
    mapped = keyed(review['rows'], 'task_id', 'semantic review tasks')
    require(set(mapped) == set(tasks) == set(public_results), 'Semantic review task coverage mismatch')
    if public_conflicts is None:
        public_conflicts = {tid: [] for tid in tasks}
    require(set(public_conflicts) == set(tasks), 'Semantic conflict task coverage mismatch')
    unsupported, critical_found = [], set()
    counts, scope_correct = Counter(), 0
    for tid, row in mapped.items():
        scope = row['scope_correct']
        require(type(scope) is bool if tid in scopes else scope is None, f'Invalid scope judgment: {tid}')
        scope_correct += scope is True
        for lane, judgments, examples in (('result', row['results'], public_results[tid]),
                                          ('conflict', row.get('conflicts', []), public_conflicts[tid])):
            judgment_map = keyed(judgments, 'doc_id', f'{tid} semantic {lane} documents')
            public = keyed(examples, 'doc_id', f'{tid} public {lane} documents')
            require(set(judgment_map) == set(public), f'Semantic {lane} document coverage mismatch: {tid}')
            for doc_id, decision in judgment_map.items():
                reviewed = keyed(decision['evidence'], 'index', f'{tid}/{doc_id} {lane} review indices')
                require(all(type(i) is int for i in reviewed)
                        and set(reviewed) == set(range(len(public[doc_id]['evidence']))),
                        f'Semantic {lane} evidence coverage mismatch: {tid}/{doc_id}')
                for i, item in reviewed.items():
                    require(type(item['supported']) is bool and type(item['critical_fact']) is bool
                            and isinstance(item['reason'], str) and item['reason'].strip(),
                            f'Incomplete semantic judgment: {tid}/{doc_id}/{i}')
                    require(not item['critical_fact'] or item['supported'], f'Unsupported critical fact: {tid}/{doc_id}/{i}')
                    counts[lane] += 1
                    if not item['supported']:
                        unsupported.append({'task_id': tid, 'doc_id': doc_id, 'index': i, 'lane': lane, 'reason': item['reason']})
                    elif item['critical_fact'] and lane == 'result':
                        critical_found.add(tid)
    return {**result, 'available': True, 'reviewer': review['reviewer'], 'covered_tasks': len(mapped),
            'covered_evidence': counts['result'], 'covered_conflict_evidence': counts['conflict'], 'scope_correct': scope_correct,
            'explicit_filter_correct': len(critical_found & filters),
            'critical_state_correct': len(critical_found & answerable_states),
            'unsupported_evidence_count': len(unsupported), 'unsupported_evidence': unsupported}


def check_test_report(report, baseline, minimum, *, service=False):
    cleanliness = report.get('exit_code') == 0 if service else report.get('success') is True
    require(cleanliness and not report['skipped'] and not report['errors'] and not report['failures']
            and (not service or report.get('failed', 0) == 0), 'Test run has failures, errors or skips')
    ids = report['successful_tests']
    require(isinstance(ids, list) and len(set(ids)) == len(ids), 'Duplicate successful test IDs')
    require(report['executed'] == report['passed'] == len(ids) >= minimum, 'Test count mismatch')
    require(set(ids) >= baseline, 'Existing baseline test IDs are missing')
    return set(ids)


def verify_test_provenance(root, report_path, mode, inventory, code):
    folder = report_path.resolve().parent
    path = folder / 'source-provenance.json'
    proof = read_json(path)
    require(proof['mode'] == mode and proof['unchanged'] is True and proof['source_failure'] is None
            and type(proof['exit_code']) is int and proof['exit_code'] == 0,
            f'Test provenance suite or execution mismatch: {mode}')
    require(proof['result_sha256'] == digest(report_path), f'Test result hash mismatch: {mode}')
    require(proof['driver_stdout_sha256'] == digest(folder / 'driver-stdout.txt'), f'Test driver output hash mismatch: {mode}')
    started, finished = (datetime.fromisoformat(proof[key]) for key in ('started_utc', 'finished_utc'))
    require(started.tzinfo is not None and finished.tzinfo is not None and started <= finished,
            f'Test provenance timestamps are invalid: {mode}')

    command = proof['command']
    runner = root / ('run_search_tests.py' if mode == 'search' else 'service/run_tests.py')
    require(isinstance(command, list) and len(command) == 7 and command[1:4] == ['-B', '-X', 'utf8']
            and Path(command[4]).resolve() == runner and command[5] == '--output'
            and Path(command[6]).resolve() == folder, f'Test provenance command mismatch: {mode}')

    fixtures = {}
    initial_copy = read_json(root / 'reports/initial-copy-manifest.json')
    for entry in initial_copy['files']:
        relative = PurePosixPath(entry['path'])
        if len(relative.parts) > 1 and relative.parts[0] not in ('tests', 'service'):
            fixtures[entry['path']] = entry['sha256']
    require(len(proof['code_paths']) == len(code) and set(proof['code_paths']) == code,
            f'Test code coverage mismatch: {mode}')
    sources = verify_inventory(root, proof['files'])
    require(set(sources) == code | set(fixtures), f'Test source and fixture coverage mismatch: {mode}')
    require(all(sources[name] == inventory[name] for name in code)
            and all(sources[name]['sha256'] == sha for name, sha in fixtures.items()),
            f'Tested source differs from trial code or inherited fixtures: {mode}')
    return path


def relative_files(root, directories, pattern='*'):
    return {path.relative_to(root).as_posix() for d in directories for path in (root / d).rglob(pattern)
            if path.is_file()}


def verify_run_inventory(root, run, dataset, manifest):
    require(manifest['dataset'] == dataset, 'Run input manifest dataset mismatch')
    inventory = verify_inventory(root, manifest['files'])
    inputs = relative_files(root, (f'{dataset}/bundle', f'{dataset}/annotations'))
    required = {f'{dataset}/{path}' for path in ('bundle/tasks.json', 'bundle/assets/documents.json',
                'bundle/assets/metadata.json', 'annotations/task-focus.json', 'annotations/evidence-catalog.json')}
    require(required <= inputs and inputs <= set(inventory), 'Dataset manifest coverage mismatch')
    code = set(inventory) - inputs
    from closure_generation import generation_required
    from closure_successor import successor_required
    from closure_fifth import fifth_required
    if generation_required(root) or successor_required(root) or fifth_required(root):
        from closure_artifacts import code_files
        require(code == {p.relative_to(root).as_posix() for p in code_files(root)},
                'Generation source inventory must cover exactly the current code')
    require({'closure_trial.py', 'closure_audit.py', 'closure_verify_tests.py', 'PLAN.md'} <= code
            and relative_files(root, ('service/doc_service', 'tests', 'service/tests'), '*.py') <= code,
            'Source code manifest coverage mismatch')
    snapshot = run / 'code-snapshot'
    require(relative_files(snapshot, ('.',)) == code, 'Snapshot source coverage mismatch')
    verify_inventory(snapshot, [inventory[name] for name in sorted(code)])
    return inventory, inputs, code


def load_dataset(root, dataset, inputs):
    folder = root / dataset
    bundle = folder / 'bundle'
    documents = keyed(read_json(bundle / 'assets/documents.json'), 'doc_id', 'source documents')
    tasks = keyed(read_json(bundle / 'tasks.json'), 'task_id', 'tasks')
    annotated = keyed(read_json(folder / 'annotations/task-focus.json')['rows'], 'task_id', 'task focus')
    metadata = keyed(read_json(bundle / 'assets/metadata.json'), 'doc_id', 'recorded metadata')
    require(len(documents) == 36 and set(metadata) == set(documents), 'Document or metadata coverage mismatch')
    require(len(tasks) == 72 and set(tasks) == set(annotated), 'Task or focus annotation coverage mismatch')
    require(Counter(t['answerability'] for t in tasks.values()) == {'answerable': 60, 'unanswerable': 12}
            and Counter(t['kind'] for t in tasks.values()) == DISTRIBUTION, 'Dataset label totals mismatch')
    owners = Counter(doc['owner'] for doc in documents.values())
    require(len(owners) == 3 and set(owners.values()) == {12}, 'Dataset owner distribution mismatch')
    require(Counter(t['actor'] for t in tasks.values()) == {owner: 24 for owner in owners}, 'Task actor distribution mismatch')
    for doc_id, doc in documents.items():
        disk_path = f'{dataset}/bundle/{doc["path"]}'
        require(disk_path in inputs and digest(relative_path(root, disk_path)) == doc['sha256'], f'Source PDF mismatch: {doc_id}')
        require(doc['version'] == metadata[doc_id]['version'] == 1 and doc['expected_text'].strip(),
                f'Source version or text mismatch: {doc_id}')
    for tid, task in tasks.items():
        gold = task['accepted_document_ids']
        require(bool(gold) == (task['answerability'] == 'answerable') and len(gold) == len(set(gold)), f'Gold set mismatch: {tid}')
        references = set(gold) | set(task.get('wrong_target_document_ids', []))
        require(all(doc_id in documents and documents[doc_id]['owner'] == task['actor'] for doc_id in references),
                f'Reference owner mismatch: {tid}')
        require(task['question_form'] == annotated[tid]['question_form']
                and task['requested_state'] == annotated[tid]['requested_state'], f'Form annotation mismatch: {tid}')
    return documents, tasks, annotated, {doc_id: row['recorded_ai_response'] for doc_id, row in metadata.items()}


def expected_request(request_id, actor, op, args):
    return {'request_id': request_id, 'token': f'synthetic-{actor}-token', 'op': op, 'args': args}


def verify_request_log(run, documents, tasks, metadata):
    expected = []
    for arm in ARMS:
        for doc_id, doc in documents.items():
            expected.append((arm, expected_request(f'ingest-{doc_id}', doc['owner'], 'ingest',
                             {'path': doc['path'], 'client_document_id': doc_id})))
            expected.append((arm, expected_request(f'process-{doc_id}', doc['owner'], 'process',
                             {'doc_id': doc_id, 'expected_version': doc['version']})))
    orders = tuple(permutations(ARMS))
    for i, (tid, task) in enumerate(tasks.items()):
        request = expected_request(f'query-{tid}', task['actor'], 'search', {'query': task['query'], 'limit': LIMIT})
        expected.extend((arm, request) for arm in orders[i % len(orders)])

    requests, responses = read_rows(run / 'requests.jsonl'), read_rows(run / 'responses.jsonl')
    require(len(requests) == len(responses) == len(expected) == 432, 'Expected 432 paired API log entries')
    search = {}
    for index, ((arm, request), recorded, returned) in enumerate(zip(expected, requests, responses), 1):
        require(recorded == {'sequence': index, 'arm': arm, 'request': request}, f'API request mismatch at sequence {index}')
        rid = request['request_id']
        response, elapsed = returned['response'], returned['elapsed_ms']
        require(returned['sequence'] == index and returned['arm'] == arm
                and returned['request_id'] == response['request_id'] == rid,
                f'API response identity mismatch at sequence {index}')
        require(set(response) == {'request_id', 'ok', 'state', 'data', 'error'}
                and response['ok'] is True and response['error'] is None,
                f'API response failed at sequence {index}')
        require(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0, f'Invalid elapsed time: {index}')
        if request['op'] == 'search':
            require(response['state'] == 'ready', f'Unexpected search state: {rid}/{arm}')
            search[(rid.removeprefix('query-'), arm)] = returned
            continue
        doc_id = request['args'].get('doc_id', request['args'].get('client_document_id'))
        doc, data = documents[doc_id], response['data']
        state = 'received' if request['op'] == 'ingest' else 'ready'
        require(response['state'] == data['state'] == state and data['doc_id'] == data['client_document_id'] == doc_id
                and data['owner_id'] == doc['owner'] and data['version'] == doc['version']
                and data['original_sha256'] == doc['sha256'], f'API setup response inconsistent: {rid}/{arm}')
        require(data['metadata'] == (None if state == 'received' else metadata[doc_id]), f'API setup metadata mismatch: {rid}/{arm}')
    return search, orders


def verify_setup(run, documents, tasks, metadata):
    owners = {doc['owner'] for doc in documents.values()}
    candidates = {owner: sorted(doc_id for doc_id, doc in documents.items() if doc['owner'] == owner) for owner in owners}
    controls = read_json(run / 'controls.json')
    require(controls['candidate_sets'] == candidates and controls['limit'] == LIMIT
            and controls['same_documents'] is True and controls['same_metadata'] is True
            and controls['raw_query_only'] is True and controls['live_service_ai_calls'] == 0,
            'Trial control declaration mismatch')
    setup = read_json(run / 'setup.json')
    require(len(setup) == 108 and {(row['arm'], row['doc_id']) for row in setup} ==
            {(arm, doc_id) for arm in ARMS for doc_id in documents}
            and all(row['ready_text_metadata_blob_index_match'] is True for row in setup), 'Setup record coverage mismatch')
    usage = read_json(run / 'usage.json')
    require(set(usage) == set(ARMS) and usage['body'] == usage['metadata'] == usage['improved']
            and set(usage['body']) == owners, 'Usage differs between comparison arms')
    for owner, counts in usage['body'].items():
        require(counts['monthly_documents'] == len(candidates[owner])
                and counts['monthly_queries'] == sum(t['actor'] == owner for t in tasks.values())
                and counts['backup_bytes'] == 0, f'Usage count mismatch: {owner}')

    before = {}
    for arm in ARMS:
        snapshot = read_json(run / f'{arm}-before.json')
        before[arm] = snapshot
        require(snapshot == read_json(run / f'{arm}-after.json'), f'Trial state changed: {arm}')
        recorded_docs = keyed(snapshot['documents'], 'doc_id', f'{arm} state documents')
        index = keyed(snapshot['index'], 'doc_id', f'{arm} index documents')
        require(set(recorded_docs) == set(index) == set(documents), f'State or index document coverage mismatch: {arm}')
        expected_blobs, storage = {}, Counter()
        for doc_id, doc in documents.items():
            recorded, indexed = recorded_docs[doc_id], index[doc_id]
            require(recorded['owner_id'] == indexed['owner_id'] == doc['owner']
                    and recorded['version'] == indexed['version'] == doc['version']
                    and recorded['text'] == doc['expected_text'] and recorded['state'] == 'ready'
                    and recorded['metadata'] == metadata[doc_id] and recorded['original_sha256'] == doc['sha256'],
                    f'Invalid document/index source state: {arm}/{doc_id}')
            meta = metadata[doc_id]
            content = doc['expected_text'] if arm == 'body' else ' '.join(
                [doc['expected_text'], meta['title'], meta['category'], *meta['tags']])
            tokens = (token for token in normalize('NFKC', content).lower().split() if token != '문서')
            require(indexed['tokens'] == dict(Counter(tokens)), f'Index tokens mismatch: {arm}/{doc_id}')
            blob = f'blobs/{doc["owner"]}/{doc["sha256"]}.pdf'
            path = relative_path(run / 'states' / arm, blob)
            require(digest(path) == doc['sha256'] and path.stat().st_size == recorded['size_bytes'], f'Blob mismatch: {arm}/{doc_id}')
            if blob not in expected_blobs:
                storage[doc['owner']] += path.stat().st_size
            expected_blobs[blob] = doc['sha256']
        require(snapshot['blobs'] == expected_blobs
                and all(usage[arm][o]['storage_bytes'] == storage[o] for o in owners), f'Blob inventory mismatch: {arm}')
    require(before['body']['documents'] == before['metadata']['documents'] == before['improved']['documents']
            and before['metadata']['index'] == before['improved']['index'], 'Before state differs between comparison arms')
    return candidates


def calculate_saved_lanes(paired, tasks, documents, metadata, candidates, logged, orders):
    require(list(paired) == list(tasks), 'Paired tasks differ from the sealed task order')
    public_metrics, candidate_metrics, form_details = [], [], []
    public_results, public_conflicts = {}, {}
    gold_violations, source_violations = [], []
    checked_spans, checked_conflict_spans = 0, 0
    lane_errors = (AuditError, KeyError, TypeError, IndexError)
    for i, (tid, task) in enumerate(tasks.items()):
        record = paired[tid]
        require({key: record[key] for key in task} == task, f'Paired task differs from input: {tid}')
        require(record['order'] == list(orders[i % len(orders)]), f'Paired arm order mismatch: {tid}')
        gold = set(task['accepted_document_ids'])
        actor = task['actor']
        public_row = {key: task[key] for key in ('task_id', 'answerability', 'kind')}
        for arm in ARMS:
            lane = record[arm]
            log = logged[(tid, arm)]
            require(lane['response'] == log['response'] and lane['elapsed_ms'] == log['elapsed_ms'],
                    f'Paired response differs from API log: {tid}/{arm}')
            response = lane['response']
            data, ok = response['data'], response['ok'] is True
            ranked = check_ranked_rows(data['results'], documents, actor, LIMIT)
            require(all(row['metadata'] == metadata[doc_id] for doc_id, row in ranked.items()),
                    f'Result differs from recorded metadata: {tid}/{arm}')
            public_row[arm] = evaluate_results(gold, ok, data['results'])
            require({key: lane[key] for key in public_row[arm]} == public_row[arm], f'Saved ranking metric mismatch: {tid}/{arm}')
        public_metrics.append(public_row)

        improved = record['improved']
        data = improved['response']['data']
        public_results[tid] = data['results']
        mode, status = data['query_mode'], data['answer_status']
        require(mode in ('browse', 'question'), f'Invalid query mode: {tid}')
        require(status in ('supported', 'ambiguous', 'insufficient_evidence')
                and (status != 'supported' or bool(data['results']))
                and (status != 'insufficient_evidence' or not data['results']), f'Invalid answer status: {tid}')
        candidate_list = data['candidates']
        ranked_candidates = check_ranked_rows(candidate_list, documents, actor, LIMIT)
        require(all(row['metadata'] == metadata[doc_id] for doc_id, row in ranked_candidates.items()),
                f'Candidate metadata mismatch: {tid}')
        explanations = improved['candidate_explanations']
        try:
            check_candidate_scores(ranked_candidates, explanations, candidates[actor], LIMIT)
            checked_conflict_spans += check_conflicts(data, documents, actor, metadata, ranked_candidates)
        except AuditError as error:
            raise AuditError(f'{tid}: {error}') from error
        public_conflicts[tid] = data.get('conflicts', [])
        for result in data['results']:
            doc_id = result['doc_id']
            require(doc_id in ranked_candidates and result['score'] == ranked_candidates[doc_id]['score']
                    and result.get('candidate_score', result['score']) == result['score'],
                    f'Public result has no matching scored candidate: {tid}/{doc_id}')
            if doc_id not in gold:
                gold_violations.append({'task_id': tid, 'doc_id': doc_id})
            evidence = result.get('evidence')
            if not isinstance(evidence, list) or not evidence:
                source_violations.append({'task_id': tid, 'doc_id': doc_id, 'reason': 'Public result has no evidence'})
                continue
            for index, item in enumerate(evidence):
                try:
                    checked_spans += check_evidence(task, result, item, documents[doc_id]['expected_text'], mode)
                except lane_errors as error:
                    source_violations.append({'task_id': tid, 'doc_id': doc_id, 'index': index, 'reason': str(error)})
        form_details.append(check_form(task, explanations))
        computed = evaluate_results(gold, True, candidate_list)
        require(improved['candidate_evaluation'] == computed, f'Saved candidate metric mismatch: {tid}')
        candidate_metrics.append({**public_row, 'improved': computed})
    return (public_metrics, candidate_metrics, public_results, public_conflicts,
            form_details, gold_violations, source_violations, checked_spans, checked_conflict_spans)


def verify_summary(run, dataset, manifest_hash, public, candidate, public_by_kind):
    summary = read_json(run / 'summary.json')
    require(summary['status'] == 'completed' and summary['dataset'] == dataset
            and summary['documents'] == 36 and summary['tasks'] == 72 and summary['public_requests'] == 432
            and summary['live_service_ai_calls'] == 0 and summary['run_input_manifest_sha256'] == manifest_hash,
            'Run summary identity or provenance mismatch')
    require({key: summary[key] for key in METRIC_KEYS} == producer_metrics(public), 'Public summary metric mismatch')
    require(summary['candidate_metrics'] == producer_metrics(candidate), 'Candidate summary metric mismatch')
    require(summary['by_kind'] == {kind: producer_metrics(values) for kind, values in public_by_kind.items()},
            'Question-kind summary metric mismatch')
    return summary


def verify_previous_response_parity(root, paired, dataset='current-dev'):
    from closure_continuation import historical_trial_path
    path = historical_trial_path(root, dataset)
    previous = keyed(read_rows(path), 'task_id', 'previous paired tasks')
    require(set(previous) == set(paired), 'Historical baseline tasks differ from development tasks')
    for tid, row in paired.items():
        for arm in ('body', 'metadata'):
            require(row[arm]['response'] == previous[tid][arm]['response'], f'Historical response changed: {tid}/{arm}')
    return 2 * len(paired)


def verify_fresh_authoring(root, build_hash, code_hash):
    reports = root / 'reports'
    build_path = reports / 'closure-input-build.json'
    build = read_json(build_path)
    require(digest(build_path) == build_hash and build['passed'] is True
            and build['documents'] == 36 and build['tasks'] == 72,
            'Fresh input build proof is missing or mismatched')
    name = build['authoring_directory']
    directory = relative_path(root, name)
    require(directory.is_dir() and directory.relative_to(root).as_posix() == name, 'Invalid active fresh authoring path')
    first_open = read_json(reports / 'closure-holdout-first-open.json')
    require(first_open['first_root_semantic_access'] is True and first_open['code_seal_sha256'] == code_hash
            and first_open['authoring_directory'] == name, 'Fresh source first-open proof mismatch')
    require(digest(directory / 'qa-review.json') == build['qa_sha256'], 'Active authoring QA hash mismatch')
    return relative_files(root, (name,)), first_open['opened_utc'], build['created_utc']


def verify_review_approvals(root, refs, sealed_code):
    """Independently bind both reviews and development acceptance to one candidate."""
    required = {'spec', 'quality', 'development', 'development_manifest', 'development_paired', 'development_audit'}
    require(required <= refs.keys(), 'Review approval reference coverage is incomplete')
    paths = {label: relative_path(root, refs[label]['path']) for label in required}
    for label, path in paths.items():
        require(digest(path) == refs[label]['sha256'], 'Review approval report digest mismatch: '+label)
    development = paths['development_manifest'].parent
    require(paths['development_paired'] == development/'paired-results.jsonl'
            and paths['development'] == development/'summary.json', 'Development review references cross candidates')
    recorded = verify_inventory(root, read_json(paths['development_manifest'])['files'])
    require(sealed_code and all(recorded.get(name) == row for name, row in sealed_code.items()),
            'Approved development source differs from sealed source')
    expected_inputs = {'run-input-manifest.json': refs['development_manifest']['sha256'],
                       'paired-results.jsonl': refs['development_paired']['sha256']}
    expected = {**expected_inputs, 'code_sha256': {name: row['sha256'] for name, row in sealed_code.items()}}
    reviewers = []
    for label in ('spec', 'quality'):
        review = read_json(paths[label])
        require(review.get('passed') is True and review.get('independent_from_implementation') is True,
                'Missing independent '+label+' approval')
        require(review.get('dataset') == 'current-dev' and review.get('candidate') == development.name,
                label+' approval candidate mismatch')
        require(isinstance(review.get('reviewer'), str) and review['reviewer'].strip(), label+' reviewer missing')
        require(review.get('approval_bindings') == expected, label+' approval source/output mismatch')
        reviewers.append(review['reviewer'])
    require(len(set(reviewers)) == 2, 'Independent review roles are not separate')
    dev = read_json(paths['development_audit'])
    require(dev.get('passed') is True and dev.get('dataset') == 'current-dev'
            and dev.get('bindings') == expected_inputs, 'Development audit approval source/output mismatch')
    return {'reviewers': reviewers, 'approved_code_files': len(sealed_code), 'candidate': development.name}


def verify_fresh_seals(root, run, manifest, inventory, inputs, code, summary, tests, service_tests):
    reports = root / 'reports'
    code_path, input_path = reports / 'closure-code-seal.json', reports / 'closure-input-seal.json'
    attempt = read_json(reports / 'closure-holdout-attempt.json')
    code_seal, input_seal = read_json(code_path), read_json(input_path)
    code_hash, input_hash = digest(code_path), digest(input_path)
    require(attempt['output'] == run.relative_to(root).as_posix()
            and attempt['code_seal_sha256'] == input_seal['code_seal_sha256'] == code_hash
            and attempt['input_seal_sha256'] == input_hash, 'Fresh attempt pre-execution seals do not match')
    require(code_seal['fresh_semantic_contents_opened_by_root_or_implementer'] is False,
            'Fresh evaluation blindness declaration is missing')
    sealed_code = verify_inventory(root, code_seal['files'])
    sealed_inputs = verify_inventory(root, input_seal['files'])
    authoring, first_opened, materialized = verify_fresh_authoring(root, input_seal['build_sha256'], code_hash)
    require(set(sealed_code) == code and set(sealed_inputs) == inputs | authoring,
            'Fresh seal coverage differs from run inputs')
    require(all(inventory[p] == sealed_code[p] for p in code)
            and all(inventory[p] == sealed_inputs[p] for p in inputs), 'Fresh seal bytes differ from run inputs')
    timestamps = [code_seal['created_utc'], first_opened, materialized, input_seal['created_utc'],
                  attempt['claimed_utc'], manifest['created_utc'], summary['created_utc']]
    dates = [datetime.fromisoformat(t) for t in timestamps]
    require(all(d.tzinfo is not None for d in dates) and dates == sorted(dates), 'Fresh seal timestamps are out of order')
    refs = code_seal['references']
    require(set(refs) >= {'tests', 'service_tests', 'tests_provenance', 'service_tests_provenance',
                         'spec', 'quality', 'development', 'development_manifest', 'development_paired', 'development_audit'},
            'Code seal reference coverage is incomplete')
    for label, ref in refs.items():
        path = relative_path(root, ref['path'])
        require(digest(path) == ref['sha256'], f'Code seal reference mismatch: {label}')
    approvals = verify_review_approvals(root, refs, sealed_code)
    from closure_continuation import validate_continuation_seal
    from closure_generation import generation_required
    from closure_successor import successor_required
    from closure_fifth import active_generation, fifth_required
    generation = active_generation(root)
    required = generation_required(root) or successor_required(root) or fifth_required(root)
    continuation = (generation.validate_generation_seal if required else validate_continuation_seal)(root, code_seal)
    if required:
        generation.validate_generation_inputs(root, code_seal, input_seal)
    for label, path in (('tests', tests), ('service_tests', service_tests)):
        provenance = path.parent / 'source-provenance.json'
        require(digest(path) == refs[label]['sha256'] and digest(provenance) == refs[f'{label}_provenance']['sha256'],
                f'Fresh audit test artifacts differ from their pre-execution seal: {label}')
        finished = datetime.fromisoformat(read_json(provenance)['finished_utc'])
        require(finished <= dates[0], f'Test execution finished after the fresh code seal: {label}')
    dev = read_json(relative_path(root, refs['development_audit']['path']))
    require(dev['passed'] is True and dev['dataset'] == 'current-dev'
            and dev['bindings']['run-input-manifest.json'] == refs['development_manifest']['sha256'],
            'Independent development audit did not pass on the sealed candidate')
    return {'code_seal_sha256': code_hash, 'input_seal_sha256': input_hash,
            'development_audit_sha256': refs['development_audit']['sha256'], 'approvals': approvals,
            'continuation': continuation}


def verify_regressions(path, paired_hash, test_hash, successful_ids):
    proof = read_json(path)
    require(proof['schema_version'] == 1 and proof['bindings'] == {
        'paired-results.jsonl': paired_hash, 'search-test-result.json': test_hash}, 'Regression proof bindings mismatch')
    require(set(proof['cases']) == KNOWN_CASES, 'Required known-error proof coverage mismatch')
    for tid, entry in proof['cases'].items():
        require(entry['passed'] is True and entry['reason'].strip()
                and isinstance(entry['test_ids'], list) and entry['test_ids']
                and set(entry['test_ids']) <= successful_ids, f'Known-error evidence missing: {tid}')
    return sorted(proof['cases'])


def at_least(numerator, denominator, percent):
    return denominator > 0 and numerator is not None and 100 * numerator >= percent * denominator


def gate(result, name, passed, **detail):
    result['gates'][name] = {'passed': passed, **detail}


def capture_gate(result, name, check):
    try:
        value = check()
    except (AuditError, OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, AssertionError) as error:
        gate(result, name, False, reason=str(error))
        return None
    gate(result, name, True)
    return value


def ranking_gates(result, dataset, public, candidate, public_rows, candidate_rows, gold_violations):
    improved = public['arms']['improved']
    topical = candidate['arms']['improved']
    from closure_continuation import candidate_minimum
    requirement = candidate_minimum(dataset, public['arms'])
    positive_group = {kind: value for kind, value in result['public_by_kind'].items() if value['answerable_total']}
    weak_group = [kind for kind, value in positive_group.items()
                  if 3 * value['arms']['improved']['hit3_correct'] < 2 * value['answerable_total']]
    relevant = {'AX025', 'AX070'} if dataset == 'current-dev' else set()
    missed_cases = [row['task_id'] for row in candidate_rows if row['task_id'] in relevant and not row['improved']['hit3']]
    found_cases = {row['task_id'] for row in candidate_rows if row['task_id'] in relevant}

    gate(result, 'public_answerable_hit1', improved['hit1_correct'] >= 48, actual=improved['hit1_correct'], minimum=48, denominator=60)
    gate(result, 'public_answerable_hit3', improved['hit3_correct'] >= 54, actual=improved['hit3_correct'], minimum=54, denominator=60)
    gate(result, 'public_answerable_hit3_each_kind', not weak_group, weak_kinds=weak_group)
    gate(result, 'public_unanswerable_empty', improved['correct_empty'] == 12 and not improved['false_positive'],
         correct_empty=improved['correct_empty'], false_positive=improved['false_positive'], denominator=12,
         false_positive_ids=[row['task_id'] for row in public_rows if row['improved']['false_positive']])
    gate(result, 'public_documents_belong_to_gold', not gold_violations, violations=gold_violations)
    gate(result, 'candidate_hit1', topical['hit1_correct'] >= requirement['hit1_correct'],
         actual=topical['hit1_correct'], minimum=requirement['hit1_correct'], denominator=60)
    gate(result, 'candidate_hit3', topical['hit3_correct'] >= requirement['hit3_correct'],
         actual=topical['hit3_correct'], minimum=requirement['hit3_correct'], denominator=60)
    gate(result, 'candidate_known_examples', not missed_cases and found_cases == relevant,
         missing=sorted(relevant - found_cases), misses=missed_cases)
    return all(item['passed'] is True for name, item in result['gates'].items()
               if name.startswith(('public_', 'candidate_')))


def add_semantic_gates(result, form_details, review):
    forms = [detail for detail in form_details if detail['expected_mode'] is not None]
    correct = sum(detail['form_correct'] for detail in forms)
    presupposition = [detail['task_id'] for detail in forms if detail['inquiry_presupposes_positive']]
    wrong_targets = [{'task_id': detail['task_id'], **check} for detail in form_details for check in detail['wrong_target_checks']]
    wrong_support = [check for check in wrong_targets if check['status'] == 'supported']
    unavailable = [check for check in wrong_targets if check['status'] == 'unavailable']

    result['form_diagnostics'] = {'correct': correct, 'total': len(forms), 'inquiry_presupposition_ids': presupposition,
                                  'wrong_target_checked': len(wrong_targets) - len(unavailable),
                                  'wrong_target_supported': wrong_support, 'wrong_target_unavailable': unavailable,
                                  'details': form_details}
    gate(result, 'question_form_and_direction', at_least(correct, len(forms), 90), actual=correct, denominator=len(forms), percent=90)
    gate(result, 'inquiry_has_no_positive_filter', not presupposition, task_ids=presupposition)
    gate(result, 'enumerated_wrong_target_not_supported', not wrong_support and not unavailable,
         unsupported_checks=wrong_support, unavailable_checks=unavailable)
    result['semantic_available'] = review['available']
    result['semantic_review'] = review
    gate(result, 'independent_semantic_review', review['available'], covered_tasks=review['covered_tasks'],
         covered_evidence=review['covered_evidence'], covered_conflict_evidence=review['covered_conflict_evidence'])
    for label, numerator, denominator in (
        ('explicit_completion_scope', 'scope_correct', 'scope_total'),
        ('answerable_explicit_state_filter', 'explicit_filter_correct', 'explicit_filter_total'),
        ('answerable_state_critical_fact', 'critical_state_correct', 'critical_state_total'),
    ):
        correct, total = review[numerator], review[denominator]
        gate(result, label, at_least(correct, total, 80), actual=correct, denominator=total, percent=80)
    gate(result, 'zero_unsupported_public_evidence', review['unsupported_evidence_count'] == 0,
         unsupported=review['unsupported_evidence_count'])


def result_path(path):
    return path / 'result.json' if path.is_dir() else path


def audit_run(root, run, dataset, result, *, semantic_review, tests, service_tests, regression_proof, preservation):
    """Read saved artifacts; the CLI separately claims the actual acceptance audit."""
    require(not (run / 'failure.json').exists(), 'Trial recorded a failure and did not complete')
    manifest_path, paired_path = run / 'run-input-manifest.json', run / 'paired-results.jsonl'
    manifest = read_json(manifest_path)
    bindings = {manifest_path.name: digest(manifest_path), paired_path.name: digest(paired_path)}
    result['bindings'] = bindings
    inventory, inputs, code = verify_run_inventory(root, run, dataset, manifest)
    result['verified_input_file_count'] = len(inventory)
    gate(result, 'run_input_and_source_snapshot', True)
    documents, tasks, focus, metadata = load_dataset(root, dataset, inputs)
    candidates = verify_setup(run, documents, tasks, metadata)
    logged, orders = verify_request_log(run, documents, tasks, metadata)
    gate(result, 'trial_setup_and_request_integrity', True, setup_requests=216, search_requests=len(logged))
    paired = keyed(read_rows(paired_path), 'task_id', 'paired task records')

    (public_rows, candidate_rows, public_results, public_conflicts, forms, gold_violations, source_violations,
     checked_spans, checked_conflict_spans) = calculate_saved_lanes(paired, tasks, documents, metadata, candidates, logged, orders)
    public, candidate = aggregate(public_rows), aggregate(candidate_rows)
    result['public_metrics'] = public
    result['candidate_metrics'] = candidate
    result['public_by_kind'] = {kind: aggregate([r for r in public_rows if r['kind'] == kind]) for kind in DISTRIBUTION}
    result['candidate_by_kind'] = {kind: aggregate([r for r in candidate_rows if r['kind'] == kind]) for kind in DISTRIBUTION}
    result['numeric_passed'] = ranking_gates(result, dataset, public, candidate, public_rows, candidate_rows, gold_violations)
    gate(result, 'source_evidence_exact_offsets', not source_violations, offset_unit='Unicode code points in raw source',
         checked=checked_spans, checked_conflict_spans=checked_conflict_spans, violations=source_violations)
    summary = verify_summary(run, dataset, bindings[manifest_path.name], public, candidate, result['public_by_kind'])
    gate(result, 'producer_metric_reconciliation', True)

    if dataset in DATASETS and dataset != 'holdout':
        parity = capture_gate(result, 'previous_body_metadata_response_parity', lambda: verify_previous_response_parity(root, paired, dataset))
        result['unchanged_historical_responses'] = parity
    else:
        result['seals'] = capture_gate(result, 'fresh_input_code_and_development_audit_seals',
            lambda: verify_fresh_seals(root, run, manifest, inventory, inputs, code, summary, tests, service_tests))

    semantic = review_semantics(dataset, None, bindings, tasks, focus, public_results, public_conflicts)
    if semantic_review is not None:
        adjudicated = capture_gate(result, 'semantic_review_binding_and_exhaustiveness',
            lambda: review_semantics(dataset, read_json(semantic_review), bindings, tasks, focus, public_results, public_conflicts))
        if adjudicated is not None:
            semantic = adjudicated
    add_semantic_gates(result, forms, semantic)

    def verify_search_tests():
        baseline = check_test_report(read_json(root / 'reports/baseline-02/result.json'), set(), 933)
        require(len(baseline) == 933, 'Historical test baseline count mismatch')
        test_ids = check_test_report(read_json(tests), baseline, 934)
        from closure_continuation import inherited_test_coverage
        inherited_test_coverage(read_json(root/'reports/inherited-baseline-01/result.json'), read_json(tests))
        from closure_generation import generation_required
        from closure_successor import successor_required
        from closure_fifth import active_generation, fifth_required
        if generation_required(root) or successor_required(root) or fifth_required(root):
            active_generation(root).check_generation_test_coverage(root, read_json(tests), read_json(service_tests))
        provenance = verify_test_provenance(root, tests, 'search', inventory, code)
        result['tests'] = {'baseline_passed': len(baseline), 'passed': len(test_ids),
                           'new_test_ids': sorted(test_ids - baseline), 'sha256': digest(tests),
                           'source_provenance_sha256': digest(provenance)}
        return test_ids

    def verify_service_tests():
        from closure_continuation import check_service_coverage
        test_ids = check_service_coverage(root, read_json(service_tests))
        provenance = verify_test_provenance(root, service_tests, 'service', inventory, code)
        result['service_tests'] = {'passed': len(test_ids), 'sha256': digest(service_tests),
                                   'source_provenance_sha256': digest(provenance)}

    search_ids = capture_gate(result, 'existing_search_tests_and_new_tests', verify_search_tests)
    capture_gate(result, 'service_tests', verify_service_tests)

    if dataset == 'current-dev':
        if regression_proof is None or search_ids is None:
            gate(result, 'known_error_regression_proof', False, reason='Known-error case proof and successful test IDs are required')
        else:
            result['proved_regressions'] = capture_gate(result, 'known_error_regression_proof',
                lambda: verify_regressions(regression_proof, bindings[paired_path.name], digest(tests), search_ids))

    if preservation:
        add_preservation_gates(root, result)
    elif dataset == 'holdout':
        gate(result, 'prior_artifact_preservation', False, reason='Final audit requires --preservation')


def add_preservation_gates(root, result):
    """Verify every archived generation and expose each exact checked count."""
    def verify_prior_artifacts():
        from closure_continuation import verify_prior_ledger
        ledger = verify_prior_ledger(root)
        return len(verify_inventory(root.parents[1], ledger))
    result['verified_original_artifacts'] = capture_gate(result, 'prior_artifact_preservation', verify_prior_artifacts)
    from closure_generation import generation_required, verify_generation_parent
    if generation_required(root):
        parent = capture_gate(result, 'parent09_artifact_preservation',
                              lambda: verify_generation_parent(root, preservation=True))
        result['verified_parent09_artifacts'] = parent['files'] if parent else None
    from closure_successor import successor_required, verify_generation_parent as verify_successor_parent
    if successor_required(root):
        parent = capture_gate(result, 'parent1901_artifact_preservation',
                              lambda: verify_successor_parent(root, preservation=True))
        result['verified_parent1901_artifacts'] = parent['files'] if parent else None
    from closure_fifth import fifth_required, verify_generation_parent as verify_fifth_parent
    if fifth_required(root):
        parent = capture_gate(result, 'parent1902_artifact_preservation',
                              lambda: verify_fifth_parent(root, preservation=True))
        result['verified_parent1902_artifacts'] = parent['files'] if parent else None


def claim_actual_holdout_audit(root, run, output, *, semantic_review, tests, service_tests, preservation):
    """Claim before reading saved evidence; failures consume the actual audit."""
    from closure_artifacts import now
    marker = root/'reports/closure-holdout-audit-attempt.json'
    marker.parent.mkdir(parents=True, exist_ok=True)
    report = {'schema_version': 1, 'claimed_utc': now(), 'dataset': 'holdout',
              'run': run.relative_to(root).as_posix(), 'output': output.relative_to(root).as_posix(),
              'preservation_requested': preservation,
              'policy': 'One actual fresh acceptance audit including failures; never retry under another output name.',
              'scope': 'Actual acceptance CLI only; separate saved-only analysis does not claim an actual audit.'}

    def binding(path):
        if path is None:
            return None
        path = path.resolve()
        return {'path': path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path),
                'sha256': digest(path) if path.is_file() else None}

    # Exclusive creation comes before hashes or artifact analysis. Even failure
    # while collecting bindings leaves a durable claim and prevents another run.
    with marker.open('x', encoding='utf8') as destination:
        try:
            report['bindings'] = {name: binding(path) for name, path in {
                'code_seal': root/'reports/closure-code-seal.json',
                'input_seal': root/'reports/closure-input-seal.json',
                'trial_attempt': root/'reports/closure-holdout-attempt.json',
                'run_manifest': run/'run-input-manifest.json',
                'paired_results': run/'paired-results.jsonl', 'summary': run/'summary.json',
                'semantic_review': semantic_review, 'tests': tests, 'service_tests': service_tests}.items()}
        except Exception as error:
            report['binding_failure'] = {'type': type(error).__name__, 'message': str(error)}
            json.dump(report, destination, ensure_ascii=False, indent=2)
            destination.write('\n')
            raise
        json.dump(report, destination, ensure_ascii=False, indent=2)
        destination.write('\n')
    return marker


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True, help='Saved trial report directory')
    parser.add_argument('--dataset', choices=DATASETS, required=True)
    parser.add_argument('--semantic-review', type=Path)
    parser.add_argument('--regression-proof', type=Path)
    parser.add_argument('--tests', type=Path, required=True, help='Search test result JSON or its parent directory')
    parser.add_argument('--service-tests', type=Path, required=True, help='Service test result JSON or its parent directory')
    parser.add_argument('--preservation', action='store_true', help='Verify each previously preserved file against its ledger')
    parser.add_argument('--output', type=Path, required=True, help='New JSON report under reports/')
    args = parser.parse_args()
    run, output = args.run.resolve(), args.output.resolve()
    if not run.is_relative_to(ROOT / 'reports') or not output.is_relative_to(ROOT / 'reports') or output.is_relative_to(run):
        parser.error('Use a trial under reports/ and a new report outside the trial directory')
    if output.exists():
        parser.error('Output path already exists')
    result = {'dataset': args.dataset, 'run': run.relative_to(ROOT).as_posix(),
              'passed': False, 'numeric_passed': False, 'semantic_available': False, 'gates': {}}
    if args.dataset == 'holdout':
        marker = claim_actual_holdout_audit(ROOT, run, output, semantic_review=args.semantic_review,
            tests=result_path(args.tests), service_tests=result_path(args.service_tests), preservation=args.preservation)
        result['actual_audit_attempt'] = {'path': marker.relative_to(ROOT).as_posix(), 'sha256': digest(marker)}
    capture_gate(result, 'saved_trial_consistency', lambda: audit_run(ROOT, run, args.dataset, result,
        semantic_review=args.semantic_review, tests=result_path(args.tests), service_tests=result_path(args.service_tests),
        regression_proof=args.regression_proof, preservation=args.preservation))
    result['passed'] = all(entry['passed'] is True for entry in result['gates'].values())
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf8') as destination:
        json.dump(result, destination, ensure_ascii=False, indent=2)
        destination.write('\n')
    print(json.dumps({'dataset': result['dataset'], 'passed': result['passed'], 'numeric_passed': result['numeric_passed'],
                     'semantic_available': result['semantic_available'],
                     'failed_gates': [name for name, entry in result['gates'].items() if entry['passed'] is not True]}, ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
