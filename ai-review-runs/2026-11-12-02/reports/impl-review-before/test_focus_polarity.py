"""Development and renamed synthetic regressions for focus and local polarity.

Only the previous evaluation, now dev, is read. No new holdout fixtures are used.
"""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import normalize, query_constraints, target_evidence


def observed(query, text):
    return target_evidence(query_constraints(query), text)['observations']


class FocusPolarityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.queries = {q['task_id']: q['query'] for q in json.loads(
            (ROOT / 'dev/bundle/tasks.json').read_text(encoding='utf8'))}
        cls.documents = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def assert_quotes(self, items, text):
        body = re.sub(r'\s+', ' ', normalize(text)).strip()
        for item in items:
            self.assertIn(re.sub(r'\s+', ' ', item['clause']).strip(), body)
            self.assertTrue(item['scope']['matched'])

    def test_dev_x003_completion_question_is_not_a_filter(self):
        value = query_constraints(self.queries['X003'])
        self.assertEqual(value['question_mode'], 'inquiry')
        self.assertIsNone(value['state_requirement'])
        self.assertEqual(value['target_terms'], ['비상통로', '유도등', '보강'])
        self.assertNotIn('냉장창고', value['focus_text'])

    def test_dev_x004_temporal_background_is_not_target(self):
        value = query_constraints(self.queries['X004'])
        self.assertEqual(value['state_requirement'], 'done')
        self.assertEqual(value['target_terms'], ['냉장창고', '온도경보'])
        self.assertNotIn('출하대', value['focus_text'])

    def test_dev_x040_quoted_title_is_not_target(self):
        value = query_constraints(self.queries['X040'])
        self.assertEqual(value['state_requirement'], 'not_done')
        self.assertEqual(value['target_terms'], ['방문안내판'])
        self.assertEqual(value['action'], 'repair')
        self.assertNotIn('쉼터', value['focus_text'])

    def test_dev_x051_reported_completion_is_background(self):
        value = query_constraints(self.queries['X051'])
        self.assertEqual(value['question_mode'], 'inquiry')
        self.assertIsNone(value['state_requirement'])
        self.assertIsNone(value['document_role_requirement'])
        self.assertEqual(value['target_terms'], ['공용복도', '음성안내기', '설치'])
        self.assertNotIn('화상장비', value['focus_text'])

    def test_dev_x062_before_approval_is_negative_filter(self):
        value = query_constraints(self.queries['X062'])
        self.assertEqual(value['question_mode'], 'filter')
        self.assertEqual(value['state_requirement'], 'not_approved')
        self.assertEqual(value['target_terms'], ['교육실', '무선망', '확장'])

    def test_dev_x063_confirmation_selects_second_sentence(self):
        value = query_constraints(self.queries['X063'])
        self.assertEqual(value['question_mode'], 'inquiry')
        self.assertIsNone(value['state_requirement'])
        self.assertIsNone(value['document_role_requirement'])
        self.assertEqual(value['target_terms'], ['교육실', '무선망', '확장'])
        self.assertNotIn('화상장비', value['focus_text'])

    def test_dev_w008_before_approval_is_observed_as_negative(self):
        text = self.documents['W008']
        items = observed(self.queries['X062'], text)
        self.assertTrue(any(i['state'] == 'not_approved' and '승인 전이다' in i['clause'] for i in items), items)
        self.assert_quotes(items, text)

    def test_source_quote_survives_pdf_wraps_in_compound_clause(self):
        text = '가온 단말 교체는 승인을 받았으나\n아직 한 대도 교체하지 않아\n미완료다.'
        for query, state in [('가온 단말 교체 승인 여부', 'approved'),
                             ('가온 단말 교체 완료 여부', 'not_done')]:
            with self.subTest(query=query):
                items = observed(query, text)
                self.assertEqual({i['state'] for i in items}, {state})
                self.assert_quotes(items, text)

    def test_partial_other_target_does_not_negate_completed_target(self):
        text = '가온 단말 교체는 완료했지만 자작 펌프 교체는 2대만 완료했다.'
        items = observed('가온 단말 교체를 전부 완료한 기록', text)
        self.assertEqual({i['state'] for i in items}, {'done'}, items)
        self.assert_quotes(items, text)

    def test_partial_completion_does_not_negate_whole_approval(self):
        text = '가온 단말 교체는 승인을 받았으나 2대만 교체해 전체 미완료다.'
        items = observed('가온 단말 교체가 전체 승인된 기록', text)
        self.assertEqual({i['state'] for i in items}, {'approved'}, items)
        self.assert_quotes(items, text)

    def test_relative_target_binds_same_subject_subaction(self):
        query = '네 대 시험을 끝낸 가온 단말 교체의 근거를 찾아줘.'
        text = '가온 단말 교체는 네 대 설치와 시험을 완료했다.'
        items = observed(query, text)
        self.assertEqual({i['state'] for i in items}, {'done'}, items)
        self.assert_quotes(items, text)

    def test_subaction_cannot_borrow_target_from_new_named_object(self):
        query = '네 대 시험을 끝낸 가온 단말 교체의 근거를 찾아줘.'
        text = '가온 단말 교체는 보류한 채 자작 펌프 시험을 완료했다.'
        self.assertEqual(observed(query, text), [])

    def test_past_status_statement_is_not_a_question(self):
        for status in ('완료된 상태였다', '끝난 상태였다'):
            with self.subTest(status=status):
                text = f'가온 단말 교체는 {status}.'
                items = observed('가온 단말 교체 완료 여부', text)
                self.assertEqual({i['state'] for i in items}, {'done'}, items)
                self.assert_quotes(items, text)

    def test_past_status_filter_is_not_a_question(self):
        value = query_constraints('가온 단말 교체가 완료된 상태였던 기록을 찾아줘.')
        self.assertEqual(value['question_mode'], 'filter')
        self.assertEqual(value['state_requirement'], 'done')


