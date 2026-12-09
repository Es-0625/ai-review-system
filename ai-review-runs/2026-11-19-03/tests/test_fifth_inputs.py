"""Synthetic BG/BH contract checks, independent of all blind semantic contents."""
import copy
from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
import re
import unittest
from unittest import mock

import closure_artifacts as artifacts
import test_generation_harness as inherited


def promote_synthetic_authoring(folder):
    """Rename temporary generation-three fixtures and rebind their synthetic QA."""
    from closure_qa_check import RAW, REVIEWED
    prefixes = {'BC': 'BG', 'BD': 'BH', 'AD': 'AF', 'BE': 'BI', 'EG': 'EI'}
    for path in folder.glob('*.json'):
        text = path.read_text(encoding='utf8')
        text = re.sub(r'\b(?:BC[0-9]{3}|BD[0-9]{3}|AD[1-6]|BE[1-6]|EG[0-9]{3})\b',
                      lambda match: prefixes[match[0][:2]]+match[0][2:], text)
        text = text.replace('P1R-LOCAL-CLOSURE-HOLDOUT-3', 'P1R-LOCAL-CLOSURE-HOLDOUT-5')
        path.write_text(text, encoding='utf8')
    raw = {name: artifacts.sha(folder/name) for name in RAW}
    blind = artifacts.sha(folder/'queries-blind.json')
    manifest = artifacts.load(folder/'qa-blind-manifest.json')
    manifest.update(raw_files=raw, blind_sha256=blind)
    (folder/'qa-blind-manifest.json').write_text(json.dumps(manifest), encoding='utf8')
    first = artifacts.load(folder/'qa-first-pass.json')
    first.update(blind_sha256=blind, documents_sha256=raw['documents-raw.json'])
    (folder/'qa-first-pass.json').write_text(json.dumps(first), encoding='utf8')
    review = artifacts.load(folder/'qa-review.json')
    review.update(raw_files=raw, reviewed_files={name: artifacts.sha(folder/name) for name in REVIEWED},
                  first_pass_sha256=artifacts.sha(folder/'qa-first-pass.json'))
    (folder/'qa-review.json').write_text(json.dumps(review), encoding='utf8')


class FifthInputTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_fifth'), 'Fifth input generation is missing')
        import closure_input_validation
        self.validator = closure_input_validation
        self.fixture = inherited.GenerationContractTests(methodName='runTest')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        self.fixture.create_synthetic_authoring()
        self.folder = self.root/'holdout/authoring'
        self.legacy_inputs = self.inputs()
        promote_synthetic_authoring(self.folder)
        self.fixture.save('reports/fifth-parent.json', {'synthetic': 'select generation five'})

    def inputs(self):
        return (artifacts.load(self.folder/'documents-raw.json'),
                artifacts.load(self.folder/'metadata-raw.json')['rows'],
                artifacts.load(self.folder/'queries-reviewed.json')['rows'],
                artifacts.load(self.folder/'evidence-catalog-reviewed.json'),
                artifacts.load(self.folder/'task-focus-reviewed.json')['rows'])

    def run_cli(self, output, *args):
        import preflight_inputs
        with mock.patch.object(preflight_inputs, 'ROOT', self.root), \
             mock.patch('sys.argv', ['preflight_inputs.py', '--output', output, *args]), redirect_stdout(StringIO()):
            status = preflight_inputs.main()
        return status, artifacts.load(self.folder/output)

    def test_generation_five_is_explicit_and_legacy_default_remains_compatible(self):
        self.assertEqual(72, self.validator.validate_inputs(*self.inputs(), generation=5)['counts']['tasks'])
        self.assertEqual(72, self.validator.validate_inputs(*self.legacy_inputs)['counts']['tasks'])
        with self.assertRaises(AssertionError):
            self.validator.validate_inputs(*self.legacy_inputs, generation=5)
        with self.assertRaises(AssertionError):
            self.validator.validate_inputs(*self.inputs(), generation=4)

    def test_all_fifth_namespaces_seed_and_dataset_are_registered(self):
        import closure_fifth
        self.assertEqual((2026111903, 'P1R-LOCAL-CLOSURE-HOLDOUT-5'), (closure_fifth.FRESH_SEED, closure_fifth.FRESH_DATASET))
        for mode in ('document', 'task', 'family', 'business', 'evidence', 'dataset'):
            source, metadata, tasks, catalog, focus = copy.deepcopy(self.inputs())
            if mode == 'document':
                source['documents'][0]['doc_id'] = 'BE001'
            elif mode == 'task':
                tasks[0]['task_id'] = 'BF001'
            elif mode == 'family':
                source['documents'][0]['family_id'] = 'AE1'
            elif mode == 'business':
                catalog['businesses'][0]['business_id'] = 'BG1'
            elif mode == 'evidence':
                catalog['entries'] = [{'evidence_id': 'EH001', 'doc_id': 'BG001', 'business_id': 'BI1',
                    'quote': source['documents'][0]['text'], 'operation': 'fixture operation', 'action': 'completion', 'state': 'done'}]
            else:
                source['dataset'] = 'P1R-LOCAL-CLOSURE-HOLDOUT-4'
            with self.subTest(mode=mode), self.assertRaises((AssertionError, ValueError)):
                self.validator.validate_inputs(source, metadata, tasks, catalog, focus, generation=5)

    def test_nfkc_case_and_particle_internal_hints_cannot_evade_body_metadata_or_query_checks(self):
        for target in ('body', 'metadata', 'query'):
            for value in ('BG001', 'bh001', 'AF1', 'BI1', 'EI001', 'Ｐ０１', 'ＢＧ０３６', 'ＥＩ９９９'):
                source, metadata, tasks, catalog, focus = copy.deepcopy(self.inputs())
                if target == 'body':
                    source['documents'][0]['text'] += ' '+value+'의 가상 내용'
                elif target == 'metadata':
                    metadata[0]['recorded_ai_response']['title'] = value+'의 가상 내용'
                else:
                    tasks[0]['query'] = value+'의 가상 내용'
                with self.subTest(target=target, value=value), self.assertRaisesRegex(AssertionError, 'identity hint'):
                    self.validator.validate_inputs(source, metadata, tasks, catalog, focus, generation=5)

    def test_bare_document_query_missing_row_and_owner_coverage_are_rejected(self):
        for mode in ('stopword', 'task', 'metadata', 'focus', 'owner'):
            source, metadata, tasks, catalog, focus = copy.deepcopy(self.inputs())
            if mode == 'stopword':
                tasks[0]['query'] = ' \t 문서 \n 문서 '
            elif mode == 'task':
                tasks.pop()
            elif mode == 'metadata':
                metadata.pop()
            elif mode == 'focus':
                focus.pop()
            else:
                source['documents'][0]['owner'] = 'P02'
            with self.subTest(mode=mode), self.assertRaises((AssertionError, ValueError)):
                self.validator.validate_inputs(source, metadata, tasks, catalog, focus, generation=5)

    def test_actual_preflight_uses_same_generation_five_validator_with_864_qa_decisions(self):
        import closure_build, preflight_inputs
        self.assertIs(self.validator.validate_inputs, closure_build.validate_inputs)
        self.assertIs(self.validator.validate_inputs, preflight_inputs.validate_inputs)
        status, report = self.run_cli('fifth-preflight.json', '--qa-provenance')
        self.assertEqual(0, status)
        self.assertTrue(report['passed'])
        self.assertEqual((0, 0, 0), (report['search_calls'], report['service_calls'], report['score_calls']))
        self.assertEqual(864, report['qa_provenance']['candidate_decisions'])
        self.assertFalse((self.root/'holdout/bundle').exists())

    def test_fifth_qa_cannot_skip_first_pass_or_any_candidate_judgment(self):
        original = artifacts.load(self.folder/'qa-review.json')
        for mode in ('first_pass', 'matrix'):
            value = copy.deepcopy(original)
            if mode == 'first_pass':
                value['first_pass_sha256'] = '0'*64
            else:
                value['candidate_judgments'].pop()
            (self.folder/'qa-review.json').write_text(json.dumps(value), encoding='utf8')
            status, report = self.run_cli('fifth-bad-'+mode+'.json', '--qa-provenance')
            self.assertEqual(1, status)
            self.assertFalse(report['passed'])

    def test_preflight_is_exclusive_and_alternate_raw_inputs_cannot_certify_qa(self):
        self.assertEqual(0, self.run_cli('fifth-exclusive.json')[0])
        with self.assertRaises(FileExistsError):
            self.run_cli('fifth-exclusive.json')
        status, report = self.run_cli('fifth-raw-qa.json', '--queries', 'queries-raw.json',
            '--catalog', 'evidence-catalog-raw.json', '--focus', 'task-focus-raw.json', '--qa-provenance')
        self.assertEqual(1, status)
        self.assertFalse(report['passed'])


if __name__ == '__main__':
    unittest.main()
