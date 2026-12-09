"""Generation-four protocol guards using only inherited synthetic fixtures."""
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
import test_generation_harness as generation_fixture


class SuccessorContractTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_successor'),
                             'Fourth-development successor contract is missing')
        import closure_successor
        self.successor = closure_successor
        inherited = generation_fixture.GenerationContractTests(methodName='runTest')
        inherited.setUp()
        self.addCleanup(inherited.doCleanups)
        self.fixture = inherited
        self.parent = inherited.root
        self.root = self.parent.parent/'2026-11-19-02'
        shutil.copytree(self.parent, self.root)
        for name in ('closure_successor.py', 'tests/test_successor_harness.py'):
            self.save(name, '# synthetic successor source: '+name+'\n')
        for name in ('bundle/tasks.json', 'annotations/task-focus.json'):
            path = self.save('recovery-dev/'+name, {'synthetic': 'unchanged exposed input'})
            destination = self.parent/'holdout'/name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        parent_code = [p for p in artifacts.code_files(self.parent)]
        self.parent_save('reports/closure-code-seal.json', {'files': self.entries(parent_code, self.parent)})
        parent_inputs = [p for p in (self.parent/'holdout').rglob('*') if p.is_file()]
        self.parent_save('reports/closure-input-seal.json', {'files': self.entries(parent_inputs, self.parent)})
        search = artifacts.load(self.parent/'reports/parent-inherited-tests.json')
        search['successful_tests'] += [f'parent1901-added-{i}' for i in range(67)]
        search.update(executed=1195, passed=1195)
        service = artifacts.load(self.parent/'reports/parent-inherited-service-tests.json')
        self.parent_save('reports/final-search-03/result.json', search)
        self.parent_save('reports/final-service-03/result.json', service)
        self.save('reports/parent1901-inherited-tests.json', search)
        self.save('reports/parent1901-inherited-service-tests.json', service)
        self.parent_save('reports/holdout-01/paired-results.jsonl', json.dumps({
            'task_id': 'BD-synthetic', 'body': {'response': {'ok': True}},
            'metadata': {'response': {'ok': True}}})+'\n')
        self.parent_save('reports/closure-holdout-audit-attempt.json', {'dataset': 'holdout'})
        self.parent_save('reports/holdout-audit-01.json', {'dataset': 'holdout', 'passed': False,
            'actual_audit_attempt': {'path': 'reports/closure-holdout-audit-attempt.json',
                'sha256': artifacts.sha(self.parent/'reports/closure-holdout-audit-attempt.json')}})
        for name in ('README.md', 'DEVELOPMENT.md'):
            self.parent_save(name, 'Synthetic finalized failure record.\n')
        binding = {'parent': '2026-11-19-01', 'dataset': 'recovery-dev', 'source_dataset': 'holdout',
            'source_run': 'reports/holdout-01', 'inherited_search_tests': 1195, 'inherited_service_tests': 61,
            'parent_code_seal_sha256': artifacts.sha(self.parent/'reports/closure-code-seal.json'),
            'parent_input_seal_sha256': artifacts.sha(self.parent/'reports/closure-input-seal.json')}
        self.save('reports/successor-parent.json', binding)
        ledger = self.entries([p for p in self.parent.rglob('*') if p.is_file()], self.root.parents[1])
        ledger_path = self.save('reports/parent1901-artifact-ledger.json', ledger)
        self.save('reports/parent1901-artifact-summary.json', {'files': len(ledger), 'ledger_sha256': artifacts.sha(ledger_path)})
        constants = mock.patch.multiple(self.successor, FIXED_PARENT_COUNT=len(ledger),
                                        FIXED_PARENT_SHA256=artifacts.sha(ledger_path))
        constants.start()
        self.addCleanup(constants.stop)
        self.contract = {**inherited.contract,
            'development_datasets': list(self.successor.DEVELOPMENT_DATASETS),
            'fresh_dataset': 'P1R-LOCAL-CLOSURE-HOLDOUT-4', 'seed': 2026111902}
        self.save('reports/successor-contract-freeze.json', self.contract)
        self.code = self.entries(artifacts.code_files(self.root))
        self.paths = {key: self.root/path.relative_to(self.parent) for key, path in inherited.paths.items()}
        self.paths.update({key: self.root/name for key, name in self.successor.PARENT_REFERENCES.items()})
        self.paths['successor_contract'] = self.root/'reports/successor-contract-freeze.json'
        self.reviews = [artifacts.load(self.paths[role]) for role in ('spec', 'quality')]
        self.refresh_development()
        search['successful_tests'].append('new-successor-test')
        search.update(executed=1196, passed=1196)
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

    def entries(self, paths, root=None):
        root = root or self.root
        return [{'path': p.relative_to(root).as_posix(), 'sha256': artifacts.sha(p), 'bytes': p.stat().st_size}
                for p in sorted(set(paths))]

    def save(self, name, value):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding='utf8')
        return path

    def parent_save(self, name, value):
        path = self.parent/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding='utf8')
        return path

    def refresh_development(self):
        hashes = {row['path']: row['sha256'] for row in self.code}
        for dataset, prefix in self.successor.DEVELOPMENT_PREFIXES.items():
            run = self.root/'reports'/(prefix+'-01')
            inputs = [p for folder in ('bundle', 'annotations') for p in (self.root/dataset/folder).rglob('*') if p.is_file()]
            manifest = self.save(run.relative_to(self.root)/'run-input-manifest.json', {'dataset': dataset, 'files': self.code+self.entries(inputs)})
            paired = self.save(run.relative_to(self.root)/'paired-results.jsonl', '{"synthetic":"approved output"}\n')
            summary = self.save(run.relative_to(self.root)/'summary.json', {'dataset': dataset, 'status': 'completed'})
            bindings = {'run-input-manifest.json': artifacts.sha(manifest), 'paired-results.jsonl': artifacts.sha(paired)}
            audit_path = self.save('reports/'+prefix+'-audit.json', {'passed': True, 'dataset': dataset,
                'bindings': bindings, 'numeric_passed': True, 'semantic_available': True,
                'gates': {name: {'passed': True} for name in self.fixture.generation.REQUIRED_DEVELOPMENT_GATES | {'known_error_regression_proof'}}})
            summary_key = prefix if dataset == 'current-dev' else prefix+'_development'
            self.paths.update({summary_key: summary, prefix+'_manifest': manifest, prefix+'_paired': paired, prefix+'_audit': audit_path})
            for review in self.reviews:
                lead = '' if dataset == 'current-dev' else prefix+'_'
                review.update({lead+'dataset': dataset, lead+'candidate': run.name,
                               lead+'approval_bindings': {**bindings, 'code_sha256': hashes}})
        for role, review in zip(('spec', 'quality'), self.reviews):
            self.save(self.paths[role].relative_to(self.root), review)

    def seal(self):
        return {'files': self.code, 'created_utc': '2020-01-01T00:02:00+00:00',
            'fresh_semantic_contents_opened_by_root_or_implementer': False,
            'references': {key: {'path': path.relative_to(self.root).as_posix(), 'sha256': artifacts.sha(path)}
                           for key, path in self.paths.items()}}

    def validate(self, seal=None):
        return self.successor.validate_generation_seal(self.root, seal or self.seal())

    def code_cli(self, recovery=True):
        import closure_seal
        args = ['closure_seal.py', 'code', '--tests', str(self.paths['tests'].parent),
                '--service-tests', str(self.paths['service_tests'].parent),
                '--spec', str(self.paths['spec']), '--quality', str(self.paths['quality'])]
        for prefix in ('development', 'promoted', 'expanded')+ (('recovery',) if recovery else ()):
            args += ['--'+prefix, str(self.paths[prefix+'_manifest'].parent),
                     '--'+prefix+'-audit', str(self.paths[prefix+'_audit'])]
        with mock.patch.object(artifacts, 'ROOT', self.root), mock.patch.object(closure_seal, 'ROOT', self.root), \
             mock.patch('sys.argv', args), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            closure_seal.main()

    def test_four_exact_development_approvals_and_latest_inherited_ids_can_freeze(self):
        result = self.validate()
        self.assertEqual(1195, result['parent1901_search_tests'])
        self.assertEqual(61, result['parent1901_service_tests'])
        self.assertEqual(set(self.successor.DEVELOPMENT_DATASETS), set(result['development']))
        self.code_cli()
        self.assertIn('recovery_audit', artifacts.load(self.root/'reports/closure-code-seal.json')['references'])

    def test_real_source_root_cannot_fall_back_without_either_successor_marker(self):
        actual = Path(self.successor.__file__).resolve().parent
        self.assertTrue(self.successor.successor_required(actual))
        for name in ('successor-parent.json', 'successor-contract-freeze.json'):
            (self.root/'reports'/name).unlink()
        with mock.patch.object(self.successor, 'SOURCE_ROOT', self.root):
            self.assertIs(self.successor, self.successor.active_generation(self.root))
            with self.assertRaises((AssertionError, ValueError, OSError)):
                self.validate()

    def test_cli_rejects_omitted_fourth_development_before_seal(self):
        with self.assertRaisesRegex(AssertionError, 'FOUR'):
            self.code_cli(recovery=False)
        self.assertFalse((self.root/'reports/closure-code-seal.json').exists())

    def test_every_fourth_approval_and_parent_contract_reference_is_required(self):
        for name in ('recovery_development', 'recovery_manifest', 'recovery_paired', 'recovery_audit',
                     'successor_contract', 'generation_contract', *self.successor.PARENT_REFERENCES):
            seal = self.seal()
            del seal['references'][name]
            with self.subTest(name=name), self.assertRaises((AssertionError, ValueError)):
                self.validate(seal)

    def test_fourth_candidate_output_source_and_independent_reviews_are_bound(self):
        for role in ('spec', 'quality'):
            path = self.paths[role]
            original = artifacts.load(path)
            for field, value in [('recovery_candidate', 'other'), ('recovery_dataset', 'holdout'),
                                 ('recovery_approval_bindings', {}), ('independent_from_implementation', False)]:
                self.save(path.relative_to(self.root), {**original, field: value})
                with self.subTest(role=role, field=field), self.assertRaises((AssertionError, ValueError)):
                    self.validate()
            self.save(path.relative_to(self.root), original)

    def test_fourth_semantic_or_required_gate_failure_cannot_freeze(self):
        path = self.paths['recovery_audit']
        original = artifacts.load(path)
        for value in ({**original, 'passed': False}, {**original, 'gates': {}},
                      {**original, 'semantic_available': False}, {**original, 'bindings': {}}):
            self.save(path.relative_to(self.root), value)
            with self.assertRaises((AssertionError, ValueError)):
                self.validate()

    def test_fourth_saved_output_and_unsealed_source_mutation_are_rejected(self):
        for path in (self.paths['recovery_paired'], self.root/'recovery-dev/bundle/tasks.json'):
            before = path.read_bytes()
            path.write_bytes(before+b' ')
            with self.subTest(path=path.name), self.assertRaises((AssertionError, ValueError)):
                self.validate()
            path.write_bytes(before)
        frozen = self.seal()
        self.save('service/doc_service/unapproved.py', '# unapproved code\n')
        with self.assertRaises((AssertionError, ValueError)):
            self.validate(frozen)

    def test_latest_test_ids_and_inherited_test_source_cannot_be_replaced(self):
        path = self.paths['tests']
        report = artifacts.load(path)
        report['successful_tests'][-2] = 'replacement-parent1901-test'
        self.save(path.relative_to(self.root), report)
        with self.assertRaises((AssertionError, ValueError)):
            self.successor.check_generation_test_coverage(self.root, report, artifacts.load(self.paths['service_tests']))
        test_path = self.root/'tests/test_generation_harness.py'
        test_path.write_text('# changed inherited expectations\n', encoding='utf8')
        with self.assertRaisesRegex(AssertionError, 'Inherited test source'):
            self.successor.verify_generation_parent(self.root)

    def test_parent_ledger_must_match_fixed_anchor_even_with_self_consistent_summary(self):
        path = self.root/'reports/parent1901-artifact-ledger.json'
        changed = artifacts.load(path)
        changed[0]['sha256'] = '0'*64
        self.save(path.relative_to(self.root), changed)
        self.save('reports/parent1901-artifact-summary.json', {'files': len(changed), 'ledger_sha256': artifacts.sha(path)})
        with self.assertRaisesRegex(AssertionError, 'fixed ledger'):
            self.successor.verify_generation_parent(self.root)

    def test_parent_failure_records_and_exact_inventory_remain_preserved(self):
        self.successor.verify_generation_parent(self.root, preservation=True)
        self.parent_save('reports/late-unregistered.json', {'unregistered': True})
        with self.assertRaisesRegex(AssertionError, 'inventory'):
            self.successor.verify_generation_parent(self.root, preservation=True)

    def test_recovery_copy_and_parent_seals_are_byte_bound(self):
        for path in (self.root/'recovery-dev/bundle/tasks.json', self.parent/'reports/closure-input-seal.json'):
            before = path.read_bytes()
            path.write_bytes(before+b' ')
            with self.subTest(path=path.name), self.assertRaises((AssertionError, ValueError)):
                self.successor.verify_generation_parent(self.root)
            path.write_bytes(before)

    def test_separate_successor_contract_rejects_generation_downgrade_or_changed_criteria(self):
        legacy_hash = artifacts.sha(self.root/'reports/generation-contract-freeze.json')
        self.successor.verify_generation_contract(self.root)
        path = self.root/'reports/successor-contract-freeze.json'
        for field, value in [('development_datasets', list(self.fixture.generation.DEVELOPMENT_DATASETS)),
                             ('fresh_dataset', self.fixture.generation.FRESH_DATASET), ('seed', 2026111901),
                             ('fresh_semantic_contents_opened_by_root_or_implementer', True)]:
            self.save(path.relative_to(self.root), {**self.contract, field: value})
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                self.successor.verify_generation_contract(self.root)
        self.assertEqual(legacy_hash, artifacts.sha(self.root/'reports/generation-contract-freeze.json'))
        self.save(path.relative_to(self.root), self.contract)
        self.save('PLAN.md', 'Changed acceptance thresholds after freeze.\n')
        with self.assertRaisesRegex(AssertionError, 'contract changed'):
            self.successor.verify_generation_contract(self.root)

    def test_recovery_candidate_minimum_and_historical_response_parity(self):
        self.assertEqual({'hit1_correct': 47, 'hit3_correct': 56}, continuation.candidate_minimum('recovery-dev', {}))
        paired = {r['task_id']: r for r in audit.read_rows(self.parent/'reports/holdout-01/paired-results.jsonl')}
        self.assertEqual(2, audit.verify_previous_response_parity(self.root, paired, 'recovery-dev'))
        paired['BD-synthetic']['metadata']['response'] = {'ok': False}
        with self.assertRaises(audit.AuditError):
            audit.verify_previous_response_parity(self.root, paired, 'recovery-dev')

    def materialize_protocol(self):
        code = self.seal()
        self.save('reports/closure-code-seal.json', code)
        directory = self.root/'holdout/authoring'
        directory.mkdir(parents=True)
        self.save('holdout/authoring/qa-review.json', {'synthetic': True})
        self.successor.record_first_open(self.root, directory)
        self.save('holdout/bundle/tasks.json', {'synthetic': 'protocol only'})
        files = self.entries([p for p in (self.root/'holdout').rglob('*') if p.is_file()])
        build = {'passed': True, 'dataset': self.successor.FRESH_DATASET, 'seed': self.successor.FRESH_SEED,
            'documents': 36, 'tasks': 72, 'created_utc': artifacts.now(), 'authoring_directory': 'holdout/authoring',
            'materialized_files': files, 'authoring_files': [r for r in files if '/authoring/' in r['path']],
            'authoring_unchanged_during_build': True}
        self.save('reports/closure-input-build.json', build)
        inputs = {'created_utc': artifacts.now(), 'files': files,
            'code_seal_sha256': artifacts.sha(self.root/'reports/closure-code-seal.json'),
            'build_sha256': artifacts.sha(self.root/'reports/closure-input-build.json')}
        self.successor.validate_generation_inputs(self.root, code, inputs)
        self.save('reports/closure-input-seal.json', inputs)
        return code, inputs

    def test_first_open_and_trial_claim_are_exclusive_across_output_names(self):
        self.materialize_protocol()
        self.successor.claim_holdout(self.root, self.root/'reports/holdout-01')
        with self.assertRaises(FileExistsError):
            self.successor.claim_holdout(self.root, self.root/'reports/retry')
        with self.assertRaises(FileExistsError):
            self.successor.record_first_open(self.root, self.root/'holdout/authoring')

    def test_actual_audit_claim_failure_is_consumed_without_retry(self):
        self.materialize_protocol()
        run = self.root/'reports/holdout-01'
        audit.claim_actual_holdout_audit(self.root, run, self.root/'reports/audit-01.json',
            semantic_review=None, tests=self.paths['tests'], service_tests=self.paths['service_tests'], preservation=True)
        with self.assertRaises(FileExistsError):
            audit.claim_actual_holdout_audit(self.root, run, self.root/'reports/audit-retry.json',
                semantic_review=None, tests=self.paths['tests'], service_tests=self.paths['service_tests'], preservation=True)

    def test_build_input_and_trial_entry_points_cannot_omit_fourth_approval(self):
        import closure_build, closure_seal, closure_trial
        code = self.seal()
        del code['references']['recovery_audit']
        self.save('reports/closure-code-seal.json', code)
        (self.root/'holdout/authoring').mkdir(parents=True)
        for entry in ('build', 'input', 'trial'):
            with self.subTest(entry=entry), ExitStack() as stack:
                for module in (artifacts, closure_build, closure_seal, closure_trial):
                    stack.enter_context(mock.patch.object(module, 'ROOT', self.root))
                with self.assertRaisesRegex(AssertionError, 'FOUR'):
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

    def test_fourth_synthetic_pdf_build_input_freeze_and_trial_use_new_generation(self):
        import closure_build, closure_seal, closure_trial
        from test_successor_inputs import promote_synthetic_authoring
        self.code_cli()
        self.fixture.root = self.root
        self.fixture.create_synthetic_authoring()
        promote_synthetic_authoring(self.root/'holdout/authoring')
        with ExitStack() as stack:
            for module in (artifacts, closure_build, closure_seal, closure_trial):
                stack.enter_context(mock.patch.object(module, 'ROOT', self.root))
            stack.enter_context(redirect_stdout(StringIO()))
            with mock.patch('sys.argv', ['closure_build.py', '--authoring', str(self.root/'holdout/authoring')]):
                closure_build.main()
            built = artifacts.load(self.root/'reports/closure-input-build.json')
            self.assertEqual(('P1R-LOCAL-CLOSURE-HOLDOUT-4', 2026111902), (built['dataset'], built['seed']))
            self.assertEqual({f'BE{i:03d}' for i in range(1, 37)},
                             {d['doc_id'] for d in artifacts.load(self.root/'holdout/bundle/assets/documents.json')})
            with mock.patch('sys.argv', ['closure_seal.py', 'input']):
                closure_seal.main()
            trial = closure_trial.Trial('holdout', self.root/'reports/holdout-01')
            try:
                result = trial.execute()
            finally:
                trial.close()
            self.assertEqual(('completed', 36, 72, 432),
                             (result['status'], result['documents'], result['tasks'], result['public_requests']))
            with self.assertRaises(FileExistsError):
                closure_trial.Trial('holdout', self.root/'reports/another-output')


if __name__ == '__main__':
    unittest.main()
