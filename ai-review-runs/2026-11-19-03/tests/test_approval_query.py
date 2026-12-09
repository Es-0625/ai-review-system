"""Approval query grammar must bind the requested job without changing quotes."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence


class ApprovalQueryTargetTests(unittest.TestCase):
    def test_new_relative_predicates_select_following_business(self):
        for prefix in ('', '시행 ', '7월 2일 시행 ', '2026년 7월 2일 시행 '):
            for modifier in ('승인을 얻은', '승인이 내려진', '승인을 얻지 못한'):
                with self.subTest(prefix=prefix, modifier=modifier):
                    req = query_constraints(prefix + modifier + ' 보라 보존함 이관 기록을 찾아줘.')
                    self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])
                    self.assertEqual(req['question_mode'], 'filter')
                    self.assertEqual(req['state_requirement'],
                                     'not_approved' if '못한' in modifier else 'approved')

    def test_topic_connector_and_only_document_particle_bound_the_name(self):
        for modifier in ('승인을 받은', '승인을 얻은', '승인이 내려진'):
            for tail in ('에 관한 자료만 찾아 주세요.', ' 기록만 찾아 주세요.'):
                with self.subTest(modifier=modifier, tail=tail):
                    req = query_constraints('시행 ' + modifier + ' 보라 보존함 이관' + tail)
                    self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_document_particle_is_not_a_prefix_of_business_noun(self):
        for noun in ('자료만들기', '메모만들기'):
            for modifier in ('승인을 받은', '승인을 얻은', '승인이 내려진'):
                with self.subTest(noun=noun, modifier=modifier):
                    req = query_constraints(modifier + ' 보라 ' + noun + ' 도구 이관 기록을 찾아줘.')
                    self.assertEqual(req['target_terms'], ['보라', noun, '도구', '이관'])

    def test_only_document_particle_ends_alone_or_before_object_particle(self):
        for document in ('자료', '기록', '메모', '회의록'):
            for particle in ('만', '만을'):
                with self.subTest(document=document, particle=particle):
                    req = query_constraints('시행 승인을 얻은 보라 보존함 이관에 관한 '
                                            + document + particle + ' 찾아줘.')
                    self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_following_action_and_document_role_are_retained(self):
        for modifier in ('승인을 얻은', '승인이 내려진'):
            with self.subTest(modifier=modifier):
                req = query_constraints('시행 ' + modifier + ' 보라 표찰 배포 회의록을 찾아줘.')
                self.assertEqual(req['target_terms'], ['보라', '표찰'])
                self.assertEqual(req['action'], 'deployment')
                self.assertEqual(req['document_role_requirement'], 'meeting')

    def test_unknown_business_action_keeps_meeting_document_requirement(self):
        req = query_constraints('시행 승인을 얻은 보라 보존함 이관에 관한 회의록만 찾아줘.')
        self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])
        self.assertEqual(req['document_role_requirement'], 'meeting')

    def test_name_internal_execution_word_is_not_removed(self):
        for query in ('보라 시행 보존함 이관의 승인을 처음 받지 못한 이유를 알려줘.',
                      '시행 승인을 얻은 보라 시행 보존함 이관 기록을 찾아줘.',
                      '시행 승인이 내려진 보라 시행 보존함 이관 자료를 찾아줘.'):
            with self.subTest(query=query):
                req = query_constraints(query)
                self.assertEqual(req['target_terms'], ['보라', '시행', '보존함', '이관'])

    def test_separately_named_subject_wins_over_following_name(self):
        for modifier in ('승인을 받은', '승인을 얻은', '승인이 내려진'):
            with self.subTest(modifier=modifier):
                req = query_constraints('자주 기록함 이관이 시행 ' + modifier +
                                        ' 보라 보존함 이관에 관한 자료를 찾아줘.')
                self.assertEqual(req['target_terms'], ['자주', '기록함', '이관'])
                found = target_evidence(req, '자주 기록함 이관은 승인됐다. 보라 보존함 이관은 승인됐다.')['observations']
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0]['clause'], '자주 기록함 이관은 승인됐다')

    def test_independent_requests_remain_ambiguous(self):
        req = query_constraints('시행 승인을 얻은 보라 보존함 이관 자료를 찾아줘, '
                                '시행 승인이 내려진 자주 기록함 이관 자료도 찾아줘.')
        self.assertTrue(req['focus_ambiguous'])
        self.assertEqual(req['target_terms'], [])

    def test_existing_neutral_prefix_or_route_and_approval_forms_remain_valid(self):
        for prefix in ('', '최종 ', '이미 ', '현재 ', '이번 '):
            for modifier, expected in (('승인을 받은', 'approved'), ('승인된', 'approved'),
                                       ('미승인인', 'not_approved'), ('승인을 받지 못한', 'not_approved')):
                with self.subTest(prefix=prefix, modifier=modifier):
                    req = query_constraints(prefix + modifier + ' 보라 보존함 이관 기록을 찾아줘.')
                    self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])
                    self.assertEqual(req['state_requirement'], expected)

    def test_other_business_approval_cannot_satisfy_new_modifier(self):
        req = query_constraints('시행 승인을 얻은 보라 보존함 이관에 관한 자료만 찾아줘.')
        text = '자주 기록함 이관은 시행 승인을 받았다. 보라 보존함 이관은 시행 승인을 받지 못했다.'
        found = target_evidence(req, text)['observations']
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['clause'], '보라 보존함 이관은 시행 승인을 받지 못했다')
        self.assertEqual(found[0]['observed_state'], 'not_approved')
        self.assertEqual(found[0]['fit']['status'], 'contradicted')


class ApprovalQueryModeTests(unittest.TestCase):
    def test_obtained_negative_state_is_a_negative_filter(self):
        for predicate in ('승인을 얻지 못한', '승인을 얻지 않은', '승인이 거절된'):
            with self.subTest(predicate=predicate):
                req = query_constraints('보라 보존함 이관이 ' + predicate + ' 상태를 확인할 자료를 보여줘.')
                self.assertEqual(req['question_mode'], 'filter')
                self.assertEqual(req['state_requirement'], 'not_approved')

    def test_approval_reason_is_an_inquiry_without_state_requirement(self):
        for predicate in ('승인을 처음 받지 못한', '승인을 얻지 못한', '승인이 거절된',
                          '승인을 받은', '승인을 얻은', '승인이 내려진'):
            for reason in ('이유를', '까닭을', '사유를'):
                with self.subTest(predicate=predicate, reason=reason):
                    req = query_constraints('보라 보존함 이관의 ' + predicate + ' ' + reason + ' 알려줘.')
                    self.assertEqual(req['question_mode'], 'inquiry')
                    self.assertIsNone(req['state_requirement'])
                    self.assertEqual(req['state_kind'], 'approved')
                    self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_reason_about_detail_inside_approved_documents_remains_filter(self):
        for modifier in ('승인된', '승인을 얻은'):
            with self.subTest(modifier=modifier):
                req = query_constraints(modifier + ' 보라 보존함 이관 자료 중 지연 이유가 적힌 기록을 찾아줘.')
                self.assertEqual(req['question_mode'], 'filter')
                self.assertEqual(req['state_requirement'], 'approved')
                self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_reason_noun_substring_cannot_turn_a_named_job_into_an_inquiry(self):
        req = query_constraints('시행 승인을 얻은 이유서 보존함 이관 기록을 찾아줘.')
        self.assertEqual(req['question_mode'], 'filter')
        self.assertEqual(req['state_requirement'], 'approved')
        self.assertEqual(req['target_terms'], ['이유서', '보존함', '이관'])

    def test_reason_without_a_business_does_not_become_the_business(self):
        req = query_constraints('시행 승인을 얻지 못한 이유를 알려줘.')
        self.assertEqual(req['question_mode'], 'inquiry')
        self.assertIsNone(req['state_requirement'])
        self.assertNotIn('이유', req['target_terms'])

    def test_execution_governor_after_possessive_is_not_part_of_business(self):
        req = query_constraints('보라 보존함 이관의 시행 승인이 거절된 까닭을 알려줘.')
        self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])
        self.assertEqual(req['question_mode'], 'inquiry')

    def test_quoted_negative_state_is_identical_across_filter_and_reason(self):
        text = '보라 보존함 이관은 시행 승인을 받지 못했다.'
        queries = (('시행 승인을 얻은 보라 보존함 이관 자료를 찾아줘.', 'contradicted'),
                   ('보라 보존함 이관이 시행 승인을 얻지 못한 상태의 자료를 찾아줘.', 'supported'),
                   ('보라 보존함 이관의 시행 승인을 처음 받지 못한 이유를 알려줘.', 'unknown'))
        for query, fit in queries:
            with self.subTest(query=query):
                found = target_evidence(query_constraints(query), text)['observations']
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0]['state'], 'not_approved')
                self.assertEqual(found[0]['observed_state'], 'not_approved')
                self.assertEqual(found[0]['fit']['status'], fit)

    def test_hypothetical_future_and_unverified_source_remain_uncertain(self):
        req = query_constraints('시행 승인이 내려진 보라 보존함 이관 자료를 찾아줘.')
        texts = ('보라 보존함 이관의 시행 승인이 내려졌다고 가정한다.',
                 '보라 보존함 이관의 시행 승인이 내려질 예정이다.',
                 '미확인 보고에 따르면 보라 보존함 이관의 시행 승인이 없었다.')
        for text in texts:
            with self.subTest(text=text):
                found = target_evidence(req, text)['observations']
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0]['observed_state'], 'uncertain')
                self.assertEqual(found[0]['fit']['status'], 'unknown')

    def test_reason_words_in_source_do_not_change_finite_approval_observation(self):
        req = query_constraints('보라 보존함 이관의 승인을 처음 받지 못한 이유를 알려줘.')
        found = target_evidence(req, '자료가 부족하다는 이유로 보라 보존함 이관의 시행 승인을 내주지 않았다.')['observations']
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['observed_state'], 'not_approved')
        self.assertEqual(found[0]['fit']['status'], 'unknown')


if __name__ == '__main__':
    unittest.main()
