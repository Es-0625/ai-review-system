"""New positive grammar must retain explicit modality and document conditions."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


class RecallGuardTests(unittest.TestCase):
    def test_ordinary_target_nouns_are_not_inferred_to_be_reporters(self):
        for noun in ('선반', '원반', '교실', '전시실', '온실'):
            for particle in ('은', '의'):
                query = '푸른 ' + noun + ' 배포를 완료한 자료'
                text = '푸른 ' + noun + particle + ' 배포를 마쳤다고 보고했다.'
                with self.subTest(noun=noun, particle=particle):
                    result = target_evidence(query_constraints(query), text)
                    self.assertEqual([x['state'] for x in result['observations']], ['done'])
                    self.assertEqual(result['observations'][0]['fit']['status'], 'supported')

    def test_reporter_and_ordinary_target_are_separate_prefixes(self):
        for actor in ('자료운영반', '장비관리팀', '시설지원실'):
            for noun in ('선반', '교실', '전시실'):
                query = '푸른 ' + noun + ' 배포를 완료한 자료'
                text = actor + '은 푸른 ' + noun + '의 배포를 마쳤다고 보고했다.'
                with self.subTest(actor=actor, noun=noun):
                    result = target_evidence(query_constraints(query), text)
                    self.assertEqual([x['state'] for x in result['observations']], ['done'])
                    self.assertEqual(result['observations'][0]['fit']['status'], 'supported')

    def test_direct_past_action_has_same_modality_boundary_as_its_report(self):
        for predicate in ('옮겼다', '설치했다', '정비했다'):
            for prefix, accepted in (('', True), ('자료운영반은 ', True),
                                     ('만약 ', False), ('가정한 자료운영반은 ', False),
                                     ('확인되지 않은 보고에 따르면 ', False)):
                text = prefix + '푸른 상자를 ' + predicate
                with self.subTest(text=text):
                    self.assertEqual(any(asserted_state(e) for e in state_expressions(text)), accepted)

    def test_new_refusal_predicates_are_negative_facts_only_when_unqualified(self):
        for predicate in ('승인을 거절했다', '승인을 주지 않았다', '승인을 내주지 않았다'):
            for lead in ('', '회계심사반은 '):
                with self.subTest(predicate=predicate, lead=lead):
                    result = target_evidence(query_constraints('푸른 상자 승인 여부'), lead + '푸른 상자의 ' + predicate)
                    self.assertEqual([x['state'] for x in result['observations']], ['not_approved'])

    def test_new_refusal_predicates_do_not_assert_hypothetical_reporters_or_quotes(self):
        for predicate in ('승인을 거절했다', '승인을 주지 않았다', '승인을 내주지 않았다'):
            for text in ('가정한 회계심사반은 푸른 상자의 ' + predicate,
                         '만약 푸른 상자의 ' + predicate,
                         '푸른 상자의 ' + predicate + '는 미확인 주장이다',
                         '푸른 상자의 ' + predicate + '고 가정했다'):
                with self.subTest(text=text):
                    self.assertFalse(any(asserted_state(e) for e in state_expressions(text)))

    def test_new_negative_completion_has_the_same_hypothetical_actor_gate(self):
        for prefix in ('가정한 자료운영반은 ', '상상 속 장비관리팀은 '):
            text = prefix + '푸른 상자 배포는 끝나지 않았다'
            with self.subTest(text=text):
                self.assertFalse(any(asserted_state(e) for e in state_expressions(text)))

    def test_explicit_document_kind_is_retained_while_target_is_parsed(self):
        constraints = query_constraints('정산 기록에서 푸른 상자 정산이 완료됐는지 알려줘.')
        self.assertEqual(constraints['document_role_requirement'], 'payment')
        self.assertEqual(constraints['target_terms'], ['푸른', '상자'])

    def test_following_document_noun_cannot_replace_an_existing_subject(self):
        for noun in ('초안', '설계도', '요청서'):
            with self.subTest(noun=noun):
                constraints = query_constraints('푸른 상자 요금이 승인된 ' + noun)
                self.assertEqual(constraints['target_terms'], ['푸른', '상자', '요금'])

    def test_partial_past_action_report_does_not_imply_whole_completion(self):
        query = '푸른 상자 열 개 전체 정비를 완료한 자료'
        text = '자료운영반은 푸른 상자 열 개 중 앞 세 개를 정비했다고 보고했다.'
        result = target_evidence(query_constraints(query), text)
        self.assertEqual([x['state'] for x in result['observations']], ['done'])
        self.assertEqual(result['observations'][0]['claim_scope']['extent'], 'part')
        self.assertEqual(result['observations'][0]['fit']['status'], 'unknown')


if __name__ == '__main__':
    unittest.main()
