"""Ground approval state in the requested work and the explicit grantor."""
import unittest

from approval_operation_diagnostics import FORMAL_PRINT_QUERY, ROOT, development_rows, read
from doc_service.search_intent import query_constraints, scoped_state_fit, target_evidence
from evidence_validation import canonical


PROJECT = '해온 우산수선소 회수대 교체'
CHANGE = PROJECT + '의 배수판 높이 변경'
INSTALL = PROJECT + '의 뒷문 옆 임시 회수대 설치'
PRINT = '산숨 생활사관 구술기록 정리의 유족 확인용 인쇄'
CHANGE_QUERY = CHANGE + '이 승인된 문서를 보여 주세요.'


def observe(query, body):
    requirements = query_constraints(query)
    evidence = target_evidence(requirements, body)
    return scoped_state_fit(requirements, body, evidence), evidence


def evidence_for(evidence, quote, field):
    return [item for item in evidence[field] if canonical(item['clause']) == canonical(quote)]


class DevelopmentApprovalOperationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.docs, cls.catalog = development_rows()

    def test_ar009_different_operation_retains_positive_source_state_without_support(self):
        fit, evidence = observe(self.tasks['AR009']['query'], self.docs['AQ026']['expected_text'])
        quote = self.catalog['EX036']['quote']
        self.assertEqual(fit['status'], 'unknown')
        self.assertFalse(evidence_for(evidence, quote, 'observations'))
        excluded_items = evidence_for(evidence, quote, 'excluded_evidence')
        self.assertEqual(len(excluded_items), 1)
        excluded, = excluded_items
        self.assertEqual(excluded['scope']['reason'], 'different_approval_operation')
        self.assertEqual(excluded['source_approval']['state'], 'approved')
        self.assertEqual(excluded['source_approval']['target_expression'], INSTALL)
        self.assertEqual(excluded['source_approval']['operation_expression'], '뒷문 옆 임시 회수대 설치')

    def test_ar071_recovers_exact_source_fact_without_manufacturing_an_alias(self):
        fit, evidence = observe(self.tasks['AR071']['query'], self.docs['AQ008']['expected_text'])
        quote = self.catalog['EX010']['quote']
        self.assertEqual(fit['status'], 'unknown')
        excluded_items = evidence_for(evidence, quote, 'excluded_evidence')
        self.assertEqual(len(excluded_items), 1)
        excluded, = excluded_items
        fact = excluded['source_approval']
        self.assertEqual(fact['target_expression'], PRINT)
        self.assertEqual(fact['operation_expression'], '유족 확인용 인쇄')
        self.assertEqual(fact['grantor_expression'], '관장')
        self.assertEqual(fact['predicate'], '결재를 내주셨습니다')
        self.assertEqual(fact['state'], 'approved')
        text = ' '.join(self.docs['AQ008']['expected_text'].splitlines())
        span = fact['normalized_source_span']
        self.assertEqual(text[span['start']:span['end']] + span['terminator'], quote)
        self.assertFalse(evidence['observations'])

    def test_ar071_formal_name_control_and_unrelated_approval(self):
        fit, evidence = observe(FORMAL_PRINT_QUERY, self.docs['AQ008']['expected_text'])
        self.assertEqual(fit['status'], 'supported')
        self.assertEqual(len(evidence_for(evidence, self.catalog['EX010']['quote'], 'observations')), 1)
        full_clause = '시설팀에서 회람한 ' + self.catalog['EX011']['quote']
        excluded, = evidence_for(evidence, full_clause, 'excluded_evidence')
        self.assertFalse(excluded['scope']['matched'])

    def test_original_72_public_query_constraints(self):
        before = read(ROOT / 'reports/approval-operation-before.json')['query_constraints']
        self.assertEqual(len(before), 72)
        self.assertEqual({key: query_constraints(t['query']) for key, t in self.tasks.items()}, before)


