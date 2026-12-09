"""Reproduce independent-review blockers using synthetic artifacts only."""
import copy
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import closure_artifacts as artifacts
import closure_audit as audit
import closure_input_validation as inputs_tool
import test_generation_preflight as preflight_tests


class InternalIdentityHintTests(unittest.TestCase):
    def setUp(self):
        self.fixture = preflight_tests.GenerationPreflightTests(methodName='runTest')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)

    def with_evidence(self):
        source, metadata, tasks, catalog, focus = self.fixture.inputs()
        catalog['entries'] = [{'evidence_id': 'EG001', 'doc_id': 'BC001', 'business_id': 'BE1',
            'quote': source['documents'][0]['text'], 'operation': '합성 검사', 'action': 'completion', 'state': 'done'}]
        return source, metadata, tasks, catalog, focus

    def test_any_document_owner_question_evidence_or_other_internal_id_is_forbidden_in_body(self):
        original = self.with_evidence()
        for token in ('BC002', 'P02', 'BD001', 'EG001', 'EG002', 'AD2', 'BE2', 'ＢＣ００２', 'bc002'):
            changed = copy.deepcopy(original)
            changed[0]['documents'][0]['text'] += ' 내부 힌트 '+token
            with self.subTest(token=token), self.assertRaisesRegex(AssertionError, 'Internal identity hint'):
                inputs_tool.validate_inputs(*changed)

    def test_all_internal_id_categories_are_forbidden_in_searchable_metadata(self):
        original = self.with_evidence()
        for field in ('title', 'tags'):
            for token in ('BC002', 'P02', 'BD001', 'EG001', 'EG002', 'AD2', 'BE2'):
                changed = copy.deepcopy(original)
                response = changed[1][0]['recorded_ai_response']
                if field == 'title':
                    response[field] = '내부 힌트 '+token
                else:
                    response[field][0] = token
                with self.subTest(field=field, token=token), self.assertRaisesRegex(AssertionError, 'Internal identity hint'):
                    inputs_tool.validate_inputs(*changed)

    def test_structured_annotation_references_remain_allowed(self):
        values = self.with_evidence()
        values[1][0]['grounding'] = {'doc_id': 'BC001', 'evidence_id': 'EG001'}
        self.assertTrue(inputs_tool.validate_inputs(*values)['annotations']['passed'])

    def test_ordinary_longer_ascii_words_are_not_mistaken_for_internal_identifiers(self):
        values = self.with_evidence()
        values[0]['documents'][0]['text'] += ' 가상 ROAD12 모델 안내.'
        values[1][0]['recorded_ai_response']['title'] = '가상 ROAD12 모델'
        self.assertTrue(inputs_tool.validate_inputs(*values)['annotations']['passed'])

    def test_actual_qa_preflight_rejects_cross_document_hint_even_with_rebound_qa_hashes(self):
        self.assertEqual(0, self.fixture.run_cli('clean-qa-control.json', '--qa-provenance')[0])
        folder = self.fixture.folder
        source_path = folder/'documents-raw.json'
        source = artifacts.load(source_path)
        source['documents'][0]['text'] += ' 내부 힌트 BC002'
        source_path.write_text(json.dumps(source), encoding='utf8')
        manifest_path = folder/'qa-blind-manifest.json'
        manifest = artifacts.load(manifest_path)
        manifest['raw_files']['documents-raw.json'] = artifacts.sha(source_path)
        manifest_path.write_text(json.dumps(manifest), encoding='utf8')
        first_path = folder/'qa-first-pass.json'
        first = artifacts.load(first_path)
        first['documents_sha256'] = artifacts.sha(source_path)
        first_path.write_text(json.dumps(first), encoding='utf8')
        review_path = folder/'qa-review.json'
        review = artifacts.load(review_path)
        review['raw_files']['documents-raw.json'] = artifacts.sha(source_path)
        review['first_pass_sha256'] = artifacts.sha(first_path)
        review_path.write_text(json.dumps(review), encoding='utf8')
        status, report, stdout = self.fixture.run_cli('hinted-qa-control.json', '--qa-provenance')
        self.assertEqual(1, status, 'Cross-document hint passed actual preflight with valid QA provenance')
        self.assertIn('Internal identity hint', report['traceback'])
        self.assertNotIn('BC002', stdout)


