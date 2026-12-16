"""Freeze and execute the same three dispatch coupling cases once."""
from pathlib import Path
import importlib.util
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
r = here.parent
integration = r / 'wholeflow-baseline-contract-integration-v01'
spec = importlib.util.spec_from_file_location('u04_dependencies', integration / 'dependencies.py')
dependencies = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dependencies)
descriptor = dependencies.descriptor
proposal = r / 'wholeflow-dispatch-coupling-proposal-v06'
name = sys.argv[1] if len(sys.argv) == 2 else 'proof-001'
assert re.fullmatch(r'proof-\d{3}', name)
dest = here / name
assert not dest.exists(), 'Single-use proof directory; no automatic retry'
before = json.loads((integration / 'preservation-before.json').read_text('utf8'))
assert dependencies.preserved(before)['status'] == 'passed'
names = [
    'candidate conversation uses bound dispatch factory for all seven roles and retains exact receipts',
    'baseline conversation uses the same dispatch factory and its own five-role history',
    'outer control pause after meaning bytes blocks adoption and every later role',
]
test = proposal / 'coupling.test.mjs'
assert re.findall(r"^test\('([^']+)'", test.read_text('utf8'), re.M) == names
closure = dependencies.closure(r, [test], tests=True)
bindings = closure['files'] + [descriptor(path) for path in [Path(__file__), integration / 'dependencies.py',
    integration / 'preservation-before.json', here / 'fixture-source.json']]
bindings = list({item['record_ref']: item for item in bindings}.values())
dest.mkdir()

def dump(filename, value):
    with (dest / filename).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

snapshots = []
for index, item in enumerate(bindings, 1):
    original = Path(item['record_ref'])
    if original.suffix in ['.mjs', '.py', '.txt']:
        target = dest / 'source-snapshot' / (str(index).zfill(4) + original.suffix)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as stream:
            stream.write(original.read_bytes())
        snapshots.append({'original': item, 'snapshot': descriptor(target)})
dump('source-snapshot.json', snapshots)
dump('test-dependencies.json', closure)
command = ['node', '--test', '--test-reporter=tap', '--test-concurrency=1', 'coupling.test.mjs']
dump('plan.json', {'schema_version': 'M1-U04-COUPLING-PLAN-0.1', 'command': command, 'working_directory': str(proposal),
    'tests': ['coupling.test.mjs'], 'fixed_test_names': names, 'expected_tests': 3, 'repetitions': 1, 'automatic_retry': False,
    'source_bindings': bindings, 'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'covered_roles': ['dispatch_coupling'], 'actual_model_calls': 0, 'simulation_only': True,
    'source_snapshot': descriptor(dest / 'source-snapshot.json')})
result = subprocess.run(command, cwd=proposal, capture_output=True)
for filename, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / filename).open('xb') as stream:
        stream.write(data)
dump('exit.json', {'exit_code': result.returncode, 'normal_exit': result.returncode >= 0, 'command': command, 'automatic_retry': False})
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
strict = (text.startswith('TAP version 13\n') and all(len(values) == 1 for values in matches.values())
    and counts['tests'] == counts['pass'] == 3 and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M) == [('ok', str(index), name) for index, name in enumerate(names, 1)]
    and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['3']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I))
preservation = dependencies.preserved(before)
dump('preservation-after.json', preservation)
unchanged = preservation['status'] == 'passed' and all(descriptor(item['record_ref']) == item for item in bindings)
status = 'passed' if result.returncode == 0 and strict and unchanged else 'failed'
summary = {'status': status, 'exit_code': result.returncode, 'counts': counts, 'expected_tests': 3,
    'complete_fixed_suite': strict, 'source_unchanged': unchanged, 'source_bindings': len(bindings), 'preservation': preservation,
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'simulation_only': True,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {filename: descriptor(dest / filename) for filename in ['plan.json', 'stdout.tap', 'stderr.txt', 'exit.json',
        'test-dependencies.json', 'source-snapshot.json', 'preservation-after.json']}}
dump('summary.json', summary)
print(json.dumps({key: summary[key] for key in ['status', 'exit_code', 'counts', 'source_unchanged', 'source_bindings', 'actual_model_calls']}))
sys.exit(0 if status == 'passed' else 1)
