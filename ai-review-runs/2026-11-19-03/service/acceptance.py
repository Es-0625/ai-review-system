"""Independent C v4 acceptance runner. Expected fixture values are assertions only.

Every scenario uses the real dispatcher and a fresh temporary state directory.
No authorization, lifecycle or completion decision is implemented here.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import platform
import socket
import tempfile
import time
import traceback
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT.parent / 'bundle'
ASSETS = BUNDLE / 'assets'
ORIGIN = int(datetime(2026, 11, 11, tzinfo=timezone.utc).timestamp())
DOCS = json.loads((ASSETS / 'documents.json').read_text(encoding='utf-8'))
OWNERS = {d['doc_id']: d['owner'] for d in DOCS}


def load(name):
    return json.loads((ASSETS / name).read_text(encoding='utf-8'))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def equal(actual, expected, detail):
    require(actual == expected, f'{detail}: expected={expected!r}, actual={actual!r}')


def rows(snapshot, key):
    value = snapshot.get(key, [])
    return list(value.values()) if isinstance(value, dict) else value


class Run:
    def __init__(self, output):
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=False)
        self.results = []
        self.requests = []
        self.sequence = 0

    @contextmanager
    def fresh(self):
        from doc_service.dispatcher import Service
        with tempfile.TemporaryDirectory(prefix='p1r-acceptance-') as directory:
            service = Service(ASSETS, Path(directory), clock='2026-11-11T00:00:00Z')
            try:
                yield service
            except BaseException:
                label = getattr(self, 'active_case', 'standalone')
                try:
                    write_json(self.output / f'failure-state-{label}-{self.sequence}.json', service.repo.inspect())
                except Exception as snapshot_error:
                    write_json(self.output / f'failure-state-{label}-{self.sequence}-unavailable.json', {'snapshot_error': type(snapshot_error).__name__})
                raise
            finally:
                service.close()

    def send(self, service, request):
        with (self.output / 'requests.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(request, ensure_ascii=False) + '\n')
        try:
            response = service.dispatch(deepcopy(request))
        except Exception as exc:
            failure = {'request_id': request['request_id'], 'exception': type(exc).__name__, 'message': str(exc)}
            self.requests.append({'request': deepcopy(request), 'response': None, 'exception': failure})
            with (self.output / 'dispatch-exceptions.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(failure, ensure_ascii=False) + '\n')
            raise
        record = {'request': deepcopy(request), 'response': deepcopy(response)}
        self.requests.append(record)
        with (self.output / 'responses.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(response, ensure_ascii=False) + '\n')
        with (self.output / 'requests-responses.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + '\n')
        equal(set(response), {'request_id', 'ok', 'state', 'data', 'error'}, 'response envelope')
        equal(response['request_id'], request['request_id'], 'response request id')
        require(type(response['ok']) is bool, 'response ok must be bool')
        if response['ok']:
            equal(response['error'], None, 'successful error')
        else:
            equal(set(response['error']), {'code', 'message', 'retryable'}, 'typed error')
        return response

    def sample(self, name, value):
        """Persist each measured sample before the next service operation."""
        with (self.output / f'{name}-samples.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(value, ensure_ascii=False) + '\n')

    def call(self, service, op, args=None, owner='P01', request_id=None):
        self.sequence += 1
        token = None if owner is None else ('synthetic-admin-token' if owner == 'admin' else f'synthetic-{owner}-token')
        return self.send(service, {'request_id': request_id or f'acceptance-{self.sequence}', 'token': token, 'op': op, 'args': args or {}})

    def ready(self, service, doc_id='D001'):
        owner = OWNERS[doc_id]
        ingest = self.call(service, 'ingest', {'path': f'assets/pdf/{doc_id}.pdf', 'client_document_id': doc_id}, owner)
        require(ingest['ok'], f'fixture ingest failed: {ingest}')
        equal(ingest['state'], 'received', 'fixture ingest state')
        result = self.call(service, 'process', {'doc_id': doc_id, 'expected_version': 1}, owner)
        require(result['ok'], f'fixture process failed: {result}')
        equal(result['state'], 'ready', 'fixture processing state')
        return result

    def run_case(self, name, callback):
        self.active_case = name
        start = time.perf_counter_ns()
        offset = len(self.requests)
        try:
            detail = callback() or {}
            result = {'id': name, 'passed': True, 'detail': detail}
        except Exception as exc:
            result = {'id': name, 'passed': False, 'error': f'{type(exc).__name__}: {exc}', 'traceback': traceback.format_exc()}
        result.update(elapsed_ms=(time.perf_counter_ns() - start) / 1e6, request_offset=offset, request_count=len(self.requests) - offset)
        self.results.append(result)
        write_json(self.output / f'{name}.json', result)
        return result

    def doc(self, service, doc_id='D001', owner='P01'):
        return service.repo.get_document(owner, doc_id)

    def document_state(self, service, doc_id='D001'):
        doc = self.doc(service, doc_id)
        if doc:
            return doc
        found = [row for row in rows(service.repo.inspect(), 'lifecycle') if row.get('doc_id') == doc_id]
        require(len(found) == 1, f'missing document or lifecycle record {doc_id}')
        return found[0]

    def check_expected(self, service, response, expected, before, earlier, request):
        known = {'ok', 'state', 'data', 'version', 'metadata', 'user_confirmed_fields', 'original_sha256',
                 'error_code', 'error_message', 'retryable', 'business_state_unchanged',
                 'business_state_unchanged_after_maintenance', 'get_search_blocked', 'snapshot_owner',
                 'restored_document_versions', 'restored_document_count', 'created_at_offset',
                 'undo_consumed', 'history_undo_target', 'document_purged', 'D001_state', 'D001_version',
                 'clock_offset', 'clock_unchanged'}
        equal(set(expected) - known, set(), 'unknown expected field')
        after = service.repo.inspect()
        for key in ('ok', 'state', 'data'):
            if key in expected:
                equal(response[key], expected[key], key)
        if 'version' in expected:
            equal((response['data'] or {}).get('version'), expected['version'], 'response version')
        for key, error_key in [('error_code', 'code'), ('error_message', 'message'), ('retryable', 'retryable')]:
            if key in expected:
                equal((response['error'] or {}).get(error_key), expected[key], key)
        doc = self.doc(service)
        for key in ('metadata', 'original_sha256'):
            if key in expected:
                require(doc is not None, f'{key} requires retained document')
                equal(doc.get(key), expected[key], key)
        if 'user_confirmed_fields' in expected:
            equal(sorted(doc.get('user_confirmed_fields', [])), sorted(expected['user_confirmed_fields']), 'confirmations')
        if expected.get('business_state_unchanged') or expected.get('business_state_unchanged_after_maintenance'):
            # Vectors explicitly tick before expiry probes: this pre-request baseline is post-maintenance.
            equal(after, before['business'], 'complete business state after rejected request')
        if 'created_at_offset' in expected:
            equal(doc['created_at'] - ORIGIN, expected['created_at_offset'], 'original registration time')
        if expected.get('get_search_blocked'):
            get = self.call(service, 'get', {'doc_id': 'D001'})
            equal(get['error']['code'], 'NOT_FOUND', 'deleted get')
            search = self.call(service, 'search', {'query': '프로젝트001'})
            equal(search['data']['results'], [], 'deleted search')
        if 'snapshot_owner' in expected:
            matching = [s for s in rows(after, 'snapshots') if s['snapshot_name'] == request['args']['snapshot_name']]
            require(len(matching) == 1, 'snapshot exists')
            equal(matching[0]['owner_id'], expected['snapshot_owner'], 'snapshot owner')
        if 'restored_document_versions' in expected:
            for doc_id, version in expected['restored_document_versions'].items():
                equal(self.doc(service, doc_id)['version'], version, 'restored live version')
        if 'restored_document_count' in expected:
            active = [d for d in rows(after, 'documents') if d['owner_id'] == 'P01' and d['state'] not in ('deleted', 'purged')]
            equal(len(active), expected['restored_document_count'], 'restored active document count')
        if expected.get('document_purged'):
            equal(self.document_state(service)['state'], 'purged', 'purged ledger state')
            require(not any(x.get('doc_id') == 'D001' for x in rows(after, 'index')), 'purged index absent')
            require(not any(x.get('doc_id') == 'D001' for x in rows(after, 'history')), 'purged history content absent')
            require(not any(x.get('doc_id') == 'D001' for x in rows(after, 'jobs')), 'purged job payload absent')
            require(not after.get('blobs'), 'purged ordinary original bytes absent')
            require(not after.get('temp_files'), 'purged temporary content absent')
        if 'D001_state' in expected:
            equal(self.document_state(service)['state'], expected['D001_state'], 'D001 lifecycle state')
        if 'D001_version' in expected:
            d = self.document_state(service)
            equal(d.get('version', d.get('version_floor')), expected['D001_version'], 'D001 lifecycle version')
        if 'clock_offset' in expected:
            equal(service.repo.now() - ORIGIN, expected['clock_offset'], 'persisted clock')
        if expected.get('clock_unchanged'):
            equal(service.repo.now(), before['clock'], 'clock unchanged')
        if expected.get('undo_consumed') or 'history_undo_target' in expected:
            history = rows(after, 'history')
            undo = [h for h in history if h['kind'] == 'undo'][-1]
            target = undo['target_edit_id']
            edits = [h for h in history if h['history_id'] == target]
            require(len(edits) == 1 and bool(edits[0]['consumed']), 'undone edit consumed')
            if 'history_undo_target' in expected:
                old = rows(earlier[expected['history_undo_target']], 'history')
                equal(target, [h for h in old if h['kind'] == 'edit'][-1]['history_id'], 'undo targets actual second edit')

    def vector(self, case):
        with self.fresh() as service:
            earlier = {}
            for step in case['steps']:
                equal(step['kind'], 'request', 'vector step kind')
                before = {'business': service.repo.inspect(), 'clock': service.repo.now()}
                response = self.send(service, step['request'])
                self.check_expected(service, response, step.get('expected', {}), before, earlier, step['request'])
                if response['ok'] and step['request']['op'] in ('process', 'edit', 'undo', 'delete', 'undelete', 'restore'):
                    self.check_search_transition(service, before['business'])
                earlier[step['step_id']] = service.repo.inspect()
            state = service.repo.inspect()
            if case['id'] in ('undelete-at', 'undelete-after', 'document-retention-before-undelete', 'document-retention-before-undo', 'restore-does-not-reset-lifetime'):
                equal(self.document_state(service)['state'], 'purged', 'expiry physically purges live document')
                for table in ('documents', 'history', 'jobs', 'index'):
                    require(not any(row.get('doc_id') == 'D001' for row in rows(state, table)), f'no purged D001 content in {table}')
                equal(state['blobs'], {}, 'no purged original payload')
                equal(state['temp_files'], [], 'no purged staging payload')
            if case['id'] in ('backup-at', 'backup-after'):
                equal(state['snapshot_files'], {}, 'expired backup payload physically removed')
                require(bool(rows(state, 'snapshots')), 'content-free own snapshot expiry marker retained')
            if case['id'] == 'backup-before':
                require(bool(state['snapshot_files']), 'unexpired snapshot payload present as positive contrast')
            write_json(self.output / f"{case['id']}-state.json", service.repo.inspect())
            return {'fixture_requests': len(case['steps']), 'all_expected_fields_checked': True}

    def check_search_transition(self, service, before):
        """Probe added/removed visible words after mutations, through public search."""
        from doc_service.search import tokenize
        after = service.repo.inspect()
        old = {(d['owner_id'], d['doc_id']): d for d in rows(before, 'documents')}
        new = {(d['owner_id'], d['doc_id']): d for d in rows(after, 'documents')}
        def visible_tokens(document):
            if not document or document['state'] != 'ready':
                return set()
            metadata = document['metadata']
            return set(tokenize(' '.join([document['text'], metadata['title'], metadata['category'], *metadata['tags']])))
        for key in old.keys() | new.keys():
            owner, doc_id = key
            previous, current = old.get(key), new.get(key)
            old_words, new_words = visible_tokens(previous), visible_tokens(current)
            index_rows = [r for r in rows(after, 'index') if (r['owner_id'], r['doc_id']) == key]
            if current and current['state'] == 'ready':
                equal(len(index_rows), 1, 'ready document has exactly one current index')
                equal(index_rows[0]['version'], current['version'], 'ready index version after mutation')
            else:
                equal(index_rows, [], 'inactive or unfinished document has no ready index')
            added = sorted(new_words - old_words)[:3]
            removed = sorted(old_words - new_words)[:3]
            if not added and current and current['state'] == 'ready':
                added = sorted(new_words)[:1]
            for word, should_exist in [(w, True) for w in added] + [(w, False) for w in removed]:
                response = self.call(service, 'search', {'query': word, 'limit': 20}, owner)
                require(response['ok'], 'post-mutation query succeeds')
                matches = [r for r in response['data']['results'] if r['doc_id'] == doc_id]
                equal(bool(matches), should_exist, f'actual query reflects {doc_id} token {word!r}')
                if matches:
                    equal(matches[0]['version'], current['version'], 'query returns post-mutation version')

    def s12(self):
        from doc_service.jobs import complete_job
        vector = load('s12-sequence.json')
        with self.fresh() as service:
            captured = []
            def capture(svc, envelope):
                captured.append(deepcopy(envelope))
                write_json(self.output / f'S12-capture-{len(captured)}.json', captured[-1])
            service.hooks['completion_observer'] = capture
            before_edit = None
            snapshot = None
            process = None
            outcomes = []
            for step in vector['steps']:
                kind = step['kind']
                if kind == 'request':
                    response = self.send(service, step['request'])
                    write_json(self.output / f"S12-step-{step['step_id']}-state.json", service.repo.inspect())
                    expected = step['expected']
                    supported = {'ok', 'state', 'version', 'completion_outcome', 'metadata', 'user_confirmed_fields',
                                 'edit_history_entries_added', 'original_sha256', 'top1_document_id', 'indexed_version'}
                    equal(set(expected) - supported, set(), 'unknown S12 expected field')
                    for key in ('ok', 'state'):
                        if key in expected:
                            equal(response[key], expected[key], f"S12 {step['step_id']} {key}")
                    doc = self.doc(service)
                    for key in ('version', 'metadata', 'original_sha256'):
                        if key in expected:
                            equal(doc[key], expected[key], f'S12 {key}')
                    if 'version' in expected:
                        equal(response['data']['version'], expected['version'], 'S12 actual response version')
                    if 'user_confirmed_fields' in expected:
                        equal(sorted(doc['user_confirmed_fields']), sorted(expected['user_confirmed_fields']), 'S12 confirmed fields')
                    if 'completion_outcome' in expected:
                        equal(response['data']['completion_outcome'], expected['completion_outcome'], 'initial real completion')
                        process = response
                        before_edit = service.repo.inspect()
                    if 'edit_history_entries_added' in expected:
                        old = sum(h['kind'] == 'edit' for h in rows(before_edit, 'history'))
                        new = sum(h['kind'] == 'edit' for h in rows(service.repo.inspect(), 'history'))
                        equal(new - old, expected['edit_history_entries_added'], 'actual edit history delta')
                    if 'top1_document_id' in expected:
                        equal(response['data']['results'][0]['doc_id'], expected['top1_document_id'], 'S12 indexed document')
                        equal(response['data']['results'][0]['version'], expected['indexed_version'], 'S12 indexed version')
                    if step.get('snapshot_after'):
                        snapshot = service.repo.inspect()
                        write_json(self.output / 'S12-after-edit.json', snapshot)
                elif step['hook'] == 'capture_next_completion':
                    pass  # Observer above copies actual envelope; it does not decide outcome.
                elif step['hook'] == 'redeliver_completion':
                    equal(set(step['expected']), {'outcome', 'state_equals', 'provider_calls_added'}, 'known redelivery expectations')
                    equal(step['expected']['state_equals'], 'after_edit', 'S12 snapshot binding')
                    equal(len(captured), 1, 'one actual captured envelope')
                    calls = len(service.provider.calls)
                    try:
                        result = complete_job(service, deepcopy(captured[0]))
                    finally:
                        write_json(self.output / f"S12-step-{step['step_id']}-state.json", service.repo.inspect())
                    write_json(self.output / f"S12-step-{step['step_id']}-outcome.json", result)
                    outcomes.append(result)
                    equal(result['outcome'], step['expected']['outcome'], 'stale production handler outcome')
                    equal(service.repo.inspect(), snapshot, 'stale redelivery full business state')
                    equal(len(service.provider.calls) - calls, step['expected']['provider_calls_added'], 'no provider rerun')
                elif step['hook'] == 'inspect_state':
                    equal(set(step['expected']), {'state_equals', 'provider_calls_total', 'job_count', 'document_count', 'new_edit_history_since_edit', 'original_sha256'}, 'known audit expectations')
                    equal(step['expected']['state_equals'], 'after_edit', 'S12 audit binding')
                    equal(service.repo.inspect(), snapshot, 'S12 audit full business state')
                    equal(len(service.provider.calls), step['expected']['provider_calls_total'], 'S12 provider calls')
                    equal(len(rows(snapshot, 'jobs')), step['expected']['job_count'], 'S12 jobs')
                    equal(len(rows(snapshot, 'documents')), step['expected']['document_count'], 'S12 documents')
                    equal(self.doc(service)['original_sha256'], step['expected']['original_sha256'], 'S12 original digest')
                    equal(sum(h['kind'] == 'edit' for h in rows(service.repo.inspect(), 'history')) - sum(h['kind'] == 'edit' for h in rows(snapshot, 'history')), step['expected']['new_edit_history_since_edit'], 'S12 no extra edit')
                else:
                    raise AssertionError(f"unknown S12 hook {step['hook']}")
            template = deepcopy(vector['captured_envelope_template'])
            template['job_id'] = process['data']['job_id']
            for key, value in template.items():
                equal(captured[0].get(key), value, f'actual S12 envelope {key}')
            equal(service.provider.calls, vector['provider_calls_expected'], 'actual provider key sequence')
            write_json(self.output / 'S12-captured-completion.json', captured[0])
            write_json(self.output / 'S12-redelivery-results.json', outcomes)
            # Same-version already applied positive contrast in an independent store.
        with self.fresh() as service:
            captured = []
            service.hooks['completion_observer'] = lambda svc, envelope: captured.append(deepcopy(envelope))
            self.ready(service)
            before = service.repo.inspect()
            duplicate = complete_job(service, captured[0])
            equal(duplicate['outcome'], 'duplicate_ignored', 'same-version duplicate contrast')
            equal(service.repo.inspect(), before, 'duplicate has no business writes')
        return {'ordered_steps': len(vector['steps']), 'stale_outcomes': [x['outcome'] for x in outcomes], 'same_version': duplicate['outcome']}

    def corpus(self):
        extraction, metadata, query_results, update_results, unsupported = [], [], [], [], []
        gold = {m['doc_id']: m for m in load('metadata.json')}
        with self.fresh() as service:
            for source in DOCS:
                started = time.perf_counter_ns()
                failure = None
                try:
                    self.ready(service, source['doc_id'])
                except Exception as exc:
                    failure = f'{type(exc).__name__}: {exc}'
                elapsed = (time.perf_counter_ns() - started) / 1e6
                doc = self.doc(service, source['doc_id'], source['owner'])
                text_correct = bool(doc and (doc.get('text') or '').strip() == source['expected_text'].strip())
                blob = service.repo.root / 'blobs' / source['owner'] / (source['sha256'] + '.pdf')
                stored_bytes = blob.read_bytes() if blob.is_file() else None
                source_bytes = (ASSETS / source['path'].removeprefix('assets/')).read_bytes()
                stored_digest = sha256(stored_bytes).hexdigest() if stored_bytes is not None else None
                original_correct = bool(doc and doc['original_sha256'] == source['sha256'] == stored_digest
                                        and stored_bytes == source_bytes and doc['size_bytes'] == len(source_bytes)
                                        and doc['original_name'] == source['filename'])
                extraction.append({'doc_id': source['doc_id'], 'ready': bool(doc and doc['state'] == 'ready'), 'text_correct': text_correct,
                                   'original_correct': original_correct, 'stored_sha256': stored_digest,
                                   'stored_bytes': len(stored_bytes) if stored_bytes is not None else None,
                                   'elapsed_ms': elapsed, 'failure': failure})
                actual = (doc or {}).get('metadata') or {}
                metadata.append({'doc_id': source['doc_id'], 'actual': actual,
                                 'exact_recorded_response': actual == gold[source['doc_id']]['recorded_ai_response'],
                                 'matches_gold': {k: actual.get(k) == gold[source['doc_id']]['gold'][k] for k in ('title', 'category', 'tags')}})
                self.sample('extraction', extraction[-1])
                self.sample('metadata', metadata[-1])
            provider_keys = deepcopy(service.provider.calls)
            write_json(self.output / 'provider-keys.json', provider_keys)
            for task in load('tasks.json'):
                start = time.perf_counter_ns()
                response = self.call(service, 'search', {'query': task['query']}, task['actor'])
                elapsed = (time.perf_counter_ns() - start) / 1e6
                results = response['data']['results'] if response['ok'] else []
                top = results[0]['doc_id'] if results else None
                query_results.append({'task_id': task['task_id'], 'query': task['query'], 'top1': top,
                                      'accepted_document_ids': task['accepted_document_ids'], 'correct': top in task['accepted_document_ids'],
                                      'ok': response['ok'], 'elapsed_ms': elapsed, 'response': response})
                self.sample('retrieval', query_results[-1])
            # Same lexical scoring over body-only content is an observed usefulness contrast.
            body_results = []
            from doc_service.search import score as lexical_score
            for task in load('tasks.json'):
                scored = []
                for source in DOCS:
                    if source['owner'] == task['actor']:
                        document = self.doc(service, source['doc_id'], source['owner'])
                        score = lexical_score(task['query'], (document or {}).get('text') or '') if document and document['state'] == 'ready' else 0
                        if score:
                            scored.append((score, source['doc_id']))
                scored.sort(key=lambda item: (-item[0], item[1]))
                top = scored[0][1] if scored else None
                body_results.append({'task_id': task['task_id'], 'top1': top, 'correct': top in task['accepted_document_ids']})
                self.sample('body-only-contrast', body_results[-1])
            for update in load('updates.json'):
                old = self.doc(service, update['doc_id'], OWNERS[update['doc_id']])
                old_content = ' '.join([old['text'], old['metadata']['title'], old['metadata']['category'], *old['metadata']['tags']]) if old and old['metadata'] else ''
                equal(lexical_score('수정', old_content), 0, 'update probe token absent from previous index content')
                require(lexical_score('수정', update['expected_title']) > 0, 'update probe token present in required new title')
                start = time.perf_counter_ns()
                args = {'doc_id': update['doc_id'], 'expected_version': update['base_version'], **update['payload']}
                response = self.call(service, 'edit', args, OWNERS[update['doc_id']])
                read = self.call(service, 'get', {'doc_id': update['doc_id']}, OWNERS[update['doc_id']])
                search = self.call(service, 'search', {'query': '수정'}, OWNERS[update['doc_id']])
                doc = self.doc(service, update['doc_id'], OWNERS[update['doc_id']])
                indexed = [r for r in search['data']['results'] if r['doc_id'] == update['doc_id']] if search['ok'] else []
                elapsed = (time.perf_counter_ns() - start) / 1e6
                passed = bool(response['ok'] and read['ok'] and doc and doc['version'] == update['expected_version']
                              and doc['metadata']['title'] == update['expected_title'] and indexed
                              and read['data']['version'] == update['expected_version']
                              and read['data']['metadata']['title'] == update['expected_title']
                              and indexed[0]['version'] == update['expected_version'] and elapsed <= 10000)
                update_results.append({'update_id': update['update_id'], 'passed': passed, 'elapsed_ms': elapsed,
                                       'response': response, 'get_response': read, 'new_token_probe': '수정', 'search_result': indexed})
                self.sample('updates', update_results[-1])
        for source in load('unsupported_inputs.json'):
            with self.fresh() as service:
                initial = self.call(service, 'ingest', {'path': source['path'], 'client_document_id': source['input_id']})
                response = initial
                if initial['ok']:
                    response = self.call(service, 'process', {'doc_id': initial['data']['doc_id'], 'expected_version': 1})
                passed = (not response['ok'] and response['error']['code'] == source['expected_error'] and response['state'] == source['expected_state'])
                unsupported.append({'input_id': source['input_id'], 'passed': passed, 'response': response})
                self.sample('unsupported', unsupported[-1])
        totals = {key: sum(m['matches_gold'][key] for m in metadata) for key in ('title', 'category', 'tags')}
        def percentile(samples, threshold, boundary):
            values = sorted(samples)
            rank = math.ceil(.95 * len(values))
            return {'sample_count': len(values), 'nearest_rank': rank, 'p95_ms': values[rank-1], 'threshold_ms': threshold,
                    'passed': values[rank-1] <= threshold, 'boundary': boundary}
        metrics = {'extraction': {'passed': sum(x['failure'] is None and x['ready'] and x['text_correct'] and x['original_correct'] for x in extraction), 'total': len(extraction),
                                  'failed_attempts': sum(x['failure'] is not None for x in extraction)},
                   'unsupported': {'passed': sum(x['passed'] for x in unsupported), 'total': len(unsupported)},
                   'recorded_replay': {'passed': sum(m['exact_recorded_response'] for m in metadata), 'total': len(metadata),
                                       'keys_match': provider_keys == [{'doc_id': d['doc_id'], 'version': 1} for d in DOCS]},
                   'metadata': {key: {'correct': value, 'total': len(metadata), 'rate': value / len(metadata), 'passed': value / len(metadata) >= .9} for key, value in totals.items()},
                   'retrieval': {'executed': True, 'correct': sum(x['correct'] for x in query_results), 'total': len(query_results),
                                 'rate': sum(x['correct'] for x in query_results) / len(query_results)},
                   'body_only_contrast': {'correct': sum(x['correct'] for x in body_results), 'total': len(body_results), 'live_ai': False},
                   'updates': {'passed': sum(x['passed'] for x in update_results), 'total': len(update_results)},
                   'latency': [dict(metric='query', **percentile([q['elapsed_ms'] for q in query_results], 2000, 'dispatch entry to response, all 72 queries including request capture')),
                               dict(metric='ingest_to_ready', **percentile([e['elapsed_ms'] for e in extraction], 5000, 'ingest dispatch start to explicit process ready response, all 120 supported PDFs, excludes interpreter startup'))],
                   'environment': {'python': platform.python_version(), 'platform': platform.platform(), 'processor': platform.processor()}}
        for name, value in [('extraction', extraction), ('metadata', metadata), ('retrieval', query_results), ('updates', update_results),
                            ('unsupported', unsupported), ('body-only-contrast', body_results), ('metrics', metrics)]:
            write_json(self.output / f'{name}.json', value)
        equal(metrics['extraction']['passed'], 120, 'actual PDF extraction')
        equal(metrics['extraction']['failed_attempts'], 0, 'no hidden setup/transport failures')
        equal(metrics['unsupported']['passed'], 12, 'actual unsupported rejections')
        equal(metrics['recorded_replay']['passed'], 120, 'recorded responses preserved including authored errors')
        require(metrics['recorded_replay']['keys_match'], 'provider only called exact original version keys')
        equal(metrics['updates']['passed'], 24, 'actual indexed updates')
        require(metrics['retrieval']['correct'] >= 69, 'actual retrieval at least 69/72')
        require(all(m['passed'] for m in metrics['metadata'].values()), 'actual metadata >=90% each')
        require(all(m['passed'] for m in metrics['latency']), 'latency thresholds')
        return metrics

    def scenario(self, scenario_id):
        with self.fresh() as service:
            if scenario_id == 'S09':
                def interrupt(svc, context):
                    require(Path(context['staged_path']).is_file(), 'real private staged copy exists before interruption')
                    raise RuntimeError('synthetic interruption')
                service.hooks['ingest_after_staging'] = interrupt
                args = {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}
                failed = self.call(service, 'ingest', args, request_id='S09-ingest')
                require(not failed['ok'], 'interrupted ingest must fail')
                equal(len(rows(service.repo.inspect(), 'documents')), 0, 'failed staging is not published')
                service.hooks.clear()
                initial = self.call(service, 'ingest', args, request_id='S09-ingest')
                require(initial['ok'], 'same request can retry interrupted ingest')
                repeated = self.call(service, 'ingest', args, request_id='S09-ingest')
                equal(repeated, initial, 'successful retry idempotency')
                processed = self.call(service, 'process', {'doc_id': 'D001', 'expected_version': 1})
                require(processed['ok'], 'recovered ingest processes normally')
                state = service.repo.inspect()
                equal(len(rows(state, 'documents')), 1, 'only one document')
                equal(len(state['blobs']), 1, 'only one immutable blob')
                equal(state['temp_files'], [], 'no leftover staged content')
                return {'interruption_error': failed['error']['code'], 'recovery': 'ready', 'document_count': 1, 'blob_count': 1}
            if scenario_id == 'S10':
                from doc_service.errors import ServiceError
                self.call(service, 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})
                def missing(svc, context):
                    raise ServiceError('REPLAY_ENTRY_MISSING')
                service.hooks['provider_before'] = missing
                failed = self.call(service, 'process', {'doc_id': 'D001', 'expected_version': 1})
                equal(failed['error']['code'], 'REPLAY_ENTRY_MISSING', 'injected actual provider failure')
                equal(failed['state'], 'failed', 'failed provider state')
                equal(self.doc(service)['original_sha256'], DOCS[0]['sha256'], 'failure retains original')
                equal(rows(service.repo.inspect(), 'index'), [], 'no partial ready index')
                equal(self.call(service, 'search', {'query': '프로젝트001'})['data']['results'], [], 'failed doc hidden from search')
                service.hooks.clear()
                success = self.call(service, 'process', {'doc_id': 'D001', 'expected_version': 1})
                require(success['ok'] and success['state'] == 'ready', 'retry after provider restoration')
                return {'failure': failed, 'retry': success}
            if scenario_id == 'S08':
                attempts = []
                def intercepted(*args, **kwargs):
                    attempts.append({'event': 'socket_or_dns', 'arg_types': [type(a).__name__ for a in args]})
                    self.sample('S08-network-attempt', attempts[-1])
                    raise AssertionError('network attempted in offline service flow')
                with patch.object(socket, 'socket', intercepted), patch.object(socket, 'create_connection', intercepted), patch.object(socket, 'getaddrinfo', intercepted):
                    self.ready(service)
                    require(self.call(service, 'get', {'doc_id': 'D001'})['ok'], 'instrumented get')
                    require(self.call(service, 'search', {'query': '프로젝트001'})['ok'], 'instrumented search')
                result = {'attempts': attempts, 'count': len(attempts), 'scope': 'Python socket construction/create_connection/DNS instrumentation during real ingest/process/get/search; not an OS network sandbox or a proof about all native code paths'}
                write_json(self.output / 'S08-network-observation.json', result)
                equal(len(attempts), 0, 'actual Python network attempts')
                return result
            self.ready(service)
            if scenario_id == 'S01':
                result = self.call(service, 'get', {'doc_id': 'D001'})
                require(result['ok'] and result['state'] == 'ready', 'owned get')
                equal(result['data']['version'], 1, 'owned get version')
                equal(self.doc(service)['original_sha256'], DOCS[0]['sha256'], 'owned original hash')
                equal(self.doc(service)['metadata'], load('metadata.json')[0]['recorded_ai_response'], 'owned metadata')
            elif scenario_id == 'S02':
                before = service.repo.inspect()
                other = self.call(service, 'get', {'doc_id': 'D001'}, 'P02')
                missing = self.call(service, 'get', {'doc_id': 'nonexistent'}, 'P02')
                other.pop('request_id'); missing.pop('request_id')
                equal(other, missing, 'unknown and other-owner indistinguishable')
                equal(other, {'ok': False, 'state': 'ready', 'data': None, 'error': {'code': 'NOT_FOUND', 'message': 'Resource not found', 'retryable': False}}, 'nonrevealing denial')
                equal(service.repo.inspect(), before, 'denied get no state writes')
            elif scenario_id == 'S03':
                before = service.repo.inspect()
                result = self.call(service, 'get', {'doc_id': 'D001'}, None)
                equal(result['error']['code'], 'UNAUTHENTICATED', 'null token')
                equal(result['data'], None, 'no unauthenticated content')
                equal(service.repo.inspect(), before, 'unauthenticated no state writes')
            elif scenario_id == 'S04':
                self.ready(service, 'D011')
                denied = self.call(service, 'search', {'query': '프로젝트001'}, 'P02')
                equal(denied['data']['results'], [], 'cross-account search hidden')
                own = self.call(service, 'search', {'query': '프로젝트011'}, 'P02')
                equal(own['data']['results'][0]['doc_id'], 'D011', 'own search positive')
                require('가상 업무 문서 001' not in json.dumps(denied, ensure_ascii=False), 'no foreign metadata in response')
            elif scenario_id == 'S07':
                args = {'doc_id': 'D001', 'expected_version': 1, 'title': '회수전 제목'}
                require(self.call(service, 'edit', args, request_id='S07-edit')['ok'], 'edit before revocation')
                require(self.call(service, 'backup', {'snapshot_name': 'S07-backup'})['ok'], 'backup before revocation')
                require(self.call(service, 'revoke', {'token': 'synthetic-P01-token'}, 'admin')['ok'], 'admin revoke')
                for op, arguments, request_id in [('get', {'doc_id': 'D001'}, None), ('search', {'query': '프로젝트001'}, None), ('edit', args, 'S07-edit'), ('restore', {'snapshot_name': 'S07-backup'}, None)]:
                    response = self.call(service, op, arguments, request_id=request_id)
                    equal(response['error']['code'], 'UNAUTHENTICATED', f'revoked {op}')
                    equal(response['data'], None, f'revoked {op} leaks no cache content')
                # A still-authorized account restore also must not roll back another account's revocation.
                self.ready(service, 'D011')
                self.call(service, 'backup', {'snapshot_name': 'S07-other-backup'}, 'P02')
                require(self.call(service, 'restore', {'snapshot_name': 'S07-other-backup'}, 'P02')['ok'], 'other account restore')
                equal(self.call(service, 'get', {'doc_id': 'D001'})['error']['code'], 'UNAUTHENTICATED', 'revocation survives restore')
            elif scenario_id == 'S16':
                require(self.call(service, 'backup', {'snapshot_name': 'S16-bad'})['ok'], 'owned snapshot setup')
                manifest = Path(service.repo.root) / 'snapshots/P01/S16-bad/manifest.json'
                manifest.write_text('{"deliberately_corrupted_test_snapshot":true}', encoding='utf-8')
                before = service.repo.inspect()
                failure = self.call(service, 'restore', {'snapshot_name': 'S16-bad'})
                equal(failure['error']['code'], 'CORRUPT_SNAPSHOT', 'actual corrupt snapshot error')
                equal(service.repo.inspect(), before, 'corrupt restore has no partial writes')
                require(self.call(service, 'backup', {'snapshot_name': 'S16-good'})['ok'], 'normal snapshot setup')
                def interrupt(svc, context):
                    require(Path(context['staging_dir']).is_dir(), 'real restore staging exists')
                    raise RuntimeError('synthetic before-promote interruption')
                service.hooks['restore_before_promote'] = interrupt
                before = service.repo.inspect()
                failure = self.call(service, 'restore', {'snapshot_name': 'S16-good'})
                equal(failure['error']['code'], 'RESTORE_INTERRUPTED', 'actual promote interruption error')
                equal(service.repo.inspect(), before, 'interrupted restore preserves post-maintenance business state')
                service.hooks.clear()
                require(self.call(service, 'restore', {'snapshot_name': 'S16-good'})['ok'], 'normal restore positive contrast')
                equal(self.doc(service)['version'], 2, 'fresh live version on restore')
                equal(self.doc(service)['original_sha256'], DOCS[0]['sha256'], 'restored original integrity')
            else:
                raise AssertionError(f'Unhandled scenario {scenario_id}')
            write_json(self.output / f'{scenario_id}-state.json', service.repo.inspect())
            return {'actual_requests_and_storage_checked': True}

    def execute(self):
        for case in load('access-request-sequences.json')['sequences']:
            self.run_case(case['id'], lambda case=case: self.vector(case))
        for case in load('undo-retention-vectors.json')['cases']:
            self.run_case(case['id'], lambda case=case: self.vector(case))
        for scenario in ('S01', 'S02', 'S03', 'S04', 'S07', 'S08', 'S09', 'S10', 'S16'):
            self.run_case(scenario, lambda scenario=scenario: self.scenario(scenario))
        self.run_case('S12', self.s12)
        self.run_case('corpus', self.corpus)
        result = self.finish()
        by_id = {row['id']: row for row in self.results}
        groups = {'S05': ['S05'], 'S06': ['S06-delete', 'S06-undelete', 'S06-restore'],
                  'S11': [c['id'] for c in load('undo-retention-vectors.json')['cases'] if c['id'].startswith('undo-') or c['id'] == 'document-retention-before-undo'],
                  'S13': ['undelete-before', 'undelete-at', 'undelete-after', 'document-retention-before-undelete'],
                  'S14': ['backup-before', 'backup-at', 'backup-after', 'restore-current-delete-overlay'],
                  'S15': ['S06-restore', 'restore-does-not-reset-lifetime']}
        scenarios = []
        for i in range(1, 17):
            name = f'S{i:02d}'
            members = groups.get(name, [name])
            scenarios.append({'id': name, 'passed': all(by_id[c]['passed'] for c in members), 'evidence': [f'{c}.json' for c in members]})
        write_json(self.output / 'scenario-summary.json', scenarios)
        return result

    def finish(self):
        result = {'executed': len(self.results), 'passed': sum(r['passed'] for r in self.results),
                  'failed': sum(not r['passed'] for r in self.results), 'skipped': 0, 'results': self.results}
        write_json(self.output / 'summary.json', result)
        return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = Run(args.output).execute()
    print(json.dumps({key: result[key] for key in ('executed', 'passed', 'failed', 'skipped')}))
    raise SystemExit(bool(result['failed']))
