"""Tests for handoff artifacts and portable validation; no service is implemented."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path(os.environ.get('BUNDLE_UNDER_TEST', ROOT / 'bundle'))


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


class HandoffContractTests(unittest.TestCase):
    def test_s05_has_complete_category_tag_request_and_owner_control(self):
        path = BUNDLE / 'assets/access-request-sequences.json'
        self.assertTrue(path.exists(), 'S05 concrete request sequence is missing')
        seq = next(x for x in read(path)['sequences'] if x['id'] == 'S05')
        denied = next(x['request'] for x in seq['steps'] if x['step_id'] == 'other_edit')
        owner = next(x['request'] for x in seq['steps'] if x['step_id'] == 'owner_edit')
        self.assertEqual(set(denied), {'request_id', 'token', 'op', 'args'})
        self.assertEqual(set(denied['args']), {'doc_id', 'expected_version', 'category', 'tags'})
        self.assertEqual(owner['args'], denied['args'])
        self.assertNotEqual(owner['token'], denied['token'])

    def test_s06_distinguishes_document_undelete_and_account_restore(self):
        path = BUNDLE / 'assets/access-request-sequences.json'
        self.assertTrue(path.exists(), 'S06 concrete request sequences are missing')
        seqs = {x['id']: x for x in read(path)['sequences']}
        for ident, op in [('S06-delete', 'delete'), ('S06-undelete', 'undelete'), ('S06-restore', 'restore')]:
            steps = [x for x in seqs[ident]['steps'] if x['step_id'].startswith('other_')]
            self.assertEqual(len(steps), 1)
            step = steps[0]
            self.assertEqual(step['request']['op'], op)
            self.assertEqual(step['expected']['error_code'], 'NOT_FOUND')
            self.assertEqual(set(step['request']['args']), {'snapshot_name'} if op == 'restore' else {'doc_id', 'expected_version'})
            self.assertTrue(any(x['step_id'].startswith('owner_') and x['expected']['ok'] is True for x in seqs[ident]['steps']))

    def test_undo_restores_previous_confirmation_set_and_has_expiry(self):
        spec = read(BUNDLE / 'implementation-spec.json')
        self.assertIn('cancellation_retention_contract', spec, 'Undo/expiry policy is missing')
        policy = spec['cancellation_retention_contract']
        self.assertEqual(policy['undo']['window_seconds'], 604800)
        self.assertEqual(policy['undo']['restore_fields'], ['metadata', 'user_confirmed_fields'])
        self.assertEqual(policy['undo']['history_mode'], 'append_new_version_consume_latest_edit')
        self.assertEqual(policy['clock']['valid_window'], 'start <= now < expires_at')

    def test_lifecycle_uses_original_event_clocks(self):
        spec = read(BUNDLE / 'implementation-spec.json')
        self.assertIn('cancellation_retention_contract', spec, 'Lifecycle event policy is missing')
        policy = spec['cancellation_retention_contract']
        self.assertEqual(policy['document_retention'], {'start_field': 'created_at', 'seconds': 2592000, 'reset_on_edit_undo_undelete_restore': False})
        self.assertEqual(policy['undelete']['window_seconds'], 86400)
        self.assertEqual(policy['backup']['window_seconds'], 604800)
        self.assertEqual(policy['clock']['expiry_comparison'], 'now >= expires_at')

    def test_asset_checker_runs_without_sibling_runs(self):
        with tempfile.TemporaryDirectory(prefix='p1r baseline isolated ') as temp:
            target = Path(temp) / '이동한 자료'
            target.mkdir()
            for name in ['verify-assets.py', 'asset-bundle.json']:
                shutil.copyfile(BUNDLE / name, target / name)
            shutil.copytree(BUNDLE / 'assets', target / 'assets')
            shutil.copytree(BUNDLE / 'case-c', target / 'case-c')
            output = Path(temp) / 'asset-result.json'
            call = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(target / 'verify-assets.py'), '--output', str(output)], cwd=temp, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(call.returncode, 0, call.stdout + call.stderr)
            self.assertTrue(read(output)['pass'])
            self.assertEqual(read(output)['search_counts']['current']['numerator'], 58)


if __name__ == '__main__':
    unittest.main()
