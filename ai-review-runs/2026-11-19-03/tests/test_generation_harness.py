"""Synthetic, isolated guards for the third-development continuation."""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout, redirect_stderr
from io import StringIO
from unittest import mock
from collections import Counter
from unicodedata import normalize

import closure_artifacts as artifacts
import closure_audit as audit
import closure_continuation as continuation
import test_closure_continuation as inherited


class GenerationContractTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('closure_generation'),
                             'Third-development generation contract is missing')
        import closure_generation
        self.generation = closure_generation
        legacy = inherited.ContinuationTests(methodName='runTest')
        legacy.setUp()
        self.addCleanup(legacy.doCleanups)
        self.area = tempfile.TemporaryDirectory()
        self.addCleanup(self.area.cleanup)
        self.root = Path(self.area.name)/'ai-review-runs'/'2026-11-19-01'
        shutil.copytree(legacy.root, self.root)
        self.parent = self.root.parent/'2026-11-18-09'
        self.parent.mkdir()
        self.save('closure_generation.py', '# synthetic generation module\n')
        self.save('closure_input_validation.py', '# synthetic input validation module\n')
        self.save('preflight_inputs.py', '# synthetic preflight entry point\n')
        self.save('tests/test_generation_harness.py', '# synthetic test inventory\n')
        runtime_path = self.save('current-dev/bundle/runtime-contract.json', {
            'token_map': {f'synthetic-P{i:02d}-token': f'P{i:02d}' for i in range(1, 4)},
            'test_admin_token': 'synthetic-admin-token',
            'configuration': {'initial_user_quota': {'monthly_docs': 100, 'monthly_queries': 1000,
                                                   'storage_bytes': 524288000}}})
        old_ledger_path = self.root/'reports/prior-artifact-ledger.json'
        old_ledger = artifacts.load(old_ledger_path)
        old_ledger.append({'path': 'ai-review-runs/2026-11-18-08/current-dev/bundle/runtime-contract.json',
                           'sha256': artifacts.sha(runtime_path), 'bytes': runtime_path.stat().st_size})
        self.save(old_ledger_path.relative_to(self.root), old_ledger)
        self.save('reports/prior-artifact-summary.json', {'files': len(old_ledger), 'ledger_sha256': artifacts.sha(old_ledger_path)})
        old_constants = mock.patch.multiple(continuation, FIXED_PRIOR_COUNT=len(old_ledger),
                                            FIXED_PRIOR_SHA256=artifacts.sha(old_ledger_path))
        old_constants.start()
        self.addCleanup(old_constants.stop)
        self.save('expanded-dev/bundle/tasks.json', {'original': 'expanded-dev'})
        self.save('expanded-dev/annotations/task-focus.json', {'rows': []})
        for name in ('bundle/tasks.json', 'annotations/task-focus.json'):
            path = self.parent/'holdout'/name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.root/'expanded-dev'/name, path)
        parent_source = self.parent/'service/doc_service/old.py'
        parent_source.parent.mkdir(parents=True)
        parent_source.write_text('# sealed parent source', encoding='utf8')
        self.parent_save('reports/closure-code-seal.json', {'files': self.entries([parent_source], self.parent)})
        parent_inputs = list((self.parent/'holdout').rglob('*.json'))
        self.parent_save('reports/closure-input-seal.json', {'files': self.entries(parent_inputs, self.parent)})
        search = artifacts.load(self.root/'reports/inherited/result.json')
        search['successful_tests'] += [f'parent-added-{i}' for i in range(66)]
        search.update(executed=1128, passed=1128)
        self.parent_save('reports/final-search-09/result.json', search)
        service = artifacts.load(self.root/'reports/service/result.json')
        self.parent_save('reports/final-service-09/result.json', service)
        self.save('reports/parent-inherited-tests.json', search)
        self.save('reports/parent-inherited-service-tests.json', service)
        baseline = copy.deepcopy(search)
        baseline.update(executed=933, passed=933, successful_tests=search['successful_tests'][:933])
        self.save('reports/baseline-02/result.json', baseline)
        self.save('reports/inherited-baseline-01/result.json', artifacts.load(self.root/'reports/inherited/result.json'))
        parent_rows = [{'task_id': 'BD-fixture', 'body': {'response': {'ok': True}},
                        'metadata': {'response': {'ok': True}}}]
        self.parent_save('reports/holdout-01/paired-results.jsonl',
                         '\n'.join(json.dumps(row) for row in parent_rows)+'\n')
        ledger = self.entries([p for p in self.parent.rglob('*') if p.is_file()], self.root.parents[1])
        ledger_path = self.save('reports/parent09-artifact-ledger.json', ledger)
        self.save('reports/parent09-artifact-summary.json', {'files': len(ledger), 'ledger_sha256': artifacts.sha(ledger_path)})
        self.parent_binding = {
            'parent': '2026-11-18-09', 'dataset': 'expanded-dev', 'source_dataset': 'holdout',
            'source_run': 'reports/holdout-01', 'inherited_search_tests': 1128, 'inherited_service_tests': 61,
            'parent_code_seal_sha256': artifacts.sha(self.parent/'reports/closure-code-seal.json'),
            'parent_input_seal_sha256': artifacts.sha(self.parent/'reports/closure-input-seal.json')}
        self.save('reports/continuation-parent.json', self.parent_binding)
        for name in ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
            self.save(name, 'Synthetic frozen contract: '+name)
        self.contract = {'created_utc': '2019-12-31T00:00:00+00:00',
            'fresh_semantic_contents_opened_by_root_or_implementer': False,
            'development_datasets': ['current-dev', 'promoted-dev', 'expanded-dev'],
            'fresh_dataset': 'P1R-LOCAL-CLOSURE-HOLDOUT-3', 'seed': 2026111901,
            'files': {name: artifacts.sha(self.root/name) for name in
                      ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md')}}
        self.save('reports/generation-contract-freeze.json', self.contract)
        constants = mock.patch.multiple(self.generation, FIXED_PARENT_COUNT=len(ledger),
                                        FIXED_PARENT_SHA256=artifacts.sha(ledger_path))
        constants.start()
        self.addCleanup(constants.stop)
        self.code = self.entries(artifacts.code_files(self.root))
        self.paths = {}
        self.reviews = [artifacts.load(self.root/'reports/spec.json'), artifacts.load(self.root/'reports/quality.json')]
        code_hashes = {row['path']: row['sha256'] for row in self.code}
        for dataset, prefix, run_name in [('current-dev', 'development', 'development-01'),
                                          ('promoted-dev', 'promoted', 'promoted-01'),
                                          ('expanded-dev', 'expanded', 'expanded-01')]:
            run = self.root/'reports'/run_name
            data = [p for folder in ('bundle', 'annotations') for p in (self.root/dataset/folder).rglob('*') if p.is_file()]
            manifest = self.save(f'reports/{run_name}/run-input-manifest.json',
                                 {'dataset': dataset, 'files': self.code+self.entries(data)})
            paired = self.save(f'reports/{run_name}/paired-results.jsonl', '{"synthetic":"approved output"}\n')
            summary = self.save(f'reports/{run_name}/summary.json', {'dataset': dataset, 'status': 'completed'})
            bindings = {'run-input-manifest.json': artifacts.sha(manifest), 'paired-results.jsonl': artifacts.sha(paired)}
            audit_path = self.save(f'reports/{prefix}-audit.json', {'passed': True, 'dataset': dataset,
                'bindings': bindings, 'numeric_passed': True, 'semantic_available': True,
                'gates': {name: {'passed': True} for name in
                          self.generation.REQUIRED_DEVELOPMENT_GATES | {'known_error_regression_proof'}}})
            self.paths.update({prefix: summary, prefix+'_manifest': manifest,
                               prefix+'_paired': paired, prefix+'_audit': audit_path})
            for review in self.reviews:
                if dataset == 'current-dev':
                    review.update(dataset=dataset, candidate=run_name, approval_bindings={**bindings, 'code_sha256': code_hashes})
                else:
                    review.update({prefix+'_dataset': dataset, prefix+'_candidate': run_name,
                                   prefix+'_approval_bindings': {**bindings, 'code_sha256': code_hashes}})
        self.paths['promoted_development'] = self.paths.pop('promoted')
        self.paths['expanded_development'] = self.paths.pop('expanded')
        for role, review in zip(('spec', 'quality'), self.reviews):
            self.paths[role] = self.save('reports/'+role+'.json', review)
        self.paths['inherited_tests'] = self.root/'reports/inherited-baseline-01/result.json'
        for key, name in self.generation.PARENT_REFERENCES.items():
            self.paths[key] = self.root/name
        self.paths['generation_contract'] = self.root/'reports/generation-contract-freeze.json'
        current = copy.deepcopy(search)
        current['successful_tests'].append('new-generation-test')
        current.update(executed=1129, passed=1129)
        for label, mode, report in [('tests', 'search', current), ('service_tests', 'service', service)]:
            folder = self.root/'reports'/('current' if mode == 'search' else 'service')
            self.paths[label] = self.save(folder.relative_to(self.root).as_posix()+'/result.json', report)
            stdout = self.save(folder.relative_to(self.root).as_posix()+'/driver-stdout.txt', 'fixture stdout')
            runner = self.root/('run_search_tests.py' if mode == 'search' else 'service/run_tests.py')
            self.paths[label+'_provenance'] = self.save(folder.relative_to(self.root).as_posix()+'/source-provenance.json', {
                'mode': mode, 'exit_code': 0, 'unchanged': True, 'source_failure': None,
                'result_sha256': artifacts.sha(self.paths[label]), 'driver_stdout_sha256': artifacts.sha(stdout),
                'started_utc': '2020-01-01T00:00:00+00:00', 'finished_utc': '2020-01-01T00:01:00+00:00',
                'files': self.code, 'code_paths': [row['path'] for row in self.code],
                'command': [sys.executable, '-B', '-X', 'utf8', str(runner), '--output', str(folder)]})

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

    def seal(self):
        return {'files': self.code, 'created_utc': '2020-01-01T00:02:00+00:00',
            'fresh_semantic_contents_opened_by_root_or_implementer': False,
            'references': {key: {'path': path.relative_to(self.root).as_posix(), 'sha256': artifacts.sha(path)}
                           for key, path in self.paths.items()}}

    def validate(self, seal=None):
        return self.generation.validate_generation_seal(self.root, seal or self.seal())

    def test_all_three_exact_development_runs_and_1128_parent_ids_can_freeze(self):
        result = self.validate()
        self.assertEqual(1128, result['parent_search_tests'])
        self.assertEqual(61, result['parent_service_tests'])
        self.assertEqual({'current-dev', 'promoted-dev', 'expanded-dev'}, set(result['development']))

    def code_cli(self, expanded=True):
        import closure_seal
        args = ['closure_seal.py', 'code', '--tests', str(self.paths['tests'].parent),
                '--service-tests', str(self.paths['service_tests'].parent),
                '--spec', str(self.paths['spec']), '--quality', str(self.paths['quality']),
                '--development', str(self.paths['development_manifest'].parent),
                '--development-audit', str(self.paths['development_audit']),
                '--promoted', str(self.paths['promoted_manifest'].parent),
                '--promoted-audit', str(self.paths['promoted_audit'])]
        if expanded:
            args += ['--expanded', str(self.paths['expanded_manifest'].parent),
                     '--expanded-audit', str(self.paths['expanded_audit'])]
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(artifacts, 'ROOT', self.root))
            stack.enter_context(mock.patch.object(closure_seal, 'ROOT', self.root))
            stack.enter_context(mock.patch('sys.argv', args))
            stack.enter_context(redirect_stdout(StringIO()))
            stack.enter_context(redirect_stderr(StringIO()))
            closure_seal.main()

    def test_cli_cannot_seal_only_the_original_two_development_sets(self):
        with self.assertRaises((AssertionError, ValueError)):
            self.code_cli(expanded=False)
        self.assertFalse((self.root/'reports/closure-code-seal.json').exists())

    def test_cli_accepts_and_seals_exact_three_development_bindings(self):
        try:
            self.code_cli()
        except SystemExit as error:
            self.fail('Code freeze CLI lacks the third development contract: '+str(error))
        code = artifacts.load(self.root/'reports/closure-code-seal.json')
        self.assertEqual(self.paths['expanded_paired'].relative_to(self.root).as_posix(),
                         code['references']['expanded_paired']['path'])
        self.assertEqual(1128, self.validate(code)['parent_search_tests'])

    def test_actual_build_input_and_trial_entry_points_reject_a_missing_third_approval(self):
        import closure_build
        import closure_seal
        import closure_trial
        code = self.seal()
        del code['references']['expanded_audit']
        self.save('reports/closure-code-seal.json', code)
        (self.root/'holdout/authoring').mkdir(parents=True)
        for entry in ('build', 'input', 'trial'):
            with self.subTest(entry=entry), ExitStack() as stack:
                stack.enter_context(mock.patch.object(artifacts, 'ROOT', self.root))
                stack.enter_context(mock.patch.object(closure_build, 'ROOT', self.root))
                stack.enter_context(mock.patch.object(closure_seal, 'ROOT', self.root))
                stack.enter_context(mock.patch.object(closure_trial, 'ROOT', self.root))
                with self.assertRaisesRegex(AssertionError, 'All THREE'):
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

    def create_synthetic_authoring(self):
        """Protocol-only boilerplate, unrelated to the actual independent corpus."""
        from closure_qa_check import RAW, REVIEWED
        docs, metadata, tasks, focus, businesses = [], [], [], [], []
        kinds = ['status_version']*4+['temporal']*2+['direct_fact']*2+['terse_ambiguous', 'token_variant']+['unanswerable']*2
        for family in range(1, 7):
            owner, family_id, business = f'P{(family-1)//2+1:02d}', f'AD{family}', f'BE{family}'
            businesses.append({'business_id': business, 'owner': owner, 'family_id': family_id,
                               'label': '가상자료', 'aliases': ['가상자료']})
            for position in range(6):
                doc_id = f'BC{(family-1)*6+position+1:03d}'
                docs.append({'doc_id': doc_id, 'owner': owner, 'family_id': family_id,
                             'source_label': '가상 검사 원문', 'text': '가상자료 로컬 검사 내용입니다.'})
                metadata.append({'doc_id': doc_id, 'version': 1, 'grounding': '가상자료',
                    'recorded_ai_response': {'title': '가상 검사', 'category': '미분류', 'tags': ['가상자료', '검사', '샘플']}})
            for position, kind in enumerate(kinds):
                tid, positive = f'BD{(family-1)*12+position+1:03d}', kind != 'unanswerable'
                form = ['approval_inquiry', 'approval_filter', 'completion_inquiry', 'completion_filter'][position] if position < 4 else 'other'
                requested = 'approved' if form == 'approval_filter' else 'done' if form == 'completion_filter' else None
                gold = [f'BC{(family-1)*6+1:03d}'] if positive else []
                if kind == 'terse_ambiguous':
                    gold.append(f'BC{(family-1)*6+2:03d}')
                other_family = family+1 if family % 2 else family-1
                tasks.append({'task_id': tid, 'actor': owner, 'family_id': family_id,
                              'query': '가상자료', 'kind': kind, 'question_form': form, 'requested_state': requested,
                              'answerability': 'answerable' if positive else 'unanswerable',
                              'accepted_document_ids': gold, 'intent': 'Synthetic protocol fixture intent.',
                              'gold_rationale': 'Synthetic protocol fixture rationale.', 'target_description': '가상자료',
                              'wrong_target_document_ids': [f'BC{(other_family-1)*6+1:03d}'] if position < 4 else []})
                focus.append({'task_id': tid, 'business_id': business, 'focus_quote': '가상자료',
                              'question_form': form, 'requested_state': requested})
                if form.startswith('completion_'):
                    focus[-1]['requested_scope'] = {'extent': 'unspecified', 'quantity': None, 'total': None,
                                                   'unit': None, 'part_label': None, 'expression': ''}
        folder = 'holdout/authoring/'
        payloads = {'documents-raw.json': {'dataset': 'P1R-LOCAL-CLOSURE-HOLDOUT-3', 'fictional': True, 'documents': docs},
                    'metadata-raw.json': {'rows': metadata},
                    'queries-raw.json': {'rows': tasks}, 'queries-reviewed.json': {'rows': tasks},
                    'evidence-catalog-raw.json': {'businesses': businesses, 'entries': []},
                    'evidence-catalog-reviewed.json': {'businesses': businesses, 'entries': []},
                    'task-focus-raw.json': {'rows': focus}, 'task-focus-reviewed.json': {'rows': focus},
                    'queries-blind.json': {'rows': [{k: t[k] for k in ('task_id', 'actor', 'query')} for t in tasks]}}
        for name, value in payloads.items():
            self.save(folder+name, value)
        hashes = {name: artifacts.sha(self.root/folder/name) for name in RAW}
        blind_hash = artifacts.sha(self.root/folder/'queries-blind.json')
        self.save(folder+'qa-blind-manifest.json', {'created_utc': '2020-01-01T00:03:00+00:00',
            'raw_files': hashes, 'blind_sha256': blind_hash, 'visible_fields': ['task_id', 'actor', 'query']})
        first_tasks, decisions = [], []
        for task in tasks:
            judgments = [{'doc_id': doc['doc_id'], 'accepted': doc['doc_id'] in task['accepted_document_ids'],
                          'rationale': 'Synthetic protocol fixture decision.'} for doc in docs if doc['owner'] == task['actor']]
            first_tasks.append({**{k: task[k] for k in ('task_id', 'actor', 'query', 'accepted_document_ids')},
                                'candidate_judgments': judgments})
            decisions += [{'task_id': task['task_id'], **judgment} for judgment in judgments]
        first = self.save(folder+'qa-first-pass.json', {'saved_utc': '2020-01-01T00:04:00+00:00',
            'reviewer': 'synthetic-first-pass', 'blind_sha256': blind_hash, 'documents_sha256': hashes['documents-raw.json'],
            'permitted_query_fields': ['task_id', 'actor', 'query'], 'tasks': first_tasks})
        self.save(folder+'qa-review.json', {'reviewed_utc': '2020-01-01T00:05:00+00:00',
            'reviewer': 'synthetic-final-review', 'passed': True, 'reviewed_tasks': 72, 'candidate_decisions': 864,
            'raw_files': hashes, 'reviewed_files': {name: artifacts.sha(self.root/folder/name) for name in REVIEWED},
            'first_pass_sha256': artifacts.sha(first), 'candidate_judgments': decisions,
            'task_reviews': [{'task_id': task['task_id']} for task in tasks]})

    def test_real_synthetic_pdf_build_input_freeze_and_once_only_trial(self):
        import closure_build
        import closure_seal
        import closure_trial
        self.code_cli()
        self.create_synthetic_authoring()
        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(artifacts, 'ROOT', self.root))
            stack.enter_context(mock.patch.object(closure_build, 'ROOT', self.root))
            stack.enter_context(mock.patch.object(closure_seal, 'ROOT', self.root))
            stack.enter_context(mock.patch.object(closure_trial, 'ROOT', self.root))
            stack.enter_context(redirect_stdout(StringIO()))
            with mock.patch('sys.argv', ['closure_build.py', '--authoring', str(self.root/'holdout/authoring')]):
                closure_build.main()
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
                closure_trial.Trial('holdout', self.root/'reports/holdout-02')

    def test_expanded_candidate_minima_and_fresh_identity_are_registered(self):
        self.assertEqual({'hit1_correct': 53, 'hit3_correct': 60},
                         continuation.candidate_minimum('expanded-dev', {}))
        self.assertTrue(hasattr(self.generation, 'validate_fresh_identity'), 'Fresh generation identity guard missing')
        docs = [{'doc_id': f'BC{i:03d}', 'family_id': f'AD{(i-1)//6+1}'} for i in range(1, 37)]
        tasks = [{'task_id': f'BD{i:03d}', 'family_id': f'AD{(i-1)//12+1}'} for i in range(1, 73)]
        self.generation.validate_fresh_identity(docs, tasks)
        for kind in ('docs', 'tasks', 'family'):
            changed_docs, changed_tasks = copy.deepcopy(docs), copy.deepcopy(tasks)
            if kind == 'docs':
                changed_docs[0]['doc_id'] = 'BA001'
            elif kind == 'tasks':
                changed_tasks[0]['task_id'] = 'BB001'
            else:
                changed_docs[0]['family_id'] = 'AD7'
            with self.subTest(kind=kind), self.assertRaises((AssertionError, ValueError)):
                self.generation.validate_fresh_identity(changed_docs, changed_tasks)

    def test_actual_source_root_cannot_downgrade_when_marker_is_removed(self):
        self.assertTrue(self.generation.generation_required(Path(self.generation.__file__).resolve().parent))
        (self.root/'reports/continuation-parent.json').unlink()
        with self.assertRaises((AssertionError, ValueError, OSError)):
            self.validate()

    def test_third_development_and_parent_references_are_all_required(self):
        for name in ('expanded_development', 'expanded_manifest', 'expanded_paired', 'expanded_audit',
                     'generation_contract', *self.generation.PARENT_REFERENCES):
            seal = self.seal()
            del seal['references'][name]
            with self.subTest(name=name), self.assertRaises((AssertionError, ValueError)):
                self.validate(seal)

    def test_frozen_three_dataset_document_contract_cannot_be_omitted_or_downgraded(self):
        self.assertTrue(hasattr(self.generation, 'verify_generation_contract'), 'Frozen document contract guard missing')
        self.generation.verify_generation_contract(self.root)
        path = self.root/'reports/generation-contract-freeze.json'
        for field, value in [('development_datasets', ['current-dev', 'promoted-dev']),
                             ('fresh_dataset', 'P1R-LOCAL-CLOSURE-HOLDOUT-2'),
                             ('files', {}), ('fresh_semantic_contents_opened_by_root_or_implementer', True)]:
            self.save(path.relative_to(self.root), {**self.contract, field: value})
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                self.generation.verify_generation_contract(self.root)
        self.save(path.relative_to(self.root), self.contract)
        self.save('SCOPE.md', 'changed completion thresholds')
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.verify_generation_contract(self.root)

    def test_each_development_output_and_input_is_bound_to_the_approval(self):
        for prefix in ('development', 'promoted', 'expanded'):
            path = self.paths[prefix+'_paired']
            before = path.read_bytes()
            try:
                path.write_bytes(before+b' ')
                with self.subTest(prefix=prefix), self.assertRaises((AssertionError, ValueError)):
                    self.validate()  # Ref hash updated, reviewer binding deliberately stale.
            finally:
                path.write_bytes(before)
        for dataset in ('current-dev', 'promoted-dev', 'expanded-dev'):
            path = self.root/dataset/'bundle/tasks.json'
            before = path.read_bytes()
            try:
                path.write_bytes(before+b' ')
                with self.subTest(dataset=dataset), self.assertRaises((AssertionError, ValueError)):
                    self.validate()
            finally:
                path.write_bytes(before)

    def test_third_review_source_candidate_and_independence_cannot_be_substituted(self):
        for role in ('spec', 'quality'):
            path = self.paths[role]
            original = artifacts.load(path)
            for field, value in [('expanded_candidate', 'other'), ('expanded_dataset', 'holdout'),
                                 ('expanded_approval_bindings', {}), ('independent_from_implementation', False)]:
                self.save(path.relative_to(self.root), {**original, field: value})
                with self.subTest(role=role, field=field), self.assertRaises((AssertionError, ValueError)):
                    self.validate()
            self.save(path.relative_to(self.root), original)

    def test_failed_third_audit_or_missing_semantic_gate_cannot_freeze(self):
        path = self.paths['expanded_audit']
        original = artifacts.load(path)
        for value in ({**original, 'passed': False}, {**original, 'gates': {}},
                      {**original, 'semantic_available': False}, {**original, 'bindings': {}}):
            self.save(path.relative_to(self.root), value)
            with self.assertRaises((AssertionError, ValueError)):
                self.validate()

    def test_source_mutation_and_added_unsealed_file_are_rejected(self):
        seal = self.seal()
        extra = self.save('service/doc_service/later.py', 'unsealed = True')
        with self.assertRaises((AssertionError, ValueError)):
            self.validate(seal)
        extra.unlink()
        path = self.root/'closure_generation.py'
        path.write_text('# modified after review', encoding='utf8')
        with self.assertRaises((AssertionError, ValueError)):
            self.validate(seal)

    def test_parent_66_additional_test_ids_cannot_be_removed_or_replaced(self):
        path = self.paths['tests']
        report = artifacts.load(path)
        report['successful_tests'][-2] = 'substituted-parent-test'
        self.save(path.relative_to(self.root), report)
        proof_path = self.paths['tests_provenance']
        proof = artifacts.load(proof_path)
        proof['result_sha256'] = artifacts.sha(path)
        self.save(proof_path.relative_to(self.root), proof)
        with self.assertRaises((AssertionError, ValueError)):
            self.validate()

    def test_parent_ledger_cannot_be_replaced_with_a_self_consistent_summary(self):
        path = self.root/'reports/parent09-artifact-ledger.json'
        changed = artifacts.load(path)
        changed[0]['sha256'] = '0'*64
        self.save(path.relative_to(self.root), changed)
        self.save('reports/parent09-artifact-summary.json', {'files': len(changed), 'ledger_sha256': artifacts.sha(path)})
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.verify_generation_parent(self.root)

    def test_parent_code_and_input_seals_are_checked_against_fixed_ledger(self):
        for name in ('closure-code-seal.json', 'closure-input-seal.json'):
            path = self.parent/'reports'/name
            before = path.read_bytes()
            try:
                path.write_bytes(before+b' ')
                with self.subTest(name=name), self.assertRaises((AssertionError, ValueError)):
                    self.generation.verify_generation_parent(self.root)
            finally:
                path.write_bytes(before)

    def test_parent_preservation_rejects_unregistered_files(self):
        self.generation.verify_generation_parent(self.root, preservation=True)
        self.parent_save('reports/unregistered-later.json', {'added_after_ledger': True})
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.verify_generation_parent(self.root, preservation=True)

    def test_expanded_baseline_parity_uses_the_parent_once_only_responses(self):
        rows = audit.read_rows(self.parent/'reports/holdout-01/paired-results.jsonl')
        paired = {row['task_id']: row for row in rows}
        self.assertEqual(2, audit.verify_previous_response_parity(self.root, paired, 'expanded-dev'))
        paired['BD-fixture']['body']['response'] = {'ok': False}
        with self.assertRaises(audit.AuditError):
            audit.verify_previous_response_parity(self.root, paired, 'expanded-dev')

    def materialize(self):
        code = self.seal()
        self.save('reports/closure-code-seal.json', code)
        directory = self.root/'holdout/authoring'
        directory.mkdir(parents=True)
        self.save('holdout/authoring/qa-review.json', {'synthetic': True})
        self.generation.record_first_open(self.root, directory)
        self.save('holdout/bundle/tasks.json', {'synthetic': 'no search'})
        files = self.entries([p for p in (self.root/'holdout').rglob('*') if p.is_file()])
        build = {'passed': True, 'dataset': self.generation.FRESH_DATASET, 'seed': self.generation.FRESH_SEED,
                 'documents': 36, 'tasks': 72, 'created_utc': artifacts.now(),
                 'authoring_directory': 'holdout/authoring', 'materialized_files': files,
                 'authoring_files': [row for row in files if '/authoring/' in row['path']],
                 'authoring_unchanged_during_build': True}
        self.save('reports/closure-input-build.json', build)
        inputs = {'created_utc': artifacts.now(), 'files': files,
                  'code_seal_sha256': artifacts.sha(self.root/'reports/closure-code-seal.json'),
                  'build_sha256': artifacts.sha(self.root/'reports/closure-input-build.json')}
        self.generation.validate_generation_inputs(self.root, code, inputs)
        self.save('reports/closure-input-seal.json', inputs)
        return code, inputs

    def test_full_three_development_open_build_input_and_single_trial_claim(self):
        self.materialize()
        result = self.generation.claim_holdout(self.root, self.root/'reports/holdout-01')
        self.assertEqual('reports/holdout-01', result['output'])
        with self.assertRaises(FileExistsError):
            self.generation.claim_holdout(self.root, self.root/'reports/holdout-retry')
        with self.assertRaises(FileExistsError):
            self.generation.record_first_open(self.root, self.root/'holdout/authoring')

    def test_invalid_three_dataset_approval_cannot_create_first_open(self):
        code = self.seal()
        del code['references']['expanded_audit']
        self.save('reports/closure-code-seal.json', code)
        (self.root/'holdout/authoring').mkdir(parents=True)
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.record_first_open(self.root, self.root/'holdout/authoring')
        self.assertFalse((self.root/'reports/closure-holdout-first-open.json').exists())

    def test_first_open_cannot_precede_its_code_freeze_timestamp(self):
        code = self.seal()
        code['created_utc'] = '2099-01-01T00:00:00+00:00'
        self.save('reports/closure-code-seal.json', code)
        (self.root/'holdout/authoring').mkdir(parents=True)
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.record_first_open(self.root, self.root/'holdout/authoring')
        self.assertFalse((self.root/'reports/closure-holdout-first-open.json').exists())

    def test_authoring_and_build_inventory_cannot_change_after_materialization(self):
        code, inputs = self.materialize()
        path = self.root/'holdout/authoring/qa-review.json'
        path.write_text('{"different":true}', encoding='utf8')
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.validate_generation_inputs(self.root, code, inputs)
        self.assertFalse((self.root/'reports/closure-holdout-attempt.json').exists())

    def test_new_authoring_file_resealed_input_and_postfreeze_code_are_rejected(self):
        code, inputs = self.materialize()
        extra = self.save('holdout/authoring/later.json', {'not_validated': True})
        inputs['files'] += self.entries([extra])
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.validate_generation_inputs(self.root, code, inputs)
        extra.unlink()
        self.save('service/doc_service/late.py', '# added after freeze')
        with self.assertRaises((AssertionError, ValueError)):
            self.generation.claim_holdout(self.root, self.root/'reports/holdout-01')
        self.assertFalse((self.root/'reports/closure-holdout-attempt.json').exists())

    def test_wrong_generation_or_out_of_order_build_cannot_claim_attempt(self):
        code, inputs = self.materialize()
        build_path = self.root/'reports/closure-input-build.json'
        original = artifacts.load(build_path)
        for field, value in [('dataset', 'P1R-LOCAL-CLOSURE-HOLDOUT-2'), ('seed', 0),
                             ('created_utc', '2019-01-01T00:00:00+00:00')]:
            self.save(build_path.relative_to(self.root), {**original, field: value})
            inputs['build_sha256'] = artifacts.sha(build_path)
            with self.subTest(field=field), self.assertRaises((AssertionError, ValueError)):
                self.generation.validate_generation_inputs(self.root, code, inputs)


