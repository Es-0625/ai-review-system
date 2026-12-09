"""Persist an actual CLI smoke transcript without reusing existing state."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT.parent / 'bundle'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    payload = (BUNDLE / 'smoke-requests.jsonl').read_bytes()
    (out / 'requests.jsonl').write_bytes(payload)
    cmd = [sys.executable, '-X', 'utf8', '-m', 'doc_service', '--assets', str(BUNDLE / 'assets'),
           '--state-dir', str(out / 'state'), '--provider', 'recorded', '--clock', '2026-11-11T00:00:00Z']
    failure = None
    try:
        result = subprocess.run(cmd, cwd=ROOT, input=payload, capture_output=True, timeout=30)
        stdout, stderr, exit_code = result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, exit_code = exc.stdout or b'', exc.stderr or b'', None
        failure = {'kind': 'timeout', 'timeout_seconds': 30}
    except OSError as exc:
        stdout, stderr, exit_code = b'', b'', None
        failure = {'kind': 'startup', 'exception': type(exc).__name__}
    (out / 'responses.jsonl').write_bytes(stdout)
    (out / 'stderr.txt').write_bytes(stderr)
    try:
        responses = [json.loads(s) for s in stdout.decode('utf-8').splitlines()]
        digest = '3923adb218d9c655c8268b2579d76787a8f13888ea34610ef33f75aeae15d661'
        stored = out / 'state/blobs/P01' / (digest + '.pdf')
        checks = {'exit_zero': exit_code == 0, 'response_count_nine': len(responses) == 9,
                  'all_successful': all(r['ok'] for r in responses), 'stderr_empty': not stderr,
                  'last_version_five': responses[-1]['data']['version'] == 5,
                  'original_sha256': responses[-1]['data']['original_sha256'] == digest,
                  'actual_original_bytes': stored.read_bytes() == (BUNDLE / 'assets/pdf/D001.pdf').read_bytes()}
    except Exception as exc:
        checks = {'parse': False, 'error': type(exc).__name__}
    report = {'command': subprocess.list2cmdline(cmd), 'cwd': str(ROOT), 'exit_code': exit_code, 'failure': failure,
              'request_sha256': hashlib.sha256(payload).hexdigest(), 'checks': checks,
              'passed': all(value is True for value in checks.values())}
    (out / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False)); return 0 if report['passed'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
