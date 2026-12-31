"""Preserve the parent audit process streams and exact prelaunch script bytes."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

C = Path(__file__).resolve().parent
W = C.parents[2]
out = C / 'parent-command-v01'
out.mkdir()


def pin(file):
    raw = Path(file).read_bytes()
    return dict(record_ref=str(Path(file).resolve()), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def save(file, value):
    with Path(file).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


files = [C / 'verify-saved-evidence-v01.py', C / 'inspect-parent-readiness-v01.mjs', Path(__file__)]
scripts = [pin(file) for file in files]
for index, file in enumerate(files):
    with (out / ('prelaunch-' + str(index) + file.suffix)).open('xb') as stream:
        stream.write(file.read_bytes())
command = [sys.executable, '-X', 'utf8', str(files[0])]
save(out / 'plan.json', dict(command=command, cwd=str(W), scripts=scripts, repetitions=1, automatic_retries=0))
with (out / 'stdout.log').open('xb') as stdout, (out / 'stderr.log').open('xb') as stderr:
    process = subprocess.run(command, cwd=W, stdout=stdout, stderr=stderr, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
result = dict(exit_code=process.returncode, plan=pin(out / 'plan.json'), stdout=pin(out / 'stdout.log'), stderr=pin(out / 'stderr.log'), scripts_unchanged=all(pin(row['record_ref']) == row for row in scripts), automatic_retries=0)
save(out / 'result.json', result)
print(json.dumps(result))
raise SystemExit(process.returncode)
