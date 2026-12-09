"""Regression coverage for documented completion and qualified grantors."""
import unittest

from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence
from evidence_validation import canonical
from signed_record_diagnostics import (
    APPROVAL, APPROVAL_FILTER, APPROVAL_OBJECT, APPROVAL_QUERY, INSTALLATION,
    INSTALLATION_QUERY, RECORD, RECORD_PREFIX, development_rows,
)


def observe(query, source):
    requirements = query_constraints(query)
    evidence = target_evidence(requirements, source)
    return scoped_state_fit(requirements, source, evidence), evidence


def matching(evidence, field, quote):
    return [item for item in evidence[field] if canonical(item['clause']) == canonical(quote)]


def source_facts(evidence, field):
    return [item[field] for key in ('observations', 'excluded_evidence')
            for item in evidence[key] if field in item]


class SourceSpanTestCase(unittest.TestCase):
    def single(self, items):
        self.assertEqual(len(items), 1, items)
        return items[0]

    def assertSourceSpan(self, source, fact, quote, start=None):
        flat = ' '.join(line.strip() for line in normalize(source).splitlines() if line.strip())
        span = fact['normalized_source_span']
        if start is not None:
            self.assertEqual(span['start'], start)
        self.assertEqual(flat[span['start']:span['end']] + span['terminator'], normalize(quote))


class FixedDevelopmentTests(SourceSpanTestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.docs, cls.catalog = development_rows()

    def test_whole_signed_installation_is_observed_with_exact_record_span(self):
        source = self.docs['AU005']['expected_text']
        quote = self.catalog['EZ007']['quote']
        fit, evidence = observe(self.tasks['AV013']['query'], source)
        item = self.single(matching(evidence, 'observations', quote))
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['claim_scope'], self.catalog['EZ007']['claim_scope'])
        self.assertEqual(item['fit']['scope_relation'], 'same')
        self.assertEqual(fit['status'], 'supported')
        fact = item['source_completion']
        self.assertEqual(fact['operation_expression'], '설치')
        self.assertEqual(fact['record_expression'], '인수증 원본')
        self.assertNotIn('signer_expression', fact)
        self.assertSourceSpan(source, fact, quote)

    def test_partial_installation_remains_done_without_deciding_the_whole(self):
        source = self.docs['AU003']['expected_text']
        fit, evidence = observe(self.tasks['AV013']['query'], source)
        item = self.single(matching(evidence, 'observations', self.catalog['EZ004']['quote']))
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(item['fit']['scope_relation'], 'part_of')
        self.assertEqual(item['fit']['status'], 'unknown')
        self.assertEqual(fit['status'], 'unknown')

    def test_inquiry_observes_the_approval_without_requiring_a_positive_state(self):
        source = self.docs['AU032']['expected_text']
        quote = self.catalog['EZ046']['quote']
        query = self.tasks['AV049']['query']
        self.assertEqual(query_constraints(query)['question_mode'], 'inquiry')
        self.assertIsNone(query_constraints(query)['state_requirement'])
        fit, evidence = observe(query, source)
        item = self.single(evidence['observations'])
        self.assertEqual(canonical(item['clause']), canonical(quote))
        self.assertEqual(item['observed_state'], 'approved')
        self.assertEqual(item['fit']['status'], 'unknown')
        self.assertEqual(fit['status'], 'unknown')
        fact = item['source_approval']
        self.assertEqual(fact['target_expression'], '푸른등 작업실 직조틀 인계')
        self.assertEqual(fact['grantor_expression'], '지역 장비 분과')
        self.assertSourceSpan(source, fact, quote)

    def test_explicit_approval_filter_supports_the_same_work(self):
        source = self.docs['AU032']['expected_text']
        fit, evidence = observe(APPROVAL_FILTER, source)
        item = self.single(matching(evidence, 'observations', self.catalog['EZ046']['quote']))
        self.assertEqual(item['fit']['status'], 'supported')
        self.assertEqual(fit['status'], 'supported')

    def test_refusal_and_approval_for_other_work_never_bind_to_the_inquiry(self):
        query = self.tasks['AV049']['query']
        for source in (self.catalog['EZ047']['quote'],
                       '동새벽 느린책방 기증책 인계를 결재했다.'):
            with self.subTest(source=source):
                fit, evidence = observe(query, source)
                self.assertFalse(evidence['observations'])
                self.assertEqual(fit['status'], 'unknown')


