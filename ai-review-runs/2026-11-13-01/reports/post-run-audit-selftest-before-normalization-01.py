"""Invented fixtures only. No held-out content or evaluation modules are read."""
from pathlib import Path
import importlib.util
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('independent_saved_auditor', ROOT / 'post_run_audit.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def scope(extent='unspecified', quantity=None, total=None, unit=None, part_label=None, expression=''):
    return dict(extent=extent, quantity=quantity, total=total, unit=unit, part_label=part_label, expression=expression)


class AuditContractTests(unittest.TestCase):
    def setUp(self):
        self.part = scope('part', 4, 10, '개', '첫', '열 개 중 첫 네 개')
        self.whole = scope('whole', 10, 10, '개', None, '열 개 전체')
        self.entry = {'evidence_id': 'E1', 'action': 'completion', 'state': 'done', 'claim_scope': self.part}

    def test_00_independent_scope_core_exists(self):
        self.assertTrue(hasattr(audit, 'scope_relation'), 'scope/fit independent core has not been implemented')

    def test_absent_scope_and_unresolved_explicit_scope_are_distinct(self):
        self.assertEqual(audit.scope_relation(self.part, scope()), 'same')
        self.assertEqual(audit.scope_relation(self.part, scope(expression='대안 범위')), 'unknown')
        self.assertNotEqual(audit.request_key(scope()), audit.request_key(scope(expression='대안 범위')))

    def test_part_does_not_prove_whole_and_missing_parent_total_is_unknown(self):
        self.assertEqual(audit.scope_relation(self.part, self.whole), 'part_of')
        self.assertEqual(audit.scope_relation(dict(self.part, total=None), self.part), 'unknown')
        self.assertEqual(audit.scope_relation(self.whole, self.part), 'unknown')
        check = audit.reference_fit('correct_target', self.part, [self.entry], self.whole, 'not_done', 'completion_filter', {'status': 'unknown'})
        self.assertEqual((check['status'], check['expected_status']), ('matched', 'unknown'))

    def test_bare_whole_and_number_only_are_not_overinterpreted(self):
        self.assertEqual(audit.scope_relation(self.whole, scope('whole', expression='전체')), 'same')
        self.assertEqual(audit.scope_relation(scope('whole', expression='전체'), self.whole), 'unknown')
        self.assertEqual(audit.scope_relation(scope(quantity=4, unit='개', expression='네 개'), self.part), 'unknown')

    def test_same_scope_conflict_is_not_selected_and_zero_evidence_unavailable(self):
        refs = [self.entry, dict(self.entry, evidence_id='E2', state='not_done')]
        check = audit.reference_fit('correct_target', self.part, refs, self.part, 'done', 'completion_filter', {'status': 'supported'})
        self.assertEqual(check['status'], 'conflicting_reference')
        summary = audit.reference_summary([], {'status': 'unknown'}, 'completion_filter')
        self.assertEqual(summary['status'], 'unavailable')

    def test_schema_rejects_boolean_count_and_unbacked_scope(self):
        self.assertFalse(audit.scope_valid(dict(self.part, quantity=True)))
        self.assertFalse(audit.scope_valid(scope('whole')))
        self.assertFalse(audit.scope_valid(scope(quantity=4, expression='네 개')))
        self.assertTrue(audit.scope_valid(scope(expression='셋 또는 넷')))

    def test_duplicate_channel_invalid_expression_remains_visible(self):
        quote = '열 개 중 첫 네 개 설치를 완료했다.'
        item = {'clause': quote, 'observed_state': 'done', 'state': 'done', 'claim_scope': self.part, 'fit': {'status': 'unknown'}}
        other = dict(item, claim_scope=dict(self.part, expression='문서에 없는 표현'), state='not_done')
        exp = {'target_evidence': {'available': True, 'observations': [item]}, 'state': {'evidence': [other]}, 'requirement_fit': {'evidence': [item]}}
        rows, occurrence, removed = audit.clauses_used(exp)
        self.assertEqual((len(rows), occurrence, removed), (1, 3, 2))
        self.assertEqual(len(rows[0]['claim_scopes']), 2)
        self.assertIn(False, rows[0]['alias_checks'])
        checks = [audit.reference_scope('correct_target', claim, [self.entry], 'completion', quote) for claim in rows[0]['claim_scopes']]
        self.assertEqual([c['status'] for c in checks], ['matched', 'invalid'])

    def test_failure_remains_in_retrieval_denominator(self):
        task = {'task_id': 'synthetic', 'answerability': 'answerable', 'accepted_document_ids': ['D']}
        result = audit.response_metrics(task, {'ok': False})
        summary = audit.aggregate([{**task, **{arm: result for arm in audit.ARMS}}])
        self.assertEqual((summary['answerable_total'], summary['arms']['improved']['mrr'], summary['arms']['improved']['execution_failures']), (1, 0.0, 1))

    def test_unverified_source_or_scope_never_produces_fit_success(self):
        self.assertEqual(audit.reference_fit('wrong_target', self.part, [self.entry], self.part, 'done', 'completion_filter', {'status': 'supported'})['status'], 'unavailable')
        self.assertEqual(audit.reference_scope('correct_target', None, [self.entry], 'completion', 'source')['status'], 'missing')
        self.assertEqual(audit.request_scope_status(scope(), [scope(expression='unresolved')], 'unresolved'), 'mismatched')

    def test_pdf_unicode_bfrange_and_bfchar_with_flate(self):
        cmap = b'1 beginbfchar\n<0001> <AC00>\nendbfchar\n1 beginbfrange\n<0002> <0003> <0061>\nendbfrange'
        content = b'BT /Font 9 Tf [<000100020003>]TJ 0 -14 Td [<0003>]TJ ET'
        def obj(ident, body):
            return str(ident).encode() + b' 0 obj\n' + body + b'\nendobj\n'
        def stream(value):
            packed = zlib.compress(value)
            return b'<< /Filter /FlateDecode /Length ' + str(len(packed)).encode() + b' >>\nstream\n' + packed + b'\nendstream'
        data = b'%PDF-1.7\n' + obj(1, b'<< /Type /Page /Contents [3 0 R] >>') + obj(2, stream(cmap)) + obj(3, stream(content))
        self.assertEqual(audit.pdf_text(data), (1, '가ab\nb'))

    def test_every_emitted_channel_is_inspected_even_when_unused(self):
        exp = {'target_evidence': {'available': False, 'excluded_evidence': [{'clause': '실제 원문', 'state': 'done', 'observed_state': 'not_done', 'claim_scope': dict(self.part, expression='없는 구간')}]}}
        emitted = list(audit.all_observation_fields(exp))
        self.assertEqual(len(emitted), 1)
        self.assertIn('excluded_evidence', emitted[0][0])
        self.assertNotEqual(emitted[0][1]['state'], emitted[0][1]['observed_state'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
