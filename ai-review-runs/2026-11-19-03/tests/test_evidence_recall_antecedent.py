"""An antecedent must name the governing subject, not a referenced object."""
import unittest
from doc_service.search_intent import explain


def observe(query, text):
    return explain(query, {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}})['target_evidence']['observations']


class AntecedentRoleTests(unittest.TestCase):
    def test_referenced_object_is_not_the_next_sentences_subject(self):
        for prefix in ('은하 표찰을 참고한 달빛 목록', '은하 표찰을 관리하는 달빛 목록',
                       '은하 표찰을 인용한 달빛 목록', '달빛 목록은 은하 표찰을 참고해'):
            with self.subTest(prefix=prefix):
                text = prefix + ' 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.'
                self.assertEqual(observe('은하 표찰 대조를 완료한 문서', text), [])

    def test_direct_named_subject_keeps_adjacent_count_fact(self):
        text = '은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.'
        found = observe('은하 표찰 대조를 완료한 문서', text)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['state'], 'done')
        self.assertEqual(found[0]['claim_scope']['quantity'], 3)
        self.assertEqual(found[0]['clause'], '앞 세 묶음을 대조 완료했다')

    def test_explicit_genitive_subject_is_still_a_business_anchor(self):
        text = ('은하 표찰의 기관 채택안은 승인되지 않았다. 표찰 열 묶음 모두의 대조를 완료했다. '
                '그 가운데 앞 세 묶음을 대조 완료했다.')
        found = observe('은하 표찰 대조를 완료한 문서', text)
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [10, 3])
        self.assertEqual({item['state'] for item in found}, {'done'})

    def test_quantified_noun_phrase_is_not_rejected_as_another_subject(self):
        text = '표본 열 묶음 모두의 입도 목록 작성을 끝냈다. 앞 세 묶음의 목록 작성을 마쳤다.'
        found = observe('표본 목록을 완료한 문서', text)
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [10, 3])
        self.assertEqual({item['state'] for item in found}, {'done'})


if __name__ == '__main__':
    unittest.main()
