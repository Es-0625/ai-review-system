"""Development-only regressions for question focus and quoted body evidence."""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search import explain
from doc_service.search_intent import normalize, query_constraints


def document(text, title=''):
    return {'text': text, 'metadata': {'title': title, 'category': '', 'tags': []}}


class FocusEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tasks = json.loads((ROOT / 'prior-dev/bundle/tasks.json').read_text(encoding='utf8'))
        cls.query = next(t['query'] for t in tasks if t['task_id'] == 'V063')
        cls.documents = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'prior-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def observations(self, result):
        evidence = result.get('target_evidence')
        self.assertIsInstance(evidence, dict, 'Target evidence must be available separately from scoring')
        self.assertTrue(evidence['available'])
        return evidence['observations']

    def assert_body_quotes(self, result, text):
        body = re.sub(r'\s+', ' ', normalize(text)).strip()
        for item in self.observations(result):
            self.assertIn(re.sub(r'\s+', ' ', item['clause']).strip(), body)
            self.assertTrue(item['scope']['matched'])
            self.assertTrue(item['scope']['reason'])

    def test_v063_uses_actual_noticeboard_question(self):
        c = query_constraints(self.query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIsNone(c['state_requirement'])
        self.assertEqual(c.get('state_kind'), 'done')
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('소식지', c['target_terms'])
        self.assertIn('대피 안내판', c.get('focus_text', ''))
        self.assertTrue(any('소식지 배포 완료' in t for t in c.get('background_texts', [])))
        self.assertIn({'kind': 'date', 'value': [5, 12]}, c['times'])

    def test_v063_does_not_use_u017_newsletter_completion_as_state_filter(self):
        result = explain(self.query, document(self.documents['U017']))
        self.assertEqual(result['state']['status'], 'unknown')
        self.assertEqual(result['state']['evidence'], [])
        self.assertFalse(any('소식지 삼백 부' in o['clause'] for o in self.observations(result)))

    def test_v063_finds_actual_u035_partial_noticeboard_evidence(self):
        text = self.documents['U035']
        result = explain(self.query, document(text))
        observations = self.observations(result)
        self.assertTrue(any(o['state'] == 'not_done' and '대피 안내판' in o['clause']
                            for o in observations), observations)
        self.assert_body_quotes(result, text)

    def test_inquiry_still_observes_positive_target_completion(self):
        text = '소식지 배포는 완료했다. 대피 안내판 부착을 전부 완료했다.'
        result = explain(self.query, document(text))
        observations = self.observations(result)
        self.assertTrue(any(o['state'] == 'done' and '대피 안내판 부착' in o['clause']
                            for o in observations), observations)
        self.assertEqual(result['state']['status'], 'unknown')
        self.assertEqual(result['state']['evidence'], [])
        self.assert_body_quotes(result, text)

    def test_inquiry_still_observes_negative_target_completion(self):
        text = '소식지 배포를 완료했다. 대피 안내판 부착은 완료하지 않았다.'
        result = explain(self.query, document(text))
        observations = self.observations(result)
        self.assertTrue(any(o['state'] == 'not_done' and '대피 안내판' in o['clause']
                            for o in observations), observations)
        self.assertFalse(any(o['state'] == 'done' for o in observations), observations)
        self.assert_body_quotes(result, text)

    def test_no_positive_state_bonus_is_applied_to_an_inquiry(self):
        query = '대피 안내판 부착은 완료됐나요?'
        positive = explain(query, document('대피 안내판 부착은 완료했다.'))
        negative = explain(query, document('대피 안내판 부착은 미완료다.'))
        self.assertEqual(positive['score'], negative['score'])
        self.assertEqual(positive['state']['status'], 'unknown')
        self.assertEqual(negative['state']['status'], 'unknown')
        self.assertEqual({o['state'] for o in self.observations(positive)}, {'done'})
        self.assertEqual({o['state'] for o in self.observations(negative)}, {'not_done'})

    def test_background_after_question_is_not_selected(self):
        query = '대피 안내판도 전부 벽에 붙어 있었나요? 참고로 소식지 배포 완료 연락은 먼저 왔어요.'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIsNone(c['state_requirement'])
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('소식지', c['target_terms'])
        self.assertTrue(any('소식지' in t for t in c.get('background_texts', [])))

    def test_quoted_background_before_question_is_not_selected(self):
        query = '"소식지 배포 완료"라는 연락과 별개로 대피 안내판 부착도 완료됐나요?'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('소식지', c['target_terms'])
        self.assertTrue(any('소식지' in t for t in c.get('background_texts', [])))

    def test_reported_question_inside_quotes_is_background(self):
        query = '"소식지 배포가 완료됐나요?"라는 지난 문의와 별개로 대피 안내판 부착은 끝났나요?'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('소식지', c['target_terms'])

    def test_followup_detail_question_keeps_main_target(self):
        query = '대피 안내판 부착이 끝났나요? 당시 미부착 수량도 알고 싶어요.'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIsNone(c['state_requirement'])
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('수량', c['target_terms'])

    def test_background_before_filter_does_not_change_filter_target(self):
        query = '소식지 배포 완료 연락과 별개로 대피 안내판 부착을 완료한 기록을 찾아줘.'
        result = explain(query, document('대피 안내판 부착을 완료했다.'))
        c = result['query_constraints']
        self.assertEqual(c['question_mode'], 'filter')
        self.assertEqual(c['state_requirement'], 'done')
        self.assertIn('안내판', c['target_terms'])
        self.assertNotIn('소식지', c['target_terms'])
        self.assertEqual(result['state']['status'], 'supported')
        self.assertTrue(result['state']['evidence'])

    def test_approved_documents_with_who_detail_remain_filter(self):
        query = '모란 장비 구매가 승인된 자료 중 누가 담당자인지 찾아줘.'
        result = explain(query, document('모란 장비 구매를 승인했다.'))
        c = result['query_constraints']
        self.assertEqual(c['question_mode'], 'filter')
        self.assertEqual(c['state_requirement'], 'approved')
        self.assertEqual(c.get('state_kind'), 'approved')
        self.assertEqual(result['state']['status'], 'supported')
        self.assertTrue(result['state']['evidence'])
        self.assertEqual({o['state'] for o in self.observations(result)}, {'approved'})

    def test_approved_documents_with_quantity_detail_remain_filter(self):
        query = '모란 장비 구매가 승인된 자료에서 몇 대인지 찾아줘.'
        result = explain(query, document('모란 장비 구매는 승인되지 않았다.'))
        self.assertEqual(result['query_constraints']['question_mode'], 'filter')
        self.assertEqual(result['query_constraints']['state_requirement'], 'approved')
        self.assertEqual(result['state']['status'], 'contradicted')
        self.assertEqual({o['state'] for o in self.observations(result)}, {'not_approved'})

    def test_completion_suffix_in_body_is_asserted_and_quoted(self):
        text = '대피 안내판 부착은 완료되었습니다.'
        result = explain('대피 안내판 부착을 완료한 기록', document(text))
        self.assertEqual(result['state']['status'], 'supported')
        self.assertEqual({o['state'] for o in self.observations(result)}, {'done'})
        self.assert_body_quotes(result, text)

    def test_hold_is_negative_but_negated_hold_does_not_assert_approval(self):
        query = '모란 장비 구매가 승인된 자료'
        held = explain(query, document('모란 장비 구매 승인은 보류되었다.'))
        not_held = explain(query, document('모란 장비 구매 승인은 보류하지 않았다.'))
        self.assertEqual(held['state']['status'], 'contradicted')
        self.assertEqual({o['state'] for o in self.observations(held)}, {'not_approved'})
        self.assertEqual(not_held['state']['status'], 'unknown')
        self.assertEqual({o['state'] for o in self.observations(not_held)}, {'uncertain'})

    def test_completion_hold_is_bound_to_actual_target(self):
        text = '소식지 배포를 완료했다. 대피 안내판 부착은 보류되었다.'
        result = explain(self.query, document(text))
        observations = self.observations(result)
        self.assertTrue(any(o['state'] == 'not_done' and '대피 안내판' in o['clause']
                            for o in observations), observations)
        self.assertFalse(any('소식지' in o['clause'] for o in observations), observations)

    def test_question_and_future_in_body_are_uncertain_observations(self):
        for text in ('대피 안내판 부착이 완료됐는지 확인한다.',
                     '대피 안내판 부착은 완료할 예정이다.'):
            with self.subTest(text=text):
                result = explain('대피 안내판 부착 완료 기록', document(text))
                self.assertEqual(result['state']['status'], 'unknown')
                self.assertEqual({o['state'] for o in self.observations(result)}, {'uncertain'})

    def test_other_target_observation_is_excluded_with_scope_reason(self):
        text = '소식지 배포를 완료했다. 대피 안내판 부착은 검토 중이다.'
        result = explain(self.query, document(text))
        self.assertEqual(self.observations(result), [])
        excluded = result['target_evidence'].get('excluded_evidence', [])
        self.assertTrue(any('소식지' in o['clause'] and not o['scope']['matched']
                            and o['scope']['reason'] for o in excluded), excluded)

    def test_pdf_wrap_does_not_invent_or_drop_target_quote(self):
        text = '대피 안내판의 최종\n부착을 완료했다.'
        result = explain('대피 안내판 부착은 끝났나요?', document(text))
        self.assertEqual({o['state'] for o in self.observations(result)}, {'done'})
        self.assert_body_quotes(result, text)

    def test_explicit_draft_role_survives_focus_extraction(self):
        query = '소식지 배포 완료 연락과 별개로 모란 초안에서 승인 여부를 확인해줘.'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertIsNone(c['state_requirement'])
        self.assertEqual(c['document_role_requirement'], 'draft')

    def test_report_received_before_main_inquiry_is_background(self):
        query = '소식지 배포가 완료됐다는 연락을 받은 뒤, 대피 안내판은 모두 붙어 있었나요?'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertEqual(c['target_terms'], ['대피', '안내판'])
        self.assertTrue(any('연락을 받은 뒤' in t for t in c['background_texts']))

    def test_inline_report_after_main_inquiry_is_background(self):
        query = '대피 안내판 부착이 끝났는지 확인해줘, 소식지 배포 완료 연락은 먼저 왔어요.'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertEqual(c['target_terms'], ['대피', '안내판'])
        self.assertTrue(any('소식지' in t for t in c['background_texts']))

    def test_date_background_without_report_word_is_not_target(self):
        query = '소식지 배포를 완료한 5월 12일에는 대피 안내판도 전부 벽에 붙어 있었나요?'
        c = query_constraints(query)
        self.assertEqual(c['question_mode'], 'inquiry')
        self.assertEqual(c['target_terms'], ['대피', '안내판'])
        self.assertIn({'kind': 'date', 'value': [5, 12]}, c['times'])

    def test_formal_attachment_inquiry_has_no_positive_condition(self):
        result = explain('대피 안내판이 벽에 붙어 있었습니까?',
                         document('대피 안내판은 벽에 붙어 있었다.'))
        self.assertEqual(result['query_constraints']['question_mode'], 'inquiry')
        self.assertIsNone(result['query_constraints']['state_requirement'])
        self.assertEqual({o['state'] for o in self.observations(result)}, {'done'})

    def test_direct_attachment_assertion_and_negation_are_observed(self):
        for text, state in [('대피 안내판을 부착했다.', 'done'),
                            ('대피 안내판은 부착하지 않았다.', 'not_done'),
                            ('대피 안내판은 붙이지 못했다.', 'not_done')]:
            with self.subTest(text=text):
                result = explain(self.query, document(text))
                self.assertEqual({o['state'] for o in self.observations(result)}, {state})
                self.assert_body_quotes(result, text)

    def test_negated_hold_query_is_not_an_approval_filter(self):
        c = query_constraints('모란 장비 구매 승인이 보류되지 않은 자료')
        self.assertIsNone(c['state_requirement'])
        self.assertEqual(c['question_mode'], 'none')

    def test_completion_linked_by_formal_past_ending_keeps_source_quote(self):
        text = '대피 안내판 부착은 완료되었고 소식지 배포는 검토 중이다.'
        result = explain('대피 안내판 부착 완료 기록', document(text))
        self.assertEqual(result['state']['status'], 'supported')
        self.assertTrue(result['state']['evidence'])
        self.assert_body_quotes(result, text)

    def test_new_target_cannot_inherit_previous_target_through_repeated_action(self):
        text = '대피 안내판 부착을 확인했고 소식지 부착을 완료했다.'
        result = explain('대피 안내판 부착 완료 기록', document(text))
        self.assertNotEqual(result['state']['status'], 'supported')
        self.assertEqual(self.observations(result), [])

    def test_subjectless_body_needs_matching_heading(self):
        query = '대피 안내판 부착은 끝났나요?'
        with_heading = explain(query, document('대피 안내판 부착\n전부 완료했다.'))
        without_heading = explain(query, document('전부 완료했다.'))
        self.assertEqual({o['state'] for o in self.observations(with_heading)}, {'done'})
        self.assertEqual(self.observations(without_heading), [])

    def test_repeated_pdf_lines_do_not_create_a_nonexistent_quote(self):
        text = '대피 안내판은\n부착을 확인했고\n대피 안내판은\n부착을 완료했다.'
        result = explain('대피 안내판 부착은 끝났나요?', document(text))
        self.assertTrue(self.observations(result))
        self.assert_body_quotes(result, text)

    def test_payment_inquiry_cannot_gain_a_bonus_from_other_business_payment(self):
        query = '모란 카드 정산은 완료됐나요?'
        before = '업무 기록\n모란 카드 정산은 검토 중이다. '
        positive = explain(query, document(before + '소식지 비용을 정산했다.'))
        negative = explain(query, document(before + '소식지 비용을 정산하지 않았다.'))
        self.assertEqual(positive['lexical_unique_matches'], 3)
        self.assertEqual(negative['lexical_unique_matches'], 3)
        self.assertEqual(positive['score'], negative['score'])
        for result in (positive, negative):
            self.assertEqual(result['query_constraints']['question_mode'], 'inquiry')
            self.assertIsNone(result['query_constraints']['state_requirement'])
            self.assertIsNone(result['query_constraints']['document_role_requirement'])
            self.assertEqual(result['query_constraints']['action'], 'payment')
            self.assertEqual(result['state']['status'], 'unknown')
            self.assertEqual(result['state']['evidence'], [])

    def test_payment_inquiry_observes_target_state_without_document_type_bonus(self):
        query = '모란 카드 정산은 완료됐나요?'
        for text, state in [('모란 카드 정산을 완료했다.', 'done'),
                            ('모란 카드 정산은 미완료다.', 'not_done')]:
            with self.subTest(text=text):
                result = explain(query, document(text))
                self.assertEqual(result['state']['status'], 'unknown')
                self.assertEqual({o['state'] for o in self.observations(result)}, {state})

    def test_meeting_inquiry_is_an_action_without_document_type_bonus(self):
        query = '모란 카드 회의는 완료됐나요?'
        meeting = explain(query, document('회의 기록\n모란 카드 회의를 완료했다.'))
        ordinary = explain(query, document('업무 기록\n모란 카드 회의를 완료했다.'))
        self.assertEqual(meeting['lexical_unique_matches'], ordinary['lexical_unique_matches'])
        self.assertEqual(meeting['score'], ordinary['score'])
        for result in (meeting, ordinary):
            self.assertEqual(result['query_constraints']['question_mode'], 'inquiry')
            self.assertIsNone(result['query_constraints']['document_role_requirement'])
            self.assertEqual(result['query_constraints']['action'], 'meeting')
            self.assertEqual(result['query_constraints']['target_terms'], ['모란', '카드'])
            self.assertEqual(result['state']['status'], 'unknown')
            self.assertEqual({o['state'] for o in self.observations(result)}, {'done'})

    def test_progress_inquiry_does_not_imply_a_payment_or_meeting_document(self):
        for action, word in [('payment', '정산'), ('meeting', '회의')]:
            with self.subTest(word=word):
                c = query_constraints(f'모란 카드 {word} 진행 여부를 알려줘.')
                self.assertEqual(c['question_mode'], 'inquiry')
                self.assertIsNone(c['state_requirement'])
                self.assertIsNone(c['state_kind'])
                self.assertIsNone(c['document_role_requirement'])
                self.assertEqual(c['action'], action)
                self.assertEqual(c['target_terms'], ['모란', '카드'])

    def test_explicit_payment_document_type_remains_a_condition_for_inquiry(self):
        good = document('정산 기록\n모란 카드 비용을 정산했다.')
        wrong_type = document('제안 초안\n모란 카드 비용을 정산했다.')
        for kind in ('정산서', '정산 기록'):
            with self.subTest(kind=kind):
                query = f'{kind}에서 모란 카드 정산이 완료됐는지 알려줘.'
                result = explain(query, good)
                self.assertEqual(result['query_constraints']['question_mode'], 'inquiry')
                self.assertIsNone(result['query_constraints']['state_requirement'])
                self.assertEqual(result['query_constraints']['document_role_requirement'], 'payment')
                self.assertEqual(result['state']['status'], 'supported')
                self.assertGreater(result['score'], explain(query, wrong_type)['score'])

    def test_explicit_meeting_minutes_remain_a_condition_for_inquiry(self):
        query = '회의록에서 모란 카드 검수 완료 여부를 알려줘.'
        good = explain(query, document('회의 기록\n모란 카드 검수는 미완료다.'))
        wrong_type = explain(query, document('제안 초안\n모란 카드 검수는 미완료다.'))
        self.assertEqual(good['query_constraints']['question_mode'], 'inquiry')
        self.assertIsNone(good['query_constraints']['state_requirement'])
        self.assertEqual(good['query_constraints']['document_role_requirement'], 'meeting')
        self.assertEqual(good['state']['status'], 'supported')
        self.assertGreater(good['score'], wrong_type['score'])

    def test_explicit_approved_draft_keeps_role_and_approval_condition(self):
        query = '모란 카드 요금이 승인된 초안'
        good = explain(query, document('제안 초안\n모란 카드 요금을 승인했다.'))
        bad = explain(query, document('제안 초안\n모란 카드 요금을 승인하지 않았다.'))
        self.assertEqual(good['query_constraints']['document_role_requirement'], 'draft')
        self.assertEqual(good['query_constraints']['state_requirement'], 'approved')
        self.assertEqual(good['state']['status'], 'supported')
        self.assertEqual(bad['state']['status'], 'contradicted')


if __name__ == '__main__':
    unittest.main()
