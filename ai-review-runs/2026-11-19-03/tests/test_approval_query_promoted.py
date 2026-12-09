"""Five formerly held-out questions are now fixed, explicit development cases."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence


ROOT = Path(__file__).resolve().parents[1]


class PromotedApprovalQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {row['task_id']: row for row in json.loads((ROOT / 'approval-query-dev/bundle/tasks.json').read_text(encoding='utf-8'))}
        cls.docs = {row['doc_id']: row for row in json.loads((ROOT / 'approval-query-dev/bundle/assets/documents.json').read_text(encoding='utf-8'))}

    def observations(self, task_id, doc_id):
        req = query_constraints(self.tasks[task_id]['query'])
        return req, target_evidence(req, self.docs[doc_id]['expected_text'])['observations']

    def test_aj028_reason_does_not_require_positive_approval(self):
        req, found = self.observations('AJ028', 'AI025')
        self.assertEqual(self.tasks['AJ028']['question_form'], 'other')
        self.assertEqual(req['question_mode'], 'inquiry')
        self.assertIsNone(req['state_requirement'])
        self.assertEqual(req['target_terms'], ['풀잎', '점자책', '배치'])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['observed_state'], 'not_approved')
        self.assertEqual(found[0]['fit']['status'], 'unknown')

    def test_aj055_failed_obtaining_is_a_negative_filter(self):
        req, found = self.observations('AJ055', 'AI017')
        self.assertEqual(req['question_mode'], 'filter')
        self.assertEqual(req['state_requirement'], 'not_approved')
        self.assertEqual(req['target_terms'], ['물빛', '운반표'])
        self.assertEqual(req['action'], 'attachment')
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['observed_state'], 'not_approved')
        self.assertEqual(found[0]['fit']['status'], 'supported')

    def test_aj056_obtained_modifier_selects_actual_business(self):
        req, found = self.observations('AJ056', 'AI002')
        self.assertEqual(req['target_terms'], ['은모래', '급수', '전환'])
        self.assertEqual(req['state_requirement'], 'approved')
        self.assertEqual(len(found), 1)
        self.assertIn('은모래 급수 전환은', found[0]['clause'])
        self.assertEqual(found[0]['observed_state'], 'approved')
        self.assertEqual(found[0]['fit']['status'], 'supported')

    def test_aj057_rejection_reason_keeps_quote_state_separate(self):
        req, found = self.observations('AJ057', 'AI005')
        self.assertEqual(self.tasks['AJ057']['question_form'], 'other')
        self.assertEqual(req['question_mode'], 'inquiry')
        self.assertIsNone(req['state_requirement'])
        self.assertEqual(req['target_terms'], ['아침종', '음성목록', '대조'])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['observed_state'], 'not_approved')
        self.assertEqual(found[0]['fit']['status'], 'unknown')

    def test_aj070_granted_modifier_excludes_other_approved_business(self):
        req, found = self.observations('AJ070', 'AI026')
        self.assertEqual(req['target_terms'], ['아롱길', '안내기둥', '세움'])
        self.assertEqual(req['state_requirement'], 'approved')
        self.assertEqual(len(found), 1)
        self.assertIn('아롱길 안내기둥 세움은', found[0]['clause'])
        self.assertEqual(found[0]['observed_state'], 'approved')
        self.assertEqual(found[0]['fit']['status'], 'supported')


if __name__ == '__main__':
    unittest.main()