class AuditIndexNormalizationTests(unittest.TestCase):
    def setUp(self):
        self.area = tempfile.TemporaryDirectory()
        self.addCleanup(self.area.cleanup)
        self.run = Path(self.area.name)

    def fixture(self, text):
        metadata = {f'D{i:02d}': {'title': 'ＴＩＴＬＥ 문서', 'category': '가상', 'tags': ['ＴＡＧ']}
                    for i in range(36)}
        documents, snapshots = {}, {}
        content_bytes = b'synthetic local bytes'
        import hashlib
        digest = hashlib.sha256(content_bytes).hexdigest()
        for i in range(36):
            doc_id, owner = f'D{i:02d}', f'P{i//12+1}'
            documents[doc_id] = {'owner': owner, 'version': 1, 'expected_text': text, 'sha256': digest}
        candidates = {owner: sorted(doc_id for doc_id, doc in documents.items() if doc['owner']==owner)
                      for owner in ('P1', 'P2', 'P3')}
        def save(name, value):
            path = self.run/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value), encoding='utf8')
        save('controls.json', {'candidate_sets': candidates, 'limit': 20, 'same_documents': True,
                              'same_metadata': True, 'raw_query_only': True, 'live_service_ai_calls': 0})
        save('setup.json', [{'arm': arm, 'doc_id': doc_id, 'ready_text_metadata_blob_index_match': True}
                           for arm in audit.ARMS for doc_id in documents])
        tasks = {f'T{i:02d}': {'actor': f'P{i//24+1}'} for i in range(72)}
        usage = {owner: {'monthly_documents': 12, 'monthly_queries': 24, 'backup_bytes': 0,
                         'storage_bytes': len(content_bytes)} for owner in candidates}
        save('usage.json', {arm: usage for arm in audit.ARMS})
        for arm in audit.ARMS:
            docs, index, blobs = [], [], {}
            for doc_id, doc in documents.items():
                meta = metadata[doc_id]
                docs.append({'doc_id': doc_id, 'owner_id': doc['owner'], 'version': 1,
                    'text': text, 'state': 'ready', 'metadata': meta, 'original_sha256': digest, 'size_bytes': len(content_bytes)})
                content = text if arm == 'body' else ' '.join([text, meta['title'], meta['category'], *meta['tags']])
                tokens = Counter(t for t in normalize('NFKC', content).lower().split() if t != '문서')
                index.append({'doc_id': doc_id, 'owner_id': doc['owner'], 'version': 1, 'tokens': dict(tokens)})
                blob = f'blobs/{doc["owner"]}/{digest}.pdf'
                blob_path = self.run/'states'/arm/blob
                blob_path.parent.mkdir(parents=True, exist_ok=True)
                blob_path.write_bytes(content_bytes)
                blobs[blob] = digest
            snapshot = {'documents': docs, 'index': index, 'blobs': blobs}
            snapshots[arm] = snapshot
            save(arm+'-before.json', snapshot)
            save(arm+'-after.json', snapshot)
        return documents, tasks, metadata, snapshots

    def test_nfkc_case_and_standalone_document_stopword_match_real_index_contract(self):
        documents, tasks, metadata, _ = self.fixture('ＡＢＣ abc 문서 문서함 ① 1')
        try:
            self.assertEqual(3, len(audit.verify_setup(self.run, documents, tasks, metadata)))
        except audit.AuditError as error:
            self.fail('Valid normalized service indexes were rejected: '+str(error))

    def test_tampered_unnormalized_missing_and_stopword_index_tokens_are_rejected(self):
        for change in ('unnormalized', 'missing', 'stopword'):
            documents, tasks, metadata, snapshots = self.fixture('ＡＢＣ abc 문서 문서함 ① 1')
            tokens = snapshots['body']['index'][0]['tokens']
            if change == 'unnormalized':
                tokens['ａｂｃ'] = tokens.pop('abc')
            elif change == 'missing':
                del tokens['문서함']
            else:
                tokens['문서'] = 1
            for when in ('before', 'after'):
                (self.run/f'body-{when}.json').write_text(json.dumps(snapshots['body']), encoding='utf8')
            with self.subTest(change=change), self.assertRaisesRegex(audit.AuditError, 'Index tokens mismatch'):
                audit.verify_setup(self.run, documents, tasks, metadata)


if __name__ == '__main__':
    unittest.main()