class ApprovalOperationContrastTests(unittest.TestCase):
    def test_same_operation_settled_approval_and_refusal(self):
        for predicate, expected in (
            ('승인됐습니다', 'supported'),
            ('허가했다', 'supported'),
            ('승인하지 않았다', 'contradicted'),
            ('허가하지 않았다', 'contradicted'),
        ):
            with self.subTest(predicate=predicate):
                fit, _ = observe(CHANGE_QUERY, f'{CHANGE}은 전날 {predicate}.')
                self.assertEqual(fit['status'], expected)

    def test_other_operation_refusal_and_project_only_state_are_unresolved(self):
        for body in (f'{INSTALL}는 승인하지 않았다.', f'{INSTALL}는 허가했다.', f'{PROJECT}는 승인됐다.'):
            with self.subTest(body=body):
                fit, evidence = observe(CHANGE_QUERY, body)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])

    def test_same_work_does_not_prove_a_signature(self):
        query = CHANGE + '이 서명까지 끝나 허가된 문서를 보여 주세요.'
        fit, evidence = observe(query, CHANGE + '은 전날 승인됐습니다.')
        self.assertEqual(fit['status'], 'unknown')
        item, = evidence['observations']
        self.assertEqual(item['observed_state'], 'approved')
        self.assertEqual(item['scope']['reason'], 'same_explicit_approval_operation')
        self.assertEqual(item['fit']['reason'], 'approval_signature_requirement_unverified')

    def test_pending_hypothetical_and_competing_project_stay_unresolved(self):
        for body in (
            f'{CHANGE}은 아직 허가 여부가 정해지지 않았다.',
            f'만일 {CHANGE}이 승인됐다면 기록한다.',
            f'가상으로 {CHANGE}을 승인했다.',
            f'{CHANGE}을 승인했다는 소문이 있다.',
            '푸른 우산수선소 회수대 교체의 배수판 높이 변경은 승인됐다.',
        ):
            with self.subTest(body=body):
                fit, _ = observe(CHANGE_QUERY, body)
                self.assertEqual(fit['status'], 'unknown')

    def test_background_and_nested_possessive_stay_in_their_own_spans(self):
        full = PROJECT + '의 배수판의 볼트 교체'
        query = f'{full}가 승인된 문서를 보여 주세요. {INSTALL}는 이미 읽었어요.'
        for target, expected in ((full, 'supported'), (INSTALL, 'unknown'),
                                 (PROJECT + '의 지붕의 볼트 교체', 'unknown')):
            with self.subTest(target=target):
                fit, _ = observe(query, f'{target}는 전날 승인됐다.')
                self.assertEqual(fit['status'], expected)

    def test_nesting_inside_the_business_name_preserves_the_work_arguments(self):
        business = '솔내 재단의 보행교 난간 교체'
        target = business + '의 볼트 높이 변경'
        fit, evidence = observe(target + '이 승인된 문서를 보여 주세요.', target + '은 승인됐다.')
        self.assertEqual(fit['status'], 'supported')
        observation, = evidence['observations']
        fact = observation['source_approval']
        self.assertEqual(fact['business_expression'], business)
        self.assertEqual(fact['operation_expression'], '볼트 높이 변경')

    def test_grantor_is_governing_subject_and_whole_role(self):
        for prefix, expected in (
            (f'{PRINT}에는 관장이', 'supported'),
            (f'관장이 {PRINT}를', 'supported'),
            (f'{PRINT}에는 팀장이', 'unknown'),
            (f'{PRINT}에는 부관장이', 'unknown'),
            (f'{PRINT}에는 관장에게', 'unknown'),
            (f'{PRINT}에는', 'unknown'),
            (f'{PRINT}에는 관장의 보고에서 팀장이', 'unknown'),
            (f'{PRINT}에는 관장과 팀장이', 'unknown'),
        ):
            with self.subTest(prefix=prefix):
                fit, _ = observe(FORMAL_PRINT_QUERY, f'{prefix} 결재를 내주셨습니다.')
                self.assertEqual(fit['status'], expected)

    def test_print_operation_preserves_whole_words_and_possessive_owner(self):
        for target in (PRINT.replace('유족 확인용', '유족 확인용지'),
                       PRINT.replace('인쇄', '인쇄물'),
                       PRINT.replace('산숨', '산숨별'),
                       PRINT.replace('유족 확인용 인쇄', '외부 반출')):
            with self.subTest(target=target):
                fit, _ = observe(FORMAL_PRINT_QUERY, f'{target}에는 관장이 결재를 내주셨습니다.')
                self.assertEqual(fit['status'], 'unknown')


