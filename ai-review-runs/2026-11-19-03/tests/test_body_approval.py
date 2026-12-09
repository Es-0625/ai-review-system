"""Fixed development pairs and contrasts for local source approval observations."""
import json
from pathlib import Path
import unittest

from body_approval_query_diagnostics import EXPECTED_PAIRS
from doc_service.search_intent import query_constraints, target_evidence, time_fit
from evidence_validation import canonical


ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    'EV005': '천창 배수홈 세척',
    'EV007': '수변잔교 야간 안전등 교체',
    'EV011': '도서반납함 동결 방지 덮개 설치',
    'EV013': '천창 배수홈 세척',
    'EV017': '천창 완료판 교체',
    'EV033': '수변잔교 야간 점등 허가 표지 부착',
    'EV040': '수변잔교 야간 안전등 교체',
    'EV041': '수변잔교 야간 점등 허가 표지 부착',
    'EV051': '천창 배수홈 세척',
    'EV052': '수변잔교 야간 점등 허가 표지 부착',
}


def read(name):
    return json.loads((ROOT / 'body-approval-dev' / name).read_text(encoding='utf-8'))


class DevelopmentBodyApprovalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {r['task_id']: r for r in read('bundle/tasks.json')}
        cls.docs = {r['doc_id']: r for r in read('bundle/assets/documents.json')}
        cls.catalog = {r['evidence_id']: r for r in read('annotations/evidence-catalog.json')['entries']}
        cls.baseline = json.loads((ROOT / 'reports/body-approval-diagnostics-before.json').read_text(encoding='utf-8'))

    def test_fixed_pair_extracts_local_state_and_binds_only_verified_identity(self):
        self.assertEqual(len(self.baseline['rows']), 12)
        self.assertEqual({(r['task_id'], r['doc_id'], r['evidence_id']) for r in self.baseline['rows']}, EXPECTED_PAIRS)
        for task_id, doc_id, eid in sorted(EXPECTED_PAIRS):
            with self.subTest(task=task_id, document=doc_id, evidence=eid):
                ref = self.catalog[eid]
                query = query_constraints(self.tasks[task_id]['query'])
                result = target_evidence(query, self.docs[doc_id]['expected_text'])
                field = 'excluded_evidence' if task_id == 'AN003' else 'observations'
                cases = [item for item in result[field] if canonical(item['clause']) == canonical(ref['quote'])]
                self.assertEqual(len(cases), 1, result)
                self.assertEqual(cases[0]['source_approval']['state'], ref['state'])
                self.assertEqual(cases[0]['source_approval']['target_expression'], TARGETS[eid])
                self.assertEqual(cases[0]['scope']['matched'], task_id != 'AN003')
                if task_id != 'AN003':
                    self.assertEqual(cases[0]['observed_state'], ref['state'])
                    self.assertEqual(cases[0]['scope']['target_expression'], TARGETS[eid])
                else:
                    self.assertFalse(result['observations'])
        for row in self.baseline['rows']:
            self.assertEqual(query_constraints(row['query']), row['constraints'])

    def test_condition_and_actual_event_date_stay_in_the_quote(self):
        req = query_constraints(self.tasks['AN006']['query'])
        body = self.docs['AM026']['expected_text']
        result = target_evidence(req, body)
        found = [item for item in result['observations'] if item['observed_state'] == 'approved']
        self.assertEqual(len(found), 1)
        self.assertIn('4월 9일 운영책임자가', found[0]['clause'])
        self.assertIn('통행로를 밤 아홉 시부터 한 시간 동안 닫는 조건으로', found[0]['clause'])
        self.assertIn([4, 9], [t['value'] for t in time_fit(req, body)['evidence']])

    def test_different_dated_event_does_not_create_a_matching_time(self):
        query = query_constraints('4월 11일에 허가를 얻은 북쪽 통로 설치 건을 보여 줘.')
        body = '4월 9일 시설 담당자가 북쪽 통로 설치를 허가했다.'
        found = target_evidence(query, body)['observations']
        self.assertEqual([item['observed_state'] for item in found], ['approved'])
        self.assertEqual(time_fit(query, body)['status'], 'contradicted')


