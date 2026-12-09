"""Saved diagnostics must not relabel gold or confuse quote state with fit."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TASKS = ('AJ028', 'AJ055', 'AJ056', 'AJ057', 'AJ070')


class SavedApprovalQueryDiagnosticsTests(unittest.TestCase):
    def load_module(self):
        path = ROOT / 'approval_query_diagnostics.py'
        self.assertTrue(path.exists(), 'The saved-result diagnostics are not implemented yet.')
        spec = importlib.util.spec_from_file_location('approval_query_diagnostics_test', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def saved_fixture(self, folder, inquiry=True, missing_explanations=False):
        folder.mkdir()
        rows, details, focus = [], [], {}
        for task in TASKS:
            reason = task in ('AJ028', 'AJ057')
            state = None if reason else 'not_approved' if task == 'AJ055' else 'approved'
            constraints = {'question_mode': 'inquiry' if reason and inquiry else 'filter',
                           'state_requirement': state, 'target_terms': ['합성', task]}
            observation = {'clause': '합성 업무는 승인을 받지 못했다',
                           'state': 'not_approved', 'observed_state': 'not_approved',
                           'fit': {'status': 'unknown' if reason else 'supported'}}
            explanation = {'query_constraints': constraints, 'target_evidence': {'observations': [observation]}}
            row = {'task_id': task, 'query': '합성 질문 ' + task,
                   'question_form': 'other' if reason else 'approval_filter', 'requested_state': state,
                   'accepted_document_ids': ['SYNTHETIC-DOCUMENT'],
                   'body': {'rank': 2}, 'metadata': {'rank': 1},
                   'improved': {'rank': 1, 'candidate_explanations': {} if missing_explanations else {'SYNTHETIC-DOCUMENT': explanation}}}
            rows.append(row)
            details.append({'task_id': task, 'status': 'not_applicable' if reason else 'applicable',
                            'used_evidence': [] if reason else [{'status': 'wrong_target', 'declared_states': ['approved']}]})
            focus[task] = {'business_id': 'SYNTHETIC-BUSINESS', 'question_form': row['question_form']}
        (folder / 'paired-results.jsonl').write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')
        (folder / 'evidence-audit.json').write_text(json.dumps({'details': details}, ensure_ascii=False), encoding='utf-8')
        return focus

    def test_reason_label_is_preserved_and_observed_state_is_separate(self):
        module = self.load_module()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / 'saved'
            focus = self.saved_fixture(folder)
            result = module.analyze(folder, focus)
        cases = {case['task_id']: case for case in result['cases']}
        reason = cases['AJ028']
        self.assertEqual(reason['legacy_question_form'], 'other')
        self.assertTrue(reason['query_intent_matches_contract'])
        self.assertEqual(reason['official_audit']['status'], 'not_applicable')
        self.assertEqual(reason['observations'][0]['observed_state'], 'not_approved')
        self.assertEqual(reason['observations'][0]['fit']['status'], 'unknown')
        self.assertEqual(cases['AJ055']['business_counts']['wrong_target'], 1)
        self.assertEqual(result['limited_counts']['wrong_business_used_evidence'], 3)
        self.assertEqual(len(result['source_sha256']['paired-results.jsonl']), 64)

    def test_wrong_query_mode_does_not_become_success_from_gold_rank(self):
        module = self.load_module()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / 'saved'
            focus = self.saved_fixture(folder, inquiry=False)
            result = module.analyze(folder, focus)
        cases = {case['task_id']: case for case in result['cases']}
        self.assertFalse(cases['AJ028']['query_intent_matches_contract'])
        self.assertFalse(cases['AJ057']['query_intent_matches_contract'])
        self.assertEqual(result['limited_counts']['query_intent_matches_contract'], 3)
        self.assertEqual(cases['AJ028']['ranks']['improved'], 1)

    def test_missing_explanations_remain_unavailable(self):
        module = self.load_module()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / 'saved'
            focus = self.saved_fixture(folder, missing_explanations=True)
            result = module.analyze(folder, focus)
        self.assertEqual(result['limited_counts']['query_intent_matches_contract'], 0)
        for case in result['cases']:
            self.assertIsNone(case['constraints'])
            self.assertFalse(case['target_terms_match_fixed_expectation'])
            self.assertEqual(case['observations'], [])


if __name__ == '__main__':
    unittest.main()
