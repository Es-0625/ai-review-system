"""One fixed local invocation per named attempt; retain every plan and failure."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
r = here.parent

def read(path):
    return json.loads(Path(path).read_text('utf8'))

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def save(path, value):
    with Path(path).open('x', encoding='utf8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

attempt = sys.argv[1]
config = read(here / 'scope-plan.json')['attempts'][attempt]
destination = here / 'proof' / attempt
assert not destination.exists(), 'Preserve each attempt; never overwrite or automatically retry'
destination.mkdir(parents=True)
paths = [here / 'scope-plan.json', Path(__file__)] + [here / p for p in config['tests']]
if (here / 'preservation-before.json').exists():
    paths += [Path(d['record_ref']) for d in read(here / 'preservation-before.json')['files']]
if config.get('binding_index'):
    paths += [Path(p) for p in read(here / config['binding_index'])]
bindings = [descriptor(p) for p in dict.fromkeys(paths)]
command = ['node', '--experimental-vm-modules', '--no-warnings', '--test', '--test-reporter=tap', '--test-concurrency=1'] + config['tests']
plan = {'schema_version': 'M1-CHECKER-ALIGNMENT-LOCAL-PLAN-0.1', 'attempt': attempt,
    'command': command, 'working_directory': str(here), 'expected_tests': config['expected_tests'],
    'expected_outcome': config['expected_outcome'], 'repetitions': 1, 'automatic_retry': False,
    'source_bindings': bindings, 'actual_model_calls': 0, 'actual_probe_calls': 0,
    'real_prepare': False, 'real_environment': False, 'test_timeout': None}
save(destination / 'plan.json', plan)
snapshots = []
for index, item in enumerate(bindings):
    path = Path(item['record_ref'])
    if path.suffix in ['.mjs', '.py', '.json'] and (path.parent == here or path.parent == r / 'wholeflow-baseline-contract-entrypoint-v03' or path.name in ['prepare-baseline-contract-wholeflow-v03.mjs', 'execute-baseline-contract-wholeflow-v03.mjs']):
        snapshot = destination / 'source-snapshot' / (str(index).zfill(4) + path.suffix)
        snapshot.parent.mkdir(exist_ok=True)
        with snapshot.open('xb') as stream:
            stream.write(path.read_bytes())
        snapshots.append({'original': item, 'snapshot': descriptor(snapshot)})
save(destination / 'source-snapshot.json', snapshots)
environment = os.environ.copy()
if config.get('regression_source'):
    environment['ALIGNMENT_REGRESSION_SOURCE'] = str(r / config['regression_source'])
else:
    environment.pop('ALIGNMENT_REGRESSION_SOURCE', None)
result = subprocess.run(command, cwd=here, env=environment, capture_output=True)
for name, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (destination / name).open('xb') as stream:
        stream.write(data)
save(destination / 'exit.json', {'exit_code': result.returncode, 'signal': None,
    'command': command, 'automatic_retry': False})
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
unchanged = all(descriptor(d['record_ref']) == d for d in bindings)
strict = (text.startswith('TAP version 13\n') and all(len(v) == 1 for v in matches.values())
    and counts['tests'] == config['expected_tests'] and counts['suites'] == 0
    and all(counts[k] == 0 for k in ['cancelled', 'skipped', 'todo'])
    and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == [str(config['expected_tests'])])
passed = result.returncode == 0 and counts['pass'] == config['expected_tests'] and counts['fail'] == 0
summary = {'schema_version': 'M1-CHECKER-ALIGNMENT-LOCAL-SUMMARY-0.1',
    'status': 'passed' if passed and strict and unchanged else 'failed',
    'exit_code': result.returncode, 'counts': counts, 'source_unchanged': unchanged,
    'complete_fixed_suite': strict, 'expected_outcome': config['expected_outcome'],
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'real_prepare': False, 'real_environment': False, 'prior_suites_rerun': [],
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {name: descriptor(destination / name) for name in ['plan.json', 'stdout.tap', 'stderr.txt', 'exit.json', 'source-snapshot.json']}}
save(destination / 'summary.json', summary)
print(json.dumps({k: summary[k] for k in ['status', 'exit_code', 'counts', 'source_unchanged']}))
sys.exit(0 if summary['status'] == 'passed' else 1)
