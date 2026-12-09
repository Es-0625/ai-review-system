"""Spec review 01 reproductions and bounded report/request-role controls."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


def observe(query, text):
    return target_evidence(query_constraints(query), text)['observations']


def actor_paths(actor):
    return (
        f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포\n마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포를 소라라고 부른다. 소라를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포는 승인됐지만 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포를 마쳤다는 {actor}의 보고가 접수됐다.',
    )


class ReportRoleReviewTests(unittest.TestCase):
    def test_nonexistent_and_imagined_reporters_are_uncertain_on_every_entry_path(self):
        for actor in ('존재하지 않는 담당자', '상상 속 담당자', '실재하지 않는 책임자'):
            for text in actor_paths(actor):
                with self.subTest(actor=actor, text=text):
                    self.assertEqual([item['state'] for item in observe('푸른 표찰 배포 완료 여부', text)],
                                     ['uncertain'])

    def test_unparsed_complex_reporter_modifiers_do_not_assert_a_report(self):
        for actor in ('누군가 말한 담당자', '이름을 모르는 책임자', '멀리 떨어진 담당자',
                      '현장 안전 담당자', '상상속 담당자', '허구의 담당자'):
            with self.subTest(actor=actor):
                text = f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.'
                self.assertEqual([item['state'] for item in observe('푸른 표찰 배포 완료 여부', text)],
                                 ['uncertain'])

    def test_closed_roles_and_free_names_on_every_entry_path(self):
        for actor in ('담당자', '현장 담당자', '민서 담당자', '김민서 책임자', '자료실 책임자'):
            for text in actor_paths(actor):
                with self.subTest(actor=actor, text=text):
                    expected = 'uncertain' if actor in ('민서 담당자', '김민서 책임자') else 'done'
                    self.assertEqual([item['state'] for item in observe('푸른 표찰 배포 완료 여부', text)],
                                     [expected])

    def test_probability_and_conditional_adjuncts_are_not_target_names(self):
        for sentence in ('아마 푸른 표찰 배포를 마쳤다고 담당자가 보고했다.',
                         '푸른 표찰 배포를 아마 마쳤다고 담당자가 보고했다.',
                         '어쩌면 푸른 표찰 배포를 마쳤다고 담당자가 보고했다.',
                         '만약 푸른 표찰 배포를 마쳤다고 담당자가 보고했다.',
                         '가정상 푸른 표찰 배포를 마쳤다고 담당자가 보고했다.',
                         '확인되지 않은 주장에 따르면 푸른 표찰 배포를 마쳤다고 담당자가 보고했다.'):
            with self.subTest(sentence=sentence):
                self.assertFalse(asserted_state(state_expressions(sentence)[0]))
                self.assertFalse(any(item['state'] == 'done' for item in observe('푸른 표찰 배포 완료 여부', sentence)))

    def test_normal_object_names_do_not_supply_report_modality(self):
        for target in ('가정통신문', '가상계좌', '가상 전시실', '미확인 차량', '수량 추정 시스템'):
            for reporter in ('보고했다', '담당자가 보고했다', '현장 담당자가 보고했다'):
                with self.subTest(target=target, reporter=reporter):
                    text = f'{target} 점검을 마쳤다고 {reporter}.'
                    self.assertEqual([item['state'] for item in observe(target + ' 점검 완료 여부', text)], ['done'])

    def test_normal_object_name_in_source_alias_preserves_report_state(self):
        for target in ('가정통신문', '가상 전시실', '미확인 차량'):
            with self.subTest(target=target):
                text = f'{target} 배포를 소라라고 부른다. {target} 배포를 마쳤다고 보고했다.'
                self.assertEqual([item['state'] for item in observe('소라 완료 여부', text)], ['done'])

    def test_normal_object_name_report_can_still_donate_its_subject(self):
        text = '가정통신문 배포를 마쳤다고 보고했다. 앞 세 묶음 배포를 완료했다.'
        found = observe('가정통신문 배포 완료 여부', text)
        self.assertEqual([item['state'] for item in found], ['done', 'done'])
        self.assertEqual(found[1]['claim_scope']['quantity'], 3)
        self.assertEqual(found[1]['scope']['reason'], 'adjacent_quantified_subject')

    def test_normal_object_name_does_not_hide_hypothetical_reporter(self):
        text = '가정통신문 배포를 마쳤다고 상상 속 담당자가 보고했다. 앞 세 묶음 배포를 완료했다.'
        found = observe('가정통신문 배포 완료 여부', text)
        self.assertEqual([item['state'] for item in found], ['uncertain'])

    def test_free_business_designations_are_unresolved_reporters(self):
        for actor in ('가정통신문 담당자', '가상계좌 담당자'):
            with self.subTest(actor=actor):
                text = f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.'
                # The word remains an ordinary completed object elsewhere;
                # only the narrowed reporter-designation grammar abstains.
                self.assertEqual([item['state'] for item in observe('푸른 표찰 배포 완료 여부', text)], ['uncertain'])


class IndependentRequestReviewTests(unittest.TestCase):
    BODY = '푸른 보관함 이관은 승인됐다. 달빛 목록 편성은 승인되지 않았다.'

    def assert_two_requests(self, query):
        requirements = query_constraints(query)
        self.assertTrue(requirements.get('focus_ambiguous'))
        self.assertEqual(requirements['target_terms'], [])
        self.assertIsNone(requirements['state_kind'])
        self.assertEqual(target_evidence(requirements, self.BODY)['observations'], [])

    def test_request_before_report_context_is_not_deleted(self):
        for background in ('그리고 보고를 받은 뒤', '보고가 왔는데', '보고와 별개로'):
            with self.subTest(background=background):
                self.assert_two_requests('푸른 보관함 이관의 승인 여부를 확인해줘, ' + background +
                                         ' 달빛 목록 편성의 승인 여부를 확인해줘.')

    def test_quoted_entire_inquiries_are_outer_requests_when_requested(self):
        for opening, closing in (('"', '"'), ('“', '”'), ('‘', '’')):
            with self.subTest(opening=opening):
                self.assert_two_requests(f'{opening}푸른 보관함 이관의 승인 여부{closing}를 확인해줘, '
                                         f'{opening}달빛 목록 편성의 승인 여부{closing}도 확인해줘.')

    def test_quoted_target_names_still_allow_multiple_outer_requests(self):
        self.assert_two_requests('"푸른 보관함 이관"의 승인 여부를 확인해줘, '
                                 '"달빛 목록 편성"의 승인 여부도 확인해줘.')

    def test_reported_quoted_question_is_not_an_independent_outer_request(self):
        for quote in ('"푸른 보관함 이관은 승인됐나요?"라는 문의를 받은 뒤, ',
                      '"푸른 보관함 이관의 승인 여부를 확인해줘"라는 문의를 받은 뒤, ',
                      '“푸른 보관함 이관 승인 여부, 완료 여부”라는 문의와 별개로 '):
            with self.subTest(quote=quote):
                query = quote + '달빛 목록 편성의 승인 여부를 확인해줘.'
                requirements = query_constraints(query)
                self.assertFalse(requirements.get('focus_ambiguous', False))
                self.assertEqual(requirements['target_terms'], ['달빛', '목록', '편성'])
                self.assertEqual([item['state'] for item in target_evidence(requirements, self.BODY)['observations']],
                                 ['not_approved'])

    def test_quoted_document_title_with_state_is_context_for_one_request(self):
        query = '“푸른 보관함 이관 승인 여부”가 적힌 운영메모에서, 달빛 목록 편성의 승인 여부를 확인해줘.'
        requirements = query_constraints(query)
        self.assertFalse(requirements.get('focus_ambiguous', False))
        self.assertEqual(requirements['target_terms'], ['달빛', '목록', '편성'])

    def test_unquoted_reported_inquiry_stays_context_with_surrounding_space(self):
        for padding in ('', '  ', '\t', '참고로, ', '참고로,   '):
            with self.subTest(padding=padding):
                query = (padding + '푸른 보관함 이관의 승인 여부에 관한 보고를 받은 뒤, '
                         '달빛 목록 편성의 승인 여부를 확인해줘.')
                requirements = query_constraints(query)
                self.assertFalse(requirements.get('focus_ambiguous', False))
                self.assertEqual(requirements['target_terms'], ['달빛', '목록', '편성'])


if __name__ == '__main__':
    unittest.main()