class BodyApprovalContrastTests(unittest.TestCase):
    def setUp(self):
        self.req = query_constraints('북쪽 통로 허가 표지 부착 결재 결과?')

    def result(self, text, req=None):
        return target_evidence(req or self.req, text)

    def states(self, text, req=None):
        return [item['observed_state'] for item in self.result(text, req)['observations']
                if item['observed_state'] != 'uncertain']

    def test_label_and_payment_do_not_assert_approval(self):
        for body in (
            '북쪽 통로 허가 표지 부착 요청이 들어왔다.',
            '북쪽 통로 허가 표지 부착 건에 카드로 결제했다.',
            '북쪽 통로 허가 표지 부착 완료판을 새로 제안했다.',
        ):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])
        self.assertEqual(self.states('북쪽 통로 허가 표지 부착을 결재했다.'), ['approved'])

    def test_approval_letter_receipt_and_future_action_do_not_assert_grant(self):
        for body in (
            '북쪽 통로 허가 표지 부착 결재서를 받았다.',
            '북쪽 통로 허가 표지 부착 보고서가 접수됐다.',
            '북쪽 통로 허가 표지 부착을 결재할 예정이다.',
            '북쪽 통로 허가 표지 부착은 허가 후 작업할 계획이다.',
        ):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])
        self.assertEqual(self.states('북쪽 통로 허가 표지 부착에 허가를 내줬다.'), ['approved'])

    def test_question_hypothesis_and_unverified_or_denied_report_are_not_facts(self):
        for body in (
            '북쪽 통로 허가 표지 부착을 허가했다?',
            '만약 북쪽 통로 허가 표지 부착을 허가했다면 열쇠를 받는다.',
            '가정상 북쪽 통로 허가 표지 부착을 허가했다.',
            '북쪽 통로 허가 표지 부착을 허가했다고 적혀 있지 않다.',
            '북쪽 통로 허가 표지 부착을 불허했다고 추측했다.',
            '확인되지 않은 보고에 따르면 북쪽 통로 허가 표지 부착을 결재했다.',
            '북쪽 통로 허가 표지 부착을 결재했다고 적혀 있다, 확인되지 않았다.',
        ):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])
        self.assertEqual(self.states('북쪽 통로 허가 표지 부착은 불허되었다고 기록돼 있다.'), ['not_approved'])

    def test_permission_notice_and_completed_attachment_are_distinct(self):
        text = '시설 담당자가 북쪽 통로 허가 표지를 부착해도 된다고 문서로 통보했다.'
        self.assertEqual(self.states(text), ['approved'])
        completion = query_constraints('북쪽 통로 허가 표지 부착은 완료됐어?')
        self.assertEqual(self.states(text, completion), [])
        self.assertEqual(self.states('북쪽 통로 허가 표지가 부착됐다.', completion), ['done'])

    def test_governing_target_excludes_reference_and_intervening_business(self):
        for body in (
            '북쪽 통로 허가 표지 부착\n남쪽 통로 허가 표지 부착을 결재했다.',
            '북쪽 통로 허가 표지 부착을 참고한 남쪽 통로 표지 부착을 결재했다.',
            '북쪽 통로 허가 표지 부착을 검토했고 남쪽 통로 허가 표지 부착을 결재했다.',
            '북쪽 통로 허가 표지 부착을 검토했다. 남쪽 통로 안건을 논의했다. 결재했다.',
            '북쪽 통로 허가 표지 부착은 남쪽 통로 허가 표지 부착과 별도다. 결재했다.',
            '북쪽 통로 허가 표지 부착은 남쪽 통로 표지 부착을 결재했다고 적혀 있다.',
        ):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])

    def test_explicit_original_refusal_differs_from_later_revocation(self):
        body = ('북쪽 통로 허가 표지 부착을 4월 1일 허락하지 않았다. '
                '북쪽 통로 허가 표지 부착을 4월 9일 허가했다. '
                '북쪽 통로 허가 표지 부착에 대한 허가를 4월 12일 취소했다.')
        found = self.result(body)['observations']
        self.assertEqual([item['observed_state'] for item in found], ['not_approved', 'approved'])
        self.assertIn('4월 1일', found[0]['clause'])
        self.assertIn('4월 9일', found[1]['clause'])

    def test_relative_grant_anchors_following_business_not_condition_words(self):
        req = query_constraints('수정 도면대로 허가를 얻은 북쪽 통로 설치 건을 보여 줘.')
        self.assertEqual(self.states('시설 담당자가 수정 도면대로 남쪽 통로 설치를 허가했다.', req), [])
        self.assertEqual(self.states('시설 담당자가 수정 도면대로 북쪽 통로 설치를 허가했다.', req), ['approved'])

    def test_business_label_is_retained_as_one_nominal_target(self):
        req = query_constraints('북쪽 통로 완료판 교체 결재 결과?')
        self.assertEqual(self.states('북쪽 통로 완료판 교체를 결재했다.', req), ['approved'])
        self.assertEqual(self.states('북쪽 통로 완료판 정비를 결재했다.', req), [])

    def test_unverified_context_cannot_be_discarded_as_an_actor_modifier(self):
        body = '추정에 따라 담당자가 북쪽 통로 허가 표지 부착을 결재했다.'
        self.assertEqual(self.states(body), [])

    def test_colliding_source_alias_cannot_bind_even_if_surface_is_identical(self):
        body = ('남쪽 통로 부착을 북쪽 통로 허가 표지 부착이라고 부른다. '
                '서쪽 통로 부착을 북쪽 통로 허가 표지 부착이라고 부른다. '
                '북쪽 통로 허가 표지 부착을 결재했다.')
        self.assertEqual(self.states(body), [])

    def test_relative_head_has_priority_over_an_earlier_action(self):
        req = query_constraints('남쪽 통로 교체 후 허가를 얻은 북쪽 통로 부착 건을 보여 줘.')
        body = '남쪽 통로 교체를 허가했다. 북쪽 통로 부착을 허가했다.'
        found = self.result(body, req)['observations']
        self.assertEqual([item['scope']['target_expression'] for item in found], ['북쪽 통로 부착'])

    def test_literal_business_name_keeps_its_final_syllable(self):
        req = query_constraints('빛 고은 결재 결과?')
        body = '빛 고를 허가했다. 빛 고은을 허가했다.'
        found = self.result(body, req)['observations']
        self.assertEqual([item['scope']['target_expression'] for item in found], ['빛 고은'])

    def test_reason_does_not_swallow_independent_predicate_and_governing_object(self):
        for body in (
            '북쪽 통로 허가 표지 부착은 보류했지만 남쪽 통로 설치를 안전 문제로 허가했다.',
            '북쪽 통로 허가 표지 부착은 검토가 끝났고 남쪽 통로 설치를 통행 조건으로 허가했다.',
        ):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])
        self.assertEqual(self.states('북쪽 통로 허가 표지 부착은 통행 안전 문제로 허가했다.'), ['approved'])
        self.assertEqual(self.states('북쪽 통로 허가 표지 부착 안건은 고정턱이 튀어나온다는 이유로 반려됐다.'),
                         ['not_approved'])

    def test_connected_predicate_and_new_topic_do_not_become_a_nominal_reason(self):
        for earlier, next_topic in (
            ('거절했고', '설치는'),
            ('보류하고', '설치만'),
            ('검토 중이었고', '설치도'),
            ('제외 대상이고', '설치까지'),
            ('문제가 있고', '설치를'),
            ('기록이 없고', '설치에'),
        ):
            with self.subTest(earlier=earlier, next_topic=next_topic):
                body = f'북쪽 통로 허가 표지 부착은 {earlier} 남쪽 통로 {next_topic} 안전 문제로 허가했다.'
                self.assertEqual(self.states(body), [])

    def test_nominal_reason_does_not_contain_a_second_case_marked_work(self):
        for case in ('는', '만', '도', '에'):
            with self.subTest(case=case):
                body = f'북쪽 통로 허가 표지 부착은 남쪽 통로 설치{case} 안전 문제로 허가했다.'
                self.assertEqual(self.states(body), [])

    def test_attributed_reason_does_not_hide_a_connected_approval_target(self):
        body = '북쪽 통로 허가 표지 부착은 보류했고 남쪽 설치만 위험하다는 이유로 허가했다.'
        self.assertEqual(self.states(body), [])
        self.assertEqual(self.states(
            '북쪽 통로 허가 표지 부착 안건은 고정턱이 돌출된다는 이유로 반려됐다.'), ['not_approved'])

    def test_actor_modifier_must_be_a_recognized_role_or_assignment(self):
        for modifier in ('소문으로는', '허구의', '전언으로는', '이야기 속'):
            with self.subTest(modifier=modifier):
                found = self.result(f'{modifier} 담당자가 북쪽 통로 허가 표지 부착을 결재했다.')
                self.assertFalse(any('source_approval' in item for field in ('observations', 'excluded_evidence')
                                     for item in found[field]))
        for actor in ('시설 담당자', '안전관리 담당자', '운영책임자'):
            with self.subTest(actor=actor):
                self.assertEqual(self.states(f'{actor}가 북쪽 통로 허가 표지 부착을 결재했다.'), ['approved'])

    def test_question_punctuation_stays_with_its_own_source_occurrence(self):
        statement = '북쪽 통로 허가 표지 부착을 결재했다'
        for punctuation in ('?', ' ?', '\n?', ' !?'):
            with self.subTest(punctuation=punctuation):
                self.assertEqual(self.states(statement + punctuation), [])
        for body in (f'{statement}? {statement}.', f'{statement}.\n{statement} ?', f'{statement}\n?\n{statement}.'):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), ['approved'])

    def test_repeated_declarations_contribute_one_approval_observation(self):
        body = '북쪽 통로 허가 표지 부착을 결재했다. 북쪽 통로 허가 표지 부착을 결재했다.'
        self.assertEqual(self.states(body), ['approved'])

    def test_uncertain_prefix_survives_the_first_physical_line_break(self):
        claim = '시설 담당자가 북쪽 통로 허가 표지 부착을 결재했다.'
        for prefix in ('소문으로는', '확인되지 않은 보고에 따르면', '허구의', '이야기 속', '추정에 따라'):
            for layout in (f'{prefix} {claim}', f'{prefix}\n{claim}', f'{prefix}\n\n{claim}'):
                with self.subTest(layout=layout):
                    result = self.result(layout)
                    self.assertFalse(any('source_approval' in item for field in ('observations', 'excluded_evidence')
                                         for item in result[field]))

    def test_wrapped_positive_keeps_actor_target_and_full_source_span(self):
        statement = '시설 담당자가 북쪽 통로 허가 표지 부착을 결재했다.'
        for body in (
            statement,
            '시설\n담당자가 북쪽 통로 허가 표지 부착을 결재했다.',
            '시설 담당자가\n북쪽 통로 허가 표지 부착을\n결재했다.',
            '시설 담당자가 북쪽 통로\n허가 표지 부착을 결재했다.',
        ):
            with self.subTest(body=body):
                observed = self.result(body)['observations']
                self.assertEqual([item['observed_state'] for item in observed], ['approved'])
                self.assertEqual(observed[0]['clause'], statement[:-1])
                self.assertEqual(observed[0]['source_approval']['normalized_source_span'],
                                 {'start': 0, 'end': len(statement) - 1, 'terminator': '.'})

    def test_descriptive_first_line_requires_an_explicit_sentence_boundary(self):
        claim = '시설 담당자가 북쪽 통로 허가 표지 부착을 결재했다.'
        self.assertEqual(self.states(f'야간 점검 기록\n{claim}'), [])
        self.assertEqual(self.states(f'야간 점검 기록이다.\n{claim}'), ['approved'])


if __name__ == '__main__':
    unittest.main()
