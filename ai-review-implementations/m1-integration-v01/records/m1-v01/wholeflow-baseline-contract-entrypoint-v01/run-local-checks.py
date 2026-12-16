"""Freeze exact wrapper/helper/test bytes, then execute twenty-two declared local boundaries once."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import importlib.util

here = Path(__file__).resolve().parent
r = here.parent
integration = r / 'wholeflow-baseline-contract-integration-v01'
dest = here / 'proof-001'
assert not dest.exists(), 'Fixed one-shot proof; no automatic retry or overwrite'

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def read(path):
    return json.loads(path.read_text('utf8'))

spec = importlib.util.spec_from_file_location('proof_dependencies', integration / 'dependencies.py')
dep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dep)
preserved = dep.preserved

scope = read(here / 'scope-plan.json')
names = re.findall(r"^test\('([^']+)'", (here / 'driver.test.mjs').read_text('utf8'), re.M)
assert names == scope['fixed_tests'] and len(names) == 22
before = read(here / 'preservation-before.json')
assert preserved(before)['status'] == 'passed'
bindings = [descriptor(path) for path in [r / 'prepare-baseline-contract-wholeflow-v01.mjs', r / 'execute-baseline-contract-wholeflow-v01.mjs',
    here / 'driver.test.mjs', here / 'driver-harness.mjs', here / 'adoption-harness.mjs', here / 'prepare-harness.mjs',
    r / 'wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs', r / 'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json', here / 'scope-plan.json', Path(__file__), integration / 'prepare-version.py',
    here / 'preservation-before.json', integration / 'dependencies.py', integration / 'fixed-suite-plan.json', integration / 'entrypoint-gate-contract.json', here / 'initial-adapter-map.json', r / 'wholeflow-report-proposal-v09/report.mjs']]
bindings += read(r / 'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')['files']
# Exact explicit dependencies read by the sealed positive prepare harness.
manifest = read(r / 'wholeflow-baseline-contract-source-v01/manifest.json')
bindings += manifest['files']
for path in [r / 'wholeflow-baseline-contract-source-v01/descriptor.json', r / 'wholeflow-baseline-contract-source-v01/manifest.json',
    r / 'wholeflow-baseline-contract-proof-v01/summary.json', r / 'wholeflow-input-contract-v02/summary.json',
    r / 'formal-run-09/full-local-proof.json', r / 'd07-runtime-observation-v01/selection.json']:
    bindings.append(descriptor(path))
input_summary = read(r / 'wholeflow-input-contract-v02/summary.json')
bindings.append(input_summary['input_contract_candidate'])
proof_ref = read(r / 'wholeflow-baseline-contract-proof-v01/summary.json')['proof']; bindings.append(proof_ref)
proof = read(Path(proof_ref['record_ref']))
for check in proof['checks'] + proof['additional_boundary_checks']:
    for key in ['plan', 'summary', 'stdout']: bindings.append(check[key])
    for file in read(Path(check['plan']['record_ref']))['source_sha256']:
        if Path(file).is_absolute(): bindings.append(descriptor(file))
bindings = list({item['record_ref']: item for item in bindings}.values())

dest.mkdir()

def dump(name, value):
    with (dest / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

snapshots = []
for index, item in enumerate(bindings, 1):
    path = Path(item['record_ref'])
    if path.suffix in ['.mjs', '.py', '.txt']:
        target = dest / 'source-snapshot' / (str(index).zfill(4) + path.suffix)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as stream:
            stream.write(path.read_bytes())
        snapshots.append({'original': item, 'snapshot': descriptor(target)})
dump('source-snapshot.json', snapshots)
command = ['node', '--experimental-vm-modules', '--no-warnings', '--test', '--test-reporter=tap', '--test-concurrency=1', 'driver.test.mjs']
dump('plan.json', {'schema_version': 'M1-U04-ENTRYPOINT-LOCAL-PLAN-0.1', 'command': command, 'working_directory': str(here),
    'tests': ['driver.test.mjs'], 'fixed_test_names': names, 'expected_tests': 22, 'repetitions': 1, 'automatic_retry': False,
    'source_bindings': bindings, 'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'source_snapshot': descriptor(dest / 'source-snapshot.json'), 'predeclared_scope': descriptor(here / 'scope-plan.json'),
    'actual_driver_bytes_executed': descriptor(r / 'execute-baseline-contract-wholeflow-v01.mjs'),
    'prepare_template_change': 'Fresh reviewed scoped adoption API plus pinned completed gate proof before environment or models; no true historical27/27 coercion.',
    'report_mjs_binding_role': 'Read-only schema/return-structure reference, not execution of the reporter in this isolated suite.',
    'real_runtime_modules_loaded': 0, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'simulation_only': True})
syntax = []
for name in ['prepare-baseline-contract-wholeflow-v01.mjs', 'execute-baseline-contract-wholeflow-v01.mjs']:
    result = subprocess.run(['node', '--check', str(r / name)], capture_output=True)
    syntax.append({'source': descriptor(r / name), 'exit_code': result.returncode,
        'stdout': result.stdout.decode('utf8', errors='replace'), 'stderr': result.stderr.decode('utf8', errors='replace')})
dump('syntax-check.json', syntax)
assert all(item['exit_code'] == 0 and not item['stdout'] and not item['stderr'] for item in syntax)
result = subprocess.run(command, cwd=here, capture_output=True)
for name, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / name).open('xb') as stream:
        stream.write(data)
dump('exit.json', {'exit_code': result.returncode, 'normal_exit': result.returncode >= 0, 'command': command, 'automatic_retry': False})
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
strict = (text.startswith('TAP version 13\n') and all(len(values) == 1 for values in matches.values())
    and counts['tests'] == counts['pass'] == 22 and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M) == [('ok', str(index), name) for index, name in enumerate(names, 1)]
    and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['22']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I))
preservation = preserved(before)
dump('preservation-after.json', preservation)
unchanged = preservation['status'] == 'passed' and all(descriptor(item['record_ref']) == item for item in bindings)
scenarios = [descriptor(path) for path in sorted((here / 'fixtures').glob('*/scenario-result.json'))]
dump('scenario-index.json', scenarios)
status = 'passed' if result.returncode == 0 and strict and unchanged and len(scenarios) == 22 else 'failed'
summary = {'schema_version': 'M1-U04-ENTRYPOINT-LOCAL-SUMMARY-0.1', 'status': status, 'exit_code': result.returncode,
    'counts': counts, 'expected_tests': 22, 'complete_fixed_suite': strict, 'source_unchanged': unchanged,
    'preservation': preservation, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'real_runtime_modules_loaded': 0, 'wholeflow_prepared': False, 'wholeflow_started': False,
    'prior_suites_rerun': [], 'runtime_source_manifest_changed': False, 'runtime_modules_added': 0,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {name: descriptor(dest / name) for name in ['plan.json', 'stdout.tap', 'stderr.txt', 'exit.json', 'source-snapshot.json',
        'syntax-check.json', 'preservation-after.json', 'scenario-index.json']}}
dump('summary.json', summary)
print(json.dumps({key: summary[key] for key in ['status', 'exit_code', 'counts', 'source_unchanged', 'actual_model_calls', 'runtime_modules_added']}))
sys.exit(0 if status == 'passed' else 1)
