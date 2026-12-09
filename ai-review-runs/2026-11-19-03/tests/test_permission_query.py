"""Regression tests for permission query intent without expanding body grammar."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import query_constraints, target_evidence


ROOT = Path(__file__).resolve().parents[1]
TASKS = {task['task_id']: task for task in json.loads(
    (ROOT / 'permission-query-dev/bundle/tasks.json').read_text(encoding='utf-8'))}
FOCUS = {row['task_id']: row for row in json.loads(
    (ROOT / 'permission-query-dev/annotations/task-focus.json').read_text(encoding='utf-8'))['rows']}


class PromotedPermissionQueryTests(unittest.TestCase):
    def test_all_prior_approval_questions_preserve_attribute_mode_and_requirement(self):
        approval_rows = [row for row in TASKS.values() if row['question_form'].startswith('approval_')]
        self.assertEqual(len(approval_rows), 25)
        for row in approval_rows:
            with self.subTest(task_id=row['task_id']):
                req = query_constraints(row['query'])
                self.assertEqual(req['state_kind'], 'approved')
                self.assertEqual(req['question_mode'], row['question_form'].split('_')[1])
                self.assertEqual(req['state_requirement'], row['requested_state'])

    def test_prior_background_questions_select_the_independently_requested_text(self):
        for task_id in ('AL012', 'AL029', 'AL035', 'AL043', 'AL055', 'AL066'):
            with self.subTest(task_id=task_id):
                req = query_constraints(TASKS[task_id]['query'])
                self.assertEqual(req['focus_text'], FOCUS[task_id]['focus_quote'])
                self.assertEqual(req['background_texts'], FOCUS[task_id]['background_quotes'])

    def test_main_businesses_keep_the_words_used_in_question(self):
        expected = {
            'AL003': (['파종', '조사'], None), 'AL004': (['야간', '열람'], 'inspection'),
            'AL007': (['파종', '조사'], None), 'AL012': (['야간', '열람'], 'inspection'),
            'AL021': (['승인대장'], 'repair'), 'AL028': (['조명', '전환', '훈련'], None),
            'AL029': (['운영', '매뉴얼', '개편'], None),
            'AL035': (['반출대장'], 'repair'), 'AL043': (['저온함'], 'repair'),
            'AL047': (['시범', '파종', '조사'], None), 'AL050': (['저온함'], 'repair'),
            'AL054': (['반출대장'], 'repair'), 'AL066': (['시범', '파종', '조사'], None),
            'AL069': (['조명전환연습'], None),
        }
        for task_id, (target, action) in expected.items():
            with self.subTest(task_id=task_id):
                req = query_constraints(TASKS[task_id]['query'])
                self.assertEqual(req['target_terms'], target)
                self.assertEqual(req['action'], action)


class PermissionQueryBoundaryTests(unittest.TestCase):
    def test_names_containing_state_words_do_not_request_approval(self):
        for name in ('허가증', '결재함', '결재 한도표', '취소목록', '허가 취소 목록', '허가 신청서'):
            with self.subTest(name=name):
                req = query_constraints(f'보라 {name} 정비를 마친 기록을 찾아줘.')
                self.assertEqual(req['state_kind'], 'done')
                self.assertEqual(req['state_requirement'], 'done')
        req = query_constraints('보라 허가증 보관함 정비 자료를 찾아줘.')
        self.assertIsNone(req['state_kind'])

    def test_completed_payment_keeps_its_status_and_document_role(self):
        req = query_constraints('보라 결재함 수리의 결제가 완료됐는지 적힌 정산 자료를 찾아줘.')
        self.assertEqual(req['state_kind'], 'done')
        self.assertEqual(req['question_mode'], 'inquiry')
        self.assertEqual(req['document_role_requirement'], 'payment')
        self.assertIsNone(query_constraints('보라 자료 결제 기록을 보여줘.')['state_kind'])
        prior = query_constraints(TASKS['AL072']['query'])
        self.assertIsNone(prior['state_kind'])
        self.assertEqual(prior['document_role_requirement'], 'payment')

    def test_named_targets_keep_neutral_prefixes_and_document_like_words_separate(self):
        for prefix in ('이미 ', '현재 ', '이번 ', '5월 3일자로 실시를 최종 '):
            with self.subTest(prefix=prefix):
                req = query_constraints(prefix + '결재한 보라 시행 자료만족도 이관 기록을 찾아줘.')
                self.assertEqual(req['state_requirement'], 'approved')
                self.assertEqual(req['target_terms'], ['보라', '시행', '자료만족도', '이관'])
        req = query_constraints('보라 결재함 이관이 허가되었는지 알려줘.')
        self.assertEqual(req['target_terms'], ['보라', '결재함', '이관'])

    def test_negative_permission_filter_and_reason_have_distinct_requirements(self):
        for predicate in ('허가가 나지 않은', '허락하지 않은', '불허한', '결재를 받지 못한',
                          '허가된 적이 없는', '허가가 안 난',
                          '처음 승인해 주지 않은'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'보라 이관을 {predicate} 까닭을 알려줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'inquiry', None))
                self.assertEqual(req['target_terms'], ['보라', '이관'])
        for predicate in ('허가가 나지 않은', '허락하지 않은', '불허한', '결재를 받지 못한',
                          '허가된 적이 없는', '허가가 안 난'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'{predicate} 보라 이관 기록을 찾아줘.')
                self.assertEqual(req['state_requirement'], 'not_approved')
                self.assertEqual(req['target_terms'], ['보라', '이관'])

    def test_cancellation_only_requires_negative_approval_when_settled(self):
        for predicate in ('허가 취소를 최종 확정한', '승인 취소를 확정한',
                          '허가를 5월 13일자로 철회한', '허가가 취소된'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'보라 보존함 이관의 {predicate} 결정문을 찾아줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'filter', 'not_approved'))
                self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_cancellation_inquiry_and_unsettled_statements_are_not_positive_filters(self):
        for predicate in ('허가 취소가 확정됐는지', '허가가 취소됐다는 말이 사실인지',
                          '허가 취소 여부'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'보라 이관의 {predicate} 알려줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'inquiry', None))
        for predicate in ('허가 취소를 확정하지 않은', '허가 취소를 확정했다고 가정한',
                          '허가 취소를 최종 확정한다면', '허가 취소를 확정했다는 말만 있는',
                          '허가 취소가 아직 확정되지 않은', '허가 취소를 확정한 것은 아닌',
                          '허가 취소가 확정될 예정인'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'보라 이관의 {predicate} 기록을 찾아줘.')
                self.assertIsNone(req['state_requirement'])

    def test_independent_state_requests_keep_question_ambiguous(self):
        for separator in (', ', ' 그리고 ', '. '):
            with self.subTest(separator=separator):
                req = query_constraints('보라 이관이 허가됐는지 알려줘' + separator
                                        + '남색 표찰을 배포한 뒤 검수를 완료했는지 알려줘.')
                self.assertTrue(req.get('focus_ambiguous'))
                self.assertEqual(req['target_terms'], [])
                self.assertIsNone(req['state_requirement'])

    def test_cancellation_record_context_preserves_the_positive_request(self):
        for reference in ('참고해', '참고해서'):
            with self.subTest(reference=reference):
                background = '허가 취소 기록을 ' + reference
                req = query_constraints(background + ' 작업 허가가 난 보라 작업대장 이관 자료를 보여줘.')
                self.assertEqual(req['background_texts'], [background])
                self.assertEqual(req['state_requirement'], 'approved')
                self.assertEqual(req['target_terms'], ['보라', '작업대장', '이관'])

    def test_document_kind_detail_does_not_change_a_permission_filter(self):
        req = query_constraints('허가된 보라 보존함 이관 자료 중 지연 이유가 적힌 회의록을 찾아줘.')
        self.assertEqual(req['question_mode'], 'filter')
        self.assertEqual(req['state_requirement'], 'approved')
        self.assertEqual(req['document_role_requirement'], 'meeting')
        self.assertEqual(req['target_terms'], ['보라', '보존함', '이관'])

    def test_query_aliases_do_not_extend_or_rewrite_source_assertions(self):
        text = '보라 보존함 이관은 승인을 받지 못했다. 보라 보존함 이관은 허락을 못 받았다.'
        for query, fit in (
            ('허가를 얻은 보라 보존함 이관 기록을 찾아줘.', 'contradicted'),
            ('허가를 얻지 못한 보라 보존함 이관 기록을 찾아줘.', 'supported'),
            ('보라 보존함 이관의 허가 여부를 알려줘.', 'unknown'),
        ):
            with self.subTest(query=query):
                found = target_evidence(query_constraints(query), text)['observations']
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0]['clause'], '보라 보존함 이관은 승인을 받지 못했다')
                self.assertEqual(found[0]['observed_state'], 'not_approved')
                self.assertEqual(found[0]['fit']['status'], fit)


class ReviewedPermissionQueryTests(unittest.TestCase):
    def test_permission_question_endings_require_no_state(self):
        for ending in ('났나요?', '났는지 알려줘.', '안 났나요?', '나지 않았나요?',
                       '났습니까?', '났는가?'):
            with self.subTest(ending=ending):
                req = query_constraints('구리 배관 이관 허가가 ' + ending)
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'inquiry', None))
                self.assertEqual(req['target_terms'], ['구리', '배관', '이관'])

    def test_locally_settled_cancellation_is_negative_approval(self):
        for predicate in ('허가 취소를 확정한', '허가 취소를 공식 확정한',
                          '허가 취소를 공식적으로 최종 확정한', '허가를 취소한'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'구리 배관 이관의 {predicate} 기록을 찾아줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'filter', 'not_approved'))
                self.assertEqual(req['target_terms'], ['구리', '배관', '이관'])

    def test_cancellation_qualification_remains_an_unsettled_state(self):
        for predicate in ('허가를 취소한 적이 없는', '허가 취소를 확정한 것으로 추정한',
                          '허가 취소가 잠정 확정된', '허가 취소가 잠정적으로 확정된',
                          '허가 취소가 최종적으로 확정되지 않은', '허가 취소가 아직 확정되지 않은',
                          '허가 취소를 확정한 것으로 확인되지 않은'):
            with self.subTest(predicate=predicate):
                req = query_constraints(f'회색 우편함 이관의 {predicate} 기록을 찾아줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'none', None))
                self.assertEqual(req['target_terms'], ['회색', '우편함', '이관'])

    def test_unverified_document_detail_does_not_change_a_settled_cancellation(self):
        for detail in ('기록 중 미확인 공개 날짜를 보여줘.',
                       '기록 중 접수일이 언제인지 알려줘.',
                       '결정문에서 수령 날짜가 언제인지 알려줘.'):
            with self.subTest(detail=detail):
                req = query_constraints('보라 이관의 허가 취소를 확정한 ' + detail)
                self.assertEqual(req['state_requirement'], 'not_approved')
                self.assertEqual(req['target_terms'], ['보라', '이관'])

    def test_event_qualifiers_are_read_through_to_the_document_boundary(self):
        predicates = ('허가 취소가 확정된 상황을 가정한',
                      '허가 취소가 확정된 경우를 가정한',
                      '허가 취소를 확정한 사실이 없는',
                      '허가 취소를 확정한 것으로 알려졌다는 소문이 적힌',
                      '허가 취소를 확정한 것으로 간주한',
                      '허가 취소를 확정한 기록이 없는')
        for prefix in ('구리 배관 이관의 ', ''):
            for predicate in predicates:
                with self.subTest(prefix=prefix, predicate=predicate):
                    req = query_constraints(prefix + predicate + ' 자료를 찾아줘.')
                    self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                     ('approved', 'none', None))
                    self.assertEqual(req['target_terms'], ['구리', '배관', '이관'] if prefix else [])

    def test_explicit_documentation_differs_from_asking_whether_a_record_exists(self):
        for ending, mode, state in (
            ('기록을 찾아줘.', 'filter', 'not_approved'),
            ('것으로 확인된 기록을 찾아줘.', 'filter', 'not_approved'),
            ('기록이 있는지 알려줘.', 'inquiry', None),
        ):
            with self.subTest(ending=ending):
                req = query_constraints('구리 배관 이관의 허가 취소를 확정한 ' + ending)
                self.assertEqual((req['question_mode'], req['state_requirement']), (mode, state))
                self.assertEqual(req['target_terms'], ['구리', '배관', '이관'])

    def test_confirmed_revocation_can_modify_a_following_named_business(self):
        req = query_constraints('현재 허가가 취소된 구리 배관 이관 기록을 찾아줘.')
        self.assertEqual(req['state_requirement'], 'not_approved')
        self.assertEqual(req['target_terms'], ['구리', '배관', '이관'])

    def test_named_business_words_are_outside_the_revocation_question_ending(self):
        for query in ('인지 표찰 이관의 허가 취소를 공식 확정한 결정문을 찾아줘.',
                      '허가가 취소된 인지 표찰 이관 기록을 찾아줘.'):
            with self.subTest(query=query):
                req = query_constraints(query)
                self.assertEqual(req['state_requirement'], 'not_approved')
                self.assertEqual(req['target_terms'], ['인지', '표찰', '이관'])

    def test_independent_background_does_not_make_revocation_uncertain(self):
        background = '이전 배관 검수는 미확인 상태야.'
        focus = '구리 배관 이관의 허가 취소를 공식 확정한 결정문을 찾아줘.'
        req = query_constraints(background + ' ' + focus)
        self.assertEqual(req['background_texts'], [background])
        self.assertEqual(req['focus_text'], focus)
        self.assertEqual(req['state_requirement'], 'not_approved')
        self.assertEqual(req['target_terms'], ['구리', '배관', '이관'])

    def test_dangling_event_complements_are_not_guessed_as_following_businesses(self):
        for fragment in ('것 같은 기록', '듯 보이는 기록', '듯한 기록', '확인용 별첨 자료',
                         '것 같은 무선 장비 이관 자료', '듯 보이는 서버 정비 작업 자료'):
            with self.subTest(fragment=fragment):
                req = query_constraints('허가가 취소된 ' + fragment + '를 찾아줘.')
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'none', None))
                self.assertEqual(req['target_terms'], [])
        neutral = query_constraints('별도로 허가가 취소된 것 같은 기록을 찾아줘.')
        self.assertIsNone(neutral['state_requirement'])
        self.assertEqual(neutral['target_terms'], [])

    def test_explicit_work_head_can_bind_a_following_business_without_a_case_marker(self):
        for query, target, action in (
            ('현재 허가가 취소된 무선 장비 이관 자료를 찾아줘.', ['무선', '장비', '이관'], None),
            ('허가가 취소된 북쪽 연구실 서버 정비 작업 자료를 찾아줘.', ['북쪽', '연구실', '서버'], 'repair'),
            ('허가가 취소된 해안 표본 보존 프로젝트 자료를 찾아줘.', ['해안', '표본', '보존', '프로젝트'], None),
        ):
            with self.subTest(query=query):
                req = query_constraints(query)
                self.assertEqual(req['state_requirement'], 'not_approved')
                self.assertEqual(req['target_terms'], target)
                self.assertEqual(req['action'], action)

    def test_named_subject_and_independent_document_detail_remain_separate(self):
        uncertain = query_constraints('무선 장비 이관의 허가가 취소된 것 같은 기록을 찾아줘.')
        self.assertIsNone(uncertain['state_requirement'])
        self.assertEqual(uncertain['target_terms'], ['무선', '장비', '이관'])
        confirmed = query_constraints(
            '무선 장비 이관의 허가 철회를 공식적으로 최종 확정한 결정문에서 발송일이 언제인지 알려줘.')
        self.assertEqual(confirmed['state_requirement'], 'not_approved')
        self.assertEqual(confirmed['target_terms'], ['무선', '장비', '이관'])


class ReviewedGrantQueryTests(unittest.TestCase):
    def test_absence_of_receipt_requires_negative_approval_across_particle_choices(self):
        for receipt in ('허가를 받은', '허가를받은', '허가 받은', '허가받은',
                        '결재를 받은', '허락을 받은', '허용을 받은'):
            with self.subTest(receipt=receipt):
                for query in (f'북문 설비 교체의 {receipt} 적이 없는 기록을 찾아줘.',
                              f'{receipt} 적이 없는 북문 설비 교체 기록을 찾아줘.'):
                    with self.subTest(query=query):
                        req = query_constraints(query)
                        self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                         ('approved', 'filter', 'not_approved'))
                        self.assertEqual(req['target_terms'], ['북문', '설비'])
                        self.assertEqual(req['action'], 'repair')

    def test_adjacent_event_inquiry_and_reason_do_not_add_a_requirement(self):
        for predicate in ('허가를 받은 건가요?', '결재를 받은 것인지 확인해줘.', '허용을 받은 건가요?',
                          '허락을 받은 적이 있는지 확인해줘.', '허가를 받은 적이 없나요?',
                          '허가를 받은 적이 있나요?', '허가를 받은 상태였나요?',
                          '허가를 받은 적이 없는 이유를 알려줘.', '승인을 받은 건가요?', '허가를 받았나요?'):
            with self.subTest(predicate=predicate):
                req = query_constraints('북문 설비 교체는 ' + predicate)
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'inquiry', None))
                self.assertEqual(req['target_terms'], ['북문', '설비'])

    def test_unsettled_grant_complements_do_not_create_state_or_target(self):
        for fragment in ('것 같은', '것처럼 보이는', '듯 보이는', '거라고 추정한',
                         '사실을 가정한', '것으로 전해진', '상황을 추정한', '기록이 없는'):
            for prefix in ('북문 설비 교체의 ', ''):
                with self.subTest(fragment=fragment, prefix=prefix):
                    req = query_constraints(prefix + '허가를 받은 ' + fragment + ' 자료를 찾아줘.')
                    self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                     ('approved', 'none', None))
                    self.assertEqual(req['target_terms'], ['북문', '설비'] if prefix else [])

    def test_authorization_is_positive_and_separate_from_document_details(self):
        for query, target in (
            ('북문 설비 교체의 허가를 받은 기록을 찾아줘.', ['북문', '설비']),
            ('북문 설비 교체의 허가를 받은 것으로 확인된 기록을 찾아줘.', ['북문', '설비']),
            ('북문 설비 교체의 허가를 받은 적이 있는 기록을 찾아줘.', ['북문', '설비']),
            ('허용을 받은 청색 배관 이관 기록 중 미확인 접수일이 언제인지 알려줘.', ['청색', '배관', '이관']),
            ('결재를 받은 인지 측정함 이관 기록 중 지연 이유가 무엇인지 알려줘.', ['인지', '측정함', '이관']),
        ):
            with self.subTest(query=query):
                req = query_constraints(query)
                self.assertEqual((req['state_kind'], req['question_mode'], req['state_requirement']),
                                 ('approved', 'filter', 'approved'))
                self.assertEqual(req['target_terms'], target)
