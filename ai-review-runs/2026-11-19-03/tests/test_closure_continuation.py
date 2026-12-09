"""The exposed failed evaluation cannot be skipped at the next freeze."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import sys
from unittest import mock
import closure_continuation as continuation

from closure_continuation import (candidate_minimum, historical_trial_path,
                                  promoted_references, validate_continuation_seal,
                                  verify_prior_ledger)


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.save('service/doc_service/example.py', 'actual source')
        ledger = []
        for dataset, parent in [('current-dev', 'current-dev'), ('promoted-dev', 'holdout')]:
            path = self.save(dataset+'/bundle/tasks.json', {'original': dataset})
            ledger.append({'path': 'ai-review-runs/2026-11-18-08/'+parent+'/bundle/tasks.json',
                           'sha256': self.digest(path), 'bytes': path.stat().st_size})
        self.service_result = {'exit_code': 0, 'passed': 61, 'executed': 61, 'errors': [],
                               'failures': [], 'skipped': [], 'successful_tests': [f'service-test-{i}' for i in range(61)]}
        service_baseline = self.save('reports/inherited-service-baseline.json', self.service_result)
        ledger.append({'path': 'ai-review-runs/2026-11-18-08/reports/final-service-18/result.json',
                       'sha256': self.digest(service_baseline), 'bytes': service_baseline.stat().st_size})
        ledger_path = self.save('reports/prior-artifact-ledger.json', ledger)
        summary_path = self.save('reports/prior-artifact-summary.json',
                                 {'files': len(ledger), 'ledger_sha256': self.digest(ledger_path)})
        initial_path = self.save('reports/initial-copy-manifest.json', {'files': []})
        constants = mock.patch.multiple(continuation, FIXED_PRIOR_COUNT=len(ledger),
                                        FIXED_PRIOR_SHA256=self.digest(ledger_path), create=True)
        constants.start()
        self.addCleanup(constants.stop)
        self.code = [{'path': p.relative_to(self.root).as_posix(), 'sha256': self.digest(p),
                      'bytes': p.stat().st_size} for p in (self.source, summary_path, initial_path, service_baseline)]
        primary_manifest = self.save('reports/development-01/run-input-manifest.json',
                                     {'dataset': 'current-dev', 'files': self.code})
        primary_paired = self.save('reports/development-01/paired-results.jsonl', 'original AX output')
        self.save('reports/development-01/summary.json', {'dataset': 'current-dev', 'status': 'completed'})
        primary_bindings = {'run-input-manifest.json': self.digest(primary_manifest),
                            'paired-results.jsonl': self.digest(primary_paired)}
        self.save('reports/development-audit.json',
                  {'passed': True, 'dataset': 'current-dev', 'bindings': primary_bindings})
        self.run = self.root / 'reports/promoted-01'
        self.manifest = self.save('reports/promoted-01/run-input-manifest.json',
                                 {'dataset': 'promoted-dev', 'files': self.code})
        self.paired = self.save('reports/promoted-01/paired-results.jsonl', '{"actual":"output"}\n')
        self.save('reports/promoted-01/summary.json', {'dataset': 'promoted-dev', 'status': 'completed'})
        self.bindings = {'run-input-manifest.json': self.digest(self.manifest),
                         'paired-results.jsonl': self.digest(self.paired)}
        self.audit = self.save('reports/promoted-audit.json',
                              {'passed': True, 'dataset': 'promoted-dev', 'bindings': self.bindings})
        self.reviews = []
        for role in ('spec', 'quality'):
            review = {'passed': True, 'independent_from_implementation': True, 'reviewer': role,
                      'dataset': 'current-dev', 'candidate': 'development-01',
                      'approval_bindings': {**primary_bindings,
                          'code_sha256': {e['path']: e['sha256'] for e in self.code}},
                      'promoted_dataset': 'promoted-dev', 'promoted_candidate': self.run.name,
                      'promoted_approval_bindings': {**self.bindings,
                          'code_sha256': {e['path']: e['sha256'] for e in self.code}}}
            self.reviews.append(review)
            self.save('reports/'+role+'.json', review)
        ids = [f'inherited-test-{i}' for i in range(1062)]
        self.save('reports/inherited/result.json', {'success': True, 'passed': 1062, 'executed': 1062,
                  'successful_tests': ids, 'errors': [], 'failures': [], 'skipped': []})
        self.save('reports/current/result.json', {'success': True, 'passed': 1063, 'executed': 1063,
                  'successful_tests': ids+['new-test'], 'errors': [], 'failures': [], 'skipped': []})
        self.save('reports/service/result.json', self.service_result)
        for folder, mode in (('current', 'search'), ('service', 'service')):
            stdout = self.save('reports/'+folder+'/driver-stdout.txt', 'actual fixture stdout')
            runner = self.root/('run_search_tests.py' if mode=='search' else 'service/run_tests.py')
            self.save('reports/'+folder+'/source-provenance.json', {
                'mode': mode, 'exit_code': 0, 'unchanged': True,
                'result_sha256': self.digest(self.root/'reports'/folder/'result.json'),
                'source_failure': None, 'driver_stdout_sha256': self.digest(stdout),
                'started_utc': '2026-11-18T00:58:00+00:00',
                'finished_utc': '2026-11-18T00:59:00+00:00',
                'files': self.code, 'code_paths': [row['path'] for row in self.code],
                'command': [sys.executable, '-B', '-X', 'utf8', str(runner), '--output', str(stdout.parent)]})

    def save(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding='utf8')
        return path

    def digest(self, path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def promoted(self, **changes):
        kw = {'root': self.root, 'run': self.run, 'audit_path': self.audit,
              'spec': self.reviews[0], 'quality': self.reviews[1], 'code': self.code}
        kw.update(changes)
        return promoted_references(**kw)

    def seal(self):
        paths = self.promoted()
        paths.update(spec=self.root/'reports/spec.json', quality=self.root/'reports/quality.json',
                     tests=self.root/'reports/current/result.json',
                     inherited_tests=self.root/'reports/inherited/result.json',
                     development=self.root/'reports/development-01/summary.json',
                     development_manifest=self.root/'reports/development-01/run-input-manifest.json',
                     development_paired=self.root/'reports/development-01/paired-results.jsonl',
                     development_audit=self.root/'reports/development-audit.json',
                     service_tests=self.root/'reports/service/result.json',
                     tests_provenance=self.root/'reports/current/source-provenance.json',
                     service_tests_provenance=self.root/'reports/service/source-provenance.json')
        return {'files': self.code, 'created_utc': '2026-11-18T01:00:00+00:00',
                'references': {key: {'path': value.relative_to(self.root).as_posix(),
                'sha256': self.digest(value)} for key,value in paths.items()}}

    def test_both_development_datasets_keep_their_registered_candidate_minimum(self):
        self.assertEqual({'hit1_correct': 53, 'hit3_correct': 58}, candidate_minimum('current-dev', {}))
        self.assertEqual({'hit1_correct': 49, 'hit3_correct': 59}, candidate_minimum('promoted-dev', {}))
        self.assertEqual('2026-11-18-08', historical_trial_path(self.root, 'promoted-dev').parts[-4])
        self.assertEqual('2026-11-18-07', historical_trial_path(self.root, 'current-dev').parts[-4])

    def test_passed_promoted_run_is_bound_to_both_reviews_and_current_source(self):
        self.assertEqual(4, len(self.promoted()))
        self.assertEqual(1062, validate_continuation_seal(self.root, self.seal())['inherited_tests'])

    def test_failed_or_differently_bound_promoted_audit_blocks_freeze(self):
        for change in ({'passed': False}, {'dataset': 'holdout'}, {'bindings': {}}):
            obj = {'passed': True, 'dataset': 'promoted-dev', 'bindings': self.bindings, **change}
            self.save('reports/promoted-audit.json', obj)
            with self.subTest(change=change), self.assertRaises((AssertionError, ValueError)):
                self.promoted()

    def test_each_review_must_approve_exact_promoted_output_and_source(self):
        for role in ('spec', 'quality'):
            for field, value in [('promoted_candidate', 'other'), ('promoted_dataset', 'holdout'),
                                 ('promoted_approval_bindings', {}), ('independent_from_implementation', False)]:
                review = copy.deepcopy(self.reviews[0 if role=='spec' else 1])
                review[field] = value
                with self.subTest(role=role, field=field), self.assertRaises((AssertionError, ValueError)):
                    self.promoted(**{role: review})

    def test_new_source_cannot_use_an_old_promoted_pass(self):
        code = copy.deepcopy(self.code)
        code[0]['sha256'] = '0'*64
        with self.assertRaises((AssertionError, ValueError)):
            self.promoted(code=code)

    def test_missing_promoted_references_or_tampered_report_blocks_first_open(self):
        seal = self.seal()
        del seal['references']['promoted_audit']
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)
        seal = self.seal()
        self.save('reports/promoted-audit.json', {'passed': True})
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)

    def test_existing_1062_test_ids_may_not_disappear(self):
        seal = self.seal()
        path = self.root/'reports/current/result.json'
        current = json.loads(path.read_text())
        current['successful_tests'].pop(0)
        self.save('reports/current/result.json', current)
        seal['references']['tests']['sha256'] = self.digest(path)
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)

    def test_preservation_ledger_matches_its_fixed_count_and_digest(self):
        ledger = [{'path': 'example', 'sha256': '0'*64, 'bytes': 1}]
        path = self.save('reports/prior-artifact-ledger.json', ledger)
        self.save('reports/prior-artifact-summary.json', {'files': 1, 'ledger_sha256': self.digest(path)})
        with mock.patch.multiple(continuation, FIXED_PRIOR_COUNT=1, FIXED_PRIOR_SHA256=self.digest(path)):
            self.assertEqual(ledger, verify_prior_ledger(self.root))
            replacement = [{'path': 'different', 'sha256': '1'*64, 'bytes': 2}]
            self.save('reports/prior-artifact-ledger.json', replacement)
            self.save('reports/prior-artifact-summary.json', {'files': 1, 'ledger_sha256': self.digest(path)})
            with self.assertRaises((AssertionError, ValueError)):
                verify_prior_ledger(self.root)

    def test_primary_development_references_cannot_be_missing_or_changed_before_open(self):
        for key in ('development', 'development_manifest', 'development_paired', 'development_audit'):
            seal = self.seal()
            with self.subTest(key=key, mode='missing'), self.assertRaises((AssertionError, ValueError)):
                del seal['references'][key]
                validate_continuation_seal(self.root, seal)
            seal = self.seal()
            path = self.root/seal['references'][key]['path']
            old = path.read_bytes()
            try:
                path.write_bytes(old+b' ')
                with self.subTest(key=key, mode='changed'), self.assertRaises((AssertionError, ValueError)):
                    validate_continuation_seal(self.root, seal)
            finally:
                path.write_bytes(old)

    def test_resealed_primary_review_still_requires_actual_approved_code(self):
        seal = self.seal()
        review = copy.deepcopy(self.reviews[0])
        review['approval_bindings']['code_sha256'] = {}
        path = self.save('reports/spec.json', review)
        seal['references']['spec']['sha256'] = self.digest(path)
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)

    def test_added_source_and_changed_development_gold_block_first_open(self):
        seal = self.seal()
        extra = self.save('service/doc_service/unsealed.py', 'new source')
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)
        extra.unlink()
        self.save('promoted-dev/bundle/tasks.json', {'changed': 'gold'})
        with self.assertRaises((AssertionError, ValueError)):
            validate_continuation_seal(self.root, seal)

    def test_input_chain_is_checked_before_claiming_the_one_shot(self):
        materialized = []
        for name in ('holdout/bundle/tasks.json', 'holdout/authoring/queries-reviewed.json'):
            path = self.save(name, {'verified': True})
            materialized.append({'path': name, 'sha256': self.digest(path), 'bytes': path.stat().st_size})
        materialized.sort(key=lambda row: row['path'])
        code = {'created_utc': '2026-11-18T01:00:00+00:00'}
        code_path = self.save('reports/closure-code-seal.json', code)
        build = {'passed': True, 'documents': 36, 'tasks': 72, 'created_utc': '2026-11-18T01:02:00+00:00',
                 'authoring_directory': 'holdout/authoring', 'materialized_files': materialized,
                 'authoring_unchanged_during_build': True,
                 'authoring_files': [row for row in materialized if '/authoring/' in row['path']]}
        build_path = self.save('reports/closure-input-build.json', build)
        first = {'first_root_semantic_access': True, 'code_seal_sha256': self.digest(code_path),
                 'opened_utc': '2026-11-18T01:01:00+00:00', 'authoring_directory': 'holdout/authoring'}
        self.save('reports/closure-holdout-first-open.json', first)
        seal = {'code_seal_sha256': self.digest(code_path), 'build_sha256': self.digest(build_path),
                'created_utc': '2026-11-18T01:03:00+00:00', 'files': materialized}
        self.assertTrue(continuation.verify_input_chain(self.root, code, seal))
        for change in ({'code_seal_sha256': '0'*64}, {'build_sha256': '0'*64},
                       {'created_utc': '2026-11-18T00:59:00+00:00'}):
            with self.subTest(change=change), self.assertRaises((AssertionError, ValueError)):
                continuation.verify_input_chain(self.root, code, {**seal, **change})
        first['code_seal_sha256'] = '1'*64
        self.save('reports/closure-holdout-first-open.json', first)
        with self.assertRaises((AssertionError, ValueError)):
            continuation.verify_input_chain(self.root, code, seal)

    def test_service_result_and_both_provenances_are_required_before_open(self):
        for key in ('service_tests', 'tests_provenance', 'service_tests_provenance'):
            seal = self.seal()
            del seal['references'][key]
            with self.subTest(key=key), self.assertRaises((AssertionError, ValueError)):
                validate_continuation_seal(self.root, seal)

    def test_resealed_failed_service_or_provenance_cannot_authorize_open(self):
        for key, field, value in [('service_tests', 'passed', 60),
                                  ('tests_provenance', 'unchanged', False),
                                  ('service_tests_provenance', 'result_sha256', '0'*64)]:
            seal = self.seal()
            path = self.root/seal['references'][key]['path']
            old = path.read_bytes()
            try:
                report = json.loads(old)
                report[field] = value
                path.write_text(json.dumps(report), encoding='utf8')
                seal['references'][key]['sha256'] = self.digest(path)
                with self.subTest(key=key), self.assertRaises((AssertionError, ValueError)):
                    validate_continuation_seal(self.root, seal)
            finally:
                path.write_bytes(old)

    def test_materialized_inputs_cannot_be_replaced_or_added_then_resealed(self):
        (self.root/'holdout/authoring').mkdir(parents=True, exist_ok=True)
        for name in ('holdout/bundle/tasks.json', 'holdout/authoring/queries-reviewed.json'):
            path = self.save(name, {'actual_qa_approved': True})
            row = {'path': name, 'sha256': self.digest(path), 'bytes': path.stat().st_size}
            build = {'materialized_files': [row], 'authoring_directory': 'holdout/authoring',
                     'authoring_unchanged_during_build': True,
                     'authoring_files': [row] if '/authoring/' in name else []}
            original = path.read_bytes()
            self.assertTrue(continuation.verify_materialization(self.root, build, {'files': [row]}))
            path.write_text('{"stale_copy":true}', encoding='utf8')
            changed = {'path': name, 'sha256': self.digest(path), 'bytes': path.stat().st_size}
            with self.subTest(name=name), self.assertRaises((AssertionError, ValueError)):
                continuation.verify_materialization(self.root, build, {'files': [changed]})
            path.write_bytes(original)
            path.unlink()
        path = self.save('holdout/bundle/tasks.json', {'approved': True})
        row = {'path': 'holdout/bundle/tasks.json', 'sha256': self.digest(path), 'bytes': path.stat().st_size}
        build = {'materialized_files': [row], 'authoring_directory': 'holdout/authoring',
                 'authoring_unchanged_during_build': True, 'authoring_files': []}
        self.assertTrue(continuation.verify_materialization(self.root, build, {'files': [row]}))
        extra = self.save('holdout/authoring/later.json', {'not_part_of_build': True})
        extra_row = {'path': 'holdout/authoring/later.json', 'sha256': self.digest(extra), 'bytes': extra.stat().st_size}
        with self.assertRaises((AssertionError, ValueError)):
            continuation.verify_materialization(self.root, build, {'files': [row, extra_row]})

    def test_service_success_ids_cannot_be_missing_duplicated_or_replace_parent_tests(self):
        result_path = self.root/'reports/service/result.json'
        proof_path = self.root/'reports/service/source-provenance.json'
        original_report, original_proof = result_path.read_bytes(), proof_path.read_bytes()
        for mode in ('missing', 'duplicate', 'replace'):
            seal = self.seal()
            report = json.loads(original_report)
            if mode == 'missing':
                del report['successful_tests']
            elif mode == 'duplicate':
                report['successful_tests'][-1] = report['successful_tests'][0]
            else:
                report['successful_tests'][-1] = 'substituted-service-test'
            try:
                result_path.write_text(json.dumps(report), encoding='utf8')
                proof = json.loads(original_proof)
                proof['result_sha256'] = self.digest(result_path)
                proof_path.write_text(json.dumps(proof), encoding='utf8')
                seal['references']['service_tests']['sha256'] = self.digest(result_path)
                seal['references']['service_tests_provenance']['sha256'] = self.digest(proof_path)
                with self.subTest(mode=mode), self.assertRaises((AssertionError, ValueError)):
                    validate_continuation_seal(self.root, seal)
            finally:
                result_path.write_bytes(original_report)
                proof_path.write_bytes(original_proof)


if __name__ == '__main__':
    unittest.main()
