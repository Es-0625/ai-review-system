"""Bounded factual reporting forms and qualification controls."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


ROOT = Path(__file__).resolve().parents[1]


def observe(text, query='푸른 표찰 전체 배포를 완료한 자료'):
    return target_evidence(query_constraints(query), text)['observations']


class RecallReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {t['task_id']: t for t in json.loads(
            (ROOT / 'recall-report-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        cls.docs = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'recall-report-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def test_recorded_completion_in_non_gold_document_remains_a_done_claim(self):
        found = observe(self.docs['AE010'], self.tasks['AF024']['query'])
        items = [x for x in found if '끝났다고 남아 있다' in x['clause']]
        self.assertEqual([x['state'] for x in items], ['done'])
        self.assertEqual(items[0]['claim_scope']['quantity'], 20)
        self.assertEqual(items[0]['fit']['status'], 'unknown')

    def test_organization_owned_completion_report_receipt_preserves_claim_scope(self):
        found = observe(self.docs['AE034'], self.tasks['AF064']['query'])
        items = [x for x in found if '카드편집반의 완료 보고' in x['clause']]
        self.assertEqual([x['state'] for x in items], ['done'])
        self.assertEqual(items[0]['claim_scope']['quantity'], 24)
        self.assertEqual(items[0]['claim_scope']['extent'], 'whole')
        self.assertEqual(items[0]['fit']['status'], 'unknown')

    def test_organization_report_with_explicit_receipt_date(self):
        found = observe(self.docs['AE011'], self.tasks['AF016']['query'])
        items = [x for x in found if '온실관리반의 보고서' in x['clause']]
        self.assertEqual([x['state'] for x in items], ['done'])

    def test_actual_partial_front_actor_report_stays_done(self):
        found = observe(self.docs['AE033'], self.tasks['AF064']['query'])
        items = [x for x in found if '카드편집반은' in x['clause']]
        self.assertEqual([x['state'] for x in items], ['done'])
        self.assertEqual(items[0]['claim_scope']['quantity'], 8)
        self.assertEqual(items[0]['claim_scope']['extent'], 'part')

    def test_supported_compound_actor_positions_are_symmetric(self):
        for actor in ('문서편집반', '장비관리팀', '시설운영실', '자료운영반'):
            for text in (f'{actor}은 푸른 표찰 전체 배포를 마쳤다고 보고했다.',
                         f'푸른 표찰 전체 배포를 마쳤다고 {actor}이 보고했다.',
                         f'푸른 표찰 전체 배포를 마쳤다는 {actor}의 완료 보고가 접수되었다.'):
                with self.subTest(text=text):
                    self.assertEqual([x['state'] for x in observe(text)], ['done'])

    def test_receipt_and_record_grammar_consumes_entire_finite_tail(self):
        for tail in ('남아 있다', '보고서가 5월 3일에 접수되었다',
                     '보고가 수령된 것으로 기록되어 있다',
                     '자료관리반의 보고가 시설운영실에 도착했다'):
            with self.subTest(tail=tail):
                self.assertEqual([x['state'] for x in observe('푸른 표찰 전체 배포를 마쳤다는 ' + tail + '.')], ['done'])

    def test_new_report_routes_reject_hypothesis_plan_unverified_and_denial(self):
        for tail in ('남아 있을 예정이다', '남아 있다는 가정이다', '남아 있는지 확인하지 못했다',
                     '가정한 문서편집반의 완료 보고가 접수되었다',
                     '가정하니문서편집반의 완료 보고가 접수되었다',
                     '문서편집반의 완료 보고가 접수될 예정이다',
                     '문서편집반의 완료 보고가 접수되지 않았다',
                     '문서편집반의 완료 보고가 접수됐다는 주장은 미확인이다',
                     '문서편집반의 보고서가 5월 3일에 접수되었다는 가정이다',
                     '보고가 수령된 것으로 기록되어 있다는 주장은 확인하지 못했다'):
            with self.subTest(tail=tail):
                self.assertFalse(any(x['state'] == 'done' for x in observe('푸른 표찰 전체 배포를 마쳤다는 ' + tail + '.')))

    def test_explicit_past_action_report_and_negative_report_have_same_qualification_gate(self):
        for predicate in ('옮겼다고', '설치했다고', '정비했다고', '끝나지 않았다고'):
            for prefix in ('', '만약 ', '확인되지 않은 보고에 따르면 '):
                for tail, accepted in (('보고했다', True), ('가정했다', False),
                                       ('보고할 예정이다', False), ('보고했다는 주장은 미확인이다', False)):
                    text = prefix + '푸른 표찰을 ' + predicate + ' ' + tail
                    with self.subTest(text=text):
                        expressions = [e for e in state_expressions(text) if e['kind'] == 'done']
                        self.assertTrue(expressions)
                        self.assertEqual(any(asserted_state(e) for e in expressions), accepted and not prefix)

    def test_named_org_does_not_license_another_business_report(self):
        text = '푸른 표찰 배포를 참고한 붉은 장비 점검을 마쳤다는 문서편집반의 완료 보고가 접수되었다.'
        self.assertEqual(observe(text), [])


if __name__ == '__main__':
    unittest.main()
