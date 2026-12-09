"""Reported completed events remain observations independent of query fit."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


ROOT = Path(__file__).resolve().parents[1]


def observe(query, text):
    return target_evidence(query_constraints(query), text)['observations']


class ReportAssertionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {t['task_id']: t for t in json.loads(
            (ROOT / 'report-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        cls.docs = {d['doc_id']: d['expected_text'] for d in json.loads(
            (ROOT / 'report-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}

    def test_four_observed_development_reports_are_done(self):
        for task_id, doc_id, quote in (
                ('AD004', 'AC006', '구술녹음 열 묶음 전체의 이관이 끝났다고 인수 담당자가 보고했다'),
                ('AD043', 'AC021', '수위계 두 대의 보정을 완료했다는 계측 담당자의 보고가 있다'),
                ('AD054', 'AC030', '알레르기 표기 열 종 전체의 개정이 끝났다고 현장 담당자가 보고했다'),
                ('AD066', 'AC036', '예약함 아홉 칸 전체의 전환이 끝났다고 접수 담당자가 보고했다')):
            with self.subTest(task_id=task_id):
                found = observe(self.tasks[task_id]['query'], self.docs[doc_id])
                report = next(item for item in found if item['clause'] == quote)
                self.assertEqual(report['observed_state'], 'done')
                self.assertEqual(report['state'], 'done')
                self.assertIn(quote, ' '.join(self.docs[doc_id].split()))

    def test_ad040_ev0093_function_observation_does_not_depend_on_scope_diagnostics(self):
        found = observe(self.tasks['AD040']['query'], self.docs['AC024'])
        report = next(item for item in found if '관측실 담당자가 보고했다' in item['clause'])
        self.assertEqual(report['observed_state'], 'done')
        self.assertEqual(report['claim_scope']['quantity'], None)  # Existing unsupported unit retained.
        self.assertEqual(report['claim_scope']['unit'], None)

    def test_closed_report_actors_and_free_name_boundary(self):
        for actor in ('담당자', '현장 담당자', '민서 담당자', '자료실 책임자'):
            for predicate in ('마쳤다고', '끝났다고', '완료했다고', '마친 것으로'):
                with self.subTest(actor=actor, predicate=predicate):
                    sentence = f'푸른 보관함 이관을 {predicate} {actor}가 보고했다.'
                    # Authorized parser-support reduction, not a source label.
                    expected = 'uncertain' if actor == '민서 담당자' else 'done'
                    self.assertEqual([item['state'] for item in observe('푸른 보관함 이관 완료 여부', sentence)],
                                     [expected])

    def test_passive_receipt_of_completed_event_report(self):
        for tail in ('담당자 보고가 접수됐다', '현장 담당자의 보고가 접수되었다',
                     '보고가 접수됐다', '자료실 책임자의 보고를 받았다',
                     '담당자의 보고가 있다'):
            with self.subTest(tail=tail):
                sentence = f'푸른 보관함 이관을 마쳤다는 {tail}.'
                self.assertEqual([item['state'] for item in observe('푸른 보관함 이관 완료 여부', sentence)],
                                 ['done'])

    def test_reported_state_is_stable_for_filter_inquiry_and_negative_filter(self):
        sentence = '푸른 보관함 열 묶음 전체 이관을 마쳤다고 현장 담당자가 보고했다.'
        for query in ('푸른 보관함 열 묶음 전체 이관을 완료한 자료',
                      '푸른 보관함 열 묶음 전체 이관 완료 여부',
                      '푸른 보관함 열 묶음 전체 이관이 미완료인 자료'):
            with self.subTest(query=query):
                found = observe(query, sentence)
                self.assertEqual([item['observed_state'] for item in found], ['done'])
        self.assertEqual(observe('푸른 보관함 열 묶음 전체 이관이 미완료인 자료', sentence)[0]['fit']['status'],
                         'contradicted')

    def test_partial_report_is_done_without_claiming_whole_requirement(self):
        sentence = '푸른 보관함 열 묶음 중 앞 세 묶음 이관을 마쳤다고 현장 담당자가 보고했다.'
        found = observe('푸른 보관함 열 묶음 전체 이관을 완료한 자료', sentence)
        self.assertEqual([item['state'] for item in found], ['done'])
        self.assertEqual(found[0]['claim_scope']['quantity'], 3)
        self.assertEqual(found[0]['claim_scope']['total'], 10)
        self.assertEqual(found[0]['fit']['status'], 'unknown')
        self.assertEqual(found[0]['fit']['scope_relation'], 'part_of')

    def test_actual_report_and_later_schedule_denial_remain_separate(self):
        sentence = ('푸른 보관함 이관을 마쳤다고 현장 담당자가 보고했다. '
                    '이 보고는 실제 작업 결과이며 예정일 제안이 아니다. '
                    '달빛 표찰 회수는 다음 주 완료할 계획이다.')
        self.assertEqual([item['state'] for item in observe('푸른 보관함 이관 완료 여부', sentence)], ['done'])

    def test_hypothetical_and_assumed_report_tails_are_uncertain(self):
        for tail in ('담당자가 보고했다 치자', '담당자가 보고했다고 가정하자',
                     '담당자가 보고했다 하더라도 사실이 아니다',
                     '담당자가 보고했다, 사실로 확인되지 않았다',
                     '담당자 보고가 접수됐다고 가정한다'):
            with self.subTest(tail=tail):
                found = observe('푸른 보관함 이관 완료 여부', f'푸른 보관함 이관을 마쳤다고 {tail}.')
                self.assertEqual([item['state'] for item in found], ['uncertain'])

    def test_hypothetical_or_unconfirmed_source_before_report_is_not_promoted(self):
        for prefix in ('만약 ', '가정상 ', '확인되지 않은 주장에 따르면 '):
            with self.subTest(prefix=prefix):
                sentence = prefix + '푸른 보관함 이관을 마쳤다고 담당자가 보고했다.'
                expression = state_expressions(sentence)[0]
                self.assertFalse(asserted_state(expression))

    def test_uncertain_actor_description_is_not_a_fact_report(self):
        for actor in ('가상의 담당자', '미확인 담당자', '불확실한 담당자', '추정 담당자'):
            with self.subTest(actor=actor):
                found = observe('푸른 보관함 이관 완료 여부',
                                f'푸른 보관함 이관을 마쳤다고 {actor}가 보고했다.')
                self.assertEqual([item['state'] for item in found], ['uncertain'])

    def test_denied_fact_or_report_is_not_completed_event(self):
        for tail in ('담당자가 보고하지 않았다', '담당자가 보고한 사실은 없다',
                     '담당자가 보고했다는 것은 사실이 아니다', '담당자의 보고가 접수되지 않았다',
                     '담당자 보고가 없었다', '담당자가 사실이 아니라고 보고했다'):
            with self.subTest(tail=tail):
                found = observe('푸른 보관함 이관 완료 여부', f'푸른 보관함 이관을 마쳤다고 {tail}.')
                self.assertEqual([item['state'] for item in found], ['uncertain'])

    def test_planned_report_or_indirect_question_does_not_assert_completion(self):
        for sentence in ('푸른 보관함 이관을 마쳤다고 담당자가 보고할 예정이다.',
                         '푸른 보관함 이관을 마쳤다는 담당자 보고가 접수될 계획이다.',
                         '푸른 보관함 이관을 마쳤는지 담당자가 보고했다.',
                         '푸른 보관함 이관을 마쳤다고 담당자가 보고했는지 확인한다.'):
            with self.subTest(sentence=sentence):
                self.assertEqual([item['state'] for item in observe('푸른 보관함 이관 완료 여부', sentence)],
                                 ['uncertain'])

    def test_reporter_does_not_become_subject_of_following_quantified_fact(self):
        text = ('푸른 보관함 교체는 열 묶음을 완료했다고 현장 담당자가 보고했다. '
                '앞 세 묶음을 교체 완료했다.')
        found = observe('푸른 보관함 교체 완료 여부', text)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['state'], 'done')


if __name__ == '__main__':
    unittest.main()
