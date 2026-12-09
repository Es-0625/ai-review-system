"""Whole-donor eligibility applies to every cross-sentence carry update."""
import unittest
from doc_service.search_intent import explain


def observe(query, text):
    return explain(query, {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}})['target_evidence']['observations']


class SubjectCarryInvariantTests(unittest.TestCase):
    def test_valid_local_fact_does_not_forward_an_unsafe_donor(self):
        for ending in ('달빛 목록 대조는 다섯 묶음을 다룬다.',
                       '달빛 목록은 다섯 묶음을 다룬다.',
                       '다른 업무는 다섯 묶음을 다룬다.'):
            with self.subTest(ending=ending):
                text = ('은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했고 '
                        + ending + ' 뒤 두 묶음의 대조를 완료했다.')
                found = observe('은하 표찰 대조를 완료한 문서', text)
                self.assertEqual([item['claim_scope']['quantity'] for item in found], [3])
                self.assertEqual(found[0]['state'], 'done')
                self.assertNotIn('달빛', found[0]['clause'])

    def test_direct_local_fact_does_not_create_an_unsafe_donor(self):
        text = ('은하 표찰 대조는 앞 세 묶음을 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다. '
                '뒤 두 묶음의 대조를 완료했다.')
        found = observe('은하 표찰 대조를 완료한 문서', text)
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [3])
        self.assertEqual(found[0]['state'], 'done')

    def test_alias_local_fact_does_not_create_an_unsafe_donor(self):
        text = ('은하 표찰 대조를 별표라고 부른다. 별표는 앞 세 묶음의 대조를 완료했고 '
                '달빛 목록 대조는 다섯 묶음을 다룬다. 뒤 두 묶음의 대조를 완료했다.')
        for query in ('은하 표찰 대조를 완료한 문서', '별표 대조를 완료한 문서'):
            with self.subTest(query=query):
                found = observe(query, text)
                self.assertEqual([item['claim_scope']['quantity'] for item in found], [3])
                self.assertEqual(found[0]['state'], 'done')

    def test_two_safe_adjacent_donors_keep_their_local_facts(self):
        text = ('은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다. '
                '뒤 두 묶음의 대조를 완료했다.')
        found = observe('은하 표찰 대조를 완료한 문서', text)
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [3, 2])
        self.assertEqual({item['state'] for item in found}, {'done'})
        self.assertTrue(all(item['scope']['reason'] == 'adjacent_quantified_subject' for item in found))
        self.assertEqual(found[1]['clause'], '뒤 두 묶음의 대조를 완료했다')


if __name__ == '__main__':
    unittest.main()
