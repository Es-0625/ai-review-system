"""Separate approval-operation binding from signed completion assertions."""
import unittest

from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence
from evidence_validation import canonical
from receipt_operation_diagnostics import ROOT, development_rows, read


def observe(query, source):
    requirements = query_constraints(query)
    evidence = target_evidence(requirements, source)
    return scoped_state_fit(requirements, source, evidence), evidence


def matching(evidence, field, quote):
    return [item for item in evidence[field] if canonical(item['clause']) == canonical(quote)]


class DevelopmentReceiptOperationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.docs, cls.catalog = development_rows()

    def test_at048_excludes_other_operation_and_retains_positive_source_fact(self):
        query = self.tasks['AT048']['query']
        source = self.docs['AS026']['expected_text']
        quote = self.catalog['EY040']['quote']
        fit, evidence = observe(query, source)
        self.assertEqual(fit['status'], 'unknown')
        self.assertFalse(matching(evidence, 'observations', quote))
        [item] = matching(evidence, 'excluded_evidence', quote)
        self.assertEqual(item['scope']['reason'], 'different_approval_operation')
        self.assertEqual(item['scope']['requested_operation_expression'], '냉수 배관 연결')
        fact = item['source_approval']
        self.assertEqual(fact['business_expression'], '솔결 시음대 교체')
        self.assertEqual(fact['operation_expression'], '온수 배관 연결')
        self.assertEqual(fact['state'], 'approved')
        self.assertEqual(fact['grantor_expression'], '운영책임자')
        span = fact['normalized_source_span']
        flat = ' '.join(line.strip() for line in normalize(source).splitlines() if line.strip())
        self.assertEqual(flat[span['start']:span['end']] + span['terminator'], quote)

    def test_at007_keeps_same_operation_support_without_other_operation_fallback(self):
        query = self.tasks['AT007']['query']
        source = self.docs['AS026']['expected_text']
        quote = self.catalog['EY040']['quote']
        fit, evidence = observe(query, source)
        self.assertEqual(fit['status'], 'supported')
        [item] = matching(evidence, 'observations', quote)
        self.assertEqual(item['observed_state'], 'approved')
        self.assertEqual(item['scope']['reason'], 'same_explicit_approval_operation')
        opposite_source = source.replace('온수 배관', '냉수 배관')
        fit, evidence = observe(query, opposite_source)
        self.assertEqual(fit['status'], 'unknown')
        self.assertFalse(evidence['observations'])

    def test_at042_signed_whole_completion_has_actual_source_and_scope(self):
        query = self.tasks['AT042']['query']
        source = self.docs['AS022']['expected_text']
        quote = self.catalog['EY035']['quote']
        fit, evidence = observe(query, source)
        [item] = matching(evidence, 'observations', quote)
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['fit']['scope_relation'], 'same')
        self.assertEqual(item['claim_scope'], self.catalog['EY035']['claim_scope'])
        self.assertEqual(fit['status'], 'supported')
        self.assertEqual(item['source_completion']['signer_expression'], '두아린')
        span = item['source_completion']['normalized_source_span']
        flat = ' '.join(line.strip() for line in normalize(source).splitlines() if line.strip())
        self.assertEqual(flat[span['start']:span['end']] + span['terminator'], quote)

    def test_at042_hearsay_prefix_does_not_assert_a_signed_completion(self):
        query = self.tasks['AT042']['query']
        quote = self.catalog['EY035']['quote']
        for prefix in ('소문에 의하면', '확인되지 않은 전언에 의하면', '풍문에 따르면', '전언으로는'):
            with self.subTest(prefix=prefix):
                fit, evidence = observe(query, f'{prefix} {quote}')
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(any('source_completion' in item for field in ('observations', 'excluded_evidence')
                                     for item in evidence[field]))

    def test_at042_comma_does_not_hide_hearsay_or_hypothetical_prefix(self):
        query = self.tasks['AT042']['query']
        quote = self.catalog['EY035']['quote']
        for prefix in ('소문에 의하면', '확인되지 않은 전언에 의하면', '만약'):
            for separator in (', ', ',', ' , ', '， ', '，'):
                with self.subTest(prefix=prefix, separator=separator):
                    fit, evidence = observe(query, prefix + separator + quote)
                    self.assertEqual(fit['status'], 'unknown')
                    self.assertFalse(any('source_completion' in item for field in ('observations', 'excluded_evidence')
                                         for item in evidence[field]))

    def test_at042_actual_signed_record_with_date_comma_retains_exact_span(self):
        query = self.tasks['AT042']['query']
        quote = self.catalog['EY035']['quote']
        for separator in (', ', '， '):
            with self.subTest(separator=separator):
                source = quote.replace('8월 21일 ', '8월 21일' + separator)
                fit, evidence = observe(query, source)
                self.assertEqual(fit['status'], 'supported')
                self.assertEqual(len(evidence['observations']), 1, evidence)
                [item] = evidence['observations']
                self.assertEqual(item['observed_state'], 'done')
                self.assertEqual(item['claim_scope'], self.catalog['EY035']['claim_scope'])
                self.assertEqual(item['source_completion']['signer_expression'], '두아린')
                flat = normalize(source)
                self.assertEqual(item['source_completion']['normalized_source_span'],
                                 {'start': 0, 'end': len(flat) - 1, 'terminator': '.'})

    def test_at031_keeps_the_uncertain_observation_for_the_same_dated_record_entry(self):
        query = self.tasks['AT031']['query']
        source = self.docs['AS023']['expected_text']
        quote = self.catalog['EY037']['quote']
        fit, evidence = observe(query, source)
        self.assertEqual(fit['status'], 'unknown')
        items = matching(evidence, 'observations', quote)
        self.assertEqual(len(items), 1, evidence)
        self.assertEqual(items[0]['observed_state'], 'uncertain')
        self.assertEqual(items[0]['fit']['status'], 'unknown')
        self.assertEqual(items[0]['scope']['reason'], 'same_explicit_approval_operation')

    def test_at031_different_operation_date_record_or_business_cannot_use_the_observation(self):
        query = self.tasks['AT031']['query']
        quote = self.catalog['EY037']['quote']
        for original, replacement, reason in (
            ('전자 이력 열람', '종이 이력 열람', 'different_approval_operation'),
            ('전자 이력 열람', '전자 이력 복사', 'different_approval_operation'),
            ('8월 20일', '8월 21일', 'different_or_unresolved_approval_record_date'),
            ('장부의', '대장의', 'different_or_unresolved_approval_record'),
            ('안개등', '물안개등', 'different_or_unresolved_approval_business'),
        ):
            with self.subTest(replacement=replacement):
                source = quote.replace(original, replacement)
                fit, evidence = observe(query, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])
                items = matching(evidence, 'excluded_evidence', source)
                self.assertEqual(len(items), 1, evidence)
                self.assertEqual(items[0]['scope']['reason'], reason)

    def test_all_72_public_query_constraints_match_pristine_diagnostic(self):
        before = read(ROOT / 'diagnostic-before-2026-11-18-06.json')['query_constraints']
        self.assertEqual(len(before), 72)
        self.assertEqual({key: query_constraints(row['query']) for key, row in self.tasks.items()}, before)


