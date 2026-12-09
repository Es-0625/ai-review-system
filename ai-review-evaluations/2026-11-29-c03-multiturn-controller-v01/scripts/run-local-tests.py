"""Append-only test attempts with source snapshots. No live model invocation."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NODE = r'<USER_HOME>/AppData/Local/Programs/nodejs/node.exe'
label = sys.argv[1] if len(sys.argv) == 2 else ''
if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', label):
    raise SystemExit('A unique lowercase attempt label is required')
attempt = ROOT / 'records/local-tests' / label
attempt.mkdir(parents=True, exist_ok=False)
files = []
for area in ('controller', 'tests', 'scripts', 'basis', 'data'):
    for source in sorted((ROOT / area).rglob('*')):
        if not source.is_file():
            continue
        rel = source.relative_to(ROOT)
        target = attempt / 'sources' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        data = source.read_bytes()
        target.write_bytes(data)
        files.append({'path': rel.as_posix(), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
(attempt / 'sources.json').write_text(json.dumps({'files': files}, indent=2)+'\n', encoding='utf-8')
env = __import__('os').environ.copy()
env['F01_TEST_RECORDS'] = str(attempt / 'runs')
freeze = attempt / 'test-execution-freeze.json'
freeze.write_text(json.dumps({'files':files},indent=2)+'\n',encoding='utf-8')
env['F01_TEST_FREEZE'] = str(freeze)
tests = sorted(str(p) for p in (ROOT/'tests').glob('*.test.mjs'))
cmd = [NODE, '--test', '--test-concurrency=1', '--test-reporter=tap', *tests]
result = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True)
(attempt/'stdout.tap').write_bytes(result.stdout)
(attempt/'stderr.txt').write_bytes(result.stderr)
out = result.stdout.decode('utf-8', errors='replace')
counts = {k:int(v) for k,v in re.findall(r'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$',out,re.M)}
summary = {'date':'2026-11-29','timezone':'Asia/Seoul','label':label,'exit_code':result.returncode,'counts':counts,'source_files':len(files),'scope':'local_synthetic_controller_regression','live_evaluation':'not_run','command':cmd}
(attempt/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
if result.returncode:
    print('\n'.join(line for line in out.splitlines() if any(x in line for x in ['not ok','error:', 'expected:', 'actual:', 'location:'])))
raise SystemExit(result.returncode)
