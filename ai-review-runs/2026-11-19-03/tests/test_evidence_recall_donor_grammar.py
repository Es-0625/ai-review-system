"""A donor must consume a supported whole statement, not lack known markers."""
import unittest
from doc_service.search_intent import explain


def observe(text):
    return explain('은하 표찰 대조를 완료한 문서',
                   {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}})['target_evidence']['observations']


class PositiveDonorGrammarTests(unittest.TestCase):
    def test_initial_donor_cannot_hide_a_second_name_with_other_particles(self):
        for tail in ('다루며 달빛 목록도 다섯 묶음을 다룬다',
                     '다루며 달빛 목록만 다섯 묶음을 다룬다',
                     '다룬다면서 달빛 목록 쪽 다섯 묶음을 다룬다'):
            with self.subTest(tail=tail):
                text = f'은하 표찰 대조는 열 묶음을 {tail}. 앞 세 묶음의 대조를 완료했다.'
                self.assertEqual(observe(text), [])

    def test_carry_donor_consumes_the_entire_tail_before_forwarding(self):
        for tail in ('달빛 목록도 다섯 묶음을 다룬다', '달빛 목록만 다섯 묶음을 다룬다',
                     '달빛 목록 쪽 다섯 묶음을 다룬다고 전한다'):
            with self.subTest(tail=tail):
                text = ('은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했고 '
                        + tail + '. 뒤 두 묶음의 대조를 완료했다.')
                found = observe(text)
                self.assertEqual([item['claim_scope']['quantity'] for item in found], [3])
                self.assertEqual(found[0]['state'], 'done')

    def test_unrecognized_inventory_inflection_fails_closed(self):
        for predicate in ('다루겠더라', '다룬다고만 하더라', '다룬다면서 정리를 이어간다'):
            with self.subTest(predicate=predicate):
                text = f'은하 표찰 대조는 열 묶음을 {predicate}. 앞 세 묶음의 대조를 완료했다.'
                self.assertEqual(observe(text), [])

    def test_unparsed_state_tail_preserves_local_fact_but_stops_carry(self):
        text = ('은하 표찰 대조는 앞 세 묶음을 완료했다, 보관용으로 남겨두곤 했다. '
                '뒤 두 묶음의 대조를 완료했다.')
        found = observe(text)
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [3])
        self.assertEqual(found[0]['state'], 'done')

    def test_scope_expression_does_not_consume_unknown_words_between_counts(self):
        text = ('은하 표찰 대조는 앞 세 묶음을 다루며 달빛 목록도 다섯 묶음을 다룬다. '
                '뒤 두 묶음의 대조를 완료했다.')
        self.assertEqual(observe(text), [])


if __name__ == '__main__':
    unittest.main()