class ApprovalOperationInquiryTests(unittest.TestCase):
    business = '도담 도서실 서가 정비'
    operation = '열람실 바닥 조명 설치'
    background = '옆 사무실의 납품서를 읽다가 메모를 봤어요. '
    query = f'{business} 때 {operation}를 불허한 이유가 뭐였죠?'
    source = f'관리자가 {business}의 {operation}를 승인했다.'

    def test_same_operation_observed_without_deciding_inquiry(self):
        for connector in (' 때 ', '의 ', '에서 ', ' '):
            with self.subTest(connector=connector):
                query = self.background + self.query.replace(' 때 ', connector)
                fit, evidence = observe(query, self.source)
                self.assertEqual(fit['status'], 'unknown')
                [item] = matching(evidence, 'observations', self.source)
                self.assertEqual(item['observed_state'], 'approved')
                self.assertEqual(item['scope']['reason'], 'same_explicit_approval_operation')
                self.assertEqual(item['fit']['status'], 'unknown')

    def test_different_object_action_and_business_are_separate(self):
        for source, reason in (
            (self.source.replace('바닥 조명', '천장 조명'), 'different_approval_operation'),
            (self.source.replace('설치를', '제작을'), 'different_approval_operation'),
            (self.source.replace('도담 도서실', '솔담 도서실'), 'different_or_unresolved_approval_business'),
            (self.source.replace('열람실 바닥', '별도 열람실 바닥'), 'different_approval_operation'),
        ):
            with self.subTest(source=source):
                fit, evidence = observe(self.background + self.query, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])
                [item] = matching(evidence, 'excluded_evidence', source)
                self.assertEqual(item['scope']['reason'], reason)
                self.assertEqual(item['source_approval']['state'], 'approved')

    def test_contextual_business_boundary_preserves_possessive_inside_the_operation(self):
        operation = '열람실의 바닥 조명 설치'
        source = self.source.replace(self.operation, operation)
        for connector in (' 때 ', '에서 '):
            with self.subTest(connector=connector):
                query = self.query.replace(' 때 ', connector).replace(self.operation, operation)
                fit, evidence = observe(query, source)
                self.assertEqual(fit['status'], 'unknown')
                items = matching(evidence, 'observations', source)
                self.assertEqual(len(items), 1, evidence)
                self.assertEqual(items[0]['source_approval']['operation_expression'], operation)

    def test_same_operation_refusal_retains_source_polarity(self):
        source = self.source.replace('승인했다', '불허했다')
        fit, evidence = observe(self.background + self.query, source)
        self.assertEqual(fit['status'], 'unknown')
        items = matching(evidence, 'observations', source)
        self.assertEqual(len(items), 1, evidence)
        item = items[0]
        self.assertEqual(item['observed_state'], 'not_approved')
        self.assertEqual(item['source_approval']['state'], 'not_approved')


