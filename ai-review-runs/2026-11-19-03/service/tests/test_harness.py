"""Evidence capture failures are tested separately from service behavior."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
from acceptance import Run


class HarnessTests(unittest.TestCase):
    def test_dispatch_exception_keeps_input_and_failure_evidence(self):
        class RaisingDispatcher:
            def dispatch(self, request):
                raise RuntimeError('transport failure used only to test recorder')
        with tempfile.TemporaryDirectory() as directory:
            runner = Run(Path(directory) / 'out')
            request = {'request_id': 'record-before-call', 'token': None, 'op': 'get', 'args': {'doc_id': 'D001'}}
            with self.assertRaises(RuntimeError):
                runner.send(RaisingDispatcher(), request)
            path = runner.output / 'requests.jsonl'
            self.assertTrue(path.is_file(), 'input must be saved before calling dispatcher')
            self.assertEqual(json.loads(path.read_text(encoding='utf-8')), request)
            failure_path = runner.output / 'dispatch-exceptions.jsonl'
            self.assertTrue(failure_path.is_file(), 'exception must leave structured evidence')
            self.assertEqual(json.loads(failure_path.read_text(encoding='utf-8'))['request_id'], request['request_id'])

    def test_unknown_expected_key_fails_instead_of_silently_passing(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = Run(Path(directory) / 'out')
            with self.assertRaisesRegex(AssertionError, 'unknown expected field'):
                runner.check_expected(None, {}, {'unrecognized_assertion': True}, {}, {}, {})

    def test_failed_assertion_preserves_real_repository_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = Run(Path(directory) / 'out')
            with self.assertRaisesRegex(AssertionError, 'deliberate harness failure'):
                with runner.fresh() as service:
                    runner.ready(service)
                    raise AssertionError('deliberate harness failure')
            saved = list(runner.output.glob('failure-state-*.json'))
            self.assertEqual(len(saved), 1)
            snapshot = json.loads(saved[0].read_text(encoding='utf-8'))
            self.assertEqual(snapshot['documents'][0]['doc_id'], 'D001')
            self.assertEqual(snapshot['documents'][0]['state'], 'ready')
            self.assertEqual(len(snapshot['blobs']), 1)

    def test_smoke_timeout_preserves_partial_output_and_no_invented_exit(self):
        import run_smoke
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'out'
            timeout = subprocess.TimeoutExpired(['synthetic-test'], 30, output=b'partial-response\n', stderr=b'partial-diagnostic\n')
            with patch('sys.argv', ['run_smoke.py', '--output', str(out)]), patch.object(run_smoke.subprocess, 'run', side_effect=timeout):
                self.assertEqual(run_smoke.main(), 1)
            self.assertEqual((out / 'responses.jsonl').read_bytes(), b'partial-response\n')
            self.assertEqual((out / 'stderr.txt').read_bytes(), b'partial-diagnostic\n')
            result = json.loads((out / 'result.json').read_text(encoding='utf-8'))
            self.assertIsNone(result['exit_code'])
            self.assertEqual(result['failure']['kind'], 'timeout')
            self.assertFalse(result['passed'])


if __name__ == '__main__':
    unittest.main()
