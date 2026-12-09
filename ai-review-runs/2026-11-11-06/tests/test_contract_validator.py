"""Deliberately broken handoff inputs must be rejected; no service is simulated."""
from pathlib import Path
import importlib.util
import json
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / 'bundle'
spec = importlib.util.spec_from_file_location('contract_validator', BUNDLE / 'verify-contracts.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class ContractValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='handoff negative ')
        self.root = Path(self.temp.name)
        for source in BUNDLE.rglob('*.json'):
            target = self.root / source.relative_to(BUNDLE)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

    def tearDown(self):
        self.temp.cleanup()

    def mutate(self, name, update, sync=True):
        path = self.root / name
        value = json.loads(path.read_text(encoding='utf-8-sig'))
        update(value)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')
        if sync:
            def load(relative):
                return json.loads((self.root / relative).read_text(encoding='utf-8-sig'))
            def save(relative, data):
                (self.root / relative).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
            packet = load('case-c/case-packet.json')
            evidence = {x['id']: x for x in packet['evidence']}
            if name.startswith('assets/'):
                bundle = load('asset-bundle.json')
                key = {'assets/access-request-sequences.json': 'access_request_sequences', 'assets/undo-retention-vectors.json': 'undo_retention_vectors'}[name]
                bundle[key] = value
                save('asset-bundle.json', bundle)
                evidence['E8']['records']['bundle'] = bundle
            elif name == 'cancellation-retention-policy.json':
                spec = load('implementation-spec.json')
                spec['cancellation_retention_contract'] = value
                save('implementation-spec.json', spec)
                evidence['E7']['records'] = spec
            elif name == 'implementation-spec.json':
                evidence['E7']['records'] = value
            save('case-c/case-packet.json', packet)

    def rejected(self, code=None):
        result = validator.validate(self.root)
        self.assertFalse(result['pass'], 'Malformed fixture was silently accepted')
        self.assertTrue(result['errors'])
        if code:
            self.assertIn(code, result['errors'])

    def test_normal(self):
        self.assertTrue(validator.validate(self.root)['pass'])

    def test_s05_missing_expected_version(self):
        self.mutate('assets/access-request-sequences.json', lambda v: v['sequences'][0]['steps'][2]['request']['args'].pop('expected_version'))
        self.rejected('request_args_match_contract')

    def test_s05_title_only(self):
        def change(v):
            v['sequences'][0]['steps'][2]['request']['args'] = {'doc_id': 'D001', 'expected_version': 1, 'title': 'old error'}
        self.mutate('assets/access-request-sequences.json', change)
        self.rejected()

    def test_s06_document_id_given_to_snapshot_restore(self):
        def change(v):
            v['sequences'][3]['steps'][3]['request']['args'] = {'doc_id': 'D001'}
        self.mutate('assets/access-request-sequences.json', change)
        self.rejected()

    def test_cross_account_probe_uses_owner_token(self):
        def change(v):
            v['sequences'][0]['steps'][2]['request']['token'] = 'synthetic-P01-token'
        self.mutate('assets/access-request-sequences.json', change)
        self.rejected()

    def test_positive_control_removed(self):
        self.mutate('assets/access-request-sequences.json', lambda v: v['sequences'][0]['steps'].pop())
        self.rejected()

    def test_undo_loses_prior_confirmations(self):
        def change(v):
            case = next(c for c in v['cases'] if c['id'] == 'undo-confirmation-history')
            case['steps'][-2]['expected']['user_confirmed_fields'] = []
        self.mutate('assets/undo-retention-vectors.json', change)
        self.rejected('undo_confirmation_snapshot')

    def test_exact_expiry_incorrectly_allows_undo(self):
        def change(v):
            case = next(c for c in v['cases'] if c['id'] == 'undo-at')
            case['boundary']['allowed'] = True
            case['steps'][-1]['expected'] = {'ok': True, 'version': 3}
        self.mutate('assets/undo-retention-vectors.json', change)
        self.rejected('half_open_boundaries')

    def test_lifetime_reset_on_restore(self):
        self.mutate('cancellation-retention-policy.json', lambda v: v['document_retention'].update(reset_on_edit_undo_undelete_restore=True))
        self.rejected('retention_event_clocks')

    def test_clock_rolled_back_by_restore(self):
        self.mutate('cancellation-retention-policy.json', lambda v: v['restore'].update(restore_clock=True))
        self.rejected('restore_does_not_rewind_lifecycle')

    def test_missing_priority_boundary_case(self):
        def change(v):
            v['cases'] = [c for c in v['cases'] if c['id'] != 'document-retention-before-undelete']
        self.mutate('assets/undo-retention-vectors.json', change)
        self.rejected()

    def test_new_sequences_falsely_claim_execution(self):
        self.mutate('assets/access-request-sequences.json', lambda v: v.update(execution_status='passed'))
        self.rejected()

    def test_embedded_policy_is_not_synchronized(self):
        self.mutate('implementation-spec.json', lambda v: v['cancellation_retention_contract']['undo'].update(window_seconds=1), sync=False)
        self.rejected()

    def test_unsafe_sequence_path(self):
        self.mutate('implementation-spec.json', lambda v: v['request_sequence_refs'].append('../outside.json'))
        self.rejected()


if __name__ == '__main__':
    unittest.main()
