"""Execution-approval governors must not replace the requested business name."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence


ROOT = Path(__file__).resolve().parents[1]


class ExecutionTargetTests(unittest.TestCase):
    def test_execution_approval_modifier_selects_following_name(self):
        for prefix in ('', '7월 2일 ', '2026년 7월 2일 '):
            for state in ('승인을 받은', '승인받은', '승인된', '승인이 나지 않은'):
                with self.subTest(prefix=prefix, state=state):
                    query = prefix + '시행 ' + state + ' 푸른 보관함 이관 기록을 찾아줘.'
                    req = query_constraints(query)
                    self.assertEqual(req['target_terms'], ['푸른', '보관함', '이관'])
                    expected = 'not_approved' if '나지' in state else 'approved'
                    self.assertEqual(req['state_requirement'], expected)

    def test_following_named_action_is_selected_after_consumed_governor(self):
        req = query_constraints('7월 2일 시행 승인을 받은 푸른 표찰 배포 기록을 찾아줘.')
        self.assertEqual(req['target_terms'], ['푸른', '표찰'])
        self.assertEqual(req['action'], 'deployment')

    def test_named_source_is_required_and_other_business_is_excluded(self):
        req = query_constraints('7월 2일 시행 승인을 받은 푸른 보관함 이관 기록을 찾아줘.')
        text = ('붉은 기록함 이관은 시행 승인을 받았다. '
                '푸른 보관함 이관에는 7월 2일 시행 승인이 내려졌다.')
        found = target_evidence(req, text)['observations']
        self.assertEqual(len(found), 1, found)
        self.assertIn('푸른 보관함 이관에는', found[0]['clause'])
        self.assertEqual(found[0]['state'], 'approved')
        self.assertEqual(found[0]['fit']['status'], 'supported')

    def test_execution_inside_real_name_is_preserved(self):
        for query in ('푸른 시행 기록함 이관은 승인을 받았는지 확인해줘.',
                      '승인된 푸른 시행 기록함 이관 자료를 찾아줘.'):
            with self.subTest(query=query):
                req = query_constraints(query)
                self.assertIn('시행', req['target_terms'])
                self.assertIn('푸른', req['target_terms'])

    def test_independent_subject_is_not_consumed_as_execution_governor(self):
        req = query_constraints('푸른 보관함 이관이 시행 승인을 받은 검토 기록을 찾아줘.')
        self.assertIn('푸른', req['target_terms'])
        self.assertNotIn('검토', req['target_terms'])

    def test_document_requirement_and_independent_requests_are_preserved(self):
        req = query_constraints('시행 승인을 받은 푸른 표찰 배포 회의록을 찾아줘.')
        self.assertEqual(req['document_role_requirement'], 'meeting')
        multi = query_constraints('푸른 표찰 시행 승인 여부를 확인해줘, 붉은 도면 시행 승인 여부도 확인해줘.')
        self.assertTrue(multi['focus_ambiguous'])
        self.assertEqual(multi['target_terms'], [])


class ExecutionPrefixCompatibilityTests(unittest.TestCase):
    def test_existing_neutral_prefixes_keep_named_positive_and_negative_evidence(self):
        for prefix in ('', '최종 ', '이미 ', '현재 ', '이번 '):
            for modifier, predicate, expected in (
                    ('승인된', '승인됐다', 'approved'),
                    ('승인을 받지 못한', '승인을 받지 못했다', 'not_approved')):
                with self.subTest(prefix=prefix, modifier=modifier):
                    query = prefix + modifier + ' 은빛 보존함 이관 기록을 찾아줘.'
                    req = query_constraints(query)
                    self.assertEqual(req['target_terms'], ['은빛', '보존함', '이관'])
                    self.assertEqual(req['state_requirement'], expected)
                    text = '진홍 기록함 이관은 승인됐다. 은빛 보존함 이관은 ' + predicate + '.'
                    found = target_evidence(req, text)['observations']
                    self.assertEqual(len(found), 1, found)
                    self.assertEqual(found[0]['clause'], '은빛 보존함 이관은 ' + predicate)
                    self.assertEqual(found[0]['observed_state'], expected)
                    self.assertEqual(found[0]['fit']['status'], 'supported')

    def test_named_prefix_remains_governing_instead_of_following_business(self):
        for prefix in ('진홍 기록함 이관이 최종 ', '진홍 기록함 이관이 시행 '):
            with self.subTest(prefix=prefix):
                req = query_constraints(prefix + '승인을 받은 은빛 보존함 이관 기록을 찾아줘.')
                self.assertEqual(req['target_terms'], ['진홍', '기록함', '이관'])
                found = target_evidence(req, '진홍 기록함 이관은 승인됐다. 은빛 보존함 이관은 승인됐다.')['observations']
                self.assertEqual(len(found), 1, found)
                self.assertEqual(found[0]['clause'], '진홍 기록함 이관은 승인됐다')
                self.assertEqual(found[0]['fit']['status'], 'supported')

    def test_date_execution_governor_keeps_new_same_business_evidence(self):
        for prefix in ('시행 ', '7월 2일 시행 ', '2026년 7월 2일 시행 '):
            with self.subTest(prefix=prefix):
                req = query_constraints(prefix + '승인을 받은 은빛 보존함 이관 기록을 찾아줘.')
                self.assertEqual(req['target_terms'], ['은빛', '보존함', '이관'])
                found = target_evidence(req, '진홍 기록함 이관은 승인을 받았다. 은빛 보존함 이관은 승인을 받았다.')['observations']
                self.assertEqual(len(found), 1, found)
                self.assertEqual(found[0]['clause'], '은빛 보존함 이관은 승인을 받았다')
                self.assertEqual(found[0]['fit']['status'], 'supported')


class PromotedExecutionTargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {x['task_id']: x for x in json.loads((ROOT / 'execution-fact-dev/bundle/tasks.json').read_text(encoding='utf-8'))}
        cls.docs = {x['doc_id']: x for x in json.loads((ROOT / 'execution-fact-dev/bundle/assets/documents.json').read_text(encoding='utf-8'))}
        cls.refs = json.loads((ROOT / 'execution-fact-dev/annotations/evidence-catalog.json').read_text(encoding='utf-8'))['entries']

    def assert_actual_target(self, task_id, expected_terms, reference_ids):
        task = self.tasks[task_id]
        req = query_constraints(task['query'])
        self.assertEqual(req['target_terms'], expected_terms)
        expected_refs = [r for r in self.refs if r['evidence_id'] in reference_ids]
        for ref in expected_refs:
            with self.subTest(reference=ref['evidence_id']):
                found = target_evidence(req, self.docs[ref['doc_id']]['expected_text'])['observations']
                quoted = ' '.join(ref['quote'].split()).rstrip('.')
                matching = [x for x in found if x['clause'] == quoted]
                self.assertEqual(len(matching), 1, found)
                self.assertEqual(matching[0]['state'], ref['state'])
        # Empty evidence is not a successful exclusion: the positive references
        # above must have been returned, and every owner candidate is inspected.
        same_business = expected_refs[0]['business_id']
        for doc in self.docs.values():
            if doc['owner'] != task['actor']:
                continue
            other = [r for r in self.refs if r['doc_id'] == doc['doc_id'] and r['business_id'] != same_business]
            found = target_evidence(req, doc['expected_text'])['observations']
            for obs in found:
                for ref in other:
                    self.assertNotIn(obs['clause'], ' '.join(ref['quote'].split()), (task_id, doc['doc_id'], obs))

    def test_ah006(self):
        self.assert_actual_target('AH006', ['해솔', '조개박물관', '안내', '음성', '개편'], ['ER001', 'ER028'])

    def test_ah025(self):
        self.assert_actual_target('AH025', ['동백', '수산종묘장', '산소관', '세척'], ['ER052', 'ER073'])

    def test_ah027(self):
        self.assert_actual_target('AH027', ['별숲', '악기창고', '조율표'], ['ER059'])

    def test_ah028(self):
        self.assert_actual_target('AH028', ['소리재', '라디오자료실', '배선', '정리'], ['ER131'])


if __name__ == '__main__':
    unittest.main()
