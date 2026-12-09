"""Development evidence and adversarial contrasts for explicit permission details."""
import unittest

from approval_detail_query_diagnostics import CATALOG, DOCUMENTS, PAIRS, ROOT, TASKS, read
from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence


def source_items(result):
    return [item for field in ('observations', 'excluded_evidence') for item in result[field]
            if 'source_approval' in item]


class DevelopmentApprovalDetailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = {r['task_id']: r for r in read(TASKS)}
        cls.docs = {r['doc_id']: r for r in read(DOCUMENTS)}
        cls.refs = {r['evidence_id']: r for r in read(CATALOG)['entries']}
        cls.before = read(ROOT / 'reports/approval-detail-before.json')

    def test_all_public_query_constraints_match_previous_saved_outputs(self):
        saved = self.before['constraints_by_task']
        self.assertEqual(set(self.tasks), set(saved))
        self.assertEqual(len(saved), 72)
        for task_id, task in self.tasks.items():
            with self.subTest(task_id=task_id):
                self.assertEqual(query_constraints(task['query']), saved[task_id]['constraints'])

    def test_exact_positive_pairs_extract_bind_and_support(self):
        for task_id, doc_id, evidence_id in PAIRS[:2]:
            with self.subTest(task_id=task_id, doc_id=doc_id, evidence_id=evidence_id):
                query = query_constraints(self.tasks[task_id]['query'])
                body = self.docs[doc_id]['expected_text']
                result = target_evidence(query, body)
                clause = normalize(self.refs[evidence_id]['quote']).rstrip('.')
                linked = [item for item in result['observations'] if item['clause'] == clause]
                self.assertEqual(len(linked), 1, result)
                observed = linked[0]
                self.assertTrue(observed['scope']['matched'])
                self.assertEqual(observed['observed_state'], 'approved')
                fact = observed['source_approval']
                self.assertEqual(fact['target_expression'], '아래층 공방 사용')
                self.assertEqual(fact['recipient_expression'], '솔개마루 자전거 작업교실')
                expected_span = next(row['reference_span'] for row in self.before['rows']
                                     if row['evidence_id'] == evidence_id)
                self.assertEqual(fact['normalized_source_span'], expected_span)
                self.assertEqual(scoped_state_fit(query, body, result)['status'], 'supported')

    def test_exact_pending_pair_is_source_uncertain_and_query_abstains(self):
        task_id, doc_id, evidence_id = PAIRS[2]
        query = query_constraints(self.tasks[task_id]['query'])
        body = self.docs[doc_id]['expected_text']
        result = target_evidence(query, body)
        clause = normalize(self.refs[evidence_id]['quote']).rstrip('.')
        extracted = [item for item in source_items(result) if item['clause'] == clause]
        self.assertEqual(len(extracted), 1, result)
        fact = extracted[0]['source_approval']
        self.assertEqual(fact['state'], 'uncertain')
        self.assertEqual(fact['target_expression'], '작업교실 야간 수업')
        self.assertEqual(fact['normalized_source_span'], self.before['rows'][2]['reference_span'])
        self.assertFalse(extracted[0]['scope']['matched'])
        self.assertEqual(result['observations'], [])
        self.assertIsNone(query['state_requirement'])
        self.assertEqual(scoped_state_fit(query, body, result)['status'], 'unknown')