class ActualHoldoutAuditAttemptTests(unittest.TestCase):
    def setUp(self):
        self.area = tempfile.TemporaryDirectory()
        self.addCleanup(self.area.cleanup)
        self.root = Path(self.area.name).resolve()
        self.run = self.root/'reports/saved-holdout'
        self.run.mkdir(parents=True)
        artifacts.write(self.run/'run-input-manifest.json', {'dataset': 'holdout', 'files': []})
        (self.run/'paired-results.jsonl').write_text('', encoding='utf8')

    def call(self, output, dataset='holdout'):
        argv = ['closure_audit.py', '--dataset', dataset, '--run', str(self.run),
                '--tests', str(self.root/'reports/tests.json'), '--service-tests', str(self.root/'reports/service.json'),
                '--preservation', '--output', str(self.root/'reports'/output)]
        with mock.patch.object(audit, 'ROOT', self.root), mock.patch('sys.argv', argv), redirect_stdout(StringIO()):
            return audit.main()

    def test_failed_actual_holdout_audit_claims_once_and_blocks_second_output_before_analysis(self):
        with mock.patch.object(audit, 'audit_run', wraps=audit.audit_run) as analyzed:
            self.assertEqual(1, self.call('audit-first.json'))
            self.assertEqual(1, analyzed.call_count)
            with self.assertRaises(FileExistsError):
                self.call('audit-second.json')
            self.assertEqual(1, analyzed.call_count, 'Second invocation reached artifact analysis')
        self.assertTrue((self.root/'reports/audit-first.json').is_file())
        self.assertFalse((self.root/'reports/audit-second.json').exists())
        marker = artifacts.load(self.root/'reports/closure-holdout-audit-attempt.json')
        self.assertEqual('reports/saved-holdout', marker['run'])
        self.assertEqual('reports/audit-first.json', marker['output'])
        self.assertEqual(artifacts.sha(self.run/'paired-results.jsonl'), marker['bindings']['paired_results']['sha256'])

    def test_existing_claim_blocks_even_a_different_run_without_inspecting_its_results(self):
        artifacts.write(self.root/'reports/closure-holdout-audit-attempt.json', {'claimed': 'earlier'})
        self.run = self.root/'reports/another-holdout-with-no-inputs'
        with mock.patch.object(audit, 'audit_run', wraps=audit.audit_run) as analyzed:
            with self.assertRaises(FileExistsError):
                self.call('different-run.json')
            analyzed.assert_not_called()

    def test_development_audits_are_repeatable_even_after_a_fresh_audit_claim(self):
        marker = self.root/'reports/closure-holdout-audit-attempt.json'
        artifacts.write(marker, {'claimed': 'earlier actual holdout'})
        before = marker.read_bytes()
        self.assertEqual(1, self.call('dev-audit-first.json', 'expanded-dev'))
        self.assertEqual(1, self.call('dev-audit-second.json', 'expanded-dev'))
        self.assertEqual(before, marker.read_bytes())
        self.assertTrue((self.root/'reports/dev-audit-second.json').is_file())

    def test_readonly_saved_artifact_checker_does_not_claim_or_consume_an_actual_audit(self):
        marker = self.root/'reports/closure-holdout-audit-attempt.json'
        artifacts.write(marker, {'claimed': 'preserved actual audit'})
        before = marker.read_bytes()
        for _ in range(2):
            with self.assertRaises(audit.AuditError):
                audit.audit_run(self.root, self.run, 'holdout', {'gates': {}}, semantic_review=None,
                    tests=self.root/'reports/tests.json', service_tests=self.root/'reports/service.json',
                    regression_proof=None, preservation=False)
        self.assertEqual(before, marker.read_bytes())


if __name__ == '__main__':
    unittest.main()
