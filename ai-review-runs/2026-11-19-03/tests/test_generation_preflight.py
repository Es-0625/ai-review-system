"""Author-side generation-three preflight; never opens actual fresh authoring."""
import copy
from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest import mock

import closure_artifacts as artifacts
import test_generation_harness as harness


class GenerationPreflightTests(unittest.TestCase):
    def setUp(self):
        self.fixture = harness.GenerationContractTests(methodName='runTest')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.folder = self.root/'holdout/authoring'
        self.fixture.create_synthetic_authoring()

    def inputs(self):
        return (artifacts.load(self.folder/'documents-raw.json'),
                artifacts.load(self.folder/'metadata-raw.json')['rows'],
                artifacts.load(self.folder/'queries-reviewed.json')['rows'],
                artifacts.load(self.folder/'evidence-catalog-reviewed.json'),
                artifacts.load(self.folder/'task-focus-reviewed.json')['rows'])

    def validator(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_input_validation'),
                             'Shared generation-three input validator is missing')
        import closure_input_validation
        return closure_input_validation

    def run_cli(self, output, *args):
        import preflight_inputs
        stdout = StringIO()
        with mock.patch.object(preflight_inputs, 'ROOT', self.root), \
             mock.patch('sys.argv', ['preflight_inputs.py', '--output', output, *args]), redirect_stdout(stdout):
            status = preflight_inputs.main()
        return status, artifacts.load(self.folder/output), stdout.getvalue()

    def test_generation_three_author_preflight_accepts_current_contract(self):
        status, report, stdout = self.run_cli('synthetic-preflight.json')
        self.assertEqual(0, status, 'Valid BC/BD/AD generation-three authoring was rejected')
        self.assertTrue(report['passed'])
        self.assertEqual({'documents': 36, 'metadata': 36, 'tasks': 72, 'answerable': 60, 'unanswerable': 12}, report['counts'])
        self.assertEqual((0, 0, 0), (report['search_calls'], report['service_calls'], report['score_calls']))
        self.assertNotIn('가상자료', stdout)

    def test_build_and_preflight_share_the_same_pure_input_validator(self):
        validator = self.validator()
        import closure_build
        import preflight_inputs
        self.assertIs(validator.validate_inputs, preflight_inputs.validate_inputs)
        self.assertIs(validator.validate_inputs, closure_build.validate_inputs)
        result = validator.validate_inputs(*self.inputs())
        self.assertEqual(72, result['counts']['tasks'])
        self.assertTrue(result['annotations']['passed'])

    def test_legacy_source_api_remains_unchanged_and_accepts_legacy_ids(self):
        from build_holdout import DATASET_ID, validate, validate_source_identity
        source, metadata, tasks, catalog, _ = self.inputs()
        value = json.dumps([source, metadata, tasks, catalog], ensure_ascii=False)
        for before, after in [('BC', 'AW'), ('BD', 'AX'), ('AD', 'AA'), ('BE', 'BAA')]:
            value = value.replace(before, after)
        source, metadata, tasks, catalog = json.loads(value)
        source['dataset'] = DATASET_ID
        validate_source_identity(source, catalog)
        self.assertEqual(72, validate(source['documents'], metadata, tasks)['tasks'])

    def test_shared_validator_rejects_wrong_dataset_and_identifier_generations(self):
        validator = self.validator()
        inputs = self.inputs()
        for mode in ('dataset', 'fictional', 'document', 'task', 'family', 'business', 'evidence'):
            source, metadata, tasks, catalog, focus = copy.deepcopy(inputs)
            if mode == 'dataset':
                source['dataset'] = 'P1R-SIGNED-RECORD-AUTHORITY-HOLDOUT-1'
            elif mode == 'fictional':
                source['fictional'] = False
            elif mode == 'document':
                source['documents'][0]['doc_id'] = 'AW001'
            elif mode == 'task':
                tasks[0]['task_id'] = 'AX001'
            elif mode == 'family':
                source['documents'][0]['family_id'] = 'AA1'
            elif mode == 'business':
                catalog['businesses'][0]['business_id'] = 'BAA1'
            else:
                catalog['entries'] = [{'evidence_id': 'EAA001', 'doc_id': 'BC001', 'business_id': 'BE1',
                    'quote': source['documents'][0]['text'], 'operation': 'fixture operation', 'action': 'completion', 'state': 'done'}]
            with self.subTest(mode=mode), self.assertRaises((AssertionError, ValueError)):
                validator.validate_inputs(source, metadata, tasks, catalog, focus)

    def test_shared_validator_preserves_owner_gold_metadata_form_and_scope_controls(self):
        validator = self.validator()
        inputs = self.inputs()
        for mode in ('owner', 'gold', 'metadata', 'hint', 'form', 'scope', 'ambiguous', 'wrong_target', 'empty_query'):
            source, metadata, tasks, catalog, focus = copy.deepcopy(inputs)
            if mode == 'owner':
                tasks[0]['actor'] = 'P02'
            elif mode == 'gold':
                tasks[0]['accepted_document_ids'] = ['BC013']
            elif mode == 'metadata':
                metadata[0]['recorded_ai_response']['tags'] = ['하나']
            elif mode == 'hint':
                metadata[0]['recorded_ai_response']['title'] = 'BC001 정답'
            elif mode == 'form':
                tasks[0]['requested_state'] = 'approved'
            elif mode == 'scope':
                del focus[2]['requested_scope']
            elif mode == 'ambiguous':
                tasks[8]['accepted_document_ids'].pop()
            elif mode == 'wrong_target':
                tasks[0]['wrong_target_document_ids'] = ['BC002']
            else:
                tasks[0]['query'] = '문서'
            with self.subTest(mode=mode), self.assertRaises((AssertionError, ValueError)):
                validator.validate_inputs(source, metadata, tasks, catalog, focus)

    def test_qa_provenance_uses_current_qa_review_without_legacy_gold_review(self):
        self.assertFalse((self.folder/'gold-review.json').exists())
        status, report, _ = self.run_cli('synthetic-qa-preflight.json', '--qa-provenance')
        self.assertEqual(0, status, 'Current qa-review.json provenance was rejected')
        self.assertTrue(report['qa_provenance']['passed'])
        self.assertEqual(864, report['qa_provenance']['candidate_decisions'])

    def test_qa_provenance_rejects_tampered_first_pass_and_incomplete_matrix(self):
        review_path = self.folder/'qa-review.json'
        original = artifacts.load(review_path)
        for index, mode in enumerate(('first_hash', 'missing_judgment')):
            review = copy.deepcopy(original)
            if mode == 'first_hash':
                review['first_pass_sha256'] = '0'*64
            else:
                review['candidate_judgments'].pop()
            review_path.write_text(json.dumps(review), encoding='utf8')
            status, report, stdout = self.run_cli(f'synthetic-bad-qa-{index}.json', '--qa-provenance')
            self.assertEqual(1, status)
            self.assertFalse(report['passed'])
            self.assertNotIn('Traceback', stdout)

    def test_raw_preflight_is_allowed_but_qa_cannot_certify_an_alternate_selection(self):
        raw = ('--queries', 'queries-raw.json', '--catalog', 'evidence-catalog-raw.json', '--focus', 'task-focus-raw.json')
        self.assertEqual(0, self.run_cli('synthetic-raw.json', *raw)[0])
        status, report, _ = self.run_cli('synthetic-raw-qa.json', *raw, '--qa-provenance')
        self.assertEqual(1, status)
        self.assertFalse(report['passed'])

    def test_preflight_reports_remain_exclusive_and_new_paths_are_sealed(self):
        self.assertEqual(0, self.run_cli('synthetic-exclusive.json')[0])
        with self.assertRaises(FileExistsError):
            self.run_cli('synthetic-exclusive.json')
        actual = Path(__file__).resolve().parents[1]
        paths = {path.relative_to(actual).as_posix() for path in artifacts.code_files(actual)}
        self.assertTrue({'preflight_inputs.py', 'closure_input_validation.py', 'tests/test_generation_preflight.py'} <= paths)


if __name__ == '__main__':
    unittest.main()
