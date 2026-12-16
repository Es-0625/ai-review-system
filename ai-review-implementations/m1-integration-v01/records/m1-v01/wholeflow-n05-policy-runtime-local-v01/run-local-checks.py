"""Execute the eleven previously declared semantic boundary checks exactly once."""
from pathlib import Path
import importlib.util
import json
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
r = here.parent
integration = r / 'wholeflow-policy-integration-local-v03'
spec = importlib.util.spec_from_file_location('u04_dependencies', integration / 'dependencies.py')
dep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dep)
descriptor = dep.descriptor
dest = here / 'proof-001'
assert not dest.exists(), 'One fixed execution; failures require a separately diagnosed proof'
declaration = json.loads((here / 'boundary-cases.json').read_text('utf8'))
test = here / 'semantic-boundary.test.mjs'
names = re.findall(r"^test\('([^']+)'", test.read_text('utf8'), re.M)
assert names == declaration['tests'] and len(names) == declaration['expected_tests'] == 11
correction = json.loads((integration / 'runtime-adapter-correction.json').read_text('utf8'))
assert correction['boundary_cases_frozen_before_changes'] == descriptor(here / 'boundary-cases.json')
seen, external, directories, edges = dep.walk([test])
seed = json.loads((here / 'fixture-seed.json').read_text('utf8'))
for key in ['input', 'output', 'raw_meaning', 'source_proof']:
    assert descriptor(seed[key]['record_ref']) == seed[key]
    seen.add(Path(seed[key]['record_ref']))
seen.update([Path(__file__), here / 'boundary-cases.json', here / 'prepare-fixture.py', integration / 'dependencies.py'])
bindings = [descriptor(path) for path in sorted(seen)]
dest.mkdir()

def dump(filename, value):
    with (dest / filename).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

snapshots = []
for index, item in enumerate(bindings, 1):
    original = Path(item['record_ref'])
    if original.suffix in ['.mjs', '.py']:
        target = dest / 'source-snapshot' / (str(index).zfill(4) + original.suffix)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as stream:
            stream.write(original.read_bytes())
        snapshots.append({'original': item, 'snapshot': descriptor(target)})
dump('source-snapshot.json', snapshots)
command = ['node', '--test', '--test-reporter=tap', '--test-concurrency=1', test.name]
dump('plan.json', {'schema_version': 'M1-U04-BOUNDARY-PLAN-0.1', 'command': command, 'working_directory': str(here),
    'tests': [test.name], 'fixed_test_names': names, 'expected_tests': 11, 'repetitions': 1, 'automatic_retry': False,
    'source_bindings': bindings, 'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'declared_cases': descriptor(here / 'boundary-cases.json'), 'actual_model_calls': 0, 'simulation_only': True,
    'source_snapshot': descriptor(dest / 'source-snapshot.json'), 'import_material_edges': edges,
    'external_imports': sorted(external), 'directory_references_not_recursed': sorted(directories)})
result = subprocess.run(command, cwd=here, capture_output=True)
for filename, data in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / filename).open('xb') as stream:
        stream.write(data)
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
strict = (text.startswith('TAP version 13\n') and all(len(values) == 1 for values in matches.values())
    and counts['tests'] == counts['pass'] == 11 and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M) == [('ok', str(index), name) for index, name in enumerate(names, 1)]
    and re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['11']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I))
unchanged = all(descriptor(item['record_ref']) == item for item in bindings)
status = 'passed' if result.returncode == 0 and strict and unchanged else 'failed'
summary = {'status': status, 'exit_code': result.returncode, 'counts': counts, 'expected_tests': 11,
    'complete_fixed_suite': strict, 'source_unchanged': unchanged, 'source_bindings': len(bindings),
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'simulation_only': True,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'artifacts': {filename: descriptor(dest / filename) for filename in ['plan.json', 'stdout.tap', 'stderr.txt', 'source-snapshot.json']}}
dump('summary.json', summary)
print(json.dumps({key: summary[key] for key in ['status', 'exit_code', 'counts', 'source_unchanged', 'source_bindings', 'actual_model_calls']}))
sys.exit(0 if status == 'passed' else 1)
