"""Synthetic review provenance regressions; no search or held-out content access."""
from pathlib import Path
from unittest.mock import patch
import ast
import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def module_from_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = module_from_file('reference_audit_under_test', ROOT / 'post_run_audit.py')


class SavedTestFixture:
    """Build the actual audit_selected_tests input graph in an isolated directory."""
    def __init__(self, module=audit, counts=(2, 3), relative='reports/spec-review-05/review.json', explicit=True):
        self.module = module
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.original_root, self.original_floor = module.ROOT, module.BASELINE_TEST_FLOOR
        module.ROOT, module.BASELINE_TEST_FLOOR = self.root, counts[0]
        module.CHECKS.clear()
        module.FAILURES.clear()
        for name in ('service/doc_service/synthetic.py', 'tests/test_synthetic.py'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('synthetic fixture source\n', encoding='utf8')
        for name in module.protected_paths():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('synthetic protected source\n', encoding='utf8')
        self.hashes = {name: module.sha(self.root / name) for name in module.protected_paths()}
        for folder, count, second in ((getattr(module, 'BASELINE_RUN', 'baseline-01'), counts[0], 1), ('actual-final', counts[1], 2)):
            destination = self.root / 'reports' / folder
            destination.mkdir(parents=True)
            ids = [f'synthetic.Case.test_{i}' for i in range(count)]
            value = dict(success=True, executed=count, passed=count, successful_tests=ids,
                         failures=[], errors=[], skipped=[], finished_at_utc=f'2026-01-01T00:00:0{second}+00:00')
            self.write(destination / 'result.json', value)
            log = ''.join(f'test_{i} (synthetic.Case.test_{i}) ... ok\n' for i in range(count))
            (destination / 'stdout.txt').write_text(log + f'\nRan {count} tests in 0.001s\n\nOK\n', encoding='utf8')
        self.source = self.root / 'reports/actual-final'
        self.selected = self.root / 'reports/new-tests-final'
        shutil.copytree(self.source, self.selected)
        self.review_path = self.root / relative
        self.review = dict(passed=True, known_blockers=[], reviewed_source_sha256=dict(self.hashes))
        self.write(self.review_path, self.review)
        self.record = dict(source_run='reports/actual-final', new_test_executions=0,
                           selected_at_utc='2026-01-01T00:00:03+00:00', reviewed_source_sha256=dict(self.hashes),
                           spec_review_sha256=module.sha(self.review_path),
                           files={name: module.sha(self.source / name) for name in ('result.json', 'stdout.txt')})
        if explicit:
            self.record['spec_review_path'] = relative
        self.code = dict(new_tests_run='reports/new-tests-final', sealed_at_utc='2026-01-01T00:00:04+00:00')

    @staticmethod
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

    def change_review(self, **updates):
        self.review.update(updates)
        self.write(self.review_path, self.review)
        self.record['spec_review_sha256'] = self.module.sha(self.review_path)

    def route(self):
        self.write(self.selected / 'selection.json', self.record)
        return self.module.audit_selected_tests(self.code)

    def duplicate(self, relative='reports/copy-review.json'):
        destination = self.root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(self.review_path.read_bytes())
        return destination

    def close(self):
        self.module.ROOT, self.module.BASELINE_TEST_FLOOR = self.original_root, self.original_floor
        self.temporary.cleanup()


class ReviewReferenceTests(unittest.TestCase):
    def fixture(self, **kwargs):
        fixture = SavedTestFixture(**kwargs)
        self.addCleanup(fixture.close)
        return fixture

    def assert_route_passes(self, fixture):
        result = fixture.route()
        self.assertEqual(audit.FAILURES, [])
        self.assertEqual(result['matching_review_files'], [fixture.review_path.relative_to(fixture.root).as_posix()])
        return result

    def assert_route_rejects(self, fixture):
        fixture.route()
        self.assertTrue(any(failure['category'] == 'test_provenance' for failure in audit.FAILURES), audit.FAILURES)

    def qa_fixture(self):
        fixture = self.fixture()
        directory = fixture.root / 'holdout/authoring'
        documents = [{'doc_id': f'D{o}_{i}', 'owner': f'P{o}'} for o in range(3) for i in range(12)]
        tasks = [{'task_id': f'T{o}_{i}', 'actor': f'P{o}', 'query': f'Synthetic query {o}/{i}',
                  'accepted_document_ids': []} for o in range(3) for i in range(24)]
        raw_names = ('documents-raw.json', 'metadata-raw.json', 'queries-raw.json',
                     'evidence-catalog-raw.json', 'task-focus-raw.json')
        for name in raw_names:
            fixture.write(directory / name, {'fixture': name})
        blind = {'rows': [{key: task[key] for key in ('task_id', 'actor', 'query')} for task in tasks]}
        fixture.write(directory / 'queries-blind.json', blind)
        hashes = {name: audit.sha(directory / name) for name in raw_names}
        manifest = dict(created_utc='2026-01-01T00:00:01+00:00', visible_fields=['task_id', 'actor', 'query'],
                        raw_files=hashes, blind_sha256=audit.sha(directory / 'queries-blind.json'))
        reviews = [{**task, 'accepted_document_ids': [f'D{task["actor"][1:]}_0']} for task in tasks]
        decisions = dict(saved_utc='2026-01-01T00:00:02+00:00', permitted_query_fields=['task_id', 'actor', 'query'],
                         reviewed_tasks=72, errors=[], raw_files=hashes, blind_sha256=manifest['blind_sha256'],
                         task_reviews=reviews, candidate_judgments=[
                             dict(task_id=task['task_id'], doc_id=doc['doc_id'], accepted=doc['doc_id'] in task['accepted_document_ids'],
                                  rationale='Independent synthetic source-based rationale')
                             for task in reviews for doc in documents if task['actor'] == doc['owner']])
        fixture.write(directory / 'qa-blind-manifest.json', manifest)
        fixture.write(directory / 'qa-independent-decisions.json', decisions)
        return fixture, directory, tasks, documents, manifest, decisions

    def test_actual_route_accepts_explicit_nested_review(self):
        fixture = self.fixture()
        result = self.assert_route_passes(fixture)
        self.assertEqual(result['selection']['review_path'], 'reports/spec-review-05/review.json')

    def test_actual_route_accepts_explicit_top_level_review(self):
        self.assert_route_passes(self.fixture(relative='reports/code-review.json'))

    def test_actual_route_legacy_discovers_nested_unique_matching_hash(self):
        self.assert_route_passes(self.fixture(explicit=False))

    def test_actual_route_legacy_accepts_top_level_review(self):
        self.assert_route_passes(self.fixture(relative='reports/code-review.json', explicit=False))

    def test_actual_route_legacy_rejects_ambiguous_matching_hashes(self):
        fixture = self.fixture(relative='reports/code-review.json', explicit=False)
        fixture.duplicate('reports/another-review.json')
        self.assert_route_rejects(fixture)

    def test_actual_route_legacy_rejects_missing_hash(self):
        fixture = self.fixture(explicit=False)
        fixture.record['spec_review_sha256'] = 'f' * 64
        self.assert_route_rejects(fixture)

    def test_actual_route_explicit_path_disambiguates_duplicate_bytes(self):
        fixture = self.fixture()
        fixture.duplicate()
        self.assert_route_passes(fixture)

    def test_actual_route_missing_explicit_path_cannot_fall_back_to_matching_review(self):
        fixture = self.fixture(relative='reports/code-review.json')
        fixture.record['spec_review_path'] = 'reports/missing/review.json'
        self.assert_route_rejects(fixture)

    def test_actual_route_wrong_explicit_hash_cannot_use_different_review(self):
        fixture = self.fixture()
        fallback = fixture.duplicate()
        fixture.change_review(note='Different bytes at the explicit path')
        fixture.record['spec_review_sha256'] = audit.sha(fallback)
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_failed_review(self):
        fixture = self.fixture()
        fixture.change_review(passed=False)
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_nonempty_blockers(self):
        fixture = self.fixture()
        fixture.change_review(known_blockers=['synthetic blocker'])
        self.assert_route_rejects(fixture)

    def test_actual_route_requires_explicit_empty_blocker_list(self):
        fixture = self.fixture(relative='reports/code-review.json')
        fixture.change_review(known_blockers=None)
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_incomplete_review_source_map(self):
        fixture = self.fixture()
        incomplete = dict(fixture.hashes)
        incomplete.pop(next(iter(incomplete)))
        fixture.change_review(reviewed_source_sha256=incomplete)
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_extra_review_source_map_entry(self):
        fixture = self.fixture()
        fixture.change_review(reviewed_source_sha256={**fixture.hashes, 'undeclared.py': 'e' * 64})
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_selection_map_not_matching_frozen_sources(self):
        fixture = self.fixture()
        fixture.record['reviewed_source_sha256'] = {}
        self.assert_route_rejects(fixture)

    def test_actual_route_rejects_outside_or_noncanonical_explicit_paths_without_fallback(self):
        fixture = self.fixture(relative='reports/code-review.json')
        paths = ['outside.json', '../reports/code-review.json', '/reports/code-review.json',
                 'C:/reports/code-review.json', 'reports/../reports/code-review.json',
                 'reports\\code-review.json', 'reports//code-review.json', '', None]
        for relative in paths:
            with self.subTest(relative=relative):
                audit.FAILURES.clear()
                fixture.record['spec_review_path'] = relative
                self.assert_route_rejects(fixture)

    def test_actual_route_missing_review_is_recorded_failure_not_rebound(self):
        fixture = self.fixture()
        fixture.review_path.unlink()
        self.assert_route_rejects(fixture)

    def test_helper_accepts_nested_and_top_level_explicit_reference(self):
        self.assertTrue(hasattr(audit, 'resolve_review_reference'), 'strict review resolver is missing')
        for relative in ('reports/code-review.json', 'reports/nested/review.json'):
            with self.subTest(relative=relative):
                fixture = self.fixture(relative=relative)
                resolved, review = audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes)
                self.assertEqual(resolved, fixture.review_path)
                self.assertEqual(review, fixture.review)

    def test_helper_rejects_failed_review_incomplete_code_wrong_hash_and_outside_path(self):
        self.assertTrue(hasattr(audit, 'resolve_review_reference'), 'strict review resolver is missing')
        for problem in ('failed', 'incomplete', 'wrong_hash', 'outside', 'missing', 'malformed_json'):
            with self.subTest(problem=problem):
                fixture = self.fixture()
                if problem == 'failed':
                    fixture.change_review(passed=False)
                elif problem == 'incomplete':
                    fixture.change_review(reviewed_source_sha256={})
                elif problem == 'wrong_hash':
                    fixture.record['spec_review_sha256'] = 'f' * 64
                elif problem == 'outside':
                    fixture.record['spec_review_path'] = '../outside.json'
                elif problem == 'missing':
                    fixture.record['spec_review_path'] = 'reports/missing.json'
                else:
                    fixture.review_path.write_text('{', encoding='utf8')
                    fixture.record['spec_review_sha256'] = audit.sha(fixture.review_path)
                with self.assertRaises(ValueError):
                    audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes)

    def test_helper_legacy_requires_unique_hash_and_explicit_requirement_is_enforced(self):
        self.assertTrue(hasattr(audit, 'resolve_review_reference'), 'strict review resolver is missing')
        fixture = self.fixture(explicit=False)
        resolved, _ = audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes)
        self.assertEqual(resolved, fixture.review_path)
        with self.assertRaises(ValueError):
            audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes, allow_legacy=False)
        fixture.duplicate()
        with self.assertRaises(ValueError):
            audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes)
        fixture.record['spec_review_sha256'] = 'f' * 64
        with self.assertRaises(ValueError):
            audit.resolve_review_reference(fixture.record, fixture.root, fixture.hashes)

    def test_original_auditor_failure_remains_reproducible_in_isolated_fixture(self):
        original_path = ROOT.parent / '2026-11-14-01/post_run_audit.py'
        before = audit.sha(original_path)
        original = module_from_file('unchanged_original_auditor', original_path)
        fixture = self.fixture(module=original, explicit=False)
        fixture.route()
        self.assertEqual([(item['category'], item['check']) for item in original.FAILURES],
                         [('test_provenance', 'selection links a preserved independent review hash')])
        self.assertEqual(audit.sha(original_path), before)

    def test_selector_records_exact_root_relative_review_path(self):
        fixture = self.fixture(counts=(720, 721))
        selector = module_from_file('selection_under_test', ROOT / 'select_test_evidence.py')
        with patch.object(selector, 'ROOT', fixture.root), patch('sys.argv', ['select_test_evidence.py',
                '--source-run', 'actual-final', '--review', 'spec-review-05/review.json', '--output', 'selected-cli']), contextlib.redirect_stdout(io.StringIO()):
            selector.main()
        record = json.loads((fixture.root / 'reports/selected-cli/selection.json').read_text(encoding='utf8'))
        self.assertEqual(record.get('spec_review_path'), 'reports/spec-review-05/review.json')
        self.assertEqual(record['spec_review_sha256'], audit.sha(fixture.review_path))

    def test_selector_rejects_incomplete_review_before_creating_selection(self):
        fixture = self.fixture(counts=(720, 721))
        fixture.change_review(reviewed_source_sha256={})
        selector = module_from_file('selection_incomplete_under_test', ROOT / 'select_test_evidence.py')
        with patch.object(selector, 'ROOT', fixture.root), patch('sys.argv', ['select_test_evidence.py',
                '--source-run', 'actual-final', '--review', 'spec-review-05/review.json', '--output', 'selected-cli']), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises((AssertionError, ValueError)):
                selector.main()
        self.assertFalse((fixture.root / 'reports/selected-cli').exists())

    def test_seal_requires_valid_explicit_review_reference_before_freezing(self):
        fixture = self.fixture()
        tree = ast.parse((ROOT / 'seal_inputs.py').read_text(encoding='utf8'))
        functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
        self.assertIn('require_selected_review', functions, 'seal must validate the actual selected review before writing its manifest')
        self.assertTrue(any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'require_selected_review'
                            for node in ast.walk(functions['main'])), 'code seal must call the reference gate')
        namespace = dict(ROOT=fixture.root, sha=audit.sha, resolve_review_reference=audit.resolve_review_reference)
        isolated = ast.Module(body=[functions['require_complete_review'], functions['require_selected_review']], type_ignores=[])
        exec(compile(isolated, str(ROOT / 'seal_inputs.py'), 'exec'), namespace)
        files = [fixture.root / name for name in fixture.hashes]
        namespace['require_selected_review'](fixture.record, files)
        for change in ({'spec_review_path': 'reports/missing.json'}, {'spec_review_sha256': 'f' * 64},
                       {'reviewed_source_sha256': {}}):
            with self.subTest(change=change):
                with self.assertRaises((AssertionError, ValueError)):
                    namespace['require_selected_review']({**fixture.record, **change}, files)
        without_path = dict(fixture.record)
        without_path.pop('spec_review_path')
        with self.assertRaises((AssertionError, ValueError)):
            namespace['require_selected_review'](without_path, files)

    def test_blind_review_query_projection_hides_kind_family_and_all_gold_fields(self):
        self.assertTrue(hasattr(audit, 'audit_blind_queries'), 'blind query boundary check is missing')
        task = dict(task_id='synthetic', actor='P', query='synthetic question', kind='hidden_kind',
                    family_id='hidden_family', accepted_document_ids=['D'], answerability='answerable')
        blind = {'rows': [{key: task[key] for key in ('task_id', 'actor', 'query')}]}
        audit.FAILURES.clear()
        result = audit.audit_blind_queries(blind, [task])
        self.assertEqual(audit.FAILURES, [])
        self.assertEqual(result['visible_fields'], ['task_id', 'actor', 'query'])
        for key in ('kind', 'family_id', 'accepted_document_ids', 'answerability'):
            with self.subTest(leaked=key):
                audit.FAILURES.clear()
                audit.audit_blind_queries({'rows': [{**blind['rows'][0], key: task[key]}]}, [task])
                self.assertTrue(audit.FAILURES)

    def test_blind_review_projection_rejects_missing_duplicate_changed_and_extra_rows(self):
        self.assertTrue(hasattr(audit, 'audit_blind_queries'), 'blind query boundary check is missing')
        task = dict(task_id='synthetic', actor='P', query='synthetic question')
        for rows in ([], [task, task], [{**task, 'actor': 'other'}], [{**task, 'query': 'changed'}],
                     [task, {**task, 'task_id': 'extra'}]):
            with self.subTest(rows=rows):
                audit.FAILURES.clear()
                audit.audit_blind_queries({'rows': rows}, [task])
                self.assertTrue(audit.FAILURES)

    def test_preparation_must_cover_reference_route_tests_as_a_separate_hashed_suite(self):
        source = (ROOT / 'post_run_audit.py').read_text(encoding='utf8')
        functions = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
        prepare_source = ast.get_source_segment(source, functions['prepare'])
        self.assertIn('test_audit_review_reference.py', prepare_source)
        self.assertIn('selftest_sources_sha256', prepare_source)

    def test_qa_provenance_preserves_first_pass_without_forcing_authored_gold(self):
        self.assertTrue(hasattr(audit, 'audit_qa_provenance'), 'independent QA provenance audit is missing')
        fixture, directory, tasks, documents, _, _ = self.qa_fixture()
        result = audit.audit_qa_provenance(directory, tasks, documents)
        self.assertEqual(audit.FAILURES, [])
        self.assertEqual(result['candidate_decisions'], 864)
        self.assertEqual(result['task_reviews'], 72)
        self.assertEqual(tasks[0]['accepted_document_ids'], [])

    def test_qa_provenance_rejects_leaked_fields_wrong_hash_and_reversed_chronology(self):
        self.assertTrue(hasattr(audit, 'audit_qa_provenance'), 'independent QA provenance audit is missing')
        for problem in ('fields', 'hash', 'time'):
            with self.subTest(problem=problem):
                fixture, directory, tasks, documents, manifest, decisions = self.qa_fixture()
                if problem == 'fields':
                    decisions['permitted_query_fields'].append('kind')
                elif problem == 'hash':
                    decisions['blind_sha256'] = 'f' * 64
                else:
                    decisions['saved_utc'] = '2025-12-31T23:59:59+00:00'
                fixture.write(directory / 'qa-independent-decisions.json', decisions)
                audit.audit_qa_provenance(directory, tasks, documents)
                self.assertTrue(audit.FAILURES)

    def test_qa_provenance_rejects_missing_duplicate_and_other_owner_candidate_pairs(self):
        self.assertTrue(hasattr(audit, 'audit_qa_provenance'), 'independent QA provenance audit is missing')
        for problem in ('missing', 'duplicate', 'other_owner'):
            with self.subTest(problem=problem):
                fixture, directory, tasks, documents, _, decisions = self.qa_fixture()
                if problem == 'missing':
                    decisions['candidate_judgments'].pop()
                elif problem == 'duplicate':
                    decisions['candidate_judgments'][-1] = decisions['candidate_judgments'][0]
                else:
                    decisions['candidate_judgments'][0]['doc_id'] = 'D1_0'
                fixture.write(directory / 'qa-independent-decisions.json', decisions)
                audit.audit_qa_provenance(directory, tasks, documents)
                self.assertTrue(audit.FAILURES)


if __name__ == '__main__':
    unittest.main(verbosity=2)
