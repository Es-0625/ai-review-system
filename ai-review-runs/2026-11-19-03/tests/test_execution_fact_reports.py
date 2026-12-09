"""Actual finite reports and approval facts, distinct from scope/time fit."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


ROOT = Path(__file__).resolve().parents[1]


def observe(text, query='푸른 보관함 이관을 완료한 자료'):
    return target_evidence(query_constraints(query), text)['observations']


class FiniteFactGrammarTests(unittest.TestCase):
    def test_dated_bare_nominal_reporters_are_finite_reports(self):
        for actor in ('남도윤', '도은서', '솔바람지원실', '북부관측센터'):
            for date in ('', '7월 12일 ', '2026년 7월 12일에 '):
                with self.subTest(actor=actor, date=date):
                    found = observe(f'푸른 보관함 이관을 마쳤다고 {actor}이 {date}보고했다.')
                    self.assertEqual([x['state'] for x in found], ['done'])

    def test_explicit_completed_assignment_can_modify_reporter(self):
        for actor in ('공방 방문을 맡은 도은서', '현장 접수를 담당한 남도윤'):
            with self.subTest(actor=actor):
                found = observe(f'푸른 보관함 이관을 마쳤다고 {actor}이 7월 12일 보고했다.')
                self.assertEqual([x['state'] for x in found], ['done'])

    def test_receipt_location_and_date_can_appear_in_either_order(self):
        for location in ('도서관', '시민회관', '남부기록센터'):
            for middle in (f'{location}에 7월 14일 ', f'7월 14일 {location}에 '):
                with self.subTest(middle=middle):
                    found = observe('푸른 보관함 이관을 마쳤다는 완료보고가 ' + middle + '접수됐다.')
                    self.assertEqual([x['state'] for x in found], ['done'])

    def test_report_actual_arrival_is_finite_receipt(self):
        for tail in ('7월 14일 실제로 들어왔다', '실제로 들어왔다', '7월 14일 들어왔다'):
            with self.subTest(tail=tail):
                found = observe('푸른 보관함 이관을 마쳤다는 보고가 ' + tail + '.')
                self.assertEqual([x['state'] for x in found], ['done'])

    def test_approval_finite_predicates_preserve_affirmation_and_negation(self):
        for predicate, state in (('내려졌다', 'approved'), ('있었다', 'approved'),
                                 ('났었다', 'approved'), ('없었다', 'not_approved'),
                                 ('나지 않았다', 'not_approved'), ('나지 않은 상태였다', 'not_approved')):
            with self.subTest(predicate=predicate):
                found = observe('푸른 보관함 이관의 시행 승인이 ' + predicate + '.', '푸른 보관함 이관 승인 여부')
                self.assertEqual([x['state'] for x in found], [state])

    def test_dated_approval_record_asserts_complete_reported_fact(self):
        for verb in ('적었다', '기록했다', '보고했다'):
            with self.subTest(verb=verb):
                found = observe('푸른 보관함 이관의 시행 승인이 7월 2일 있었다고 ' + verb + '.', '푸른 보관함 이관 승인 여부')
                self.assertEqual([x['state'] for x in found], ['approved'])

    def test_reported_fact_stays_independent_of_inquiry_whole_part_and_date(self):
        text = '푸른 보관함 열 개 전체 이관을 7월 11일 마쳤다고 도은서가 7월 12일 보고했다.'
        for query in ('푸른 보관함 열 개 전체 이관 완료 여부',
                      '7월 8일 푸른 보관함 열 개 전체 이관 완료 여부',
                      '푸른 보관함 열 개 중 앞 네 개 이관을 완료한 자료'):
            with self.subTest(query=query):
                found = observe(text, query)
                self.assertEqual([x['observed_state'] for x in found], ['done'])
                self.assertEqual(found[0]['claim_scope']['quantity'], 10)
                self.assertEqual(found[0]['fit']['status'], 'unknown')


class FiniteFactGuardTests(unittest.TestCase):
    def assert_unsettled(self, text, query='푸른 보관함 이관을 완료한 자료'):
        found = observe(text, query)
        self.assertTrue(found, text)
        self.assertFalse(any(x['state'] != 'uncertain' for x in found), found)
        self.assertTrue(all(x['fit']['status'] == 'unknown' for x in found), found)

    def test_hypothesis_and_unverified_prefix_cannot_hide_before_named_reporter(self):
        for prefix in ('만약 ', '가정상 ', '아마 ', '확인되지 않은 주장에 따르면 '):
            with self.subTest(prefix=prefix):
                self.assert_unsettled(prefix + '푸른 보관함 이관을 마쳤다고 도은서가 7월 12일 보고했다.')

    def test_reporter_assignment_is_not_a_permission_to_discard_modality(self):
        for actor in ('공방 방문을 맡을 도은서', '공방 방문을 맡았다고 가정한 도은서',
                      '가상의 도은서', '존재하지 않는 도은서', '미확인 도은서',
                      '공방 방문을 맡은 아마 도은서', '공방 방문을 맡지 않은 도은서'):
            with self.subTest(actor=actor):
                self.assert_unsettled(f'푸른 보관함 이관을 마쳤다고 {actor}가 7월 12일 보고했다.')

    def test_joined_conditional_or_verbal_prefix_is_not_an_atomic_reporter(self):
        for modifier in ('가정하니', '가정하니까', '알려졌다기에', '가정한', '상상한', '존재하지않는'):
            for actor in ('문서편집반', '도은서'):
                with self.subTest(modifier=modifier, actor=actor):
                    reporter = modifier + actor
                    self.assert_unsettled(f'푸른 보관함 이관을 마쳤다고 {reporter}가 보고했다.')
                    self.assert_unsettled(f'푸른 보관함 이관을 마쳤다는 {reporter}의 보고가 접수됐다.')

    def test_full_tail_denial_question_future_and_condition_remain_unsettled(self):
        for tail in ('도은서가 보고하지 않았다', '도은서가 보고할 예정이다',
                     '도은서가 보고했다면 사실이다', '도은서가 보고했다고 가정한다',
                     '도은서가 보고했다, 사실로 확인되지 않았다',
                     '도은서가 보고했다는 주장은 사실이 아니다',
                     '도은서가 보고했는지 확인한다'):
            with self.subTest(tail=tail):
                self.assert_unsettled('푸른 보관함 이관을 마쳤다고 ' + tail + '.')

    def test_receipt_modality_is_checked_after_location_and_date(self):
        for tail in ('도서관에 7월 14일 접수될 예정이다',
                     '도서관에 7월 14일 접수되지 않았다',
                     '7월 14일 실제로 들어왔다고 가정한다',
                     '7월 14일 들어왔다는 말은 사실이 아니다',
                     '가상의 도서관에 7월 14일 접수됐다'):
            with self.subTest(tail=tail):
                self.assert_unsettled('푸른 보관함 이관을 마쳤다는 보고가 ' + tail + '.')

    def test_approval_whole_clause_guards_apply_to_negative_and_positive(self):
        for predicate in ('내려졌다고 가정한다', '내려질 예정이다', '있었다고 적을 예정이다',
                          '없었다고 가정한다', '나지 않았다고 가정한다',
                          '있었다고 적었다, 사실로 확인되지 않았다',
                          '있었다는 것은 사실이 아니다'):
            with self.subTest(predicate=predicate):
                self.assert_unsettled('푸른 보관함 이관의 시행 승인이 ' + predicate + '.', '푸른 보관함 이관 승인 여부')
        for prefix in ('만약 ', '아마 ', '미확인 보고에 따르면 '):
            with self.subTest(prefix=prefix):
                self.assert_unsettled(prefix + '푸른 보관함 이관의 시행 승인이 없었다.', '푸른 보관함 이관 승인 여부')

    def test_actual_named_reporter_does_not_join_another_business(self):
        found = observe('붉은 문서함 이관을 마쳤다고 도은서가 7월 12일 보고했다.')
        self.assertEqual(found, [])


CASES = [('AH004', 'ER105'), ('AH013', 'ER105'), ('AH025', 'ER052'), ('AH034', 'ER056'),
         ('AH034', 'ER074'), ('AH037', 'ER061'), ('AH037', 'ER071'), ('AH050', 'ER008'),
         ('AH057', 'ER044'), ('AH069', 'ER057'), ('AH019', 'ER081'), ('AH072', 'ER009')]


class PromotedDefiniteFactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {x['task_id']: x for x in json.loads((ROOT / 'execution-fact-dev/bundle/tasks.json').read_text(encoding='utf-8'))}
        cls.docs = {x['doc_id']: x for x in json.loads((ROOT / 'execution-fact-dev/bundle/assets/documents.json').read_text(encoding='utf-8'))}
        cls.refs = {x['evidence_id']: x for x in json.loads((ROOT / 'execution-fact-dev/annotations/evidence-catalog.json').read_text(encoding='utf-8'))['entries']}


def case_test(task_id, evidence_id):
    def test(self):
        task, ref = self.tasks[task_id], self.refs[evidence_id]
        text = self.docs[ref['doc_id']]['expected_text']
        expected_quote = ' '.join(ref['quote'].split()).rstrip('.')
        expressions = state_expressions(expected_quote)
        self.assertTrue(expressions)
        self.assertTrue(all(asserted_state(x) for x in expressions), expressions)
        found = target_evidence(query_constraints(task['query']), text)['observations']
        matches = [x for x in found if x['clause'] == expected_quote]
        self.assertEqual(len(matches), 1, found)
        self.assertEqual(matches[0]['state'], ref['state'])
        self.assertEqual(matches[0]['observed_state'], ref['state'])
        if (task_id, evidence_id) in [('AH025', 'ER052'), ('AH037', 'ER061'), ('AH037', 'ER071')]:
            self.assertEqual(matches[0]['fit']['status'], 'supported')
    return test


for task_id, evidence_id in CASES:
    setattr(PromotedDefiniteFactTests, f'test_{task_id.lower()}_{evidence_id.lower()}', case_test(task_id, evidence_id))


if __name__ == '__main__':
    unittest.main()