class ApprovalOperationQualityTests(unittest.TestCase):
    work = '잔빛 인쇄소 공정 정비의 제본판 고정핀 교체'
    query = work + '가 승인된 문서를 보여 주세요.'
    affirmative = work + '는 승인됐다'
    recipient = '달빛 독서 교실'
    place = '지하 자료실'
    use = recipient + '의 ' + place + ' 사용'
    object_grant = '운영협의회에서 ' + use + '을 7월 8일에 허가했다.'
    dated_grant = recipient + '에는 7월 8일자로 ' + place + ' 사용 허가를 내줬습니다.'

    def test_question_occurrences_assert_neither_polarity(self):
        for clause in (self.affirmative, self.work + '는 승인하지 않았다'):
            for terminator in ('?', ' !?', '\n？'):
                with self.subTest(clause=clause, terminator=terminator):
                    fit, evidence = observe(self.query, clause + terminator)
                    self.assertEqual(fit['status'], 'unknown')
                    self.assertFalse(evidence['observations'])
                    self.assertFalse(any('source_approval' in item for item in evidence['excluded_evidence']))

    def test_identical_question_does_not_replace_first_real_declaration(self):
        for question_first in (True, False):
            for terminator in ('.', '!'):
                question, declaration = self.affirmative + '?', self.affirmative + terminator
                repeated = (question, declaration) if question_first else (declaration, question)
                body = ' '.join((*repeated, declaration))
                with self.subTest(question_first=question_first, terminator=terminator):
                    fit, evidence = observe(self.query, body)
                    self.assertEqual(fit['status'], 'supported')
                    self.assertEqual(len(evidence['observations']), 1)
                    item = evidence['observations'][0]
                    self.assertEqual(item['clause'], self.affirmative)
                    self.assertIn('normalized_source_span', item['source_approval'])
                    span = item['source_approval']['normalized_source_span']
                    self.assertEqual(span['start'], body.index(declaration))
                    self.assertEqual(body[span['start']:span['end']] + span['terminator'], declaration)

    def test_question_and_refusal_retain_only_the_actual_negative_decision(self):
        refusal = self.work + '는 허가하지 않았다.'
        body = self.affirmative + '? ' + refusal
        fit, evidence = observe(self.query, body)
        self.assertEqual(fit['status'], 'contradicted')
        self.assertEqual([item['observed_state'] for item in evidence['observations']], ['not_approved'])
        self.assertEqual(evidence['observations'][0]['clause'], refusal[:-1])

    def test_preexisting_recipient_place_permission_forms_preserve_support(self):
        for suffix in ('을 허가받은 문서를 보여 주세요.', '을 승인한 자료를 보내 주세요.',
                       '은 허가된 자료를 보여 주세요.'):
            for body in (self.object_grant, self.dated_grant):
                with self.subTest(suffix=suffix, body=body):
                    fit, evidence = observe(self.use + suffix, body)
                    self.assertEqual(fit['status'], 'supported')
                    self.assertEqual(len(evidence['observations']), 1)
                    fact = evidence['observations'][0]['source_approval']
                    self.assertEqual(fact['recipient_expression'], self.recipient)
                    self.assertEqual(fact['target_expression'], self.place + ' 사용')

    def test_recipient_binding_keeps_place_identity_and_competing_name_guards(self):
        query = self.use + '을 허가받은 문서를 보여 주세요.'
        short_query = query.removeprefix('달빛 ')
        fit, _ = observe(short_query, self.dated_grant)
        self.assertEqual(fit['status'], 'supported')
        for body in (self.dated_grant.replace(self.place, '옥상 자료실'),
                     self.dated_grant.replace(self.recipient, '은빛 독서 교실')):
            with self.subTest(body=body):
                fit, evidence = observe(query, body)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])
        competing = self.dated_grant + ' 은빛 독서 교실은 옥상 자료실을 신청했다.'
        fit, evidence = observe(short_query, competing)
        self.assertEqual(fit['status'], 'unknown')
        self.assertFalse(evidence['observations'])
        fit, _ = observe(query, competing)
        self.assertEqual(fit['status'], 'supported')

    def test_recipient_permission_cannot_by_itself_verify_grantor_or_signature(self):
        for suffix in ('에 관장 결재를 받은 건을 보여 주세요.',
                       '이 서명까지 끝나 허가된 문서를 보여 주세요.'):
            for body in (self.object_grant, self.dated_grant):
                with self.subTest(suffix=suffix, body=body):
                    fit, _ = observe(self.use + suffix, body)
                    self.assertEqual(fit['status'], 'unknown')