class ApprovalDetailContrastTests(unittest.TestCase):
    def setUp(self):
        self.req = query_constraints('독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.')
        self.approval = '달빛 독서 교실에는 7월 8일자로 지하 자료실 사용 허가를 내줬습니다.'
        self.object_approval = '운영협의회에서 달빛 독서 교실의 지하 자료실 사용을 7월 8일에 허가했다.'

    def states(self, body, query=None):
        return [item['observed_state'] for item in target_evidence(query or self.req, body)['observations']]

    def test_recipient_form_supports_plain_and_honorific_grant(self):
        self.assertEqual(self.states(self.approval), ['approved'])
        self.assertEqual(self.states(self.approval.replace('내줬습니다', '내줬다')), ['approved'])

    def test_grantor_and_recipient_keep_their_grammatical_roles(self):
        self.assertEqual(self.states(self.object_approval), ['approved'])
        other = '독서 교실에서 달빛 수리 교실의 지하 자료실 사용을 7월 8일에 허가했다.'
        self.assertEqual(self.states(other), [])
        inverse = '운영협의회에서 달빛 수리 교실의 지하 자료실 사용을 7월 8일에 허가했다.'
        self.assertEqual(self.states(inverse), [])

    def test_other_operation_or_recipient_does_not_satisfy_the_grant(self):
        for body in (self.approval.replace('지하 자료실', '옥상 자료실'),
                     self.approval.replace('독서 교실', '수리 교실'),
                     self.approval.replace('자료실 사용', '자료실 점검'),
                     self.approval.replace('달빛 독서 교실', '북쪽 달빛 독서 교실')):
            with self.subTest(body=body):
                self.assertEqual(self.states(body), [])
        explicit = query_constraints('은빛 독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.')
        self.assertEqual(self.states(self.approval, explicit), [])

    def test_competing_named_recipients_leave_the_short_label_unresolved(self):
        exact = query_constraints('달빛 독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.')
        for competing_name in ('은빛', '남쪽 은빛'):
            with self.subTest(competing_name=competing_name):
                other = self.approval.replace('달빛', competing_name).replace('지하', '옥상')
                both = f'{self.approval} {other}'
                self.assertEqual(self.states(both), [])
                self.assertEqual(self.states(both, exact), ['approved'])

    def test_short_recipient_abstains_when_the_source_names_a_different_applicant(self):
        exact = query_constraints('달빛 독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.')
        competitors = ('은빛 독서 교실은 이번에 옥상 도서관을 신청했다.',
                       '남쪽 은빛 독서 교실이 이번에 옥상 도서관을 신청했다.')
        for competitor in competitors:
            for body in (f'{competitor} {self.approval}', f'{self.approval}\r\n{competitor}'):
                with self.subTest(body=body):
                    result = target_evidence(self.req, body)
                    self.assertEqual(result['observations'], [])
                    self.assertEqual(scoped_state_fit(self.req, body, result)['status'], 'unknown')
                    self.assertEqual(len(source_items(result)), 1)
                    self.assertEqual(source_items(result)[0]['source_approval']['state'], 'approved')
                    self.assertEqual(self.states(body, exact), ['approved'])
        for applicant in ('달빛 독서 교실', '은빛 수리 교실'):
            with self.subTest(applicant=applicant):
                body = f'{applicant}은 이번에 옥상 도서관을 신청했다. {self.approval}'
                self.assertEqual(self.states(body), ['approved'])

    def test_recipient_mentions_keep_case_and_focus_particle_boundaries(self):
        exact = query_constraints('달빛 독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.')
        mention_tails = (
            '은 별도 신청서를 냈다.', '이 별도 신청서를 냈다.', '의 별도 신청서가 접수됐다.',
            '과 별도 협의를 했다.', '에 별도로 연락했다.', '에서 별도 신청서를 냈다.',
            '에는 별도로 연락했다.', '도 별도 신청서를 냈다.', '만 별도 신청서를 냈다.',
            '까지 별도 신청서를 냈다.', '부터 검토하기로 했다.', '조차 별도 신청서를 냈다.',
            '마저 별도 신청서를 냈다.', '에서도 별도 신청서를 냈다.', '에게만 별도로 연락했다.',
        )
        for tail in mention_tails:
            with self.subTest(tail=tail):
                body = f'은빛 독서 교실{tail} {self.approval}'
                result = target_evidence(self.req, body)
                self.assertEqual(result['observations'], [])
                self.assertEqual(scoped_state_fit(self.req, body, result)['status'], 'unknown')
                self.assertEqual(self.states(body, exact), ['approved'])
                self.assertEqual(self.states(body.replace('은빛', '달빛')), ['approved'])

    def test_structured_heading_has_physical_boundary_and_full_source_span(self):
        heading = '가상 전자결재 전달 · 시행일 2026년 7월 8일'
        multiline = self.object_approval.replace(' 허가했다', '\r\n허가했다')
        result = target_evidence(self.req, f'\r\n{heading}\r\n\r\n{multiline}')
        self.assertEqual(len(result['observations']), 1, result)
        observed = result['observations'][0]
        self.assertEqual(observed['clause'], self.object_approval[:-1])
        self.assertEqual(observed['source_approval']['normalized_source_span'], {
            'start': len(heading) + 1, 'end': len(heading) + len(self.object_approval), 'terminator': '.',
        })
        for body in (f'{heading} {self.object_approval}',
                     f'{heading}이라고 추정한다\n{self.object_approval}',
                     f'가상 전자결재 전달\n{self.object_approval}',
                     f'{heading}\n허구의\n{self.object_approval}'):
            with self.subTest(body=body):
                self.assertEqual(source_items(target_evidence(self.req, body)), [])

    def test_semantic_prefix_survives_line_breaks(self):
        for prefix in ('소문으로는', '확인되지 않은 보고에 따르면', '허구의', '가상으로', '이야기 속'):
            for separator in (' ', '\n', '\r\n\r\n'):
                with self.subTest(prefix=prefix, separator=separator):
                    body = prefix + separator + self.approval
                    self.assertEqual(source_items(target_evidence(self.req, body)), [])

    def test_fiction_plan_and_hearsay_prefixes_are_not_recipient_names(self):
        heading = '가상 전자결재 전달 · 시행일 2026년 7월 8일'
        for prefix in ('극중', '극 중', '계획상', '전언상', '소설 속'):
            for separator in (' ', '\n', '\r\n'):
                for proposition in (self.approval.removeprefix('달빛 '), self.approval, self.object_approval):
                    with self.subTest(prefix=prefix, separator=separator, proposition=proposition):
                        body = heading + '\r\n' + prefix + separator + proposition
                        result = target_evidence(self.req, body)
                        self.assertEqual(source_items(result), [])
                        self.assertEqual(scoped_state_fit(self.req, body, result)['status'], 'unknown')

    def test_fictional_settings_and_example_introducers_do_not_assert_grants(self):
        heading = '가상 전자결재 전달 · 시행일 2026년 7월 8일'
        for prefix in ('동화 속', '전설 속', '가정문 속', '가령', '예컨대', '허구상'):
            for separator in (' ', '\n', '\r\n'):
                frame = prefix + separator
                bodies = (frame + self.approval.removeprefix('달빛 '),
                          f'{heading}\n{frame}{self.approval}',
                          f'{heading}\r\n{frame}{self.object_approval}')
                for body in bodies:
                    with self.subTest(body=body):
                        result = target_evidence(self.req, body)
                        self.assertEqual(source_items(result), [])
                        self.assertEqual(scoped_state_fit(self.req, body, result)['status'], 'unknown')

    def test_receipt_plan_question_and_denied_report_are_not_grants(self):
        for suffix in ('허가서를 받았습니다.', '허가를 내줄 예정입니다.', '허가를 내줬습니다?',
                       '허가를 내줬다고 적혀 있지 않다.', '허가를 내줬다고 추측했다.',
                       '허가를 내줬다, 사실 여부는 미확인이다.'):
            with self.subTest(suffix=suffix):
                body = self.approval.replace('허가를 내줬습니다.', suffix)
                self.assertEqual(source_items(target_evidence(self.req, body)), [])

    def test_refusal_and_finite_report_preserve_their_own_polarity(self):
        refused = self.approval.replace('내줬습니다', '내주지 않았다')
        recorded = self.approval.replace('내줬습니다', '내줬다고 기록돼 있다')
        self.assertEqual(self.states(refused), ['not_approved'])
        self.assertEqual(scoped_state_fit(self.req, refused)['status'], 'contradicted')
        self.assertEqual(self.states(recorded), ['approved'])

    def test_pending_exact_nominal_stays_uncertain_under_a_positive_filter(self):
        inquiry = query_constraints('독서 교실 야간 수업 허가 여부가 정해졌어?')
        positive = query_constraints('독서 교실 야간 수업을 허가받은 자료를 보내 주세요.')
        body = '독서 교실 야간 수업은 시설 상태를 먼저 확인하는 조건으로 검토 중이라 아직 허가 여부가 정해지지 않았다.'
        self.assertEqual(self.states(body, inquiry), ['uncertain'])
        self.assertEqual(self.states(body, positive), ['uncertain'])
        self.assertEqual(scoped_state_fit(positive, body)['status'], 'unknown')
        self.assertEqual(self.states(body.replace('독서 교실', '수리 교실'), inquiry), [])

    def test_pending_questions_plans_and_reports_are_not_source_facts(self):
        inquiry = query_constraints('독서 교실 야간 수업 허가 결과?')
        for tail in ('아직 허가 여부가 정해지지 않았습니까?', '허가 여부를 정할 예정이다.',
                     '아직 허가 여부가 정해지지 않았다고 추측했다.'):
            with self.subTest(tail=tail):
                self.assertEqual(source_items(target_evidence(inquiry, f'독서 교실 야간 수업은 {tail}')), [])

    def test_approval_does_not_assert_completion(self):
        completion = query_constraints('독서 교실 지하 자료실 사용을 완료했어?')
        self.assertEqual(self.states(self.approval, completion), [])


if __name__ == '__main__':
    unittest.main()
