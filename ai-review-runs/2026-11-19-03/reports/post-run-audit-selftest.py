"""Synthetic fixtures only; never open NEW holdout, run services, or rescore."""
from pathlib import Path
import importlib.util
import contextlib
import io
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / 'post_run_audit.py'
audit = None
if path.exists():
    spec = importlib.util.spec_from_file_location('independent_saved_auditor', path)
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)


def scope(extent='unspecified', quantity=None, total=None, unit=None, part_label=None, expression=''):
    return dict(extent=extent, quantity=quantity, total=total, unit=unit, part_label=part_label, expression=expression)


class AuditContractTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(audit, 'NEW independent auditor is not implemented')
        audit.CHECKS.clear()
        audit.FAILURES.clear()
        self.part = scope('part', 4, 10, '개', '첫', '열 개 중 첫 네 개')
        self.whole = scope('whole', 10, 10, '개', None, '열 개 전체')
        self.entry = {'evidence_id': 'E1', 'action': 'completion', 'state': 'done', 'claim_scope': self.part}

    def test_absent_and_explicit_unresolved_scope_differ(self):
        self.assertEqual(audit.scope_relation(self.part, scope()), 'same')
        self.assertEqual(audit.scope_relation(self.part, scope(expression='대안 범위')), 'unknown')
        self.assertNotEqual(audit.request_key(scope()), audit.request_key(scope(expression='대안 범위')))

    def test_part_does_not_prove_whole_or_unknown_parent_total(self):
        self.assertEqual(audit.scope_relation(self.part, self.whole), 'part_of')
        self.assertEqual(audit.scope_relation(dict(self.part, total=None), self.part), 'unknown')
        self.assertEqual(audit.scope_relation(self.whole, self.part), 'unknown')
        fit = audit.reference_fit('correct_target', self.part, [self.entry], self.whole, 'not_done', 'completion_filter', {'status': 'unknown'})
        self.assertEqual((fit['status'], fit['expected_status']), ('matched', 'unknown'))

    def test_bare_whole_and_number_only_remain_conservative(self):
        self.assertEqual(audit.scope_relation(self.whole, scope('whole', expression='전체')), 'same')
        self.assertEqual(audit.scope_relation(scope('whole', expression='전체'), self.whole), 'unknown')
        self.assertEqual(audit.scope_relation(scope(quantity=4, unit='개', expression='네 개'), self.part), 'unknown')

    def test_same_scope_conflict_not_selected_and_zero_evidence_unavailable(self):
        refs = [self.entry, dict(self.entry, evidence_id='E2', state='not_done')]
        fit = audit.reference_fit('correct_target', self.part, refs, self.part, 'done', 'completion_filter', {'status': 'supported'})
        self.assertEqual(fit['status'], 'conflicting_reference')
        self.assertEqual(audit.reference_summary([], {'status': 'unknown'}, 'completion_filter')['status'], 'unavailable')

    def test_scope_schema_rejects_boolean_and_unbacked_count(self):
        self.assertFalse(audit.scope_valid(dict(self.part, quantity=True)))
        self.assertFalse(audit.scope_valid(scope('whole')))
        self.assertFalse(audit.scope_valid(scope(quantity=4, expression='네 개')))
        self.assertTrue(audit.scope_valid(scope(expression='셋 또는 넷')))

    def test_channel_dedup_keeps_forged_expression_and_alias(self):
        quote = '열 개 중 첫 네 개 설치를 완료했다.'
        item = {'clause': quote, 'observed_state': 'done', 'state': 'done', 'claim_scope': self.part, 'fit': {'status': 'unknown'}}
        other = dict(item, claim_scope=dict(self.part, expression='문서에 없는 표현'), state='not_done')
        exp = {'target_evidence': {'available': True, 'observations': [item]}, 'state': {'evidence': [other]}, 'requirement_fit': {'evidence': [item]}}
        rows, occurrence, removed = audit.clauses_used(exp)
        self.assertEqual((len(rows), occurrence, removed), (1, 3, 2))
        self.assertEqual(len(rows[0]['claim_scopes']), 2)
        self.assertIn(False, rows[0]['alias_checks'])
        checks = [audit.reference_scope('correct_target', claim, [self.entry], 'completion', quote) for claim in rows[0]['claim_scopes']]
        self.assertEqual([c['status'] for c in checks], ['matched', 'invalid'])

    def test_failed_search_stays_in_positive_denominator(self):
        task = {'task_id': 'synthetic', 'answerability': 'answerable', 'accepted_document_ids': ['D']}
        metric = audit.response_metrics(task, {'ok': False})
        result = audit.aggregate([{**task, **{arm: metric for arm in audit.ARMS}}])
        self.assertEqual((result['answerable_total'], result['arms']['improved']['mrr'], result['arms']['improved']['execution_failures']), (1, 0.0, 1))

    def test_rank_ties_and_paired_gains_use_raw_response_order(self):
        task = {'task_id': 'synthetic', 'answerability': 'answerable', 'accepted_document_ids': ['B']}
        before = audit.response_metrics(task, {'ok': True, 'data': {'results': [{'doc_id': 'A', 'score': 2}, {'doc_id': 'B', 'score': 2}]}})
        after = audit.response_metrics(task, {'ok': True, 'data': {'results': [{'doc_id': 'B', 'score': 3}]}})
        self.assertEqual((before['rank'], before['rr'], before['hit1'], before['gold_in_top_tie']), (2, .5, False, True))
        result = audit.aggregate([{**task, 'body': before, 'metadata': before, 'improved': after}])
        self.assertEqual(result['pairs']['metadata_to_improved']['gained_ids'], ['synthetic'])
        self.assertEqual(result['arms']['metadata']['mrr'], .5)

    def test_unverified_source_or_scope_never_becomes_fit_success(self):
        self.assertEqual(audit.reference_fit('wrong_target', self.part, [self.entry], self.part, 'done', 'completion_filter', {'status': 'supported'})['status'], 'unavailable')
        self.assertEqual(audit.reference_scope('correct_target', None, [self.entry], 'completion', 'source')['status'], 'missing')
        self.assertEqual(audit.request_scope_status(scope(), [scope(expression='unresolved')], 'unresolved'), 'mismatched')

    def test_excluded_observation_declarations_are_visible(self):
        exp = {'target_evidence': {'available': False, 'excluded_evidence': [{'clause': '실제 원문', 'state': 'done', 'observed_state': 'not_done', 'claim_scope': dict(self.part, expression='없는 구간')}]}}
        emitted = list(audit.all_observation_fields(exp))
        self.assertEqual(len(emitted), 1)
        self.assertIn('excluded_evidence', emitted[0][0])
        self.assertNotEqual(emitted[0][1]['state'], emitted[0][1]['observed_state'])

    def test_ledger_rejects_omitted_extra_and_changed_files(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'a').write_text('original', encoding='utf8')
            manifest = base / 'ledger.json'
            audit.dump_new(manifest, {'files': [{'path': 'a', 'sha256': audit.sha(base / 'a'), 'bytes': 8}]})
            audit.ledger(manifest, {'a', 'extra'}, base=base)
            self.assertTrue(any('exact path coverage' in failure['check'] for failure in audit.FAILURES))
            audit.FAILURES.clear()
            (base / 'a').write_text('changed', encoding='utf8')
            audit.ledger(manifest, {'a'}, base=base)
            self.assertTrue(any('every hash' in failure['check'] for failure in audit.FAILURES))

    def test_gold_reference_coverage_partition_keeps_all_missing_cases(self):
        cases = [('correct', ['correct_target'], False), ('wrong', ['wrong_target'], False),
                 ('unverified', ['unannotated'], False), ('empty', [], False), ('unavailable', [], True)]
        details = []
        for task_id, statuses, absent in cases:
            details.append({'task_id': task_id, 'status': 'applicable', 'gold_reference_evidence_available': True,
                'gold_explanation_unavailable': absent, 'used_evidence': [{'is_gold_document': True, 'status': status} for status in statuses]})
        result = audit.gold_coverage(details)
        self.assertEqual(result['reference_tasks'], 5)
        self.assertEqual(result['partition_counts'], {'correct_used': 1, 'wrong_only': 1, 'unverified_only': 1, 'no_evidence': 1, 'explanation_unavailable': 1})
        self.assertEqual(sum(result['partition_counts'].values()), result['reference_tasks'])
        self.assertEqual(result['correct_used_rate'], .2)

    def test_nonstdlib_and_service_imports_are_rejected_statically(self):
        self.assertEqual(audit.prohibited_imports('import json\nfrom collections import Counter'), [])
        self.assertEqual(audit.prohibited_imports('import metrics\nfrom doc_service.search import explain'), ['doc_service.search', 'metrics'])

    def test_reference_recall_counts_unemitted_claims_and_keeps_axes_separate(self):
        self.assertTrue(hasattr(audit, 'state_reference_recall'), 'independent reference denominator not implemented')
        tasks = [{'task_id': 'T', 'question_form': 'completion_filter', 'accepted_document_ids': ['D']}]
        focus = [{'task_id': 'T', 'business_id': 'B'}]
        entries = [dict(self.entry, doc_id='D', business_id='B'), dict(self.entry, evidence_id='E2', doc_id='D', business_id='B', claim_scope=self.whole)]
        details = [{'task_id': 'T', 'status': 'applicable', 'used_evidence': [{'is_gold_document': True, 'status': 'correct_target',
            'matched_evidence_ids': ['E1', 'E2'], 'claim_scope_check': {'status': 'matched', 'reference_ids': ['E1']},
            'polarity': {'status': 'mismatched'}, 'requirement_check': {'status': 'matched'}}]}]
        result = audit.state_reference_recall(tasks, focus, {'entries': entries}, details)
        self.assertEqual((result['reference_claims'], result['recalled_claims'], result['state_verified_claims'], result['scope_verified_claims'], result['fit_verified_claims']), (2, 1, 0, 1, 1))
        self.assertEqual(result['details'][0]['missing_reference_ids'], ['E2'])
        empty = audit.state_reference_recall(tasks, focus, {'entries': entries}, [])
        self.assertEqual((empty['reference_tasks'], empty['recalled_claims']), (1, 0))

    def test_full_gold_matrix_accepts_only_complete_unique_owner_candidates(self):
        self.assertTrue(hasattr(audit, 'audit_gold_matrix'), 'gold matrix checker not implemented')
        docs = [{'doc_id': f'D{o}_{i}', 'owner': f'P{o}'} for o in range(3) for i in range(12)]
        tasks = [{'task_id': f'T{o}_{i}', 'actor': f'P{o}', 'accepted_document_ids': [f'D{o}_0']} for o in range(3) for i in range(24)]
        judgments = [{'task_id': t['task_id'], 'doc_id': d['doc_id'], 'accepted': d['doc_id'] in t['accepted_document_ids'], 'rationale': 'synthetic independent source rationale'}
                     for t in tasks for d in docs if d['owner'] == t['actor']]
        review = {'passed': True, 'reviewed_tasks': 72, 'errors': [], 'candidate_judgments': judgments, 'task_reviews': [{'task_id': t['task_id']} for t in tasks]}
        self.assertEqual(audit.audit_gold_matrix(tasks, docs, review)['candidate_decisions'], 864)
        self.assertFalse(audit.FAILURES)
        review['candidate_judgments'] = judgments[:-1] + [judgments[0]]
        audit.audit_gold_matrix(tasks, docs, review)
        self.assertTrue(any('exactly one judgment' in failure['check'] for failure in audit.FAILURES))

    def test_review_diff_preserves_paths_values_and_empty_collections(self):
        self.assertTrue(hasattr(audit, 'nested_changes'), 'review diff not implemented')
        actual = audit.nested_changes({'rows': [{'gold': ['A'], 'quote': 'source'}]}, {'rows': [{'gold': [], 'quote': 'revised'}]})
        self.assertEqual({row['path'] for row in actual}, {'/rows/0/gold/0', '/rows/0/quote'})
        self.assertEqual(next(row for row in actual if row['path'].endswith('/quote'))['before'], 'source')

    def test_execute_requires_explicit_release_before_any_file_access(self):
        self.assertTrue(hasattr(audit, 'main'), 'release gate not implemented')
        previous_root = audit.ROOT
        with tempfile.TemporaryDirectory() as directory:
            audit.ROOT = Path(directory)
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as result:
                        audit.main(['--execute', '--attempt', '1'])
                self.assertEqual(result.exception.code, 2)
                self.assertEqual(list(Path(directory).iterdir()), [])
            finally:
                audit.ROOT = previous_root

    def test_pdf_generated_subset_maps_unicode_without_renderer(self):
        cmap = b'1 beginbfchar\n<0001> <AC00>\nendbfchar\n1 beginbfrange\n<0002> <0003> <0061>\nendbfrange'
        content = b'BT /Font 9 Tf [<000100020003>]TJ 0 -14 Td [<0003>]TJ ET'
        def obj(ident, body):
            return str(ident).encode() + b' 0 obj\n' + body + b'\nendobj\n'
        def stream(value):
            packed = zlib.compress(value)
            return b'<< /Filter /FlateDecode /Length ' + str(len(packed)).encode() + b' >>\nstream\n' + packed + b'\nendstream'
        data = b'%PDF-1.7\n' + obj(1, b'<< /Type /Page /Contents [3 0 R] >>') + obj(2, stream(cmap)) + obj(3, stream(content))
        self.assertEqual(audit.pdf_text(data), (1, '가ab\nb'))

    def test_exact_transcript_schedule_separates_setup_then_cyclic_queries(self):
        self.assertTrue(hasattr(audit, 'expected_schedule'), 'exact request schedule not implemented')
        schedule = audit.expected_schedule([{'doc_id': 'D'}], [{'task_id': str(i)} for i in range(7)])
        self.assertEqual(schedule[:6], [('body', 'ingest', 'ingest-D'), ('body', 'process', 'process-D'),
            ('metadata', 'ingest', 'ingest-D'), ('metadata', 'process', 'process-D'),
            ('improved', 'ingest', 'ingest-D'), ('improved', 'process', 'process-D')])
        self.assertEqual([arm for arm, _, _ in schedule[6:9]], ['body', 'metadata', 'improved'])
        self.assertEqual([arm for arm, _, _ in schedule[9:12]], ['body', 'improved', 'metadata'])
        self.assertEqual([arm for arm, _, _ in schedule[-3:]], ['body', 'metadata', 'improved'])

    def test_test_log_provenance_accepts_dynamic_suite_and_preserves_baseline_ids(self):
        self.assertTrue(hasattr(audit, 'audit_test_result'), 'independent test log checker not implemented')
        ids = ['synthetic.Case.test_a', 'synthetic.Case.test_b']
        value = {'success': True, 'executed': 2, 'passed': 2, 'successful_tests': ids,
                 'failures': [], 'errors': [], 'skipped': []}
        log = 'test_a (synthetic.Case.test_a) ... ok\ntest_b (synthetic.Case.test_b) ... ok\n\nRan 2 tests in 0.005s\n\nOK\n'
        actual = audit.audit_test_result(value, log, 'synthetic', baseline_ids={ids[0]})
        self.assertEqual(actual['successful_test_ids'], ids)
        self.assertFalse(audit.FAILURES)
        audit.audit_test_result(value, log, 'missing baseline', baseline_ids={'synthetic.Case.test_missing'})
        self.assertTrue(any('baseline test IDs' in failure['check'] for failure in audit.FAILURES))

    def test_test_log_provenance_rejects_duplicates_missing_logs_and_skips(self):
        self.assertTrue(hasattr(audit, 'audit_test_result'), 'independent test log checker not implemented')
        value = {'success': True, 'executed': 2, 'passed': 2,
                 'successful_tests': ['synthetic.Case.test_a', 'synthetic.Case.test_a'],
                 'failures': [], 'errors': [], 'skipped': ['synthetic skip']}
        audit.audit_test_result(value, 'Ran 1 test in 0.005s\nOK\n', 'invalid synthetic')
        labels = [failure['check'] for failure in audit.FAILURES]
        self.assertTrue(any('unique successful test IDs' in label for label in labels))
        self.assertTrue(any('no failed, errored or skipped tests' in label for label in labels))
        self.assertTrue(any('stdout executed count' in label for label in labels))

    def test_final_selection_verifies_source_files_and_independent_review(self):
        self.assertTrue(hasattr(audit, 'audit_selection_record'), 'independent selection provenance checker not implemented')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, selected = root / 'reports/actual', root / 'reports/selected'
            source.mkdir(parents=True)
            selected.mkdir()
            for name in ('result.json', 'stdout.txt'):
                (source / name).write_text('synthetic', encoding='utf8')
                (selected / name).write_bytes((source / name).read_bytes())
            review_path = root / 'reports/spec-review-fixture/review.json'
            review_path.parent.mkdir()
            audit.dump_new(review_path, {'passed': True, 'known_blockers': [],
                                        'reviewed_source_sha256': {'synthetic.py': 'a' * 64}})
            record = {'source_run': 'reports/actual', 'new_test_executions': 0,
                      'selected_at_utc': '2026-01-01T00:00:02+00:00',
                      'files': {name: audit.sha(source / name) for name in ('result.json', 'stdout.txt')},
                      'spec_review_path': 'reports/spec-review-fixture/review.json',
                      'spec_review_sha256': audit.sha(review_path), 'reviewed_source_sha256': {'synthetic.py': 'a' * 64}}
            result = audit.audit_selection_record(record, selected, root, {'synthetic.py': 'a' * 64})
            self.assertEqual(result['source_run'], 'reports/actual')
            self.assertFalse(audit.FAILURES)
            (source / 'stdout.txt').write_text('changed', encoding='utf8')
            audit.audit_selection_record(record, selected, root, {'synthetic.py': 'a' * 64})
            self.assertTrue(any('source test artifact hash' in failure['check'] for failure in audit.FAILURES))

    def test_only_one_audit_execution_is_allowed_even_with_release(self):
        previous_root = audit.ROOT
        with tempfile.TemporaryDirectory() as directory:
            audit.ROOT = Path(directory)
            try:
                rejected = io.StringIO()
                with contextlib.redirect_stderr(rejected):
                    with self.assertRaises(SystemExit) as result:
                        audit.main(['--execute', '--released', '--attempt', '2'])
                self.assertEqual(result.exception.code, 2)
                self.assertIn('once-only', rejected.getvalue())
                self.assertEqual(list(Path(directory).iterdir()), [])
            finally:
                audit.ROOT = previous_root

    def test_complete_selected_test_provenance_uses_only_synthetic_files(self):
        previous_root, previous_floor = audit.ROOT, audit.BASELINE_TEST_FLOOR
        with tempfile.TemporaryDirectory() as directory:
            audit.ROOT, audit.BASELINE_TEST_FLOOR = Path(directory), 1
            try:
                for relative in audit.protected_paths():
                    path = audit.ROOT / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('synthetic protected source', encoding='utf8')
                reports = audit.ROOT / 'reports'
                for name, count, time in [(audit.BASELINE_RUN, 2, '00:00:01'), ('actual-final', 3, '00:00:02'), ('new-tests-final', 3, '00:00:02')]:
                    folder = reports / name
                    folder.mkdir(parents=True)
                    ids = [f'synthetic.Case.test_{i}' for i in range(count)]
                    value = dict(success=True, executed=count, passed=count, successful_tests=ids,
                                 failures=[], errors=[], skipped=[], finished_at_utc=f'2026-01-01T{time}+00:00')
                    audit.dump_new(folder / 'result.json', value)
                    log = ''.join(f'test_{i} (synthetic.Case.test_{i}) ... ok\n' for i in range(count)) + f'\nRan {count} tests in 0.001s\n\nOK\n'
                    (folder / 'stdout.txt').write_text(log, encoding='utf8')
                hashes = {relative: audit.sha(audit.ROOT / relative) for relative in audit.protected_paths()}
                review = reports / 'code-final-review.json'
                audit.dump_new(review, dict(passed=True, known_blockers=[], reviewed_source_sha256=hashes))
                source = reports / 'actual-final'
                selected = reports / 'new-tests-final'
                audit.dump_new(selected / 'selection.json', dict(source_run='reports/actual-final', new_test_executions=0,
                    selected_at_utc='2026-01-01T00:00:03+00:00', reviewed_source_sha256=hashes,
                    spec_review_sha256=audit.sha(review), files={name: audit.sha(source / name) for name in ('result.json', 'stdout.txt')}))
                result = audit.audit_selected_tests(dict(new_tests_run='reports/new-tests-final', sealed_at_utc='2026-01-01T00:00:04+00:00'))
                self.assertEqual((result['baseline']['executed'], result['selected_final']['executed']), (2, 3))
                self.assertFalse(audit.FAILURES)
            finally:
                audit.ROOT, audit.BASELINE_TEST_FLOOR = previous_root, previous_floor

    def test_saved_snapshot_covers_real_artifacts_and_ignores_audit_outputs(self):
        previous_root = audit.ROOT
        with tempfile.TemporaryDirectory() as directory:
            audit.ROOT = Path(directory)
            try:
                (audit.ROOT / 'reports').mkdir()
                (audit.ROOT / 'reports/post-run-audit-synthetic.json').write_text('audit output', encoding='utf8')
                (audit.ROOT / 'saved.json').write_text('saved content', encoding='utf8')
                snapshot = audit.saved_file_snapshot()
                self.assertEqual((snapshot['file_count'], snapshot['files'][0]['path']), (1, 'saved.json'))
                (audit.ROOT / 'saved.json').write_text('changed saved content', encoding='utf8')
                self.assertNotEqual(snapshot, audit.saved_file_snapshot())
            finally:
                audit.ROOT = previous_root


if __name__ == '__main__':
    unittest.main(verbosity=2)
