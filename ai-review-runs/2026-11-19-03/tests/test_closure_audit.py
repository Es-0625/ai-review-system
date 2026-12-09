"""Tests for independent checks that consume saved search artifacts."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class ClosureAuditTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_audit'), 'Saved-artifact auditor is missing')
        import closure_audit
        self.audit = closure_audit

    def test_ranking_counts_miss_in_reciprocal_rank_denominator(self):
        good = self.audit.evaluate_results({'D'}, True, [{'doc_id': 'D', 'score': 2}])
        miss = self.audit.evaluate_results({'D'}, True, [])
        bad_empty = self.audit.evaluate_results(set(), True, [{'doc_id': 'D', 'score': 2}])
        rows = [{'task_id': str(i), 'answerability': outcome, **dict.fromkeys(self.audit.ARMS, metric)}
                for i, (outcome, metric) in enumerate((('answerable', good), ('answerable', miss),
                                                      ('unanswerable', bad_empty)))]
        value = self.audit.aggregate(rows)['arms']['improved']
        self.assertEqual((value['hit1_correct'], value['hit3_correct'], value['mrr']), (1, 1, 0.5))
        self.assertEqual((value['correct_empty'], value['false_positive'], value['nonempty']), (0, 1, 2))

    def test_attributed_evidence_must_match_its_codepoint_interval(self):
        text = '첫 기록\n🌿 둘째 기록'
        self.audit.check_span(text, {'quote': '🌿 둘째', 'start': 5, 'end': 9})
        with self.assertRaisesRegex(self.audit.AuditError, 'offset'):
            self.audit.check_span(text, {'quote': '🌿 둘째', 'start': 4, 'end': 8})
        with self.assertRaisesRegex(self.audit.AuditError, 'offset'):
            self.audit.check_span(text, {'quote': '', 'start': 0, 'end': 0})

    def test_metadata_evidence_only_proves_an_exact_standalone_tag_browse(self):
        evidence = {'source': 'metadata.tags', 'metadata_index': 0, 'quote': '태그', 'start': 0, 'end': 2}
        result = {'metadata': {'tags': ['태그']}}
        self.audit.check_evidence({'query': '태그'}, result, evidence, '본문', 'browse')
        for query, mode, citation in (
            ('태그 내용이 승인됐나요?', 'browse', evidence),
            ('태그', 'question', evidence),
            ('태그', 'browse', {**evidence, 'metadata_index': 1}),
            ('태그', 'browse', {**evidence, 'state': 'approved'}),
            ('태그', 'browse', {**evidence, 'date_context': evidence}),
        ):
            with self.subTest(query=query, mode=mode, citation=citation), self.assertRaises(self.audit.AuditError):
                self.audit.check_evidence({'query': query}, result, citation, '본문', mode)

    def test_nested_evidence_offsets_validate_multiple_contexts(self):
        body = '일자 근거 서명'
        evidence = {'quote': '근거', 'start': 3, 'end': 5,
                    'date_context': {'quote': '일자', 'start': 0, 'end': 2},
                    'contexts': [{'signature_evidence': {'quote': '서명', 'start': 6, 'end': 8}}]}
        self.assertEqual(self.audit.check_evidence({}, {}, evidence, body, 'question'), 3)

    def test_nested_evidence_rejects_moved_or_incomplete_span(self):
        body = '일자 근거 서명'
        main = {'quote': '근거', 'start': 3, 'end': 5}
        for span in ({'quote': '일자', 'start': 6, 'end': 8}, {'quote': '일자', 'start': 0}, {'end': 2}):
            with self.subTest(span=span), self.assertRaisesRegex(self.audit.AuditError, 'date_context'):
                self.audit.check_evidence({}, {}, {**main, 'date_context': [span]}, body, 'question')

    def test_candidate_rows_reject_wrong_owner_bad_versions_and_ties_out_of_order(self):
        documents = {'A': {'owner': 'P', 'version': 1}, 'B': {'owner': 'P', 'version': 1},
                     'C': {'owner': 'Q', 'version': 1}}
        def result(doc_id, version=1):
            return dict(doc_id=doc_id, version=version, indexed_version=1, score=2, metadata={})
        self.audit.check_ranked_rows([result('A'), result('B')], documents, 'P', 2)
        for rows in ([result('C')], [result('A', 2)], [result('B'), result('A')], [result('A'), result('A')]):
            with self.subTest(rows=rows), self.assertRaises(self.audit.AuditError):
                self.audit.check_ranked_rows(rows, documents, 'P', 2)

    def test_candidate_lane_cannot_omit_a_higher_scored_owner_document(self):
        explanations = {'A': {'score': 3}, 'B': {'score': 1}, 'C': {'score': 0}}
        self.audit.check_candidate_scores({'A': {'score': 3}}, explanations, {'A', 'B', 'C'}, 1)
        self.audit.check_candidate_scores({'A': {'score': 3}, 'B': {'score': 1}}, explanations, {'A', 'B', 'C'}, 2)
        for rows in ({'B': {'score': 1}}, {'A': {'score': 1}}, {'A': {'score': 3}, 'B': {'score': 1}}):
            with self.subTest(rows=rows), self.assertRaises(self.audit.AuditError):
                self.audit.check_candidate_scores(rows, explanations, {'A', 'B', 'C'}, 1)

    def test_conflict_publication_requires_owner_candidate_and_exact_body_proof(self):
        documents = {'D': {'owner': 'P', 'version': 1, 'expected_text': '기록 서명'}}
        metadata = {'D': {'tags': ['기록']}}
        candidate = {'doc_id': 'D', 'version': 1, 'indexed_version': 1, 'score': 3, 'metadata': metadata['D']}
        span = {'quote': '기록', 'start': 0, 'end': 2, 'signature_evidence': {'quote': '서명', 'start': 3, 'end': 5}}
        conflict = {**candidate, 'evidence': [span]}
        data = {'results': [], 'answer_status': 'ambiguous', 'conflicts': [conflict]}
        self.assertTrue(hasattr(self.audit, 'check_conflicts'), 'Conflict artifact verification missing')
        self.assertEqual(self.audit.check_conflicts(data, documents, 'P', metadata, {'D': candidate}), 2)
        variants = ({**data, 'results': [conflict]}, {**data, 'conflicts': [conflict, conflict]},
                    {**data, 'conflicts': [{**conflict, 'score': 2}]},
                    {**data, 'conflicts': [{**conflict, 'evidence': [{**span, 'source': 'metadata.tags'}]}]},
                    {**data, 'conflicts': [{**conflict, 'evidence': [{**span, 'signature_evidence': {'quote': '기록', 'start': 3, 'end': 5}}]}]})
        for variant in variants:
            with self.subTest(variant=variant), self.assertRaises(self.audit.AuditError):
                self.audit.check_conflicts(variant, documents, 'P', metadata, {'D': candidate})

    def test_absent_semantic_review_cannot_complete_any_semantic_gates(self):
        result = self.audit.review_semantics('current-dev', None, {}, {}, {}, {})
        self.assertFalse(result['available'])
        self.assertIsNone(result['unsupported_evidence_count'])
        self.assertIsNone(result['critical_state_correct'])

    def test_semantic_review_must_cover_all_public_evidence(self):
        bindings = {'paired-results.jsonl': 'a', 'run-input-manifest.json': 'b'}
        tasks = {'T': {'answerability': 'answerable', 'question_form': 'approval_filter'}}
        review = {'schema_version': 1, 'dataset': 'current-dev', 'reviewer': 'reviewer',
                  'independent_from_implementation': True, 'bindings': bindings,
                  'rows': [{'task_id': 'T', 'scope_correct': None,
                            'results': [{'doc_id': 'D', 'evidence': [{'index': 0, 'supported': True,
                                        'critical_fact': True, 'reason': 'Same operation and direction.'}]}]}]}
        results = {'T': [{'doc_id': 'D', 'evidence': [{}, {}]}]}
        with self.assertRaisesRegex(self.audit.AuditError, 'coverage'):
            self.audit.review_semantics('current-dev', review, bindings, tasks, {'T': {}}, results)
        review['rows'][0]['results'][0]['evidence'].append({'index': 1, 'supported': False,
                                                          'critical_fact': False, 'reason': 'Other operation.'})
        result = self.audit.review_semantics('current-dev', review, bindings, tasks, {'T': {}}, results)
        self.assertEqual((result['critical_state_correct'], result['unsupported_evidence_count']), (1, 1))

    def test_semantic_review_wrong_bindings_are_rejected(self):
        review = {'schema_version': 1, 'dataset': 'holdout', 'reviewer': 'reviewer',
                  'independent_from_implementation': True, 'bindings': {'paired-results.jsonl': 'wrong'}}
        with self.assertRaisesRegex(self.audit.AuditError, 'binding'):
            self.audit.review_semantics('holdout', review, {'paired-results.jsonl': 'original'}, {}, {}, {})

    def test_semantic_review_covers_conflicts_without_counting_a_public_answer(self):
        task = {'answerability': 'answerable', 'question_form': 'completion_inquiry'}
        row = {'task_id': 'T', 'scope_correct': None, 'results': []}
        review = {'schema_version': 1, 'dataset': 'current-dev', 'reviewer': 'independent',
                  'independent_from_implementation': True, 'bindings': {}, 'rows': [row]}
        arguments = ('current-dev', review, {}, {'T': task}, {'T': {}}, {'T': []}, {'T': [{'doc_id': 'D', 'evidence': [{}]}]})
        with self.assertRaisesRegex(self.audit.AuditError, 'conflict document coverage'):
            self.audit.review_semantics(*arguments)
        row['conflicts'] = [{'doc_id': 'D', 'evidence': [{'index': 0, 'supported': True,
                            'critical_fact': True, 'reason': 'Shows one side of the conflict.'}]}]
        result = self.audit.review_semantics(*arguments)
        self.assertEqual(result['covered_conflict_evidence'], 1)
        self.assertEqual(result['critical_state_correct'], 0)

    def test_form_diagnostic_rejects_positive_presupposition_and_missing_explanation(self):
        task = {'task_id': 'T', 'question_form': 'completion_inquiry', 'requested_state': None,
                'wrong_target_document_ids': ['D']}
        expected = {'D': {'query_constraints': {'question_mode': 'inquiry', 'state_requirement': None},
                          'state': {'status': 'unknown'}, 'requirement_fit': {'status': 'unknown'}}}
        self.assertTrue(self.audit.check_form(task, expected)['form_correct'])
        self.assertFalse(self.audit.check_form(task, {})['form_correct'])
        expected['D']['query_constraints']['state_requirement'] = 'done'
        expected['D']['state']['status'] = 'supported'
        invalid = self.audit.check_form(task, expected)
        self.assertFalse(invalid['form_correct'])
        self.assertEqual(invalid['wrong_target_checks'], [{'doc_id': 'D', 'status': 'supported'}])

    def test_inventory_rejects_tampered_bytes_and_path_escape(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / 'source.txt'
            path.write_bytes(b'a')
            entry = {'path': 'source.txt', 'sha256': self.audit.digest(path), 'bytes': 1}
            self.assertEqual(self.audit.verify_inventory(root, [entry]), {'source.txt': entry})
            path.write_bytes(b'b')
            with self.assertRaisesRegex(self.audit.AuditError, 'hash'):
                self.audit.verify_inventory(root, [entry])
            with self.assertRaisesRegex(self.audit.AuditError, 'escapes'):
                self.audit.verify_inventory(root, [{**entry, 'path': '../source.txt'}])

    def test_test_report_rejects_counts_with_missing_baseline_or_duplicates(self):
        report = {'success': True, 'passed': 2, 'executed': 2, 'successful_tests': ['existing', 'new'],
                  'failures': [], 'errors': [], 'skipped': []}
        self.assertEqual(self.audit.check_test_report(report, {'existing'}, 2), {'existing', 'new'})
        report['successful_tests'] = ['substitute', 'new']
        with self.assertRaisesRegex(self.audit.AuditError, 'baseline'):
            self.audit.check_test_report(report, {'existing'}, 2)
        report['successful_tests'] = ['existing', 'existing']
        with self.assertRaisesRegex(self.audit.AuditError, 'Duplicate'):
            self.audit.check_test_report(report, {'existing'}, 2)

    def make_provenance(self, root):
        code_path, fixture_path = root / 'run_search_tests.py', root / 'fixture/items.json'
        code_path.write_bytes(b'x')
        fixture_path.parent.mkdir()
        fixture_path.write_bytes(b'[]')
        report = root / 'reports/verification/result.json'
        report.parent.mkdir(parents=True)
        report.write_bytes(b'{"success":true}')
        driver_log = report.parent / 'driver-stdout.txt'
        driver_log.write_bytes(b'OK')
        code_entry = {'path': code_path.name, 'bytes': 1, 'sha256': self.audit.digest(code_path)}
        fixture_entry = {'path': 'fixture/items.json', 'bytes': 2, 'sha256': self.audit.digest(fixture_path)}
        (root / 'reports/initial-copy-manifest.json').write_text(json.dumps({'files': [fixture_entry]}), encoding='utf8')
        proof = {'mode': 'search', 'unchanged': True, 'source_failure': None, 'exit_code': 0,
                 'result_sha256': self.audit.digest(report), 'driver_stdout_sha256': self.audit.digest(driver_log),
                 'started_utc': '2026-11-18T00:00:00+00:00', 'finished_utc': '2026-11-18T00:00:01+00:00',
                 'command': ['python', '-B', '-X', 'utf8', str(code_path), '--output', str(report.parent)],
                 'files': [code_entry, fixture_entry], 'code_paths': [code_path.name]}
        return report, proof, {code_path.name: code_entry}

    def test_test_provenance_rejects_changed_result_and_source(self):
        self.assertTrue(hasattr(self.audit, 'verify_test_provenance'), 'Test provenance verification missing')
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            report, proof, inventory = self.make_provenance(root)
            path = report.parent / 'source-provenance.json'
            path.write_text(json.dumps(proof), encoding='utf8')
            self.assertEqual(self.audit.verify_test_provenance(root, report, 'search', inventory, set(inventory)), path)
            result = report.read_bytes()
            report.write_bytes(b'{"success":false}')
            with self.assertRaisesRegex(self.audit.AuditError, 'result hash'):
                self.audit.verify_test_provenance(root, report, 'search', inventory, set(inventory))
            report.write_bytes(result)
            (root / 'run_search_tests.py').write_bytes(b'y')
            with self.assertRaisesRegex(self.audit.AuditError, 'Inventory hash mismatch'):
                self.audit.verify_test_provenance(root, report, 'search', inventory, set(inventory))

    def test_test_provenance_rejects_missing_fixture_or_wrong_suite(self):
        self.assertTrue(hasattr(self.audit, 'verify_test_provenance'), 'Test provenance verification missing')
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            report, proof, inventory = self.make_provenance(root)
            path = report.parent / 'source-provenance.json'
            for changes, message in (({'files': proof['files'][:1]}, 'coverage'), ({'mode': 'service'}, 'suite')):
                with self.subTest(changes=changes):
                    path.write_text(json.dumps({**proof, **changes}), encoding='utf8')
                    with self.assertRaisesRegex(self.audit.AuditError, message):
                        self.audit.verify_test_provenance(root, report, 'search', inventory, set(inventory))

    def test_fresh_authoring_seal_checks_the_current_build_and_first_open(self):
        self.assertTrue(hasattr(self.audit, 'verify_fresh_authoring'), 'Fresh authoring verification missing')
        with TemporaryDirectory() as temp:
            root = Path(temp)
            reports = root / 'reports'
            reports.mkdir()
            active = root / 'holdout-v2/authoring'
            active.mkdir(parents=True)
            qa = active / 'qa-review.json'
            qa.write_bytes(b'{}')
            build = {'passed': True, 'documents': 36, 'tasks': 72, 'authoring_directory': 'holdout-v2/authoring',
                     'qa_sha256': self.audit.digest(qa), 'created_utc': '2026-11-18T00:00:02+00:00'}
            build_path = reports / 'closure-input-build.json'
            build_path.write_text(json.dumps(build), encoding='utf8')
            first = {'first_root_semantic_access': True, 'code_seal_sha256': 'code',
                     'authoring_directory': build['authoring_directory'], 'opened_utc': '2026-11-18T00:00:01+00:00'}
            first_path = reports / 'closure-holdout-first-open.json'
            first_path.write_text(json.dumps(first), encoding='utf8')
            files, _, _ = self.audit.verify_fresh_authoring(root, self.audit.digest(build_path), 'code')
            self.assertEqual(files, {'holdout-v2/authoring/qa-review.json'})
            first['authoring_directory'] = 'holdout/authoring'
            first_path.write_text(json.dumps(first), encoding='utf8')
            with self.assertRaisesRegex(self.audit.AuditError, 'first-open'):
                self.audit.verify_fresh_authoring(root, self.audit.digest(build_path), 'code')


if __name__ == '__main__':
    unittest.main()