class CompletionRecordTests(SourceSpanTestCase):
    def test_documented_completion_generalizes_to_a_different_target(self):
        fit, evidence = observe(INSTALLATION_QUERY, RECORD + '.')
        item = self.single(evidence['observations'])
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(fit['status'], 'supported')
        self.assertSourceSpan(RECORD + '.', item['source_completion'], RECORD + '.', 0)

    def test_fullwidth_comma_and_pdf_wrap_preserve_selected_source_span(self):
        quote = RECORD.replace('12일에 ', '12일에， ') + '.'
        for wrap in ('설치했다는 ', '인수증 '):
            with self.subTest(wrap=wrap):
                source = quote.replace(wrap, wrap.rstrip() + '\n')
                fit, evidence = observe(INSTALLATION_QUERY, source)
                fact = self.single(source_facts(evidence, 'source_completion'))
                self.assertEqual(fit['status'], 'supported')
                self.assertSourceSpan(source, fact, quote, 0)

    def test_question_only_cannot_supply_a_signature_fact(self):
        for suffix in ('?', ' ？', ' !？', '\n?'):
            with self.subTest(suffix=suffix):
                fit, evidence = observe(INSTALLATION_QUERY, RECORD + suffix)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(source_facts(evidence, 'source_completion'))
                self.assertNotIn('done', [item['observed_state'] for item in evidence['observations']])

    def test_first_real_declaration_owns_the_source_span(self):
        intro = RECORD + '？ '
        source = intro + RECORD + '! ' + RECORD + '.'
        fit, evidence = observe(INSTALLATION_QUERY, source)
        fact = self.single(source_facts(evidence, 'source_completion'))
        self.assertEqual(fit['status'], 'supported')
        self.assertSourceSpan(source, fact, RECORD + '!', len(intro))

    def test_missing_planned_and_requested_signature_are_not_positive_records(self):
        for tail in ('소견만 남아 있다', '소견과 빈 확인 서명칸이 남아 있다',
                     '소견과 확인 서명이 없다', '소견과 확인 서명이 필요하다',
                     '소견과 확인 서명이 남을 예정이다', '소견이 있고 서명은 추후 받기로 했다'):
            with self.subTest(tail=tail):
                fit, evidence = observe(INSTALLATION_QUERY, f'{RECORD_PREFIX} 설치했다는 {tail}.')
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(source_facts(evidence, 'source_completion'))

    def test_hearsay_and_hypothesis_cannot_be_stripped_from_the_record(self):
        for prefix in ('만약', '전언에 따르면', '소문에 의하면', '확인되지 않은 보고에 따르면'):
            for separator in (' ', ', ', '，'):
                with self.subTest(prefix=prefix, separator=separator):
                    fit, evidence = observe(INSTALLATION_QUERY, prefix + separator + RECORD + '.')
                    self.assertEqual(fit['status'], 'unknown')
                    self.assertFalse(source_facts(evidence, 'source_completion'))
        fit, evidence = observe(INSTALLATION_QUERY, RECORD + '， 아직 확인되지 않았다.')
        self.assertEqual(fit['status'], 'unknown')
        self.assertFalse(source_facts(evidence, 'source_completion'))

    def test_wrapped_qualifier_keeps_the_same_assertion_boundary_as_a_space(self):
        for prefix in ('확인되지 않은 전언에 따르면', '만약'):
            for separator in ('\n', ',\n', '，\r\n', '\u2028'):
                with self.subTest(prefix=prefix, separator=repr(separator)):
                    source = prefix + separator + RECORD + '.'
                    fit, evidence = observe(INSTALLATION_QUERY, source)
                    space_separator = separator.replace('\r\n', ' ').replace('\n', ' ').replace('\u2028', ' ')
                    equivalent, _ = observe(INSTALLATION_QUERY, prefix + space_separator + RECORD + '.')
                    self.assertEqual(equivalent['status'], 'unknown')
                    self.assertEqual(fit['status'], equivalent['status'])
                    self.assertFalse(source_facts(evidence, 'source_completion'))
                    self.assertNotIn('done', [item['observed_state'] for item in evidence['observations']])

    def test_first_independent_record_after_a_qualified_record_owns_the_span(self):
        prefix = '확인되지 않은 전언에 따르면，\r\n'
        qualified = prefix + RECORD + '. '
        source = qualified + RECORD + '.'
        fit, evidence = observe(INSTALLATION_QUERY, source)
        fact = self.single(source_facts(evidence, 'source_completion'))
        self.assertEqual(fit['status'], 'supported')
        self.assertSourceSpan(source, fact, RECORD + '.', len(normalize(qualified).replace('\r\n', ' ')))

    def test_arbitrary_first_line_stays_in_record_without_a_recognized_heading(self):
        for prefix in ('확인되지 않은 전언에 따르면:', '검증되지 않은 보고에 따르면',
                       '가상 자료 · 검증 대기 중인 예시'):
            for separator in ('\n', '\r\n', '\u2028'):
                with self.subTest(prefix=prefix, separator=repr(separator)):
                    fit, evidence = observe(INSTALLATION_QUERY, prefix + separator + RECORD + '.')
                    equivalent, _ = observe(INSTALLATION_QUERY, prefix + ' ' + RECORD + '.')
                    self.assertEqual(equivalent['status'], 'unknown')
                    self.assertEqual(fit['status'], equivalent['status'])
                    self.assertFalse(source_facts(evidence, 'source_completion'))
                    self.assertNotIn('done', [item['observed_state'] for item in evidence['observations']])

    def test_ordinary_document_heading_and_record_wrap_keep_positive_source_span(self):
        quote = RECORD.replace('12일에 ', '12일에， ') + '.'
        for heading in ('가상 자료 · 인수증 정리본', '가상 자료 · 인수 기록',
                        '자료 · 2026년 5월 14일 · 인수증 정리본'):
            with self.subTest(heading=heading):
                source = heading + '\r\n' + quote.replace('설치했다는 ', '설치했다는\r\n')
                fit, evidence = observe(INSTALLATION_QUERY, source)
                fact = self.single(source_facts(evidence, 'source_completion'))
                self.assertEqual(fit['status'], 'supported')
                self.assertSourceSpan(source, fact, quote, len(heading) + 1)

    def test_future_and_negative_installation_do_not_assert_done(self):
        for predicate in ('설치할 예정이라는', '설치하지 않았다는'):
            with self.subTest(predicate=predicate):
                fit, evidence = observe(INSTALLATION_QUERY, RECORD.replace('설치했다는', predicate) + '.')
                self.assertNotEqual(fit['status'], 'supported')
                self.assertNotIn('done', [item['observed_state'] for item in evidence['observations']])

    def test_other_operation_and_other_business_do_not_satisfy_the_signed_query(self):
        for wrong_record in (RECORD.replace('설치했다는', '옮겼다는'),
                             RECORD.replace('소담 공방', '여울 공방'),
                             RECORD.replace('전시대', '보조 전시대')):
            with self.subTest(record=wrong_record):
                fit, evidence = observe(INSTALLATION_QUERY, wrong_record + '.')
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])

    def test_documented_operation_matches_explicit_signed_and_plain_filters(self):
        verbs = {'설치했': '설치', '옮겼': '이동', '정비했': '정비'}
        for request_tail in ('다고 확인 서명까지 남긴 자료를 보여 주세요.', '다는 자료를 보여 주세요.'):
            for requested in verbs:
                query = f'{INSTALLATION} {requested}{request_tail}'
                for recorded, operation in verbs.items():
                    with self.subTest(tail=request_tail, requested=requested, recorded=recorded):
                        source = RECORD.replace('설치했', recorded) + '.'
                        fit, evidence = observe(query, source)
                        matches = requested == recorded
                        self.assertEqual(fit['status'], 'supported' if matches else 'unknown')
                        items = evidence['observations' if matches else 'excluded_evidence']
                        item = self.single(items)
                        if matches:
                            self.assertEqual(item['observed_state'], 'done')
                        else:
                            self.assertFalse(evidence['observations'])
                        fact = item['source_completion']
                        self.assertEqual(fact['operation_expression'], operation)
                        self.assertEqual(fact['state'], 'done')
                        self.assertSourceSpan(source, fact, source, 0)

    def test_documented_work_can_support_a_completion_filter_without_an_operation(self):
        query = f'{INSTALLATION} 완료했다는 자료를 보여 주세요.'
        for verb in ('설치했', '옮겼', '정비했'):
            with self.subTest(verb=verb):
                fit, evidence = observe(query, RECORD.replace('설치했', verb) + '.')
                self.assertEqual(self.single(evidence['observations'])['observed_state'], 'done')
                self.assertEqual(fit['status'], 'supported')

    def test_documented_operation_matches_inquiry_without_setting_a_state_requirement(self):
        verbs = {'설치했': '설치', '옮겼': '이동', '정비했': '정비'}
        for requested in verbs:
            query = f'{INSTALLATION} {requested}다고 확인할 수 있나요?'
            requirements = query_constraints(query)
            self.assertEqual(requirements['question_mode'], 'inquiry')
            self.assertIsNone(requirements['state_requirement'])
            for recorded, operation in verbs.items():
                with self.subTest(requested=requested, recorded=recorded):
                    source = RECORD.replace('설치했', recorded) + '.'
                    fit, evidence = observe(query, source)
                    self.assertEqual(fit['status'], 'unknown')
                    if requested == recorded:
                        item = self.single(evidence['observations'])
                        self.assertEqual(item['observed_state'], 'done')
                        self.assertEqual(item['fit']['status'], 'unknown')
                    else:
                        self.assertFalse(evidence['observations'])
                        item = self.single(evidence['excluded_evidence'])
                    fact = item['source_completion']
                    self.assertEqual(fact['operation_expression'], operation)
                    self.assertEqual(fact['state'], 'done')
                    self.assertSourceSpan(source, fact, source, 0)

    def test_unsigned_actual_completion_is_done_but_does_not_fit_signature_request(self):
        for source in (f'{INSTALLATION} 설치했다.',
                       f'{INSTALLATION} 설치했다고 기록했다.',
                       f'{INSTALLATION} 설치했다. 다른 작업의 확인 서명이 남아 있다.'):
            with self.subTest(source=source):
                fit, evidence = observe(INSTALLATION_QUERY, source)
                item = self.single(evidence['observations'])
                self.assertEqual(item['observed_state'], 'done')
                self.assertEqual(item['fit']['status'], 'unknown')
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(source_facts(evidence, 'source_completion'))

    def test_generic_completion_filter_keeps_its_existing_unsigned_support(self):
        fit, evidence = observe(f'{INSTALLATION} 설치했다는 자료를 보여 주세요.', f'{INSTALLATION} 설치했다.')
        item = self.single(evidence['observations'])
        self.assertEqual(item['observed_state'], 'done')
        self.assertEqual(fit['status'], 'supported')


