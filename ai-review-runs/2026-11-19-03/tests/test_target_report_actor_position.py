"""Spec04: a pre-predicate actor cannot use the anonymous report route."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, evidence_parts, state_expressions


QUERY = '푸른 표찰 배포를 완료한 자료'


def observations(text, query=QUERY):
    return target_evidence(query_constraints(query), text)['observations']


def report_assertion(text):
    # Mirror the production state entry: a body heading is separated before
    # state expressions are formed. Scope still receives that original heading.
    _, parts = evidence_parts(text)
    expressions = [item for part in parts for item in state_expressions(part) if item['kind'] == 'done']
    return [asserted_state(item) for item in expressions]


def prefix_routes(actor):
    return {
        'direct': f'{actor}가 푸른 표찰 배포를 마쳤다고 보고했다.',
        'heading': f'푸른 표찰 배포\n{actor}가 마쳤다고 보고했다.',
        'alias': f'푸른 표찰 배포를 소라라고 부른다. {actor}가 소라를 마쳤다고 보고했다.',
        'continuation': f'푸른 표찰 배포는 승인됐지만 {actor}가 마쳤다고 보고했다.',
        'adjacent': f'푸른 표찰 배포는 열 묶음을 다룬다. {actor}가 앞 세 묶음 배포를 마쳤다고 보고했다.',
        'receipt': f'{actor}의 푸른 표찰 배포를 마쳤다는 보고가 접수됐다.',
    }


class PrefixReportActorTests(unittest.TestCase):
    def test_spec04_actor_order_pairs_have_the_same_observed_state(self):
        for actor, expected in (('가정한 담당자', 'uncertain'),
                                ('민서 담당자', 'uncertain'), ('인수 담당자', 'done')):
            for text in (f'{actor}가 푸른 표찰 배포를 마쳤다고 보고했다.',
                         f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.'):
                with self.subTest(actor=actor, text=text):
                    found = observations(text)
                    self.assertEqual(report_assertion(text), [expected == 'done'])
                    self.assertEqual([item['state'] for item in found], [expected])
                    self.assertEqual([item['fit']['status'] for item in found],
                                     ['supported' if expected == 'done' else 'unknown'])

    def test_prefix_subject_and_topic_particles_consume_the_whole_actor(self):
        for actor in ('가정한 담당자', '상상 속 책임자', '존재하지 않는 관리자',
                      '가정하니까담당자', '민서 담당자', '임의직무 팀장'):
            for particle in ('가', '이', '은', '는'):
                for space in ('', ' '):
                    with self.subTest(actor=actor, particle=particle, space=space):
                        text = f'{actor}{space}{particle} 푸른 표찰 배포를 마쳤다고 보고했다.'
                        self.assertEqual(report_assertion(text), [False])
                        self.assertEqual([item['state'] for item in observations(text)], ['uncertain'])

    def test_closed_prefix_actors_keep_the_existing_generic_vocabulary(self):
        for actor in ('담당자', '책임자', '관리자', '작성자', '검수자', '팀장',
                      '인수 담당자', '계측 책임자', '현장 관리자', '접수 작성자',
                      '운영 검수자', '관리 팀장', '기록 담당자', '검수 책임자',
                      '관측실 관리자', '자료실 작성자', '기록실 검수자', '관리실 팀장'):
            for particle in ('가', '이', '은', '는'):
                with self.subTest(actor=actor, particle=particle):
                    text = f'{actor}{particle} 푸른 표찰 배포를 마쳤다고 보고했다.'
                    self.assertEqual(report_assertion(text), [True])
                    self.assertEqual([item['state'] for item in observations(text)], ['done'])

    def test_prefix_ownership_and_receipt_use_the_same_actor_gate(self):
        for actor, accepted in (('가정한 담당자', False), ('민서 담당자', False),
                                ('가정하니담당자', False), ('자료실 책임자', True)):
            for particle in ('의', '가', '은', '는'):
                for tail in ('보고가 있다', '기록이 있었다', '보고가 접수됐다',
                             '보고를 받았다', '담당자의 보고가 접수됐다'):
                    with self.subTest(actor=actor, particle=particle, tail=tail):
                        text = f'{actor}{particle} 푸른 표찰 배포를 마쳤다는 {tail}.'
                        self.assertEqual(report_assertion(text), [accepted])
                        self.assertEqual([item['state'] for item in observations(text)],
                                         ['done' if accepted else 'uncertain'])

    def test_all_prefix_routes_separate_assertion_from_existing_scope_recall(self):
        for actor, accepted in (('가정한 담당자', False), ('민서 담당자', False),
                                ('인수 담당자', True)):
            for route, text in prefix_routes(actor).items():
                with self.subTest(actor=actor, route=route):
                    self.assertEqual(report_assertion(text), [accepted])
                    # The role is not removed from scope input. Existing strict
                    # heading/alias/carry checks still leave these four misses.
                    expected = ['done' if accepted else 'uncertain'] if route in ('direct', 'receipt') else []
                    self.assertEqual([item['state'] for item in observations(text)], expected)

    def test_unparsed_nonleading_or_multiple_role_spans_are_not_anonymous(self):
        for text in ('푸른 표찰 배포를 가정한 담당자가 마쳤다고 보고했다.',
                     '푸른 표찰 배포는 민서 담당자가 마쳤다고 보고했다.',
                     '푸른 표찰 배포는 인수 담당자가 마쳤다고 보고했다.',
                     '현장 담당자가 민서 책임자의 푸른 표찰 배포를 마쳤다는 보고가 있다.'):
            with self.subTest(text=text):
                # Determining the left boundary of a medial actor would require
                # interpreting the preceding event/modifier. Abstain, do not
                # trim arbitrary case-looking words and validate a substring.
                self.assertEqual(report_assertion(text), [False])
                self.assertFalse(any(item['state'] == 'done' for item in observations(text)))

    def test_completed_object_names_are_not_report_actor_modifiers(self):
        for target in ('가정통신문', '가상계좌', '가상 전시실', '민서 담당자 안내판', '담당자 명패'):
            for lead in ('', '현장 담당자가 '):
                with self.subTest(target=target, lead=lead):
                    text = f'{lead}{target} 점검을 마쳤다고 보고했다.'
                    self.assertEqual(report_assertion(text), [True])
                    self.assertEqual([item['state'] for item in observations(text, target + ' 점검 완료 여부')],
                                     ['done'])

    def test_unknown_prefix_report_does_not_donate_a_later_completed_subject(self):
        text = ('민서 담당자가 푸른 표찰 배포를 마쳤다고 보고했다. '
                '앞 세 묶음 배포를 완료했다.')
        found = observations(text)
        self.assertEqual([item['state'] for item in found], ['uncertain'])

    def test_prefix_actor_assertion_is_independent_of_query_fit_and_partial_scope(self):
        text = '인수 담당자가 푸른 표찰 열 묶음 중 앞 세 묶음 배포를 마쳤다고 보고했다.'
        for query in ('푸른 표찰 열 묶음 전체 배포를 완료한 자료',
                      '푸른 표찰 열 묶음 전체 배포 완료 여부',
                      '푸른 표찰 열 묶음 전체 배포가 미완료인 자료'):
            with self.subTest(query=query):
                found = observations(text, query)
                self.assertEqual([item['observed_state'] for item in found], ['done'])
                self.assertEqual(found[0]['claim_scope']['quantity'], 3)
                self.assertEqual(found[0]['claim_scope']['total'], 10)
        whole = observations(text, '푸른 표찰 열 묶음 전체 배포를 완료한 자료')[0]
        self.assertEqual(whole['fit']['status'], 'unknown')
        self.assertEqual(whole['fit']['scope_relation'], 'part_of')


if __name__ == '__main__':
    unittest.main()