class SignedCompletionReceiptTests(unittest.TestCase):
    work = '수온 기록실 자료 정리'
    prefix = f'{work} 장부 세 묶음 전량을'
    clause = f'{prefix} 옮겼다고 이하늘이 인수증에 서명했다'
    query = f'{work}에서 장부 세 묶음 전량을 옮겼다고 서명한 인수증을 보여줘.'

    def test_first_actual_declaration_is_used_once_and_has_its_own_span(self):
        for terminator in ('?', ' !?', '？'):
            with self.subTest(terminator=terminator):
                question = self.clause + terminator
                fit, evidence = observe(self.query, question)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(any(item.get('observed_state') == 'done' for item in evidence['observations']))
                source = question + ' ' + self.clause + '! ' + self.clause + '.'
                fit, evidence = observe(self.query, source)
                self.assertEqual(fit['status'], 'supported')
                [item] = evidence['observations']
                self.assertEqual(item['source_completion']['normalized_source_span'],
                                 {'start': len(question) + 1, 'end': len(question) + len(self.clause) + 1,
                                  'terminator': '!'})

    def test_signed_negative_is_opposing_completion_evidence(self):
        source = self.clause.replace('옮겼다고', '옮기지 않았다고') + '.'
        fit, evidence = observe(self.query, source)
        self.assertEqual(fit['status'], 'contradicted')
        [item] = evidence['observations']
        self.assertEqual(item['observed_state'], 'not_done')
        self.assertEqual(item['fit']['scope_relation'], 'same')

    def test_same_business_count_and_signature_do_not_bind_another_action(self):
        for action in ('정비했다고', '완료했다고'):
            with self.subTest(action=action):
                source = self.clause.replace('옮겼다고', action) + '.'
                fit, evidence = observe(self.query, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])
                items = matching(evidence, 'excluded_evidence', source)
                self.assertEqual(len(items), 1, evidence)
                self.assertEqual(items[0]['scope']['reason'], 'different_or_unresolved_signed_completion_operation')

    def test_absent_hypothetical_or_nonfinite_claim_is_not_promoted(self):
        for source in (
            f'{self.work} 이하늘이 인수증에 서명했다.',
            self.clause.replace('옮겼다고', '옮길 예정이라고') + '.',
            self.clause.replace('서명했다', '서명하겠다고 약속했다') + '.',
            self.clause.replace('서명했다', '서명해 달라고 요청했다') + '.',
            self.clause.replace('서명했다', '서명할 예정이다') + '.',
            self.clause.replace('서명했다', '서명하지 않았다') + '.',
            self.clause.replace('이하늘이 ', '') + '.',
            self.clause.replace('이하늘이', '확인되지 않은 사람이') + '.',
            '만약 ' + self.clause + '.',
            '전언에 따르면 ' + self.clause + '.',
            self.clause + ', 실제로 서명했는지는 확인되지 않았다.',
            self.clause.replace('수온', '자작') + '.',
        ):
            with self.subTest(source=source):
                fit, evidence = observe(self.query, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(any(item.get('observed_state') == 'done' for item in evidence['observations']))

    def test_unsigned_actual_completion_does_not_satisfy_signed_receipt_filter(self):
        source = f'{self.prefix} 옮겼다고 이하늘이 보고했다.'
        fit, evidence = observe(self.query, source)
        self.assertEqual(fit['status'], 'unknown')
        [item] = evidence['observations']
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['fit']['reason'], 'signed_completion_receipt_requirement_unverified')
        fit, _ = observe(self.query.replace('서명한 인수증', '보고서'), source)
        self.assertEqual(fit['status'], 'supported')
