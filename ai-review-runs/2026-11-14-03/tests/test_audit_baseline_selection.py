"""Synthetic baseline and byte-boundary migration checks; no held-out access."""
from pathlib import Path
from unittest.mock import patch
import ast
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def module_from_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


references = module_from_file('baseline_reference_fixtures', ROOT / 'tests/test_audit_review_reference.py')
audit = references.audit


class BaselineSelectionTests(unittest.TestCase):
    def fixture(self):
        fixture = references.SavedTestFixture(module=audit)
        self.addCleanup(fixture.close)
        return fixture

    def test_selected_baseline_path_is_reported_and_failed_first_attempt_is_preserved(self):
        fixture = self.fixture()
        first = fixture.root / 'reports/baseline-01/result.json'
        fixture.write(first, {'success': False, 'executed': 2, 'passed': 1, 'failures': ['synthetic first failure']})
        before = first.read_bytes()
        result = fixture.route()
        self.assertFalse(audit.FAILURES)
        self.assertEqual(result.get('baseline_run'), 'reports/baseline-02')
        self.assertEqual(first.read_bytes(), before)

    def test_missing_declared_baseline_never_selects_another_successful_run(self):
        fixture = self.fixture()
        (fixture.root / 'reports' / audit.BASELINE_RUN).rename(fixture.root / 'reports/baseline-03')
        with self.assertRaises(FileNotFoundError):
            fixture.route()

    def boundary_result(self, *, changed_path=None, missing_baseline_id=False):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        parent = Path(temporary.name)
        old, current = parent / '2026-11-14-02', parent / '2026-11-14-03'
        originals = {
            'test_recall_report_facts.py': b"(ROOT / 'dev/bundle/tasks.json')\n(ROOT / 'dev/bundle/assets/documents.json')\n",
            'test_recall_report_target.py': b"(ROOT / 'dev/bundle/tasks.json')\n(ROOT / 'dev/bundle/assets/documents.json')\n",
            'test_audit_review_reference.py': (
                b"        for folder, count, second in (('baseline-01', counts[0], 1), ('actual-final', counts[1], 2)):\n"
                b"        fixture = self.fixture(counts=(663, 664))\n"
                b"        fixture = self.fixture(counts=(663, 664))\n"
                b"        self.assertEqual(actual, expected)\n"),
            'test_unchanged.py': b"unchanged original semantic assertion\n",
        }
        for name, original in originals.items():
            old_path, new_path = old / 'tests' / name, current / 'tests' / name
            old_path.parent.mkdir(parents=True, exist_ok=True)
            new_path.parent.mkdir(parents=True, exist_ok=True)
            old_path.write_bytes(original)
            expected = original
            if name.startswith('test_recall_report_'):
                expected = expected.replace(b"'dev/bundle/", b"'recall-report-dev/bundle/")
            if name == 'test_audit_review_reference.py':
                expected = expected.replace(b"(('baseline-01', counts[0], 1)", b"((getattr(module, 'BASELINE_RUN', 'baseline-01'), counts[0], 1)")
                expected = expected.replace(b'counts=(663, 664)', b'counts=(720, 721)')
            if name == changed_path:
                expected += b'unauthorized assertion change\n'
            new_path.write_bytes(expected)
        for name in ('service/doc_service/search.py', 'service/doc_service/completion_scope.py',
                     'metrics.py', 'evidence_validation.py', 'scope_validation.py'):
            for root in (old, current):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'unchanged scoring or reference semantics\n')
        fixture = references.SavedTestFixture.write
        ids = [f'synthetic.Case.test_{i}' for i in range(720)]
        result = dict(success=True, executed=720, passed=720, successful_tests=ids,
                      errors=[], failures=[], skipped=[])
        fixture(old / 'code-manifest.json', {'new_tests_run': 'reports/new-tests-final'})
        fixture(old / 'reports/new-tests-final/result.json', result)
        baseline = dict(result)
        if missing_baseline_id:
            baseline['successful_tests'] = ids[:-1] + ['synthetic.Case.replacement']
        fixture(current / 'reports/baseline-02/result.json', baseline)
        boundary = module_from_file('synthetic_change_boundary', ROOT / 'verify_change_boundaries.py')
        with patch.object(boundary, 'ROOT', current), patch.object(boundary, 'OLD', old), \
                patch('sys.argv', ['verify_change_boundaries.py', '--output', 'reports/boundary.json']), \
                contextlib.redirect_stdout(io.StringIO()):
            exit_code = boundary.main()
        return exit_code, json.loads((current / 'reports/boundary.json').read_text(encoding='utf8'))

    def test_byte_boundary_accepts_only_declared_mechanical_fixture_edits(self):
        exit_code, result = self.boundary_result()
        self.assertEqual(exit_code, 0, result['failures'])
        self.assertTrue(result['passed'])
        self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 720)
        self.assertEqual(result.get('baseline_ids', {}).get('baseline_run'), 'reports/baseline-02')

    def test_byte_boundary_rejects_any_undeclared_original_test_bytes(self):
        for name in ('test_recall_report_facts.py', 'test_audit_review_reference.py', 'test_unchanged.py'):
            with self.subTest(path=name):
                exit_code, result = self.boundary_result(changed_path=name)
                self.assertNotEqual(exit_code, 0)
                self.assertFalse(result['passed'])
                self.assertTrue(any(name in failure for failure in result['failures']))

    def test_byte_boundary_rejects_lost_original_baseline_id(self):
        exit_code, result = self.boundary_result(missing_baseline_id=True)
        self.assertNotEqual(exit_code, 0)
        self.assertTrue(any('baseline' in failure.lower() for failure in result['failures']))

    def test_preparation_hashes_the_new_synthetic_suite_separately(self):
        source = (ROOT / 'post_run_audit.py').read_text(encoding='utf8')
        prepare = next(node for node in ast.parse(source).body
                       if isinstance(node, ast.FunctionDef) and node.name == 'prepare')
        self.assertIn('test_audit_baseline_selection.py', ast.get_source_segment(source, prepare))


if __name__ == '__main__':
    unittest.main(verbosity=2)
