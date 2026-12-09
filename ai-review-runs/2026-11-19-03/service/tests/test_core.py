import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

try:
    from doc_service.dispatcher import Service, EnvelopeError
    from doc_service.errors import ServiceError
    from doc_service.jobs import complete_job
except ImportError:
    Service = None

ASSETS = Path(__file__).resolve().parents[2] / 'bundle' / 'assets'


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(Service, 'The production service must implement the approved contract')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.service = Service(ASSETS, Path(self.tmp.name))
        self.addCleanup(lambda: self.service.close())
        self.number = 0

    def call(self, op, args=None, owner='P01', request_id=None):
        self.number += 1
        return self.service.dispatch({'request_id': request_id or str(self.number),
            'token': f'synthetic-{owner}-token', 'op': op, 'args': args or {}})

    def ready(self, doc_id='D001'):
        self.assertTrue(self.call('ingest', {'path': f'assets/pdf/{doc_id}.pdf', 'client_document_id': doc_id})['ok'])
        response = self.call('process', {'doc_id': doc_id, 'expected_version': 1})
        self.assertTrue(response['ok'], response)
        return response

    def test_explicit_processing_and_persistence(self):
        first = self.call('ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})
        self.assertEqual(('received', 1), (first['state'], first['data']['version']))
        self.assertEqual([], self.call('search', {'query': '프로젝트001'})['data']['results'])
        response = self.call('process', {'doc_id': 'D001', 'expected_version': 1})
        self.assertEqual('applied', response['data']['completion_outcome'])
        original = self.service.repo.get_document('P01', 'D001')
        self.assertEqual(hashlib.sha256((ASSETS / 'pdf/D001.pdf').read_bytes()).hexdigest(), original['original_sha256'])
        self.service.close()
        self.service = Service(ASSETS, Path(self.tmp.name))
        self.assertEqual(original, self.service.repo.get_document('P01', 'D001'))

    def test_auth_and_argument_validation_without_target_leakage(self):
        self.ready()
        before = self.service.repo.inspect()
        for op in ('get', 'edit', 'undo', 'delete', 'undelete'):
            args = {'doc_id': 'D001'}
            if op != 'get': args['expected_version'] = 1
            if op == 'edit': args['title'] = 'other'
            denied = self.call(op, args, 'P02')
            self.assertEqual({'code': 'NOT_FOUND', 'message': 'Resource not found', 'retryable': False}, denied['error'])
            self.assertIsNone(denied['data'])
        self.assertEqual(before, self.service.repo.inspect())
        self.assertEqual('FORBIDDEN', self.call('tick', {'advance_seconds': 1})['error']['code'])
        self.assertEqual('INVALID_ARGUMENT', self.call('get', {'doc_id': 'D001', 'ignored': 1})['error']['code'])
        self.assertEqual('INVALID_ARGUMENT', self.call('edit', {'doc_id': 'D001', 'expected_version': True, 'title': 'x'})['error']['code'])

    def test_envelope_failure_differs_from_null_token(self):
        with self.assertRaises(EnvelopeError): self.service.dispatch({'op': 'get'})
        response = self.service.dispatch({'request_id': 'n', 'token': None, 'op': 'get', 'args': {'doc_id': 'D001'}})
        self.assertEqual('UNAUTHENTICATED', response['error']['code'])

    def test_owner_path_and_client_identity_guards(self):
        for path in ('../bundle/assets/pdf/D001.pdf', 'assets/../../pdf/D001.pdf', 'C:/x.pdf', 'assets/assets/pdf/D001.pdf'):
            self.assertEqual('INVALID_PATH', self.call('ingest', {'path': path, 'client_document_id': 'D001'})['error']['code'])
        self.assertEqual('FORBIDDEN', self.call('ingest', {'path': 'assets/pdf/D011.pdf', 'client_document_id': 'D011'})['error']['code'])
        self.assertEqual('FORBIDDEN', self.call('ingest', {'path': 'assets/unsupported/SCAN01.pdf', 'client_document_id': 'SCAN01'}, 'P02')['error']['code'])

    def test_staging_failure_retry_and_request_conflict(self):
        def fail(*args): raise RuntimeError('injected')
        self.service.hooks['ingest_after_staging'] = fail
        args = {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}
        self.assertFalse(self.call('ingest', args, request_id='same')['ok'])
        self.assertEqual([], self.service.repo.inspect()['documents'])
        self.assertEqual([], self.service.repo.inspect()['temp_files'])
        self.service.hooks.clear()
        first = self.call('ingest', args, request_id='same')
        self.assertEqual(first, self.call('ingest', args, request_id='same'))
        self.assertEqual(1, len(self.service.repo.inspect()['documents']))
        self.assertEqual('REQUEST_ID_CONFLICT', self.call('ingest', dict(args, client_document_id='other'), request_id='same')['error']['code'])

    def test_provider_failure_no_index_and_same_version_retry(self):
        self.call('ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})
        def fail(*args): raise ServiceError('REPLAY_ENTRY_MISSING')
        self.service.hooks['provider_before'] = fail
        response = self.call('process', {'doc_id': 'D001', 'expected_version': 1})
        self.assertEqual(('failed', 'REPLAY_ENTRY_MISSING'), (response['state'], response['error']['code']))
        self.assertEqual([], self.service.repo.inspect()['index'])
        self.service.hooks.clear()
        self.assertTrue(self.call('process', {'doc_id': 'D001', 'expected_version': 1})['ok'])

    def test_missing_recorded_version_never_falls_back(self):
        ingested = self.call('ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'new-allowed-copy'})
        response = self.call('process', {'doc_id': ingested['data']['doc_id'], 'expected_version': 1})
        self.assertEqual('REPLAY_ENTRY_MISSING', response['error']['code'])
        self.assertEqual([], self.service.repo.inspect()['index'])

    def test_metadata_edit_undo_exact_confirmations_and_single_level(self):
        initial = self.ready()['data']['metadata']
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': '이전 확정 제목'})
        self.call('edit', {'doc_id': 'D001', 'expected_version': 2, 'tags': ['새확정태그']})
        response = self.call('undo', {'doc_id': 'D001', 'expected_version': 3})
        self.assertEqual(4, response['data']['version'])
        self.assertEqual(dict(initial, title='이전 확정 제목'), response['data']['metadata'])
        self.assertEqual(['title'], response['data']['user_confirmed_fields'])
        history = self.service.repo.inspect()['history']
        edits = [h for h in history if h['kind'] == 'edit']
        self.assertTrue(edits[-1]['consumed'])
        self.assertEqual(edits[-1]['history_id'], history[-1]['target_edit_id'])
        before = self.service.repo.inspect()
        self.assertEqual('NO_UNDO', self.call('undo', {'doc_id': 'D001', 'expected_version': 4})['error']['code'])
        self.assertEqual(before, self.service.repo.inspect())

    def test_index_failure_rolls_back_edit(self):
        self.ready()
        before = self.service.repo.inspect()
        def fail(*args): raise RuntimeError('injected')
        self.service.hooks['index_before'] = fail
        result = self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'must roll back'})
        self.assertEqual('INDEX_FAILED', result['error']['code'])
        self.assertEqual(before, self.service.repo.inspect())

    def test_normal_duplicate_and_stale_completion_guard(self):
        captured = []
        self.service.hooks['completion_observer'] = lambda service, env: captured.append(copy.deepcopy(env))
        self.ready()
        before = self.service.repo.inspect()
        self.assertEqual('duplicate_ignored', complete_job(self.service, captured[0])['outcome'])
        self.assertEqual(before, self.service.repo.inspect())
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': '확정'})
        before = self.service.repo.inspect()
        for _ in range(2):
            self.assertEqual('stale_ignored', complete_job(self.service, captured[0])['outcome'])
            self.assertEqual(before, self.service.repo.inspect())
        self.assertEqual([{'doc_id': 'D001', 'version': 1}], self.service.provider.calls)

    def test_deleted_and_revoked_completion_auth_before_version(self):
        captured = []
        self.service.hooks['completion_observer'] = lambda service, env: captured.append(copy.deepcopy(env))
        self.ready()
        self.call('delete', {'doc_id': 'D001', 'expected_version': 1})
        before = self.service.repo.inspect()
        self.assertEqual('inactive_ignored', complete_job(self.service, captured[0])['outcome'])
        self.assertEqual(before, self.service.repo.inspect())
        self.call('undelete', {'doc_id': 'D001', 'expected_version': 2})
        self.call('revoke', {'token': 'synthetic-P01-token'}, 'admin')
        before = self.service.repo.inspect()
        self.assertEqual('unauthorized_ignored', complete_job(self.service, captured[0])['outcome'])
        self.assertEqual(before, self.service.repo.inspect())

    def test_retention_purges_all_live_content_and_stale_cache(self):
        self.ready()
        cached = self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'purge-private-content'}, request_id='cached-edit')
        self.assertTrue(cached['ok'])
        self.call('delete', {'doc_id': 'D001', 'expected_version': 2})
        self.call('tick', {'advance_seconds': 86400}, 'admin')
        state = self.service.repo.inspect()
        for table in ('documents', 'history', 'index', 'jobs'):
            self.assertEqual([], state[table])
        self.assertEqual({}, state['blobs'])
        self.assertEqual('purged', state['lifecycle'][0]['state'])
        self.assertEqual('RETENTION_EXPIRED', self.call('undelete', {'doc_id': 'D001', 'expected_version': 1})['error']['code'])
        self.assertEqual('NOT_FOUND', self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'purge-private-content'}, request_id='cached-edit')['error']['code'])
        self.assertNotIn(b'purge-private-content', (Path(self.tmp.name) / 'service.sqlite3').read_bytes())

    def test_restore_versions_overlay_and_live_only_removal(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'b'})
        self.ready('D002')
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'new'})
        restored = self.call('restore', {'snapshot_name': 'b'})
        self.assertEqual({'D001': 3}, restored['data']['restored_document_versions'])
        self.assertIsNone(self.service.repo.get_document('P01', 'D002'))
        self.assertEqual('NO_UNDO', self.call('undo', {'doc_id': 'D001', 'expected_version': 3})['error']['code'])
        self.call('delete', {'doc_id': 'D001', 'expected_version': 3})
        self.assertEqual(0, self.call('restore', {'snapshot_name': 'b'})['data']['restored_document_count'])
        self.assertEqual('NOT_FOUND', self.call('get', {'doc_id': 'D001'})['error']['code'])

    def test_restore_corruption_and_interruption_preserve_state(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'b'})
        self.call('backup', {'snapshot_name': 'good'})
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'current'})
        path = Path(self.tmp.name) / 'snapshots/P01/b/account.sqlite3'
        path.write_bytes(b'corrupt')
        baseline = self.service.repo.inspect()
        self.assertEqual('CORRUPT_SNAPSHOT', self.call('restore', {'snapshot_name': 'b'})['error']['code'])
        self.assertEqual(baseline, self.service.repo.inspect())
        def fail(*args): raise RuntimeError('injected')
        self.service.hooks['restore_before_promote'] = fail
        self.assertEqual('RESTORE_INTERRUPTED', self.call('restore', {'snapshot_name': 'good'})['error']['code'])
        self.assertEqual(baseline, self.service.repo.inspect())

    def test_clock_and_revocation_persist_outside_restore(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'b'})
        origin = self.service.repo.now()
        self.call('tick', {'advance_seconds': 2}, 'admin')
        self.call('revoke', {'token': 'synthetic-P02-token'}, 'admin')
        self.call('restore', {'snapshot_name': 'b'})
        self.service.close()
        self.service = Service(ASSETS, Path(self.tmp.name))
        self.assertEqual(origin + 2, self.service.repo.now())
        self.assertEqual('UNAUTHENTICATED', self.call('list', owner='P02')['error']['code'])

    def test_search_normalization_frequency_ties_and_zero_exclusion(self):
        self.ready()
        self.ready('D002')
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'ＡＡ aa aa'})
        self.call('edit', {'doc_id': 'D002', 'expected_version': 1, 'title': 'aa'})
        results = self.call('search', {'query': 'AA 문서'})['data']['results']
        self.assertEqual([('D001', 3), ('D002', 1)], [(r['doc_id'], r['score']) for r in results])
        self.assertEqual([], self.call('search', {'query': 'doesnotexist'})['data']['results'])
        self.assertEqual('EMPTY_QUERY', self.call('search', {'query': ' 문서 '})['error']['code'])

    def test_quotas_are_per_owner_month_and_search_request_id(self):
        self.service.quotas['monthly_docs'] = 1
        args = {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}
        self.assertTrue(self.call('ingest', args, request_id='same')['ok'])
        self.assertTrue(self.call('ingest', args, request_id='same')['ok'])
        self.assertEqual('QUOTA_EXCEEDED', self.call('ingest', dict(args, client_document_id='another'))['error']['code'])
        self.service.quotas['monthly_queries'] = 1
        self.assertTrue(self.call('search', {'query': 'x'}, request_id='q')['ok'])
        self.assertTrue(self.call('search', {'query': 'x'}, request_id='q')['ok'])
        self.assertEqual('QUOTA_EXCEEDED', self.call('search', {'query': 'x'})['error']['code'])
        self.assertTrue(self.call('search', {'query': 'x'}, 'P02')['ok'])
        self.call('tick', {'advance_seconds': 30 * 86400}, 'admin')
        self.assertTrue(self.call('search', {'query': 'x'})['ok'])


if __name__ == '__main__':
    unittest.main()
