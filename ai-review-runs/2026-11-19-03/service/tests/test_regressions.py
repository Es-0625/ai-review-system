"""Contract and failure-injection regressions; derived assets stay in temp dirs."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid
import pymupdf
from doc_service.dispatcher import Service
from doc_service.errors import ServiceError
from doc_service.extract import validate_pdf, extract_text
from doc_service.jobs import complete_job

ASSETS = Path(__file__).resolve().parents[2] / 'bundle' / 'assets'


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.service = Service(ASSETS, self.root / 'state')
        self.addCleanup(lambda: self.service.close())
        self.counter = 0

    def call(self, op, args=None, owner='P01', request_id=None):
        self.counter += 1
        return self.service.dispatch({'request_id': request_id or str(self.counter), 'token': f'synthetic-{owner}-token', 'op': op, 'args': args or {}})

    def ingest(self, doc='D001', client=None):
        return self.call('ingest', {'path': f'assets/pdf/{doc}.pdf', 'client_document_id': client or doc})

    def ready(self):
        self.assertTrue(self.ingest()['ok'])
        result = self.call('process', {'doc_id': 'D001', 'expected_version': 1})
        self.assertTrue(result['ok'], result)

    def derived_assets(self, raw):
        directory = self.root / ('bundle-' + uuid.uuid4().hex)
        assets = directory / 'assets'
        (assets / 'pdf').mkdir(parents=True)
        for name in ('documents.json', 'metadata.json', 'unsupported_inputs.json'):
            shutil.copyfile(ASSETS / name, assets / name)
        shutil.copyfile(ASSETS.parent / 'runtime-contract.json', directory / 'runtime-contract.json')
        (assets / 'pdf/D001.pdf').write_bytes(raw)
        documents = json.loads((assets / 'documents.json').read_text(encoding='utf-8'))
        documents[0]['sha256'] = hashlib.sha256(raw).hexdigest()
        (assets / 'documents.json').write_text(json.dumps(documents, ensure_ascii=False), encoding='utf-8')
        return assets

    def use_assets(self, assets):
        self.service.close()
        self.service = Service(assets, self.root / ('state-' + uuid.uuid4().hex))

    def test_alias_allocates_uuid_and_preserves_client_identity(self):
        result = self.ingest(client='client-alias')
        actual = result['data']['doc_id']
        self.assertNotEqual('client-alias', actual)
        self.assertEqual(actual, str(uuid.UUID(actual)))
        self.assertEqual('client-alias', self.service.repo.get_document('P01', actual)['client_document_id'])
        self.assertEqual('DOCUMENT_EXISTS', self.ingest(client='client-alias')['error']['code'])
        missing = self.call('process', {'doc_id': actual, 'expected_version': 1})
        self.assertEqual('REPLAY_ENTRY_MISSING', missing['error']['code'])

    def test_known_id_cannot_claim_different_fixture(self):
        self.assertEqual('INVALID_ARGUMENT', self.ingest('D001', 'D002')['error']['code'])
        self.assertEqual([], self.service.repo.inspect()['documents'])

    def test_safe_delete_response_replay_is_idempotent(self):
        self.ready()
        args = {'doc_id': 'D001', 'expected_version': 1}
        first = self.call('delete', args, request_id='delete-once')
        baseline = self.service.inspect()
        self.assertEqual(first, self.call('delete', args, request_id='delete-once'))
        self.assertEqual(baseline, self.service.inspect())
        self.call('tick', {'advance_seconds': 86400}, 'admin')
        self.assertEqual('NOT_FOUND', self.call('delete', args, request_id='delete-once')['error']['code'])

    def test_input_bundle_cannot_be_state_root(self):
        assets = self.derived_assets((ASSETS / 'pdf/D001.pdf').read_bytes())
        unsafe = assets.parent / 'attempted-state'
        with self.assertRaises(ValueError):
            unexpected = Service(assets, unsafe)
            self.addCleanup(unexpected.close)
        self.assertFalse(unsafe.exists())

    def test_size_limit_rejected_without_registration_or_quota(self):
        assets = self.derived_assets(b'%PDF-' + b' ' * 5242880)
        self.use_assets(assets)
        self.assertEqual('LIMIT_EXCEEDED', self.ingest()['error']['code'])
        self.assertEqual(0, self.service.repo.usage('P01')['monthly_documents'])
        self.assertEqual([], self.service.inspect()['documents'])

    def test_eleven_pages_rejected_at_ingest(self):
        with pymupdf.open() as pdf:
            for _ in range(11): pdf.new_page().insert_text((72, 72), 'synthetic page')
            raw = pdf.tobytes()
        self.use_assets(self.derived_assets(raw))
        self.assertEqual('LIMIT_EXCEEDED', self.ingest()['error']['code'])

    def test_non_pdf_rejected_before_registration(self):
        self.use_assets(self.derived_assets(b'not a pdf'))
        self.assertEqual('UNSUPPORTED_FORMAT', self.ingest()['error']['code'])
        self.assertEqual([], self.service.inspect()['documents'])

    def test_empty_and_partial_extraction_never_ready(self):
        for partial in (False, True):
            with self.subTest(partial=partial):
                with pymupdf.open() as pdf:
                    first = pdf.new_page()
                    if partial: first.insert_text((72, 72), 'synthetic text')
                    pdf.new_page()
                    raw = pdf.tobytes()
                self.use_assets(self.derived_assets(raw))
                self.assertTrue(self.ingest()['ok'])
                result = self.call('process', {'doc_id': 'D001', 'expected_version': 1})
                self.assertEqual('EXTRACT_FAILED', result['error']['code'])
                self.assertEqual('failed', result['state'])
                self.assertEqual([], self.service.inspect()['index'])

    def test_all_boolean_numeric_and_unknown_args_rejected(self):
        self.ready()
        for op, args in [('list', {'limit': True}), ('list', {'offset': False}), ('search', {'query': 'x', 'limit': True}), ('undo', {'doc_id': 'D001', 'expected_version': False}), ('restore', {'snapshot_name': 'b', 'doc_id': 'D001'}), ('edit', {'doc_id': 'D001', 'expected_version': 1}), ('process', {'doc_id': 'D001', 'expected_version': 0})]:
            with self.subTest(op=op, args=args): self.assertEqual('INVALID_ARGUMENT', self.call(op, args)['error']['code'])
        self.assertEqual('INVALID_ARGUMENT', self.call('tick', {'advance_seconds': True}, 'admin')['error']['code'])

    def test_snapshot_names_are_names_not_paths(self):
        for name in ('../outside', 'C:/outside', 'a/b', '한글', '.', '', 'x' * 65):
            with self.subTest(name=name): self.assertEqual('INVALID_ARGUMENT', self.call('backup', {'snapshot_name': name})['error']['code'])

    def test_failed_metadata_validation_has_no_mutation(self):
        self.ready()
        baseline = self.service.inspect()
        for data in ({'title': ''}, {'title': 'x' * 121}, {'category': 'unknown'}, {'tags': ['same', 'same']}, {'tags': ['x' * 41]}, {'tags': [False]}):
            response = self.call('edit', {'doc_id': 'D001', 'expected_version': 1, **data})
            self.assertEqual('INVALID_METADATA', response['error']['code'])
            self.assertEqual(baseline, self.service.inspect())

    def test_deleted_processing_undeletes_failed_without_provider_rerun(self):
        self.ingest()
        def delete_at_provider(service, context):
            deleted = self.call('delete', {'doc_id': 'D001', 'expected_version': 1})
            self.assertTrue(deleted['ok'])
        self.service.hooks['provider_before'] = delete_at_provider
        result = self.call('process', {'doc_id': 'D001', 'expected_version': 1})
        self.assertFalse(result['ok'])
        self.service.hooks.clear()
        calls_before = len(self.service.provider.calls)
        undone = self.call('undelete', {'doc_id': 'D001', 'expected_version': 2})
        self.assertEqual('failed', undone['state'])
        self.assertEqual('PROCESS_INTERRUPTED', undone['data']['error']['code'])
        self.assertEqual(calls_before, len(self.service.provider.calls))

    def test_restore_index_failure_rolls_back_every_document(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'b'})
        self.call('edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'current'})
        baseline = self.service.inspect()
        def fail(*args): raise RuntimeError('injected index failure')
        self.service.hooks['index_before'] = fail
        result = self.call('restore', {'snapshot_name': 'b'})
        self.assertEqual('INDEX_FAILED', result['error']['code'])
        self.assertEqual(baseline, self.service.inspect())

    def test_startup_cleans_abandoned_snapshot_and_staged_payload(self):
        self.ready()
        orphan = self.service.repo.root / 'snapshots/P01/orphan'
        orphan.mkdir(parents=True)
        (orphan / 'account.sqlite3').write_bytes(b'abandoned')
        staged = self.service.repo.root / 'tmp/staged.pdf'
        staged.write_bytes(b'incomplete')
        root = self.service.repo.root
        self.service.close()
        self.service = Service(ASSETS, root)
        self.assertFalse(orphan.exists())
        self.assertEqual([], self.service.inspect()['temp_files'])
        self.assertTrue(self.call('get', {'doc_id': 'D001'})['ok'])

    def test_denied_cross_account_does_not_run_target_expiry(self):
        self.ready()
        baseline = self.service.inspect()
        response = self.call('undo', {'doc_id': 'D001', 'expected_version': 1}, 'P02')
        self.assertEqual('NOT_FOUND', response['error']['code'])
        self.assertEqual(baseline, self.service.inspect())

    def test_same_read_id_is_current_after_delete(self):
        self.ready()
        self.assertTrue(self.call('get', {'doc_id': 'D001'}, request_id='read')['ok'])
        self.call('delete', {'doc_id': 'D001', 'expected_version': 1})
        self.assertEqual('NOT_FOUND', self.call('get', {'doc_id': 'D001'}, request_id='read')['error']['code'])

    def test_same_search_id_is_current_and_counted_once(self):
        self.ready()
        self.assertEqual(1, len(self.call('search', {'query': '프로젝트001'}, request_id='query')['data']['results']))
        self.call('delete', {'doc_id': 'D001', 'expected_version': 1})
        self.assertEqual([], self.call('search', {'query': '프로젝트001'}, request_id='query')['data']['results'])
        self.assertEqual(1, self.service.repo.usage('P01')['monthly_queries'])

    def test_recorded_provider_requires_exact_version_for_same_document(self):
        text = 'version-key unit probe'
        self.assertEqual('가상 업무 문서 001', self.service.provider.metadata('D001', 1, text)['title'])
        with self.assertRaises(ServiceError) as failure:
            self.service.provider.metadata('D001', 2, text)
        self.assertEqual('REPLAY_ENTRY_MISSING', failure.exception.code)
        self.assertEqual([{'doc_id': 'D001', 'version': 1}, {'doc_id': 'D001', 'version': 2}], self.service.provider.calls)

    def test_process_after_received_undelete_uses_fresh_version_key(self):
        self.assertTrue(self.ingest()['ok'])
        self.assertTrue(self.call('delete', {'doc_id': 'D001', 'expected_version': 1})['ok'])
        restored = self.call('undelete', {'doc_id': 'D001', 'expected_version': 2})
        self.assertEqual(('received', 3), (restored['state'], restored['data']['version']))
        result = self.call('process', {'doc_id': 'D001', 'expected_version': 3})
        self.assertEqual(('failed', 'REPLAY_ENTRY_MISSING'), (result['state'], result['error']['code']))
        self.assertEqual([{'doc_id': 'D001', 'version': 3}], self.service.provider.calls)
        self.assertEqual([], self.service.inspect()['index'])

    def test_successful_alias_ingest_is_not_reapplied_after_purge(self):
        args = {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'one-time-alias'}
        first = self.call('ingest', args, request_id='one-time-ingest')
        self.assertTrue(first['ok'])
        self.call('tick', {'advance_seconds': 2592000}, 'admin')
        state_root = self.service.repo.root
        self.service.close()
        self.service = Service(ASSETS, state_root)
        baseline = self.service.inspect()
        response = self.call('ingest', args, request_id='one-time-ingest')
        self.assertEqual('NOT_FOUND', response['error']['code'] if response['error'] else None)
        self.assertEqual(baseline, self.service.inspect())
        self.assertEqual([], self.service.inspect()['documents'])

    def test_redacted_successful_restore_cannot_overwrite_later_edit(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'b'})
        first = self.call('restore', {'snapshot_name': 'b'}, request_id='restore-once')
        self.assertTrue(first['ok'])
        self.call('delete', {'doc_id': 'D001', 'expected_version': 2})
        self.call('undelete', {'doc_id': 'D001', 'expected_version': 3})
        self.call('edit', {'doc_id': 'D001', 'expected_version': 4, 'title': 'later user choice'})
        baseline = self.service.inspect()
        replay = self.call('restore', {'snapshot_name': 'b'}, request_id='restore-once')
        self.assertEqual(first, replay)
        self.assertEqual(baseline, self.service.inspect())
        self.assertEqual('later user choice', self.service.repo.get_document('P01', 'D001')['metadata']['title'])

    def junction(self, link, target):
        target.mkdir(parents=True)
        command = "New-Item -ItemType Junction -Path '" + str(link).replace("'", "''") + "' -Target '" + str(target).replace("'", "''") + "' | Out-Null"
        completed = subprocess.run(['powershell.exe', '-NoProfile', '-Command', command], capture_output=True, timeout=30)
        self.assertEqual(0, completed.returncode, completed.stderr.decode('utf-8', errors='replace'))
        self.addCleanup(lambda: os.rmdir(link) if link.exists() else None)

    def test_blob_owner_junction_cannot_write_outside_state(self):
        outside = self.root / 'outside-blobs'
        self.junction(self.service.repo.root / 'blobs/P01', outside)
        result = self.ingest()
        self.assertFalse(result['ok'])
        self.assertEqual([], list(outside.rglob('*')))

    def test_snapshot_owner_junction_cannot_write_outside_state(self):
        self.ready()
        outside = self.root / 'outside-snapshots'
        self.junction(self.service.repo.root / 'snapshots/P01', outside)
        result = self.call('backup', {'snapshot_name': 'b'})
        self.assertFalse(result['ok'])
        self.assertEqual([], list(outside.rglob('*')))

    def test_malformed_utf8_is_cli_exit_two_without_traceback(self):
        command = [sys.executable, '-X', 'utf8', '-m', 'doc_service', '--assets', str(ASSETS), '--state-dir', str(self.root / 'utf8-state')]
        prefix = json.dumps({'request_id': 'valid-before-malformed', 'token': 'synthetic-P01-token', 'op': 'list', 'args': {}}).encode('utf-8') + b'\n'
        completed = subprocess.run(command, cwd=Path(__file__).resolve().parents[1], input=prefix + b'\xff\n', capture_output=True, timeout=30)
        self.assertEqual(2, completed.returncode)
        self.assertNotIn(b'Traceback', completed.stderr)
        responses = completed.stdout.splitlines()
        self.assertEqual(1, len(responses))
        self.assertTrue(json.loads(responses[0])['ok'])

    def test_restore_cleanup_failure_rolls_back_database_and_files(self):
        self.ready()
        self.call('backup', {'snapshot_name': 'old'})
        self.assertTrue(self.ingest('D002')['ok'])
        self.assertTrue(self.call('process', {'doc_id': 'D002', 'expected_version': 1})['ok'])
        self.assertTrue(self.ingest('D003')['ok'])
        self.assertTrue(self.call('process', {'doc_id': 'D003', 'expected_version': 1})['ok'])
        second = self.service.repo.get_document('P01', 'D002')
        third = self.service.repo.get_document('P01', 'D003')
        second_path = self.service.repo.blob_path('P01', second['original_sha256'])
        third_path = self.service.repo.blob_path('P01', third['original_sha256'])
        # The second removal is read-only, exercising restoration of a file that
        # was already physically removed earlier in the same transaction.
        blocked_path = max((second_path, third_path), key=lambda p: p.name)
        blocked_path.chmod(stat.S_IREAD)
        self.addCleanup(lambda: blocked_path.chmod(stat.S_IWRITE) if blocked_path.exists() else None)
        baseline = self.service.inspect()
        failed = self.call('restore', {'snapshot_name': 'old'}, request_id='cleanup-restore')
        self.assertFalse(failed['ok'])
        self.assertEqual('RESTORE_INTERRUPTED', failed['error']['code'])
        self.assertEqual(baseline, self.service.inspect())
        self.assertTrue(second_path.exists(), 'Earlier removals must be restored when a later removal fails')
        blocked_path.chmod(stat.S_IWRITE)
        retried = self.call('restore', {'snapshot_name': 'old'}, request_id='cleanup-restore')
        self.assertTrue(retried['ok'], retried)
        self.assertIsNone(self.service.repo.get_document('P01', 'D002'))
        self.assertIsNone(self.service.repo.get_document('P01', 'D003'))
        self.assertFalse(second_path.exists())
        self.assertFalse(third_path.exists())

    def test_exact_ten_page_limit_is_supported(self):
        with pymupdf.open() as pdf:
            for _ in range(10): pdf.new_page().insert_text((72, 72), 'ten-page supported text')
            raw = pdf.tobytes()
        self.use_assets(self.derived_assets(raw))
        response = self.ingest()
        self.assertTrue(response['ok'], response)
        doc = self.service.repo.get_document('P01', 'D001')
        path = self.service.repo.blob_path('P01', doc['original_sha256'])
        self.assertEqual(10, extract_text(path).count('ten-page supported text'))

    def test_exact_five_mebibyte_limit_is_supported(self):
        raw = (ASSETS / 'pdf/D001.pdf').read_bytes()
        padded = raw + b' ' * (5242880 - len(raw))
        self.use_assets(self.derived_assets(padded))
        response = self.ingest()
        self.assertTrue(response['ok'], response)
        doc = self.service.repo.get_document('P01', 'D001')
        path = self.service.repo.blob_path('P01', doc['original_sha256'])
        self.assertEqual(5242880, path.stat().st_size)
        self.assertIn('프로젝트001', extract_text(path))

    def cli_requests(self, requests):
        state = self.root / ('unicode-state-' + uuid.uuid4().hex)
        command = [sys.executable, '-B', '-X', 'utf8', '-m', 'doc_service', '--assets', str(ASSETS), '--state-dir', str(state)]
        payload = ''.join(json.dumps(request, ensure_ascii=True) + '\n' for request in requests).encode('ascii')
        return subprocess.run(command, cwd=Path(__file__).resolve().parents[1], input=payload, capture_output=True, timeout=30)

    def test_escaped_lone_surrogate_request_id_is_malformed_envelope(self):
        prefix = {'request_id': 'valid-first', 'token': 'synthetic-P01-token', 'op': 'list', 'args': {}}
        malformed = dict(prefix, request_id='\ud800')
        result = self.cli_requests([prefix, malformed])
        self.assertEqual(2, result.returncode)
        self.assertNotIn(b'Traceback', result.stderr)
        responses = result.stdout.splitlines()
        self.assertEqual(1, len(responses))
        self.assertTrue(json.loads(responses[0])['ok'])

    def test_escaped_surrogates_in_metadata_values_and_keys_are_rejected(self):
        for metadata in ({'title': '\udfff'}, {'tags': ['valid', '\ud800']}, {'\ud800': 'invalid-key'}):
            with self.subTest(metadata=ascii(metadata)):
                request = {'request_id': 'bad-args', 'token': 'synthetic-P01-token', 'op': 'edit',
                           'args': {'doc_id': 'D001', 'expected_version': 1, **metadata}}
                result = self.cli_requests([request])
                self.assertEqual(2, result.returncode)
                self.assertEqual(b'', result.stdout)
                self.assertNotIn(b'Traceback', result.stderr)

    def test_korean_and_valid_non_bmp_surrogate_pairs_remain_supported(self):
        requests = [
            {'request_id': '등록😀', 'token': 'synthetic-P01-token', 'op': 'ingest', 'args': {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}},
            {'request_id': '처리💡', 'token': 'synthetic-P01-token', 'op': 'process', 'args': {'doc_id': 'D001', 'expected_version': 1}},
            {'request_id': '수정😀', 'token': 'synthetic-P01-token', 'op': 'edit', 'args': {'doc_id': 'D001', 'expected_version': 1, 'title': '한국어 확정 😀', 'tags': ['보존💡']}},
        ]
        result = self.cli_requests(requests)
        self.assertEqual(0, result.returncode, result.stderr.decode('utf-8'))
        responses = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(3, len(responses))
        self.assertTrue(all(response['ok'] for response in responses))
        self.assertEqual('수정😀', responses[-1]['request_id'])
        self.assertEqual('한국어 확정 😀', responses[-1]['data']['metadata']['title'])
        self.assertEqual(['보존💡'], responses[-1]['data']['metadata']['tags'])


if __name__ == '__main__': unittest.main()
