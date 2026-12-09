"""Real subprocess tests for transport, persistence and the provided smoke file."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT.parent / 'bundle'


def request(name, op, args=None, token='synthetic-P01-token'):
    return {'request_id': name, 'token': token, 'op': op, 'args': args or {}}


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='p1r CLI 한글 ')
        self.state = Path(self.temp.name) / 'state'

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, payload, extra=None):
        command = [sys.executable, '-X', 'utf8', '-m', 'doc_service', '--assets', str(BUNDLE / 'assets'),
                   '--state-dir', str(self.state), '--provider', 'recorded', '--clock', '2026-11-11T00:00:00Z']
        if extra:
            command += extra
        if isinstance(payload, list):
            payload = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in payload).encode('utf-8')
        return subprocess.run(command, input=payload, cwd=ROOT, capture_output=True, timeout=30)

    def responses(self, result):
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        self.assertEqual(result.stderr, b'')
        return [json.loads(line) for line in result.stdout.decode('utf-8').splitlines()]

    def test_nine_provided_smoke_requests(self):
        payload = (BUNDLE / 'smoke-requests.jsonl').read_bytes()
        result = self.invoke(payload)
        responses = self.responses(result)
        self.assertEqual(len(responses), 9)
        self.assertTrue(all(r['ok'] for r in responses), responses)
        self.assertEqual([r['state'] for r in responses], ['received', 'ready', 'ready', 'ready', 'ready', 'ready', 'deleted', 'ready', 'ready'])
        for index, version in [(0, 1), (1, 1), (3, 2), (4, 3), (6, 4), (7, 5), (8, 5)]:
            self.assertEqual(responses[index]['data']['version'], version)
        self.assertEqual(responses[2]['data']['results'][0]['doc_id'], 'D001')
        self.assertEqual(responses[-1]['data']['metadata']['title'], '가상 업무 문서 001')
        self.assertEqual(responses[-1]['data']['original_sha256'], '3923adb218d9c655c8268b2579d76787a8f13888ea34610ef33f75aeae15d661')
        stored = self.state / 'blobs/P01/3923adb218d9c655c8268b2579d76787a8f13888ea34610ef33f75aeae15d661.pdf'
        self.assertEqual(stored.read_bytes(), (BUNDLE / 'assets/pdf/D001.pdf').read_bytes())
        # The second interpreter reads the actual persisted store, not a memory-only response.
        reopened = self.responses(self.invoke([request('reopened', 'get', {'doc_id': 'D001'})]))
        self.assertTrue(reopened[0]['ok'])
        self.assertEqual(reopened[0]['data']['version'], 5)

    def test_valid_business_errors_are_json_and_exit_zero(self):
        responses = self.responses(self.invoke([request('none', 'get', {'doc_id': 'D001'}, None),
                                                 request('missing', 'get', {'doc_id': 'D001'}),
                                                 request('bad-arg', 'list', {'limti': 2})]))
        self.assertEqual(len(responses), 3)
        self.assertEqual([r['error']['code'] for r in responses], ['UNAUTHENTICATED', 'NOT_FOUND', 'INVALID_ARGUMENT'])
        self.assertTrue(all(r['data'] is None for r in responses))

    def test_malformed_json_exits_two_without_content_echo(self):
        result = self.invoke(b'{"sensitive-message": "unclosed\n')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')
        self.assertNotIn(b'sensitive-message', result.stderr)
        self.assertTrue(result.stderr)

    def test_malformed_envelope_exits_two(self):
        for payload in [b'{}\n', b'[]\n', b'null\n', b'{"request_id":"x","token":null,"op":"get","args":[]}\n']:
            with self.subTest(payload=payload):
                result = self.invoke(payload)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b'')

    def test_startup_configuration_error_exits_two(self):
        result = self.invoke(b'', ['--assets', str(Path(self.temp.name) / 'missing')])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')

    def test_bad_clock_is_startup_error(self):
        result = self.invoke(b'', ['--clock', 'not-a-clock'])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')

    def test_valid_lines_before_malformed_are_processed_once(self):
        line = json.dumps(request('initial', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})).encode()
        result = self.invoke(line + b'\nmalformed-sensitive-input\n')
        self.assertEqual(result.returncode, 2)
        responses = [json.loads(s) for s in result.stdout.splitlines()]
        self.assertEqual(len(responses), 1)
        self.assertTrue(responses[0]['ok'])
        self.assertNotIn(b'malformed-sensitive-input', result.stderr)
        state = self.responses(self.invoke([request('read', 'get', {'doc_id': 'D001'})]))
        self.assertEqual(state[0]['state'], 'received')

    def test_clock_persists_and_does_not_rewind_on_restart(self):
        setup = [request('ingest', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}),
                 request('process', 'process', {'doc_id': 'D001', 'expected_version': 1}),
                 request('backup', 'backup', {'snapshot_name': 'persistent-clock'}),
                 request('advance', 'tick', {'advance_seconds': 604800}, 'synthetic-admin-token')]
        self.assertTrue(all(r['ok'] for r in self.responses(self.invoke(setup))))
        result = self.responses(self.invoke([request('restore', 'restore', {'snapshot_name': 'persistent-clock'})]))
        self.assertEqual(result[0]['error']['code'], 'RETENTION_EXPIRED')


if __name__ == '__main__':
    unittest.main()
