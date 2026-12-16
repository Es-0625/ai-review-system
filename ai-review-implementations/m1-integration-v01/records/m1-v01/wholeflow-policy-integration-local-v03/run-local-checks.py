"""Freeze exactly the existing 55 cases before one normal-exit TAP execution."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
from dependencies import closure, descriptor, preserved

here = Path(__file__).resolve().parent
r = here.parent
name = sys.argv[1] if len(sys.argv) == 2 else 'proof-001'
assert re.fullmatch(r'proof-\d{3}', name)
dest = here / name
assert not dest.exists(), 'Immutable proof directory; no overwrite or automatic retry'
mapping = json.loads((here / 'test-map.json').read_text('utf8'))
fixed = mapping['fixed_counts']
assert fixed == {'baseline.test.mjs': 16, 'conversations.test.mjs': 8, 'controller.test.mjs': 11,
    'integration.test.mjs': 7, 'inspection.test.mjs': 8, 'environment.test.mjs': 4, 'dependencies.test.mjs': 1}
test_names = []
for file, count in fixed.items():
    names = re.findall(r"^test\('([^']+)'", (here / 'tests' / file).read_text('utf8'), re.M)
    assert len(names) == count
    test_names.extend(names)
assert len(test_names) == len(set(test_names)) == 55
before = json.loads((here / 'preservation-before.json').read_text('utf8'))
assert preserved(before)['status'] == 'passed'
failure_before = json.loads((here / 'failure-preservation-before-v02.json').read_text('utf8'))
assert preserved(failure_before)['status'] == 'passed'
runtime = closure(r)
tests = closure(r, [here / 'tests' / file for file in fixed], tests=True)
bindings = runtime['files'] + tests['files'] + [descriptor(here / filename) for filename in [
    'dependencies.py', 'run-local-checks.py', 'prepare-version.py', 'production-map.json', 'production-map-v02.json',
    'prepare-runtime-adapter.py', 'runtime-adapter-correction.json', 'failure-preservation-before.json', 'failure-preservation-before-v02.json',
    'correct-projection-expectation.py', 'projection-expectation-correction.json', 'test-map.json', 'preservation-before.json']]
bindings = list({item['record_ref']: item for item in bindings}.values())
assert all(item['new'] in bindings for item in json.loads((here / 'production-map-v02.json').read_text('utf8')))
dest.mkdir()

def dump(filename, value):
    with (dest / filename).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

snapshot = []
for index, item in enumerate(bindings, 1):
    original = Path(item['record_ref'])
    if original.suffix in ['.mjs', '.py']:
        target = dest / 'source-snapshot' / (str(index).zfill(4) + original.suffix)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as stream:
            stream.write(original.read_bytes())
        snapshot.append({'original': item, 'snapshot': descriptor(target)})
dump('source-snapshot.json', snapshot)
dump('runtime-dependencies.json', runtime)
dump('test-dependencies.json', tests)
files = ['tests/' + file for file in fixed]
command = ['node', '--test', '--test-reporter=tap', '--test-concurrency=1', *files]
dump('plan.json', {'schema_version': 'M1-U04-LOCAL-PLAN-0.1', 'command': command, 'working_directory': str(here),
    'tests': files, 'fixed_test_names': test_names, 'fixed_counts': fixed, 'expected_tests': 55, 'repetitions': 1,
    'automatic_retry': False, 'source_bindings': bindings, 'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'covered_roles': ['conversation', 'controller', 'inspection', 'environment', 'reporter'],
    'role_note': 'One executed suite reused for four controller roles and reporter, not independent executions.',
    'source_snapshot': descriptor(dest / 'source-snapshot.json'), 'actual_model_calls': 0})
result = subprocess.run(command, cwd=here, capture_output=True, env={**os.environ, 'M1_LOCAL_PROOF_DIRECTORY': str(dest)})
for filename, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / filename).open('xb') as stream:
        stream.write(data)
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
rows = re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M)
strict = (text.startswith('TAP version 13\n') and all(len(value) == 1 for value in matches.values())
    and counts['tests'] == counts['pass'] == 55 and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and [int(row[1]) for row in rows] == list(range(1, 56)) and all(row[0] == 'ok' for row in rows)
    and sorted(row[2] for row in rows) == sorted(test_names) and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['55']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I))
preservation = preserved(before)
dump('preservation-after.json', preservation)
failure_preservation = preserved(failure_before)
dump('failure-preservation-after.json', failure_preservation)
unchanged = preservation['status'] == failure_preservation['status'] == 'passed' and all(descriptor(item['record_ref']) == item for item in bindings)
status = 'passed' if result.returncode == 0 and strict and unchanged else 'failed'
summary = {'status': status, 'exit_code': result.returncode, 'counts': counts, 'expected_tests': 55,
    'complete_fixed_suite': strict, 'source_unchanged': unchanged, 'source_bindings': len(bindings),
    'runtime_files': len(runtime['files']), 'test_dependency_files': len(tests['files']), 'preservation': preservation,
    'failed_proof_preservation': failure_preservation,
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_environment_checked': False, 'simulation_only': True,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {filename: descriptor(dest / filename) for filename in ['plan.json', 'stdout.tap', 'stderr.txt',
        'runtime-dependencies.json', 'test-dependencies.json', 'source-snapshot.json', 'preservation-after.json', 'failure-preservation-after.json']}}
dump('summary.json', summary)
print(json.dumps({key: summary[key] for key in ['status', 'exit_code', 'counts', 'source_unchanged', 'runtime_files', 'actual_model_calls']}))
sys.exit(0 if status == 'passed' else 1)
