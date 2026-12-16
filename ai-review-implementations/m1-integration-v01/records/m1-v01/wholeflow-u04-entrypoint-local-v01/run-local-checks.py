"""Freeze exact entrypoint/test bytes, then execute the ten declared local boundaries once."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
r = here.parent
dest = here / 'proof-001'
assert not dest.exists(), 'Fixed one-shot proof; no automatic retry or overwrite'

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def read(path):
    return json.loads(path.read_text('utf8'))

def preserved(before):
    changed = [item['record_ref'] for item in before['files'] if not Path(item['record_ref']).is_file() or descriptor(item['record_ref']) != item]
    sets = []
    for folder in before['complete_folders']:
        actual = {str(path.resolve()) for path in Path(folder).rglob('*') if path.is_file()}
        expected = {item['record_ref'] for item in before['files'] if Path(item['record_ref']).is_relative_to(Path(folder))}
        if actual != expected:
            sets.append({'folder': folder, 'added': sorted(actual - expected), 'missing': sorted(expected - actual)})
    return {'status': 'passed' if not changed and not sets else 'failed', 'files': len(before['files']),
        'changed_files': changed, 'changed_file_sets': sets, 'live_actual18_included': False}

scope = read(here / 'scope-plan.json')
names = re.findall(r"^test\('([^']+)'", (here / 'driver.test.mjs').read_text('utf8'), re.M)
assert names == scope['fixed_tests'] and len(names) == 10
before = read(here / 'preservation-before.json')
assert preserved(before)['status'] == 'passed'
expected_prepare = (r / 'prepare-u04-wholeflow-v01.mjs').read_text('utf8')
for old, new in [('prepare-u04-wholeflow-v01.mjs', 'prepare-u04-wholeflow-v02.mjs'),
    ('execute-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v02.mjs'), ('wholeflow-u04-actual-v01', 'wholeflow-u04-actual-v02')]:
    expected_prepare = expected_prepare.replace(old, new)
assert expected_prepare == (r / 'prepare-u04-wholeflow-v02.mjs').read_text('utf8')
bindings = [descriptor(path) for path in [r / 'prepare-u04-wholeflow-v02.mjs', r / 'execute-u04-wholeflow-v02.mjs',
    here / 'driver.test.mjs', here / 'driver-harness.mjs', here / 'scope-plan.json', Path(__file__), here / 'prepare-version.py',
    here / 'preservation-before.json', here / 'initial-adapter-map.json', r / 'wholeflow-report-proposal-v06/report.mjs']]
dest.mkdir()

def dump(name, value):
    with (dest / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

snapshots = []
for index, item in enumerate(bindings, 1):
    path = Path(item['record_ref'])
    if path.suffix in ['.mjs', '.py']:
        target = dest / 'source-snapshot' / (str(index).zfill(4) + path.suffix)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as stream:
            stream.write(path.read_bytes())
        snapshots.append({'original': item, 'snapshot': descriptor(target)})
dump('source-snapshot.json', snapshots)
command = ['node', '--experimental-vm-modules', '--no-warnings', '--test', '--test-reporter=tap', '--test-concurrency=1', 'driver.test.mjs']
dump('plan.json', {'schema_version': 'M1-U04-ENTRYPOINT-LOCAL-PLAN-0.1', 'command': command, 'working_directory': str(here),
    'tests': ['driver.test.mjs'], 'fixed_test_names': names, 'expected_tests': 10, 'repetitions': 1, 'automatic_retry': False,
    'source_bindings': bindings, 'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'source_snapshot': descriptor(dest / 'source-snapshot.json'), 'predeclared_scope': descriptor(here / 'scope-plan.json'),
    'actual_driver_bytes_executed': descriptor(r / 'execute-u04-wholeflow-v02.mjs'),
    'prepare_template_change': 'Only v02 script names and owned actual directory; full adoption/input/runtime/proof gates retained byte-for-byte.',
    'report_mjs_binding_role': 'Read-only schema/return-structure reference, not execution of the reporter in this isolated suite.',
    'real_runtime_modules_loaded': 0, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'simulation_only': True})
syntax = []
for name in ['prepare-u04-wholeflow-v02.mjs', 'execute-u04-wholeflow-v02.mjs']:
    result = subprocess.run(['node', '--check', str(r / name)], capture_output=True)
    syntax.append({'source': descriptor(r / name), 'exit_code': result.returncode,
        'stdout': result.stdout.decode('utf8', errors='replace'), 'stderr': result.stderr.decode('utf8', errors='replace')})
dump('syntax-check.json', syntax)
assert all(item['exit_code'] == 0 and not item['stdout'] and not item['stderr'] for item in syntax)
result = subprocess.run(command, cwd=here, capture_output=True)
for name, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / name).open('xb') as stream:
        stream.write(data)
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
strict = (text.startswith('TAP version 13\n') and all(len(values) == 1 for values in matches.values())
    and counts['tests'] == counts['pass'] == 10 and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M) == [('ok', str(index), name) for index, name in enumerate(names, 1)]
    and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['10']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I))
preservation = preserved(before)
dump('preservation-after.json', preservation)
unchanged = preservation['status'] == 'passed' and all(descriptor(item['record_ref']) == item for item in bindings)
scenarios = [descriptor(path) for path in sorted((here / 'fixtures').glob('*/scenario-result.json'))]
dump('scenario-index.json', scenarios)
status = 'passed' if result.returncode == 0 and strict and unchanged and len(scenarios) == 10 else 'failed'
summary = {'schema_version': 'M1-U04-ENTRYPOINT-LOCAL-SUMMARY-0.1', 'status': status, 'exit_code': result.returncode,
    'counts': counts, 'expected_tests': 10, 'complete_fixed_suite': strict, 'source_unchanged': unchanged,
    'preservation': preservation, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'real_runtime_modules_loaded': 0, 'wholeflow_prepared': False, 'wholeflow_started': False,
    'prior_suites_rerun': [], 'runtime_source_manifest_changed': False, 'runtime_modules_added': 0,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {name: descriptor(dest / name) for name in ['plan.json', 'stdout.tap', 'stderr.txt', 'source-snapshot.json',
        'syntax-check.json', 'preservation-after.json', 'scenario-index.json']}}
dump('summary.json', summary)
print(json.dumps({key: summary[key] for key in ['status', 'exit_code', 'counts', 'source_unchanged', 'actual_model_calls', 'runtime_modules_added']}))
sys.exit(0 if status == 'passed' else 1)