def development_compound_case(query_id, doc_id):
    def check(self):
        text = self.documents[doc_id]
        items = observed(self.queries[query_id], text)
        compound = [i for i in items if '승인을 받았' in i['clause']]
        self.assertTrue(compound, items)
        self.assertEqual({i['state'] for i in compound}, {'approved'})
        self.assert_quotes(compound, text)
    return check


for query_id, doc_id in [('X019', 'W034'), ('X043', 'W007'), ('X062', 'W026')]:
    setattr(FocusPolarityTests, f'test_dev_{query_id.lower()}_{doc_id.lower()}_approval_is_separate',
            development_compound_case(query_id, doc_id))


FOCUS_CASES = [
    ('renamed_title_location', '“자작 펌프 교체 완료 건”을 정리한 비용수첩에서, 미완료인 가온 단말 교체를 찾아줘.',
     'filter', 'not_done', ['가온', '단말'], 'repair'),
    ('unquoted_location', '자작 펌프 교체 완료 건을 정리한 자료에서, 가온 단말 교체가 완료됐나요?',
     'inquiry', None, ['가온', '단말'], 'repair'),
    ('location_after_question', '가온 단말 교체가 완료됐나요? 참고로 “자작 펌프 교체 완료” 수첩을 보고 있어요.',
     'inquiry', None, ['가온', '단말'], 'repair'),
    ('relative_completion_target', '자작 펌프가 두 대만 바뀐 단계였을 때, 네 대 시험을 끝낸 가온 단말 교체의 근거를 찾아줘.',
     'filter', 'done', ['가온', '단말'], 'inspection'),
    ('negative_relative_target', '아직 전체 미완료인 가온 단말 교체의 수량을 알려줘.',
     'filter', 'not_done', ['가온', '단말'], 'repair'),
    ('reported_confirmation', '자작 펌프는 시험을 마쳤다는데, 가온 단말 교체도 끝난 상태였나요?',
     'inquiry', None, ['가온', '단말'], 'repair'),
    ('deictic_quantity', '거기서 가온 단말 확장도 네 대 전부 끝났다고 확인되나요?',
     'inquiry', None, ['가온', '단말', '확장'], None),
    ('first_modifier_not_main_target', '교체한 자작 펌프 자료에서, 가온 단말 교체 완료 여부를 확인해줘.',
     'inquiry', None, ['가온', '단말'], 'repair'),
    ('approved_detail_stays_filter', '가온 단말 교체가 승인된 자료에서 몇 대인지 알려줘.',
     'filter', 'approved', ['가온', '단말'], 'repair'),
    ('approval_before_filter', '가온 단말 교체가 아직 승인 전이던 자료를 찾아줘.',
     'filter', 'not_approved', ['가온', '단말'], 'repair'),
    ('approval_before_inquiry', '가온 단말 교체가 아직 승인 전이었나요?',
     'inquiry', None, ['가온', '단말'], 'repair'),
]


def focus_case(query, mode, requirement, target, action):
    def check(self):
        value = query_constraints(query)
        self.assertEqual(value['question_mode'], mode, value)
        self.assertEqual(value['state_requirement'], requirement, value)
        self.assertEqual(value['target_terms'], target, value)
        self.assertEqual(value['action'], action, value)
    return check


for name, *args in FOCUS_CASES:
    setattr(FocusPolarityTests, 'test_focus_' + name, focus_case(*args))


INQUIRIES = [
    '가온 단말 교체를 마친 건가요?',
    '가온 단말 교체는 끝난 상태였나요?',
    '가온 단말 교체가 끝났다고 확인되나요?',
    '가온 단말 교체가 승인을 받은 건가요?',
    '가온 단말 교체가 승인을 받았다고 확인되나요?',
]


def inquiry_case(query):
    def check(self):
        value = query_constraints(query)
        self.assertEqual(value['question_mode'], 'inquiry', value)
        self.assertIsNone(value['state_requirement'])
        self.assertEqual(value['target_terms'], ['가온', '단말'])
    return check


for index, query in enumerate(INQUIRIES):
    setattr(FocusPolarityTests, f'test_confirmation_ending_{index + 1}', inquiry_case(query))


