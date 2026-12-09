"""The permission comparison reads saved rows and keeps independent audit stages."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PermissionQueryDiagnosticTests(unittest.TestCase):
    def test_missing_source_marker_remains_unused_when_query_form_is_correct(self):
        self.assertTrue((ROOT / 'permission_query_diagnostics.py').is_file())
        from permission_query_diagnostics import analyze

        query = '보라 이관 허가 기록'
        quote = '위원회는 이관에 허가가 났다고 안내했다'
        constraints = {'state_kind': 'approved', 'question_mode': 'inquiry', 'state_requirement': None,
                       'focus_text': query, 'background_texts': []}
        row = {'task_id': 'EX1', 'query': query, 'accepted_document_ids': ['D1'],
               'body': {'rank': 1}, 'metadata': {'rank': 2},
               'improved': {'rank': 1, 'candidate_explanations': {
                   'D1': {'query_constraints': constraints, 'target_evidence': {
                       'observations': [], 'excluded_evidence': []}}}}}
        baseline = {'cases': {'EX1': {'question': query, 'question_form': 'approval_inquiry',
                                     'expected_requirement': None, 'expected_focus': {
                                         'focus_quote': query, 'background_quotes': [],
                                         'business_id': 'B1'}}},
                    'references': [{'task_id': 'EX1', 'ref': {
                        'doc_id': 'D1', 'evidence_id': 'E1', 'quote': quote},
                        'body_state_markers': []}]}
        audit = {'details': [{'task_id': 'EX1', 'focus_target_status': 'correct_target',
                              'used_evidence': []}]}
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'paired-results.jsonl').write_text(json.dumps(row) + '\n', encoding='utf-8')
            (directory / 'evidence-audit.json').write_text(json.dumps(audit), encoding='utf-8')
            report = analyze(directory, baseline)
        self.assertEqual(report['counts']['matching_query_contract'], 1)
        self.assertEqual(report['counts']['matching_focus_substrings'], 1)
        self.assertEqual(report['counts']['tasks_with_used_approval_reference'], 0)
        self.assertEqual(report['references'][0]['stage'], 'not_observed_or_excluded')
        self.assertEqual(report['references'][0]['reason'], 'baseline_quote_has_no_approval_marker')
