"""Record a local node:test run without overwriting an earlier attempt."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NODE = Path('<USER_HOME>/AppData/Local/Programs/nodejs/node.exe')
sys.stdout.reconfigure(encoding='utf-8')
label = sys.argv[1]
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', label):
    raise SystemExit('Invalid run label')
patterns = sys.argv[2:] or ['candidate/tests/*.test.mjs', 'candidate/transport/*.test.mjs', 'tests/*.test.mjs']
paths = sorted({p for pattern in patterns for p in ROOT.glob(pattern) if p.is_file()}, key=lambda p: str(p))
if not paths:
    raise SystemExit('No local test files matched')
directory = ROOT / 'records' / 'local-tests' / label
directory.mkdir(parents=True, exist_ok=False)
snapshot = directory / 'sources'
manifest = []
for folder in ['candidate', 'tests', 'evaluation', 'data', 'scripts']:
    for p in (ROOT / folder).rglob('*'):
        if p.is_file():
            relative = p.relative_to(ROOT)
            target = snapshot / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = p.read_bytes()
            target.write_bytes(raw)
            manifest.append({'path': relative.as_posix(), 'sha256': hashlib.sha256(raw).hexdigest()})
reviewer = ROOT / 'docs/semantic-review-rules.md'
if reviewer.is_file():
    raw = reviewer.read_bytes()
    target = snapshot / 'docs/semantic-review-rules.md'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    manifest.append({'path': 'docs/semantic-review-rules.md', 'sha256': hashlib.sha256(raw).hexdigest()})
command = [str(NODE), '--test-reporter=tap', '--test', *[p.relative_to(ROOT).as_posix() for p in paths]]
(directory / 'invocation.json').write_bytes((json.dumps({'date': '2026-11-29', 'timezone': 'Asia/Seoul', 'cwd': str(ROOT), 'command': command, 'source_manifest': manifest, 'actual_model_evaluation': False}, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
result = subprocess.run(command, cwd=ROOT, capture_output=True)
(directory / 'stdout.txt').write_bytes(result.stdout)
(directory / 'stderr.txt').write_bytes(result.stderr)
text = result.stdout.decode('utf-8', errors='replace')
counts = {key: int(match.group(1)) for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped'] if (match := re.search(r'^# ' + key + r' (\d+)\s*$', text, re.M))}
record = {'label': label, 'exit_code': result.returncode, 'counts': counts, 'stdout': 'stdout.txt', 'stderr': 'stderr.txt', 'real_model_calls': 0, 'scope': 'Local node tests; transports use synthetic test doubles, not live model service.'}
(directory / 'result.json').write_bytes((json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
print(json.dumps(record, ensure_ascii=False))
raise SystemExit(result.returncode)
