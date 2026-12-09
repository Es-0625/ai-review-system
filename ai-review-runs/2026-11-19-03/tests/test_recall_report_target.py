"""Current dev regressions and structural target/link controls; no holdout reads."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence


ROOT = Path(__file__).resolve().parents[1]


def observe(query, text):
    return target_evidence(query_constraints(query), text)['observations']


class RecallTargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {t['task_id']: t for t in json.loads(
            (ROOT / 'recall-report-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        cls.docs = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'recall-report-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def test_approval_concession_cannot_replace_negative_completion_request(self):
        query = self.tasks['AF028']['query']
        constraints = query_constraints(query)
        self.assertEqual(constraints['state_requirement'], 'not_done')
        self.assertEqual(constraints['state_kind'], 'done')
        self.assertIn('푸른상자', constraints['target_terms'])
        self.assertNotIn('재심', constraints['target_terms'])
        found = observe(query, self.docs['AE017'])
        self.assertTrue(any('끝나지 않았고' in item['clause'] and item['state'] == 'not_done'
                            for item in found), found)
        self.assertFalse(any('보완 자료를 채택' in item['clause'] for item in found))

    def test_attributive_state_before_name_uses_explicit_following_target(self):
        for task_id, doc_id, name, expected in (
                ('AF002', 'AE002', '달빛', 'approved'),
                ('AF014', 'AE007', '새벽', 'not_approved'),
                ('AF038', 'AE024', '모래', 'approved'),
                ('AF050', 'AE030', '느티', 'not_approved'),
                ('AF062', 'AE031', '들녘', 'not_approved')):
            with self.subTest(task=task_id):
                constraints = query_constraints(self.tasks[task_id]['query'])
                self.assertIn(name, constraints['target_terms'])
                self.assertFalse({'이번에', '별도로'}.intersection(constraints['target_terms']))
                found = observe(self.tasks[task_id]['query'], self.docs[doc_id])
                self.assertTrue(any(item['state'] == expected for item in found), found)

    def test_document_location_is_not_part_of_task_name(self):
        for prefix in ('3월 2일 검토 메모에서 ', '인수 확인서에서 ', '회신에서는 ',
                       '음원 진행 메모를 기준으로 ', '북온실 현장일지 시점에는 ',
                       '확인 요청서만 보면 ', '실행안에 함께 적힌 '):
            with self.subTest(prefix=prefix):
                query = prefix + '푸른 상자 배포는 완료됐는지 알려 주세요.'
                constraints = query_constraints(query)
                self.assertEqual(constraints['target_terms'], ['푸른', '상자'])
                self.assertEqual([x['state'] for x in observe(query, '푸른 상자 배포를 완료했다.')], ['done'])

    def test_material_location_cannot_remove_an_earlier_state_request(self):
        query = '푸른 상자 배포 완료 여부를 확인해줘, 검토 메모에서 별빛 표찰의 승인 여부도 확인해줘.'
        self.assertTrue(query_constraints(query)['focus_ambiguous'])
        self.assertEqual(observe(query, '별빛 표찰은 승인됐다.'), [])

    def test_attributive_filter_cannot_steal_detail_request(self):
        query = '푸른 상자 배포가 완료된 자료에서 몇 개를 사용했는지 알려줘.'
        constraints = query_constraints(query)
        self.assertEqual(constraints['target_terms'], ['푸른', '상자'])
        self.assertEqual(constraints['state_requirement'], 'done')

    def test_repeated_named_action_keeps_same_explicit_subject(self):
        query = self.tasks['AF016']['query']
        result = target_evidence(query_constraints(query), self.docs['AE011'])
        self.assertTrue(any('새벽 교체 센서' in item['clause'] for item in result['observations']), result)

    def test_repeated_action_does_not_borrow_another_explicit_subject(self):
        query = '푸른 교체 센서 전체를 교체 완료한 자료'
        for text in ('푸른 교체 센서는 보관했고 붉은 센서의 교체를 완료했다.',
                     '푸른 교체를 참고한 붉은 센서의 교체를 완료했다.',
                     '붉은 교체 센서 전체의 교체를 완료했다.'):
            with self.subTest(text=text):
                self.assertEqual(observe(query, text), [])

    def test_explicit_partial_transfer_report_is_observed_without_inventing_whole_scope(self):
        found = observe(self.tasks['AF004']['query'], self.docs['AE003'])
        items = [item for item in found if '옮겼다고 보고했다' in item['clause']]
        self.assertEqual([item['state'] for item in items], ['done'])
        self.assertNotEqual(items[0]['claim_scope']['extent'], 'whole')
        self.assertEqual(items[0]['fit']['status'], 'unknown')

    def test_negative_completion_claim_keeps_explicit_whole_and_other_business_separate(self):
        query = '푸른 상자 전체 배포가 끝나지 않았다고 적힌 자료'
        found = observe(query, '붉은 상자 전체 배포는 끝나지 않았다. 푸른 상자 전체 배포는 끝나지 않았다.')
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['state'], 'not_done')
        self.assertEqual(found[0]['claim_scope']['extent'], 'whole')


if __name__ == '__main__':
    unittest.main()