POLARITY_CASES = [
    ('approval_then_completion_negative', '가온 단말 교체는 승인을 받았으나 아직 한 대도 교체하지 않아 미완료다.', 'approved', 'not_done'),
    ('approval_then_before_installation', '가온 단말 교체는 승인을 받았지만 아직 설치 전이라 전체 미완료다.', 'approved', 'not_done'),
    ('approval_negative_completion_positive', '가온 단말 교체는 승인을 받지 않았으나 교체를 완료했다.', 'not_approved', 'done'),
    ('completion_then_approval_positive', '가온 단말 교체는 미완료지만 승인을 받았다.', 'approved', 'not_done'),
    ('completion_then_approval_negative', '가온 단말 교체는 완료했지만 승인을 받지 않았다.', 'not_approved', 'done'),
    ('formal_approval_link', '가온 단말 교체는 승인되었으나 아직 미완료다.', 'approved', 'not_done'),
    ('positive_coordination', '가온 단말 교체는 승인됐고 완료했다.', 'approved', 'done'),
    ('negative_coordination', '가온 단말 교체는 승인되지 않았고 완료하지 않았다.', 'not_approved', 'not_done'),
]


def polarity_case(text, approval, completion):
    def check(self):
        for kind, wanted in [('승인', approval), ('완료', completion)]:
            with self.subTest(kind=kind):
                items = observed(f'가온 단말 교체 {kind} 여부', text)
                self.assertEqual({i['state'] for i in items}, {wanted}, items)
                self.assert_quotes(items, text)
    return check


for name, *args in POLARITY_CASES:
    setattr(FocusPolarityTests, 'test_polarity_' + name, polarity_case(*args))


BOUNDARY_CASES = [
    ('denied_approval_predicate', '승인', '가온 단말 교체가 승인을 받은 것은 아니다.', {'not_approved'}),
    ('denied_completion_predicate', '완료', '가온 단말 교체를 완료한 것은 아니다.', {'not_done'}),
    ('unrelated_negative_after_approval', '승인', '가온 단말 교체는 승인을 받았으나 배송은 하지 않았다.', {'approved'}),
    ('unrelated_negative_after_completion', '완료', '가온 단말 교체는 완료했고 비용은 지급하지 않았다.', {'done'}),
    ('different_target_negative', '완료', '가온 단말 교체는 완료했지만 자작 펌프 교체는 미완료다.', {'done'}),
    ('different_target_positive', '완료', '가온 단말 교체는 미완료지만 자작 펌프 교체는 완료했다.', {'not_done'}),
    ('different_target_approval', '승인', '가온 단말 교체는 승인받지 않았으나 자작 펌프 교체는 승인받았다.', {'not_approved'}),
    ('same_action_different_target_no_inheritance', '승인', '가온 단말 교체는 검토 중이나 자작 펌프 교체가 승인됐다.', set()),
    ('new_target_after_shared_subject', '완료', '가온 단말 교체는 승인됐지만 자작 펌프 교체는 완료했다.', set()),
    ('other_action_after_shared_subject', '완료', '가온 단말 교체는 승인됐지만 배송을 완료했다.', set()),
    ('unrelated_negative_inside_sentence', '승인', '가온 단말 교체는 승인을 받았다, 누락은 없었다.', {'approved'}),
    ('unrelated_negative_between_marker_and_predicate', '승인', '가온 단말 교체는 승인을 문제없이 받았다.', {'approved'}),
    ('double_negative_approval', '승인', '가온 단말 교체가 승인되지 않은 것은 아니다.', {'uncertain'}),
    ('double_negative_completion', '완료', '가온 단말 교체가 미완료는 아니다.', {'uncertain'}),
    ('uncertain_approval', '승인', '가온 단말 교체가 승인됐을 수도 있다.', {'uncertain'}),
    ('uncertain_completion', '완료', '가온 단말 교체가 완료됐다는 추측이다.', {'uncertain'}),
    ('future_approval', '승인', '가온 단말 교체는 승인을 받을 예정이다.', {'uncertain'}),
    ('future_completion', '완료', '가온 단말 교체는 완료할 예정이다.', {'uncertain'}),
    ('body_question_approval', '승인', '가온 단말 교체가 승인을 받은 건가요?', {'uncertain'}),
    ('body_question_completion', '완료', '가온 단말 교체를 마친 건가요?', {'uncertain'}),
    ('negative_approval_before', '승인', '가온 단말 교체는 승인 전이다.', {'not_approved'}),
    ('approval_negation_belongs_to_predicate', '승인', '가온 단말 교체는 승인을 받지 못했다.', {'not_approved'}),
    ('subjectless_sentence_cannot_reuse_previous', '완료', '가온 단말 교체를 검토했다. 완료했다.', set()),
    ('heading_cannot_override_other_explicit_target', '완료', '가온 단말 교체\n자작 펌프 교체는 완료했다.', set()),
]


def boundary_case(kind, text, wanted):
    def check(self):
        items = observed(f'가온 단말 교체 {kind} 여부', text)
        self.assertEqual({i['state'] for i in items}, wanted, items)
        self.assert_quotes(items, text)
    return check


for name, *args in BOUNDARY_CASES:
    setattr(FocusPolarityTests, 'test_boundary_' + name, boundary_case(*args))


if __name__ == '__main__':
    unittest.main()
