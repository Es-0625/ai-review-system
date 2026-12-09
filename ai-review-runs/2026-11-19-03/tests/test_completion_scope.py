"""Intrinsic completion facts and separately scoped requirement checks.

The Z028 reproductions use the explicitly promoted development bundle only.
All other examples are direct, synthetic contracts, not evaluation fixtures.
"""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain, query_constraints
from doc_service.completion_scope import extract_scope


def document(text, title='', tags=None):
    return {'text': text, 'metadata': {'title': title, 'category': '', 'tags': tags or []}}


class CompletionScopeTests(unittest.TestCase):
    def result(self, query, text, **metadata):
        return explain(query, document(text, **metadata))

    def observation(self, result, fragment=None):
        items = result['target_evidence']['observations']
        if fragment:
            items = [item for item in items if fragment in item['clause']]
        self.assertTrue(items, result['target_evidence'])
        item = items[-1]
        self.assertIn('observed_state', item)
        self.assertIn('claim_scope', item)
        self.assertIn('fit', item)
        self.assertEqual(item['state'], item['observed_state'])
        return item

    def fit(self, result):
        self.assertIn('requirement_fit', result)
        return result['requirement_fit']

    def test_part_observed_state_is_done_for_negative_whole_question(self):
        value = self.result('가온 단말 교체 열 대 전체가 미완료인 기록',
                            '가온 단말 교체에서 첫 네 대를 만든 부분은 완료했다.')
        items = value['target_evidence']['observations']
        self.assertTrue(items)
        self.assertEqual(items[0]['state'], 'done')
        item = self.observation(value)
        self.assertEqual(item['claim_scope']['extent'], 'part')
        self.assertEqual(item['fit']['status'], 'unknown')

    def test_matching_whole_negative_directly_supports(self):
        value = self.result('가온 단말 교체 열 대 전체가 미완료인 기록',
                            '가온 단말 교체 열 대 전체는 미완료다.')
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'not_done')
        self.assertEqual(item['fit']['scope_relation'], 'same')
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_partial_done_does_not_contradict_whole_done(self):
        value = self.result('가온 단말 교체를 모두 완료한 기록',
                            '가온 단말 교체의 일부만 완료했다.')
        self.assertEqual(self.observation(value)['observed_state'], 'done')
        self.assertEqual(self.fit(value)['status'], 'unknown')
        self.assertEqual(value['state']['status'], 'unknown')

    def test_part_all_does_not_turn_into_whole(self):
        value = self.result('가온 단말 교체 완료 여부',
                            '가온 단말 교체는 앞 네 대 모두 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual(scope, {'extent': 'part', 'quantity': 4, 'total': None,
                                 'unit': '대', 'part_label': '앞', 'expression': '앞 네 대 모두'})

    def test_explicit_part_total_is_preserved(self):
        value = self.result('가온 단말 교체 완료 여부',
                            '가온 단말 열 대 중 첫 네 대만 교체를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual((scope['extent'], scope['quantity'], scope['total'], scope['unit'], scope['part_label']),
                         ('part', 4, 10, '대', '첫'))
        self.assertEqual(scope['expression'], '열 대 중 첫 네 대만')

    def test_bare_count_does_not_invent_whole_or_total(self):
        value = self.result('가온 단말 교체 완료 여부', '가온 단말 네 대 교체를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual((scope['extent'], scope['quantity'], scope['total']), ('unspecified', 4, None))

    def test_whole_scope_quantity_is_explicit(self):
        value = self.result('가온 단말 교체 열 대 전체를 완료한 기록',
                            '가온 단말 교체 열 대 전체는 완료했다.')
        expected = {'extent': 'whole', 'quantity': 10, 'total': 10, 'unit': '대',
                    'part_label': None, 'expression': '열 대 전체'}
        self.assertEqual(value['query_constraints'].get('requested_scope'), expected)
        self.assertEqual(self.observation(value)['claim_scope'], expected)

    def test_scope_not_taken_from_metadata(self):
        value = self.result('가온 단말 교체 열 대 전체를 완료한 기록',
                            '가온 단말 교체를 완료했다.', title='열 대 전체 완료', tags=['전체 열 대'])
        scope = self.observation(value)['claim_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIsNone(scope['quantity'])
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_dates_money_and_other_business_do_not_supply_scope(self):
        text = '자작 펌프 열 대 전부 수리를 완료했다. 가온 단말 교체를 9월 12일 12,000원에 완료했다.'
        value = self.result('가온 단말 교체 완료 여부', text)
        scope = self.observation(value)['claim_scope']
        self.assertEqual(scope, {'extent': 'unspecified', 'quantity': None, 'total': None,
                                 'unit': None, 'part_label': None, 'expression': ''})

    def test_explicit_scope_is_bound_to_local_predicate(self):
        text = '자작 펌프 열 대 전체 수리를 완료했고 가온 단말 교체는 앞 네 대만 완료했다.'
        value = self.result('가온 단말 교체 완료 여부', text)
        scope = self.observation(value)['claim_scope']
        self.assertEqual((scope['extent'], scope['quantity'], scope['total']), ('part', 4, None))

    def test_named_part_match(self):
        value = self.result('가온 단말 교체의 A구역을 완료한 기록',
                            '가온 단말 교체의 A구역은 완료했다.')
        item = self.observation(value)
        self.assertEqual(item['claim_scope']['part_label'], 'a구역')
        self.assertEqual(item['fit']['scope_relation'], 'same')
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_different_named_parts_are_unknown(self):
        value = self.result('가온 단말 교체의 A구역을 완료한 기록',
                            '가온 단말 교체의 B구역은 미완료다.')
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'not_done')
        self.assertEqual(item['fit']['scope_relation'], 'disjoint')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_whole_negative_does_not_decide_named_part(self):
        value = self.result('가온 단말 교체의 A구역을 완료한 기록',
                            '가온 단말 교체 전체는 미완료다.')
        self.assertEqual(self.observation(value)['observed_state'], 'not_done')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_whole_and_part_assertions_coexist(self):
        value = self.result('가온 단말 교체 열 대 전체가 미완료인 기록',
                            '가온 단말 교체 열 대 전체는 미완료지만 앞 네 대는 완료했다.')
        items = value['target_evidence']['observations']
        self.assertEqual(len(items), 2, value['target_evidence'])
        self.assertEqual([(i.get('observed_state'), i.get('claim_scope', {}).get('extent')) for i in items],
                         [('not_done', 'whole'), ('done', 'part')])
        self.assertEqual([i['fit']['status'] for i in items], ['supported', 'unknown'])
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_same_scope_conflict_stays_unknown(self):
        value = self.result('가온 단말 교체 열 대 전체를 완료한 기록',
                            '가온 단말 교체 열 대 전체는 완료했다. 가온 단말 교체 열 대 전체는 미완료다.')
        self.assertEqual(self.fit(value)['status'], 'unknown')
        self.assertEqual(self.fit(value)['reason'], 'mixed_scoped_state_evidence')

    def test_general_query_keeps_state_comparison_and_exposes_part(self):
        value = self.result('가온 단말 교체를 완료한 기록', '가온 단말 교체는 일부만 완료했다.')
        self.assertEqual(self.observation(value)['claim_scope']['extent'], 'part')
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_unresolved_part_does_not_support_specific_part(self):
        value = self.result('가온 단말 교체 앞 네 대를 완료한 기록', '가온 단말 교체 일부는 완료했다.')
        self.assertEqual(self.observation(value)['claim_scope']['extent'], 'part')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_missing_count_does_not_match_counted_whole(self):
        value = self.result('가온 단말 교체 열 대 전체를 완료한 기록', '가온 단말 교체 전체를 완료했다.')
        self.assertEqual(self.observation(value)['claim_scope']['extent'], 'whole')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_ambiguous_counts_remain_unknown(self):
        value = self.result('가온 단말 교체 앞 네 대를 완료한 기록',
                            '가온 단말 교체는 앞 네 대 또는 다섯 대를 완료했다.')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_quality_decimal_request_keeps_full_scope(self):
        value = self.result('수온 계기 교체 1.5대 전체를 완료한 기록을 찾아줘.',
                            '수온 계기 교체 5대 전체는 완료했다.')
        self.assertEqual(value['query_constraints']['target_terms'], ['수온', '계기'])
        scope = value['query_constraints']['requested_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIn('1.5대', scope['expression'])
        self.assertEqual(self.observation(value)['observed_state'], 'done')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_quality_decimal_request_retains_other_sentence_background(self):
        query = '자작 펌프 교체는 완료됐다. 수온 계기 교체 1 . 5 대 전체를 완료한 기록을 찾아줘.'
        value = self.result(query, '수온 계기 교체 5대 전체는 완료했다.')
        constraints = value['query_constraints']
        self.assertEqual(constraints['target_terms'], ['수온', '계기'])
        self.assertEqual(constraints['background_texts'], ['자작 펌프 교체는 완료됐다.'])
        self.assertEqual(constraints['requested_scope']['extent'], 'unspecified')
        self.assertIn('1 . 5 대', constraints['requested_scope']['expression'])
        self.assertEqual(self.observation(value)['observed_state'], 'done')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_scope_label_before_action_is_not_a_business_target(self):
        value = self.result('가온 단말 앞 네 대 교체를 완료한 기록',
                            '가온 단말 열 대 전체 교체는 미완료다.')
        self.assertEqual(value['query_constraints']['target_terms'], ['가온', '단말'])
        self.assertEqual(self.observation(value)['observed_state'], 'not_done')
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_missing_requested_part_total_is_unknown(self):
        value = self.result('가온 단말 열 대 중 앞 네 대 교체를 완료한 기록',
                            '가온 단말 교체는 앞 네 대를 완료했다.')
        self.assertEqual(self.observation(value)['claim_scope']['total'], None)
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_zero_count_is_not_a_positive_explicit_scope(self):
        value = self.result('가온 단말 교체 전체를 완료한 기록',
                            '가온 단말 교체 전체 0대를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIsNone(scope['quantity'])
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_reference_business_quantity_does_not_become_completion_scope(self):
        value = self.result('가온 단말 교체 전체를 완료한 기록',
                            '자작 펌프 열 대 전체의 기록을 참고해 가온 단말 교체를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIsNone(scope['quantity'])
        self.assertEqual(self.fit(value)['status'], 'unknown')

    def test_native_tens_and_publication_unit_are_bounded_counts(self):
        value = self.result('가온 소식지 배포 서른 부 전체를 완료한 기록',
                            '가온 소식지 배포 서른 부 전체를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual((scope['quantity'], scope['total'], scope['unit']), (30, 30, '부'))
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_light_unit_is_not_lost(self):
        value = self.result('가온 표시등 교체 열두 등 전체를 완료한 기록',
                            '가온 표시등 교체 열두 등 전체를 완료했다.')
        scope = self.observation(value)['claim_scope']
        self.assertEqual((scope['quantity'], scope['unit']), (12, '등'))
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_approval_ignores_completion_extent(self):
        value = self.result('가온 단말 교체 열 대 전체가 승인된 기록',
                            '가온 단말 교체는 앞 네 대만 승인했다.')
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'approved')
        self.assertEqual(item['fit']['scope_relation'], 'not_applicable')
        self.assertEqual(self.fit(value)['status'], 'supported')

    def test_requirement_fit_is_separate_from_role_and_time(self):
        value = self.result('9월 12일 가온 단말 교체 열 대 전체를 완료한 회의록',
                            '제안 초안\n가온 단말 교체 열 대 전체를 9월 13일 완료했다.')
        self.assertEqual(self.fit(value)['status'], 'supported')
        self.assertEqual(value['state']['status'], 'contradicted')
        self.assertEqual(value['time']['status'], 'contradicted')

    def test_ranking_evidence_keeps_intrinsic_state(self):
        value = self.result('가온 단말 교체 열 대 전체가 미완료인 기록',
                            '가온 단말 교체는 첫 네 대만 완료했다.')
        for item in value['state']['evidence']:
            if isinstance(item, dict):
                self.assertEqual(item['state'], 'done')
                self.assertEqual(item.get('observed_state'), 'done')
        self.assertEqual(self.observation(value)['observed_state'], 'done')

    def test_quotes_and_scope_expressions_are_contiguous_body_spans(self):
        text = '가온 단말 교체 열 대 전체는 미완료지만 앞 네 대는 완료했다.'
        value = self.result('가온 단말 교체 완료 여부', text)
        body = re.sub(r'\s+', ' ', text.lower())
        self.assertEqual(len(value['target_evidence']['observations']), 2)
        for item in value['target_evidence']['observations']:
            self.assertIn(re.sub(r'\s+', ' ', item['clause']), body)
            self.assertIn(item.get('claim_scope', {}).get('expression', '<missing>'), item['clause'])


def fit_case(query, body, expected, relation=None):
    def check(self):
        value = self.result(query, body)
        item = self.observation(value)
        self.assertEqual(item['fit']['status'], expected)
        self.assertEqual(self.fit(value)['status'], expected)
        if relation:
            self.assertEqual(item['fit']['scope_relation'], relation)
    return check


FIT_CASES = [
    ('part_count_mismatch', '가온 단말 교체 앞 네 대를 완료한 기록', '가온 단말 교체 앞 세 대는 완료했다.', 'unknown', 'unknown'),
    ('part_unit_mismatch', '가온 단말 교체 앞 네 대를 완료한 기록', '가온 단말 교체 앞 네 개는 완료했다.', 'unknown', 'unknown'),
    ('whole_count_mismatch', '가온 단말 교체 열 대 전체를 완료한 기록', '가온 단말 교체 여섯 대 전체를 완료했다.', 'unknown', 'unknown'),
    ('whole_unit_mismatch', '가온 단말 교체 열 대 전체를 완료한 기록', '가온 단말 교체 열 개 전체를 완료했다.', 'unknown', 'unknown'),
    ('matched_part_negative', '가온 단말 교체 앞 네 대를 완료한 기록', '가온 단말 교체 앞 네 대는 미완료다.', 'contradicted', 'same'),
    ('matched_part_negative_filter', '가온 단말 교체 앞 네 대가 미완료인 기록', '가온 단말 교체 앞 네 대는 미완료다.', 'supported', 'same'),
    ('matched_whole_opposite', '가온 단말 교체 열 대 전체가 미완료인 기록', '가온 단말 교체 열 대 전체는 완료했다.', 'contradicted', 'same'),
    ('whole_to_part_positive', '가온 단말 교체 앞 네 대를 완료한 기록', '가온 단말 교체 열 대 전체는 완료했다.', 'unknown', 'unknown'),
    ('part_to_whole_negative', '가온 단말 교체 열 대 전체가 미완료인 기록', '가온 단말 교체 앞 네 대는 완료했다.', 'unknown', 'part_of'),
]
for name, *args in FIT_CASES:
    setattr(CompletionScopeTests, 'test_fit_' + name, fit_case(*args))


def metamorphic_case(query, status):
    def check(self):
        text = '가온 단말 교체는 앞 네 대 모두 완료했다.'
        value = self.result(query, text)
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['claim_scope'], {'extent': 'part', 'quantity': 4, 'total': None,
                                              'unit': '대', 'part_label': '앞', 'expression': '앞 네 대 모두'})
        self.assertEqual(item['fit']['status'], status)
        self.assertEqual(self.fit(value)['status'], status)
    return check


for index, (query, status) in enumerate([
    ('가온 단말 교체 열 대 전체를 완료한 기록', 'unknown'),
    ('가온 단말 교체 열 대 전체가 미완료인 기록', 'unknown'),
    ('가온 단말 교체 앞 네 대를 완료한 기록', 'supported'),
    ('가온 단말 교체 앞 네 대가 미완료인 기록', 'contradicted'),
    ('가온 단말 교체 열 대 전체가 완료됐나요?', 'unknown'),
    ('가온 단말 교체 앞 네 대가 완료되지 않았는지 알려줘.', 'unknown'),
]):
    setattr(CompletionScopeTests, f'test_metamorphic_part_observation_{index + 1}', metamorphic_case(query, status))


def development_case(doc_id):
    def check(self):
        query = next(t['query'] for t in json.loads((ROOT / 'scope-dev/bundle/tasks.json').read_text(encoding='utf8'))
                     if t['task_id'] == 'Z028')
        text = next(d['expected_text'] for d in json.loads((ROOT / 'scope-dev/bundle/assets/documents.json').read_text(encoding='utf8'))
                    if d['doc_id'] == doc_id)
        value = self.result(query, text)
        item = self.observation(value, '첫 네 개')
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['claim_scope']['extent'], 'part')
        self.assertEqual(item['claim_scope']['quantity'], 4)
        self.assertEqual(item['fit']['status'], 'unknown')
        self.assertIn(re.sub(r'\s+', ' ', item['clause']), re.sub(r'\s+', ' ', text.lower()))
    return check


for doc_id in ('Y020', 'Y030'):
    setattr(CompletionScopeTests, f'test_dev_z028_{doc_id.lower()}_partial_state', development_case(doc_id))


# Quality-review regressions: an unsupported numeric token cannot contribute
# its trailing digits as an exact count, in either the request or the body.
MALFORMED_COUNTS = [
    ('grouped', '1,500대', '500대'),
    ('grouped_after_space', '1, 500대', '500대'),
    ('grouped_before_space', '1 ,500대', '500대'),
    ('grouped_both_spaces', '1 , 500 대', '500대'),
    ('decimal', '1.5대', '5대'),
    ('decimal_after_space', '1. 5대', '5대'),
    ('decimal_before_space', '1 .5대', '5대'),
    ('decimal_both_spaces', '1 . 5 대', '5대'),
    ('decimal_zero', '0.5대', '5대'),
    ('decimal_leading_dot', '.5대', '5대'),
    ('decimal_trailing_dot', '5.대', '5대'),
    ('range', '3~4대', '4대'),
    ('range_before_space', '3 ~4대', '4대'),
    ('range_after_space', '3~ 4대', '4대'),
    ('range_both_spaces', '3 ~ 4 대', '4대'),
    ('hyphen_range', '3-4대', '4대'),
    ('en_dash_range', '3 – 4대', '4대'),
    ('unicode_range', '3∼4대', '4대'),
    ('negative', '-5대', '5대'),
    ('negative_space', '- 5대', '5대'),
    ('unicode_negative', '−5대', '5대'),
    ('unicode_negative_space', '− 5 대', '5대'),
    ('native_negative', '-네 대', '네 대'),
    ('native_negative_space', '- 네 대', '네 대'),
    ('positive_sign', '+5대', '5대'),
    ('positive_sign_space', '+ 5 대', '5대'),
    ('zero', '0대', '5대'),
    ('zero_space', '0 대', '5대'),
]


def malformed_count_case(malformed, control, mode):
    def check(self):
        if mode == 'extract':
            scope = extract_scope(malformed + ' 전체')
        else:
            query_count = malformed if mode == 'query' else control if mode == 'body' else ''
            body_count = control if mode == 'query' else malformed
            value = self.result(f'수온 계기 교체 {query_count} 전체를 완료한 기록',
                                f'수온 계기 교체 {body_count} 전체는 완료했다.')
            item = self.observation(value)
            self.assertEqual(item['observed_state'], 'done')
            self.assertEqual(item['fit']['status'], 'unknown')
            self.assertEqual(self.fit(value)['status'], 'unknown')
            scope = value['query_constraints']['requested_scope'] if mode == 'query' else item['claim_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIsNone(scope['quantity'])
        self.assertIsNone(scope['total'])
        self.assertIsNone(scope['unit'])
        self.assertIsNone(scope['part_label'])
        self.assertIn(malformed, scope['expression'])
    return check


for name, malformed, control in MALFORMED_COUNTS:
    for mode in ('extract', 'query', 'body', 'generic_whole'):
        setattr(CompletionScopeTests, f'test_quality_{name}_{mode}', malformed_count_case(malformed, control, mode))


# The same range guard must cover supported native/digit endpoints and an
# optional first counter, without resolving either endpoint as an exact count.
RANGE_BOUNDARIES = [
    '세~네 대', '세 ~ 네 대', '3~네 대', '세~4대', '세 대~네 대', '3대~4대',
    '3대-4대', '3대–4대', '3대—4대', '3대∼4대', '3대〜4대', '3대/4대',
    '3대 — 4대', '3대 〜 4대', '3대 / 4대', '세/네 대', '세 대∼네 대',
    '3대~네 대', '세 대~4대',
    '3대~ 4대', '3대 ~4대', '세~ 네 대', '세 ~네 대',
]
for index, boundary in enumerate(RANGE_BOUNDARIES, 1):
    for mode in ('extract', 'query', 'body', 'generic_whole'):
        setattr(CompletionScopeTests, f'test_quality_range_boundary_{index:02}_{mode}',
                malformed_count_case(boundary, '4대', mode))


def incoherent_total_case(scope_text, mode):
    def check(self):
        control = '열 대 중 앞 네 대'
        query_scope_text = scope_text if mode in ('query', 'both') else control
        body_scope_text = scope_text if mode in ('body', 'both', 'generic_whole') else control
        query = (f'수온 계기 {query_scope_text} 교체를 완료한 기록' if mode != 'generic_whole'
                 else '수온 계기 교체 전체를 완료한 기록')
        value = self.result(query, f'수온 계기 {body_scope_text} 교체는 완료했다.')
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(self.fit(value)['status'], 'unknown')
        scope = value['query_constraints']['requested_scope'] if mode == 'query' else item['claim_scope']
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertIsNone(scope['quantity'])
        self.assertIsNone(scope['total'])
        self.assertEqual(scope['expression'], scope_text)
    return check


for name, scope_text in [('part_exceeds_total', '열 대 중 앞 열두 대'),
                         ('numeric_part_exceeds_total', '10대 중 앞 12대'),
                         ('zero_total', '0대 중 앞 4대'),
                         ('total_unit_mismatch', '열 개 중 앞 네 대')]:
    for mode in ('query', 'body', 'both', 'generic_whole'):
        setattr(CompletionScopeTests, f'test_quality_{name}_{mode}', incoherent_total_case(scope_text, mode))


def quantity_control_case(scope_text, expected):
    def check(self):
        value = self.result(f'수온 계기 {scope_text} 교체를 완료한 기록',
                            f'수온 계기 {scope_text} 교체는 완료했다.')
        item = self.observation(value)
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['claim_scope']['quantity'], expected)
        self.assertEqual(self.fit(value)['status'], 'supported')
    return check


for name, scope_text, expected in [('plain_integer', '500대 전체', 500),
                                  ('plain_integer_spaced', '500 대 전체', 500),
                                  ('native_whole', '열 대 전체', 10),
                                  ('native_part', '열 대 중 앞 네 대', 4),
                                  ('equal_part_total', '10대 중 앞 10대', 10)]:
    setattr(CompletionScopeTests, 'test_quality_control_' + name, quantity_control_case(scope_text, expected))


if __name__ == '__main__':
    unittest.main()
