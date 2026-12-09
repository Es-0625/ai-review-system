"""Only one governing source subject may seed a cross-sentence link."""
import unittest
from doc_service.search_intent import explain


def observe(query, text):
    return explain(query, {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}})['target_evidence']['observations']


class SingleGoverningSubjectTests(unittest.TestCase):
    def test_later_distinct_subject_is_not_ignored(self):
        for sentence in (
                '은하 표찰 대조는 열 묶음을 다루며 달빛 목록 대조는 다섯 묶음을 다룬다.',
                '은하 표찰 대조는 열 묶음을 다룬다고 적혔고 달빛 목록 대조는 다섯 묶음을 다룬다.',
                '은하 표찰 대조는 열 묶음을 다루고, 달빛 목록 대조는 다섯 묶음을 다룬다.',
                '은하 표찰 대조는 열 묶음을 다루며 달빛 목록은 다섯 묶음을 다룬다.',
                '은하 표찰 대조를 참고하며 달빛 목록은 다섯 묶음을 다룬다.'):
            with self.subTest(sentence=sentence):
                self.assertEqual(observe('은하 표찰 대조를 완료한 문서',
                                         sentence + ' 앞 세 묶음의 대조를 완료했다.'), [])

    def test_possessive_relation_does_not_rename_a_different_head(self):
        for relation in ('비교 대상인', '경쟁 업무인', '부속 문서인'):
            with self.subTest(relation=relation):
                text = f'은하 표찰의 {relation} 달빛 목록은 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.'
                self.assertEqual(observe('은하 표찰 대조를 완료한 문서', text), [])

    def test_explicit_count_cannot_hide_a_new_nominal_head(self):
        for text in ('표본 열 묶음 모두의 입도 목록의 비교 대상인 달빛 대조는 다섯 묶음을 다룬다. '
                     '앞 세 묶음의 대조를 완료했다.',
                     '표본 열 묶음 모두의 비교 대상인 달빛 목록 작성은 이어진다. '
                     '앞 세 묶음의 목록 작성을 완료했다.'):
            with self.subTest(text=text):
                self.assertEqual(observe('표본 목록을 완료한 문서', text), [])

    def test_single_subject_and_bounded_property_heads_remain_anchors(self):
        for sentence in ('은하 표찰 대조는 열 묶음을 다룬다.',
                         '은하 표찰의 기관 채택안은 승인되지 않았다.',
                         '은하 표찰의 표기 기준은 보관 목록과 같다.'):
            with self.subTest(sentence=sentence):
                found = observe('은하 표찰 대조를 완료한 문서',
                                sentence + ' 앞 세 묶음의 대조를 완료했다.')
                self.assertEqual(len(found), 1)
                self.assertEqual((found[0]['state'], found[0]['claim_scope']['quantity']), ('done', 3))


if __name__ == '__main__':
    unittest.main()
