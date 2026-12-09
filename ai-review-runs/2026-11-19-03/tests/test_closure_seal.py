"""A passing review must approve the exact tested candidate before fresh opening."""
from contextlib import ExitStack, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import closure_artifacts as artifacts
import closure_seal as seal
import closure_audit as audit_tool


class CandidateApprovalTests(unittest.TestCase):
    def execute(self, change=None, audit_after=False, rewrite_review_after=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            def write(name, value):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(value), encoding='utf8')
                return path
            source = root / 'service/doc_service/unit.py'
            source.parent.mkdir(parents=True)
            source.write_text('answer = 42\n', encoding='utf8')
            code = [{'path': 'service/doc_service/unit.py', 'sha256': artifacts.sha(source), 'bytes': source.stat().st_size}]
            search = {'success': True, 'errors': [], 'failures': [], 'skipped': [],
                      'passed': 933, 'successful_tests': ['old-test']}
            write('reports/baseline-02/result.json', search)
            write('reports/search/result.json', search)
            write('reports/service/result.json', {'exit_code': 0, 'executed': 61, 'passed': 61, 'errors': [], 'failures': []})
            for mode in ('search', 'service'):
                write(f'reports/{mode}/source-provenance.json', {
                    'unchanged': True, 'exit_code': 0, 'files': code,
                    'code_paths': [x['path'] for x in code],
                    'result_sha256': artifacts.sha(root/f'reports/{mode}/result.json')})
            dev = root / 'reports/development-test'
            manifest = write('reports/development-test/run-input-manifest.json', {'files': code})
            paired = write('reports/development-test/paired-results.jsonl', {'immutable': 'saved output'})
            write('reports/development-test/summary.json', {'status': 'completed', 'dataset': 'current-dev'})
            bindings = {manifest.name: artifacts.sha(manifest), paired.name: artifacts.sha(paired)}
            approvals = {}
            for role in ('spec', 'quality'):
                approvals[role] = {'passed': True, 'reviewer': role, 'independent_from_implementation': True,
                                   'candidate': dev.name, 'dataset': 'current-dev',
                                   'approval_bindings': {**bindings, 'code_sha256': {x['path']: x['sha256'] for x in code}}}
            audit = {'passed': True, 'dataset': 'current-dev', 'bindings': dict(bindings)}
            if change:
                change(approvals, audit)
            for role, value in approvals.items():
                write(f'reports/{role}.json', value)
            write('reports/audit.json', audit)
            args = ['closure_seal.py', 'code', '--tests', str(root/'reports/search'),
                    '--service-tests', str(root/'reports/service'), '--spec', str(root/'reports/spec.json'),
                    '--quality', str(root/'reports/quality.json'), '--development', str(dev),
                    '--development-audit', str(root/'reports/audit.json')]
            with ExitStack() as stack:
                stack.enter_context(patch.object(artifacts, 'ROOT', root))
                stack.enter_context(patch.object(seal, 'ROOT', root))
                stack.enter_context(patch('sys.argv', args))
                stack.enter_context(redirect_stdout(StringIO()))
                seal.main()
            if audit_after:
                self.assertTrue(hasattr(audit_tool, 'verify_review_approvals'), 'Fresh review-source validation missing')
                refs = json.loads((root/'reports/closure-code-seal.json').read_text(encoding='utf8'))['references']
                if rewrite_review_after:
                    changed = approvals['quality']
                    changed['approval_bindings']['code_sha256']['service/doc_service/unit.py'] = '0' * 64
                    path = write('reports/quality.json', changed)
                    refs['quality']['sha256'] = artifacts.sha(path)
                return audit_tool.verify_review_approvals(root, refs, {x['path']: x for x in code})
            return (root/'reports/closure-code-seal.json').exists()

    def test_matching_independent_reviews_can_seal(self):
        self.assertTrue(self.execute())

    def test_bare_passed_boolean_cannot_authorize_opening(self):
        def change(reviews, audit):
            reviews['quality'] = {'passed': True}
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_review_of_other_output_is_rejected(self):
        def change(reviews, audit):
            reviews['spec']['approval_bindings']['paired-results.jsonl'] = '0' * 64
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_review_of_old_code_is_rejected(self):
        def change(reviews, audit):
            reviews['quality']['approval_bindings']['code_sha256']['service/doc_service/unit.py'] = '0' * 64
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_incomplete_review_source_coverage_is_rejected(self):
        def change(reviews, audit):
            reviews['quality']['approval_bindings']['code_sha256'] = {}
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_other_development_audit_cannot_authorize_opening(self):
        def change(reviews, audit):
            audit['bindings']['run-input-manifest.json'] = '0' * 64
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_same_reviewer_cannot_claim_two_independent_reviews(self):
        def change(reviews, audit):
            reviews['quality']['reviewer'] = reviews['spec']['reviewer']
        with self.assertRaises((AssertionError, ValueError)):
            self.execute(change)

    def test_other_candidate_or_nonindependent_review_is_rejected(self):
        for field, value in [('candidate', 'development-old'), ('dataset', 'holdout'),
                             ('independent_from_implementation', False)]:
            with self.subTest(field=field):
                def change(reviews, audit):
                    reviews['spec'][field] = value
                with self.assertRaises((AssertionError, ValueError)):
                    self.execute(change)

    def test_fresh_audit_accepts_same_approved_source(self):
        self.assertTrue(self.execute(audit_after=True))

    def test_fresh_audit_rejects_stale_approval_even_if_report_digest_is_resealed(self):
        self.assertTrue(hasattr(audit_tool, 'verify_review_approvals'), 'Fresh review-source validation missing')
        with self.assertRaises(audit_tool.AuditError):
            self.execute(audit_after=True, rewrite_review_after=True)


if __name__ == '__main__':
    unittest.main()