class QualifiedGrantorTests(SourceSpanTestCase):
    def test_finite_review_modifiers_and_full_subcommittee_name_are_consumed(self):
        for actor, expected in (('보완 명세 검토를 마친 시립 시설 위원회가', '시립 시설 위원회'),
                                ('보완 명세를 검토한 시설 담당자가', '시설 담당자')):
            with self.subTest(actor=actor):
                source = f'{actor} {APPROVAL_OBJECT}를 결재했다.'
                fit, evidence = observe(APPROVAL_QUERY, source)
                item = self.single(evidence['observations'])
                self.assertEqual(item['observed_state'], 'approved')
                self.assertEqual(item['fit']['status'], 'unknown')
                fact = item['source_approval']
                self.assertEqual(fact['target_expression'], APPROVAL_OBJECT)
                self.assertEqual(fact['grantor_expression'], expected)
                self.assertSourceSpan(source, fact, source, 0)

    def test_only_the_direct_object_after_the_actor_can_bind(self):
        for source in (APPROVAL.replace('공구함 인계', '공구함 반출') + '.',
                       APPROVAL.replace('별하 전시실', '가온 창작실') + '.',
                       f'{APPROVAL_OBJECT}를 검토한 시립 시설 위원회가 가온 창작실 공구함 인계를 결재했다.'):
            with self.subTest(source=source):
                fit, evidence = observe(APPROVAL_QUERY, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertFalse(evidence['observations'])

    def test_unsettled_qualified_grant_is_never_observed_as_approved(self):
        for source in (APPROVAL + '？', f'만약 {APPROVAL}.', f'전언에 따르면 {APPROVAL}.',
                       f'전언에 따르면，{APPROVAL}.', f'“{APPROVAL}”는 가정이었다.',
                       APPROVAL.replace('결재했다', '결재하지 않았다') + '.',
                       APPROVAL.replace('결재했다', '결재할 예정이다') + '.',
                       APPROVAL.replace('검토를 마친', '검토를 마치지 않은') + '.'):
            with self.subTest(source=source):
                fit, evidence = observe(APPROVAL_QUERY, source)
                self.assertEqual(fit['status'], 'unknown')
                self.assertNotIn('approved', [item['observed_state'] for item in evidence['observations']])

    def test_fullwidth_question_cannot_own_qualified_grant_span(self):
        intro = APPROVAL + '？ '
        source = intro + APPROVAL + '.'
        _, evidence = observe(APPROVAL_QUERY, source)
        item = self.single(evidence['observations'])
        self.assertSourceSpan(source, item['source_approval'], APPROVAL + '.', len(intro))


if __name__ == '__main__':
    unittest.main()
