"""Development-only target-role regressions; no future evaluation fixtures."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence


ROOT = Path(__file__).resolve().parents[1]


def observe(query, text):
    return target_evidence(query_constraints(query), text)['observations']


class TargetRoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {t['task_id']: t for t in json.loads(
            (ROOT / 'report-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        cls.docs = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'report-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def test_ad037_extracts_requested_name_separately_from_document_context(self):
        result = query_constraints(self.tasks['AD037']['query'])
        self.assertEqual(result['target_terms'], ['물결선'])
        self.assertEqual(result['question_mode'], 'inquiry')
        self.assertIsNone(result['state_requirement'])
        self.assertTrue(any('탐방로 센서 회수' in part for part in result['background_texts']))

    def test_ad037_excludes_other_business_approval_in_all_three_old_documents(self):
        for doc_id in ('AC020', 'AC023', 'AC024'):
            with self.subTest(doc_id=doc_id):
                found = observe(self.tasks['AD037']['query'], self.docs[doc_id])
                self.assertFalse(any('탐방로 센서' in item['clause'] for item in found), found)

    def test_named_target_control_keeps_same_business_evidence(self):
        query = '달빛 표찰 회수도 적힌 재작성본에서, 푸른 보관함 이관의 승인 여부를 확인해줘.'
        for text in ('푸른 보관함 이관은 승인됐다. 달빛 표찰 회수는 승인되지 않았다.',
                     '달빛 표찰 회수는 승인됐다. 푸른 보관함 이관은 승인되지 않았다.'):
            with self.subTest(text=text):
                found = observe(query, text)
                self.assertEqual(len(found), 1, found)
                self.assertIn('푸른 보관함', found[0]['clause'])
                self.assertEqual(found[0]['fit']['status'], 'unknown')

    def test_material_context_uses_case_role_not_specific_document_name(self):
        for material in ('재작성본', '운영메모', '요약본', '검토자료', '현장수첩'):
            for separator in (', ', '， ', ' '):
                with self.subTest(material=material, separator=separator):
                    query = f'달빛 표찰 회수도 적힌 {material}에서{separator}푸른 보관함 이관의 승인 여부를 확인해줘.'
                    result = query_constraints(query)
                    self.assertEqual(result['target_terms'], ['푸른', '보관함', '이관'])
                    self.assertEqual(result['question_mode'], 'inquiry')

    def test_background_after_query_does_not_become_requested_target(self):
        query = ('푸른 보관함 이관의 승인 여부를 확인해줘, '
                 '참고로 달빛 표찰 회수도 적힌 운영메모를 보고 있어.')
        self.assertEqual(query_constraints(query)['target_terms'], ['푸른', '보관함', '이관'])
        found = observe(query, '달빛 표찰 회수는 승인됐다. 푸른 보관함 이관은 승인되지 않았다.')
        self.assertEqual([item['state'] for item in found], ['not_approved'])

    def test_reference_modifier_names_the_following_requested_head(self):
        for phrase in ('달빛 표찰 회수를 참고한', '달빛 표찰 회수를 인용한',
                       '달빛 표찰 회수를 참조하는'):
            with self.subTest(phrase=phrase):
                query = f'{phrase} 푸른 보관함 이관의 승인 여부를 확인해줘.'
                self.assertEqual(query_constraints(query)['target_terms'], ['푸른', '보관함', '이관'])

    def test_referenced_target_is_not_the_body_assertion_subject(self):
        for sentence in ('푸른 보관함 이관을 참고한 달빛 목록 편성은 승인됐다.',
                         '푸른 보관함 이관을 관리하는 달빛 목록 편성은 승인됐다.',
                         '달빛 목록은 푸른 보관함 이관을 참고하여 승인됐다.',
                         '푸른 보관함 이관을 인용해 승인됐다.'):
            with self.subTest(sentence=sentence):
                self.assertEqual(observe('푸른 보관함 이관 승인 여부', sentence), [])

    def test_reference_to_other_business_keeps_explicit_body_subject(self):
        for sentence in ('달빛 목록을 참고한 푸른 보관함 이관은 승인됐다.',
                         '푸른 보관함 이관은 달빛 목록을 참고하여 승인됐다.'):
            with self.subTest(sentence=sentence):
                self.assertEqual([item['state'] for item in observe('푸른 보관함 이관 승인 여부', sentence)],
                                 ['approved'])

    def test_comma_linked_independent_requests_remain_ambiguous(self):
        for separator in (', ', '， ', ' 그리고 '):
            for first, second in (('푸른 보관함 이관', '달빛 표찰 회수'),
                                  ('달빛 표찰 회수', '푸른 보관함 이관')):
                with self.subTest(separator=separator, first=first):
                    query = f'{first}의 승인 여부도 확인해줘{separator}{second}의 승인 여부도 확인해줘.'
                    result = query_constraints(query)
                    self.assertEqual(result['target_terms'], [])
                    self.assertIsNone(result['state_kind'])
                    self.assertIsNone(result['state_requirement'])

    def test_context_suffix_cannot_erase_an_independent_earlier_request(self):
        query = ('달빛 표찰 회수의 승인 여부를 확인해줘, 운영메모에서, '
                 '푸른 보관함 이관의 승인 여부를 확인해줘.')
        self.assertEqual(query_constraints(query)['target_terms'], [])

    def test_contrast_statement_plus_final_inquiry_keeps_final_target(self):
        query = '달빛 표찰 회수는 승인됐지만, 푸른 보관함 이관의 승인 여부를 확인해줘.'
        result = query_constraints(query)
        self.assertEqual(result['target_terms'], ['푸른', '보관함', '이관'])
        self.assertIsNone(result['state_requirement'])
        self.assertEqual([item['state'] for item in observe(query, '푸른 보관함 이관은 승인되지 않았다.')],
                         ['not_approved'])

    def test_detail_request_keeps_source_state_filter(self):
        result = query_constraints('푸른 보관함 이관이 승인된 자료에서, 몇 묶음인지 알려줘.')
        self.assertEqual(result['target_terms'], ['푸른', '보관함', '이관'])
        self.assertEqual(result['state_requirement'], 'approved')


if __name__ == '__main__':
    unittest.main()
