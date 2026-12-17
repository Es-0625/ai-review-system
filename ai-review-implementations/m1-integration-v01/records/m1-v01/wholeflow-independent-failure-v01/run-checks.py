"""Run fixed local simulations and read-only checks. No live model or retry path."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[4]
tag = sys.argv[1]
assert re.fullmatch(r'[a-z0-9-]+', tag)
directory = HERE / 'proof' / tag
directory.mkdir(parents=True, exist_ok=False)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def put(name, value):
    with (directory / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

names = sorted(p.name for p in HERE.iterdir() if p.is_file() and p.suffix in ['.mjs', '.json', '.py'])
source_before = {name: sha((HERE / name).read_bytes()) for name in names}
tests = ['controller.test.mjs', 'failure-evidence.test.mjs', 'report.test.mjs']
command = ['node', '--test', '--test-reporter=tap', '--test-concurrency=1', *[str(HERE / name) for name in tests]]
put('plan.json', {'scope':'local_only', 'command':command, 'tests':tests, 'source_sha256':source_before,
                 'automatic_retry':False, 'live_execution':False, 'expected_tests':42})
env = os.environ.copy()
env['M1_OBSERVATION_PROOF'] = str(directory)
env.pop('M1_FAILURE_OLD', None)
with (directory / 'stdout.tap').open('xb') as out, (directory / 'stderr.txt').open('xb') as err:
    result = subprocess.run(command, cwd=WORKSPACE, env=env, stdout=out, stderr=err)
stdout = (directory / 'stdout.tap').read_bytes()
stderr = (directory / 'stderr.txt').read_bytes()
counts = {}
for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']:
    matches = re.findall(r'^# '+key+r' (\d+)\s*$', stdout.decode('utf-8'), re.M)
    counts[key] = int(matches[0]) if len(matches) == 1 else None
unchanged = all(sha((HERE / name).read_bytes()) == digest for name, digest in source_before.items())
passed = result.returncode == 0 and counts == {'tests':42,'pass':42,'fail':0,'cancelled':0,'skipped':0,'todo':0} and not stderr and unchanged
summary = {'status':'passed' if passed else 'failed', 'exit_code':result.returncode, 'counts':counts,
           'source_unchanged':unchanged, 'stdout_sha256':sha(stdout), 'stderr_sha256':sha(stderr),
           'stderr_bytes':len(stderr), 'actual_model_calls':0, 'live_evaluation':'not_run',
           'execution_kind':'explicit_local_simulation_and_read_only_inspection', 'automatic_retries':0,
           'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
put('result.json', summary)
print(json.dumps(summary))
sys.exit(0 if passed else 1)
