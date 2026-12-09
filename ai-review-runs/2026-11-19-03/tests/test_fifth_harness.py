"""Fifth-generation boundaries exercised only in temporary synthetic roots."""
import copy
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import importlib.util
from io import StringIO
import json
from pathlib import Path
import shutil
import sys
import unittest
from unittest import mock

import closure_artifacts as artifacts
import closure_audit as audit
import closure_continuation as continuation
import test_successor_harness as inherited


class FifthContractTests(unittest.TestCase):
    entries = inherited.SuccessorContractTests.entries
    save = inherited.SuccessorContractTests.save
    parent_save = inherited.SuccessorContractTests.parent_save
    refresh_development = inherited.SuccessorContractTests.refresh_development
    seal = inherited.SuccessorContractTests.seal
    materialize_protocol = inherited.SuccessorContractTests.materialize_protocol

    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_fifth'),
                             'Fifth-development generation contract is missing')
        import closure_fifth
        self.fifth = self.successor = closure_fifth
        previous = inherited.SuccessorContractTests(methodName='runTest')
        previous.setUp()
        self.addCleanup(previous.doCleanups)
        self.fixture = previous.fixture
        self.parent = previous.root
        self.root = self.parent.parent/'2026-11-19-03'
        shutil.copytree(self.parent, self.root)
        for name in ('closure_fifth.py', 'closure_trial.py', 'closure_audit.py', 'closure_verify_tests.py',
                     'tests/test_fifth_harness.py', 'tests/test_fifth_inputs.py'):
            self.save(name, '# synthetic fifth source: '+name+'\n')
        for name in ('bundle/tasks.json', 'annotations/task-focus.json',
                     *(f'bundle/synthetic-{i:02d}.json' for i in range(41))):
            path = self.save('refinement-dev/'+name, {'synthetic': 'unchanged exposed input'})
            destination = self.parent/'holdout'/name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        search = artifacts.load(self.parent/'reports/parent1901-inherited-tests.json')
        search['successful_tests'] += [f'parent1902-added-{i}' for i in range(46)]
        search.update(executed=1241, passed=1241)
        service = artifacts.load(self.parent/'reports/parent1901-inherited-service-tests.json')
        refs = {}
        for label, folder, report in (('tests', 'final-search-fixture', search),
                                      ('service_tests', 'final-service-fixture', service)):
            path = self.parent_save('reports/'+folder+'/result.json', report)
            refs[label] = {'path': path.relative_to(self.parent).as_posix(), 'sha256': artifacts.sha(path)}
        self.save('reports/parent1902-inherited-tests.json', search)
        self.save('reports/parent1902-inherited-service-tests.json', service)
        self.parent_save('reports/closure-code-seal.json', {
            'files': self.entries(artifacts.code_files(self.parent), self.parent), 'references': refs})
        self.parent_save('reports/closure-input-seal.json', {
            'files': self.entries([p for p in (self.parent/'holdout').rglob('*') if p.is_file()], self.parent)})
        self.parent_save('reports/holdout-01/paired-results.jsonl', json.dumps({
            'task_id': 'BF-synthetic', 'body': {'response': {'ok': True}},
            'metadata': {'response': {'ok': True}}})+'\n')
        self.parent_save('reports/closure-holdout-audit-attempt.json', {'dataset': 'holdout'})
        self.parent_save('reports/holdout-audit-01.json', {'dataset': 'holdout', 'passed': False,
            'actual_audit_attempt': {'path': 'reports/closure-holdout-audit-attempt.json',
                'sha256': artifacts.sha(self.parent/'reports/closure-holdout-audit-attempt.json')}})
        for name in ('README.md', 'DEVELOPMENT.md'):
            self.parent_save(name, 'Synthetic finalized failure record.\n')
        for name in ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
            self.save('reports/parent1902-'+name, (self.parent/name).read_text(encoding='utf8'))
        self.save('reports/fifth-parent.json', {
            'parent': '2026-11-19-02', 'dataset': 'refinement-dev', 'source_dataset': 'holdout',
            'source_run': 'reports/holdout-01', 'inherited_search_tests': 1241, 'inherited_service_tests': 61,
            'parent_code_seal_sha256': artifacts.sha(self.parent/'reports/closure-code-seal.json'),
            'parent_input_seal_sha256': artifacts.sha(self.parent/'reports/closure-input-seal.json')})
        ledger = self.entries([p for p in self.parent.rglob('*') if p.is_file()], self.root.parents[1])
        ledger_path = self.save('reports/parent1902-artifact-ledger.json', ledger)
        self.save('reports/parent1902-artifact-summary.json', {'files': len(ledger), 'ledger_sha256': artifacts.sha(ledger_path)})
        anchors = mock.patch.multiple(self.fifth, FIXED_PARENT_COUNT=len(ledger), FIXED_PARENT_SHA256=artifacts.sha(ledger_path))
        anchors.start()
        self.addCleanup(anchors.stop)
        self.contract = {**previous.contract, 'development_datasets': list(self.fifth.DEVELOPMENT_DATASETS),
                         'fresh_dataset': 'P1R-LOCAL-CLOSURE-HOLDOUT-5', 'seed': 2026111903}
        self.save('reports/fifth-contract-freeze.json', self.contract)
        self.code = self.entries(artifacts.code_files(self.root))
        self.paths = {key: self.root/path.relative_to(self.parent) for key, path in previous.paths.items()}
        self.paths.update({key: self.root/name for key, name in self.fifth.PARENT_REFERENCES.items()})
        self.paths['fifth_contract'] = self.root/'reports/fifth-contract-freeze.json'
        self.reviews = [artifacts.load(self.paths[role]) for role in ('spec', 'quality')]
        self.refresh_development()
        search['successful_tests'].append('new-fifth-test')
        search.update(executed=1242, passed=1242)
        for label, mode, report in [('tests', 'search', search), ('service_tests', 'service', service)]:
            folder = self.paths[label].parent
            self.save(self.paths[label].relative_to(self.root), report)
            proof_path = self.paths[label+'_provenance']
            proof = artifacts.load(proof_path)
            proof.update(result_sha256=artifacts.sha(self.paths[label]), files=self.code,
                code_paths=[row['path'] for row in self.code], command=[sys.executable, '-B', '-X', 'utf8',
                    str(self.root/('run_search_tests.py' if mode == 'search' else 'service/run_tests.py')),
                    '--output', str(folder)])
            self.save(proof_path.relative_to(self.root), proof)

    def validate(self, seal=None):
        return self.fifth.validate_generation_seal(self.root, seal or self.seal())

    def code_cli(self, omit=None):
        import closure_seal
        args = ['closure_seal.py', 'code', '--tests', str(self.paths['tests'].parent),
                '--service-tests', str(self.paths['service_tests'].parent),
                '--spec', str(self.paths['spec']), '--quality', str(self.paths['quality'])]
        for prefix in self.fifth.DEVELOPMENT_PREFIXES.values():
            if prefix != omit:
                args += ['--'+prefix, str(self.paths[prefix+'_manifest'].parent),
                         '--'+prefix+'-audit', str(self.paths[prefix+'_audit'])]
        with mock.patch.object(artifacts, 'ROOT', self.root), mock.patch.object(closure_seal, 'ROOT', self.root), \
             mock.patch('sys.argv', args), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            closure_seal.main()

    def test_five_exact_approvals_latest_ids_and_parent_sources_allow_code_freeze(self):
        result = self.validate()
        self.assertEqual((1241, 61), (result['parent1902_search_tests'], result['parent1902_service_tests']))
        self.assertEqual(set(self.fifth.DEVELOPMENT_DATASETS), set(result['development']))
        self.assertEqual(43, self.fifth.verify_generation_parent(self.root)['refinement_files'])
        self.code_cli()
        refs = artifacts.load(self.root/'reports/closure-code-seal.json')['references']
        self.assertIn('refinement_audit', refs)
        self.assertIn('parent1901_ledger', refs)
        self.assertIn('parent1902_ledger', refs)

    def test_real_root_and_each_marker_select_fifth_without_downgrade(self):
        self.assertIs(self.fifth, self.fifth.active_generation(Path(self.fifth.__file__).resolve().parent))
        for name in ('fifth-parent.json', 'fifth-contract-freeze.json'):
            (self.root/'reports'/name).unlink()
        with mock.patch.object(self.fifth, 'SOURCE_ROOT', self.root):
            self.assertIs(self.fifth, self.fifth.active_generation(self.root))
            with self.assertRaises((AssertionError, ValueError, OSError)):
                self.validate()

    def test_cli_cannot_omit_any_one_of_the_five_developments(self):
        for prefix in self.fifth.DEVELOPMENT_PREFIXES.values():
            with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                self.code_cli(omit=prefix)
            self.assertFalse((self.root/'reports/closure-code-seal.json').exists())

    def test_every_development_and_parent_contract_reference_is_mandatory(self):
        for prefix in self.fifth.DEVELOPMENT_PREFIXES.values():
            for suffix in ('_manifest', '_paired', '_audit'):
                seal = self.seal()
                del seal['references'][prefix+suffix]
                with self.subTest(reference=prefix+suffix), self.assertRaises((AssertionError, ValueError)):
                    self.validate(seal)
        for name in ('refinement_development', 'fifth_contract', 'successor_contract',
                     'generation_contract', *self.fifth.PARENT_REFERENCES):
            seal = self.seal()
            del seal['references'][name]
            with self.subTest(reference=name), self.assertRaises((AssertionError, ValueError)):
                self.validate(seal)

    def test_fifth_approval_candidate_dataset_full_source_map_and_reviewers_are_bound(self):
        for role in ('spec', 'quality'):
            path = self.paths[role]
            original = artifacts.load(path)
            for field, value in [('refinement_candidate', 'other'), ('refinement_dataset', 'holdout'),
                                 ('refinement_approval_bindings', original['recovery_approval_bindings']),
                                 ('independent_from_implementation', False), ('reviewer', self.reviews[1 if role == 'spec' else 0]['reviewer'])]:
                self.save(path.relative_to(self.root), {**original, field: value})
                with self.subTest(role=role, field=field), self.assertRaises((AssertionError, ValueError)):
                    self.validate()
            modified = copy.deepcopy(original)
            modified['refinement_approval_bindings']['code_sha256'].pop(next(iter(modified['refinement_approval_bindings']['code_sha256'])))
            self.save(path.relative_to(self.root), modified)
            with self.assertRaises((AssertionError, ValueError)):
                self.validate()
            self.save(path.relative_to(self.root), original)

    def test_each_development_failure_unavailable_and_missing_gate_block_freeze(self):
        for prefix in self.fifth.DEVELOPMENT_PREFIXES.values():
            path = self.paths[prefix+'_audit']
            original = artifacts.load(path)
            for field, value in [('passed', False), ('numeric_passed', False), ('semantic_available', False), ('gates', {}), ('bindings', {})]:
                self.save(path.relative_to(self.root), {**original, field: value})
                with self.subTest(prefix=prefix, field=field), self.assertRaises((AssertionError, ValueError)):
                    self.validate()
            self.save(path.relative_to(self.root), original)

    def test_new_source_or_changed_output_input_and_snapshot_cannot_be_approved(self):
        for path in (self.paths['refinement_paired'], self.root/'refinement-dev/bundle/tasks.json',
                     self.paths['refinement_manifest']):
            original = path.read_bytes()
            path.write_bytes(original+b' ')
            with self.subTest(path=path.name), self.assertRaises((AssertionError, ValueError)):
                self.validate()
            path.write_bytes(original)
        frozen = self.seal()
        self.save('service/doc_service/unapproved.py', '# synthetic unapproved code\n')
        with self.assertRaises((AssertionError, ValueError)):
            self.validate(frozen)

    def test_unfinished_parent_anchor_blocks_real_approval(self):
        for field in ('FIXED_PARENT_COUNT', 'FIXED_PARENT_SHA256'):
            with mock.patch.object(self.fifth, field, None), self.assertRaisesRegex(AssertionError, 'anchor'):
                self.validate()

    def test_parent_ids_test_sources_and_fixed_ledger_cannot_be_replaced(self):
        report = artifacts.load(self.paths['tests'])
        report['successful_tests'][-2] = 'replacement-parent1902-test'
        with self.assertRaises((AssertionError, ValueError)):
            self.fifth.check_generation_test_coverage(self.root, report, artifacts.load(self.paths['service_tests']))
        path = self.root/'tests/test_successor_harness.py'
        original = path.read_bytes()
        path.write_bytes(original+b'# changed expectations')
        with self.assertRaisesRegex(AssertionError, 'Inherited test source'):
            self.fifth.verify_generation_parent(self.root)
        path.write_bytes(original)
        ledger_path = self.root/'reports/parent1902-artifact-ledger.json'
        ledger = artifacts.load(ledger_path)
        ledger[0]['sha256'] = '0'*64
        self.save(ledger_path.relative_to(self.root), ledger)
        self.save('reports/parent1902-artifact-summary.json', {'files': len(ledger), 'ledger_sha256': artifacts.sha(ledger_path)})
        with self.assertRaisesRegex(AssertionError, 'fixed ledger'):
            self.fifth.verify_generation_parent(self.root)

    def test_refinement_bytes_seals_and_complete_parent_inventory_are_fixed(self):
        self.fifth.verify_generation_parent(self.root, preservation=True)
        for path in (self.root/'refinement-dev/bundle/tasks.json', self.parent/'reports/closure-input-seal.json'):
            original = path.read_bytes()
            path.write_bytes(original+b' ')
            with self.subTest(path=path.name), self.assertRaises((AssertionError, ValueError)):
                self.fifth.verify_generation_parent(self.root)
            path.write_bytes(original)
        self.parent_save('reports/late-unregistered.json', {'synthetic': True})
        with self.assertRaisesRegex(AssertionError, 'inventory'):
            self.fifth.verify_generation_parent(self.root, preservation=True)

    def test_fifth_contract_cannot_change_scope_seed_identity_or_frozen_criteria(self):
        self.fifth.verify_generation_contract(self.root)
        for field, value in [('development_datasets', list(self.fifth.DEVELOPMENT_DATASETS)[:-1]),
                             ('fresh_dataset', 'P1R-LOCAL-CLOSURE-HOLDOUT-4'), ('seed', 2026111902),
                             ('fresh_semantic_contents_opened_by_root_or_implementer', True)]:
            self.save('reports/fifth-contract-freeze.json', {**self.contract, field: value})
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                self.fifth.verify_generation_contract(self.root)
        self.save('reports/fifth-contract-freeze.json', self.contract)
        self.save('PLAN.md', 'Changed threshold after freeze.\n')
        with self.assertRaisesRegex(AssertionError, 'contract changed'):
            self.fifth.verify_generation_contract(self.root)

    def test_candidate_lower_bound_and_historical_response_parity_include_refinement(self):
        self.assertEqual({'hit1_correct': 56, 'hit3_correct': 58}, continuation.candidate_minimum('refinement-dev', {}))
        self.assertIn('refinement-dev', continuation.DATASETS)
        paired = {r['task_id']: r for r in audit.read_rows(self.parent/'reports/holdout-01/paired-results.jsonl')}
        self.assertEqual(2, audit.verify_previous_response_parity(self.root, paired, 'refinement-dev'))
        paired['BF-synthetic']['body']['response'] = {'ok': False}
        with self.assertRaises(audit.AuditError):
            audit.verify_previous_response_parity(self.root, paired, 'refinement-dev')

    def test_first_open_trial_and_actual_audit_are_exclusive_across_output_names(self):
        self.materialize_protocol()
        run = self.root/'reports/holdout-01'
        self.fifth.claim_holdout(self.root, run)
        with self.assertRaises(FileExistsError):
            self.fifth.claim_holdout(self.root, self.root/'reports/retry')
        with self.assertRaises(FileExistsError):
            self.fifth.record_first_open(self.root, self.root/'holdout/authoring')
        audit.claim_actual_holdout_audit(self.root, run, self.root/'reports/audit-01.json',
            semantic_review=None, tests=self.paths['tests'], service_tests=self.paths['service_tests'], preservation=True)
        with self.assertRaises(FileExistsError):
            audit.claim_actual_holdout_audit(self.root, run, self.root/'reports/audit-retry.json',
                semantic_review=None, tests=self.paths['tests'], service_tests=self.paths['service_tests'], preservation=True)

    def test_actual_preservation_reports_new_parent_count_and_detects_new_unregistered_file(self):
        self.assertTrue(hasattr(audit, 'add_preservation_gates'), 'Actual audit needs the fifth parent preservation gate')
        result = {'gates': {}}
        audit.add_preservation_gates(self.root, result)
        self.assertTrue(result['gates']['parent1902_artifact_preservation']['passed'])
        self.assertEqual(self.fifth.FIXED_PARENT_COUNT, result['verified_parent1902_artifacts'])
        self.assertTrue(result['gates']['parent1901_artifact_preservation']['passed'])
        self.assertTrue(result['gates']['parent09_artifact_preservation']['passed'])
        self.parent_save('reports/late-unregistered.json', {'synthetic': True})
        result = {'gates': {}}
        audit.add_preservation_gates(self.root, result)
        self.assertFalse(result['gates']['parent1902_artifact_preservation']['passed'])
        self.assertIsNone(result['verified_parent1902_artifacts'])

    def test_wrong_build_seed_order_or_mutated_materialization_blocks_trial(self):
        code, inputs = self.materialize_protocol()
        path = self.root/'reports/closure-input-build.json'
        original = artifacts.load(path)
        for field, value in [('seed', 2026111902), ('dataset', 'P1R-LOCAL-CLOSURE-HOLDOUT-4'),
                             ('created_utc', '2019-01-01T00:00:00+00:00')]:
            self.save(path.relative_to(self.root), {**original, field: value})
            changed = {**inputs, 'build_sha256': artifacts.sha(path)}
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                self.fifth.validate_generation_inputs(self.root, code, changed)
        self.save(path.relative_to(self.root), original)
        self.save('holdout/bundle/tasks.json', {'synthetic': 'mutated materialization'})
        with self.assertRaises((AssertionError, ValueError)):
            self.fifth.claim_holdout(self.root, self.root/'reports/holdout-01')
        self.assertFalse((self.root/'reports/closure-holdout-attempt.json').exists())

    def test_build_input_and_trial_cannot_omit_fifth_approval(self):
        import closure_build, closure_seal, closure_trial
        code = self.seal()
        del code['references']['refinement_audit']
        self.save('reports/closure-code-seal.json', code)
        (self.root/'holdout/authoring').mkdir(parents=True)
        for entry in ('build', 'input', 'trial'):
            with self.subTest(entry=entry), ExitStack() as stack:
                for module in (artifacts, closure_build, closure_seal, closure_trial):
                    stack.enter_context(mock.patch.object(module, 'ROOT', self.root))
                with self.assertRaisesRegex(AssertionError, 'FIVE'):
                    if entry == 'build':
                        stack.enter_context(mock.patch('sys.argv', ['closure_build.py', '--authoring', str(self.root/'holdout/authoring')]))
                        closure_build.main()
                    elif entry == 'input':
                        stack.enter_context(mock.patch('sys.argv', ['closure_seal.py', 'input']))
                        closure_seal.main()
                    else:
                        self.save('reports/closure-input-seal.json', {})
                        closure_trial.Trial('holdout', self.root/'reports/holdout-01')
            self.assertFalse((self.root/'reports/closure-holdout-first-open.json').exists())
            self.assertFalse((self.root/'reports/closure-holdout-attempt.json').exists())

    def test_synthetic_pdf_build_and_input_seal_dispatch_to_fifth(self):
        import closure_build, closure_seal
        from test_fifth_inputs import promote_synthetic_authoring
        self.code_cli()
        self.fixture.root = self.root
        self.fixture.create_synthetic_authoring()
        promote_synthetic_authoring(self.root/'holdout/authoring')
        with ExitStack() as stack:
            for module in (artifacts, closure_build, closure_seal):
                stack.enter_context(mock.patch.object(module, 'ROOT', self.root))
            stack.enter_context(redirect_stdout(StringIO()))
            with mock.patch('sys.argv', ['closure_build.py', '--authoring', str(self.root/'holdout/authoring')]):
                closure_build.main()
            built = artifacts.load(self.root/'reports/closure-input-build.json')
            self.assertEqual(('P1R-LOCAL-CLOSURE-HOLDOUT-5', 2026111903), (built['dataset'], built['seed']))
            self.assertEqual({f'BG{i:03d}' for i in range(1, 37)},
                             {d['doc_id'] for d in artifacts.load(self.root/'holdout/bundle/assets/documents.json')})
            with mock.patch('sys.argv', ['closure_seal.py', 'input']):
                closure_seal.main()
            self.assertTrue((self.root/'reports/closure-input-seal.json').is_file())

    def test_synthetic_actual_audit_checks_fifth_seals_and_parent_then_consumes_failed_attempt(self):
        import closure_build, closure_seal, closure_trial
        from test_fifth_inputs import promote_synthetic_authoring
        self.code_cli()
        self.fixture.root = self.root
        self.fixture.create_synthetic_authoring()
        promote_synthetic_authoring(self.root/'holdout/authoring')
        with ExitStack() as stack:
            for module in (artifacts, closure_build, closure_seal, closure_trial, audit):
                stack.enter_context(mock.patch.object(module, 'ROOT', self.root))
            stack.enter_context(redirect_stdout(StringIO()))
            with mock.patch('sys.argv', ['closure_build.py', '--authoring', str(self.root/'holdout/authoring')]):
                closure_build.main()
            with mock.patch('sys.argv', ['closure_seal.py', 'input']):
                closure_seal.main()
            run = self.root/'reports/holdout-01'
            trial = closure_trial.Trial('holdout', run)
            try:
                summary = trial.execute()
            finally:
                trial.close()
            self.assertEqual(432, summary['public_requests'])
            arguments = ['closure_audit.py', '--dataset', 'holdout', '--run', str(run),
                         '--tests', str(self.paths['tests']), '--service-tests', str(self.paths['service_tests']),
                         '--preservation', '--output', str(self.root/'reports/actual-audit.json')]
            with mock.patch('sys.argv', arguments):
                self.assertEqual(1, audit.main())  # No independent semantic approval is supplied.
            report = artifacts.load(self.root/'reports/actual-audit.json')
            self.assertTrue(report['gates']['fresh_input_code_and_development_audit_seals']['passed'])
            self.assertTrue(report['gates']['existing_search_tests_and_new_tests']['passed'])
            self.assertTrue(report['gates']['parent1902_artifact_preservation']['passed'])
            self.assertEqual(self.fifth.FIXED_PARENT_COUNT, report['verified_parent1902_artifacts'])
            self.assertFalse(report['semantic_available'])
            self.assertFalse(report['passed'])
            arguments[-1] = str(self.root/'reports/retry-audit.json')
            with mock.patch('sys.argv', arguments), self.assertRaises(FileExistsError):
                audit.main()
            self.assertFalse((self.root/'reports/retry-audit.json').exists())


if __name__ == '__main__':
    unittest.main()
