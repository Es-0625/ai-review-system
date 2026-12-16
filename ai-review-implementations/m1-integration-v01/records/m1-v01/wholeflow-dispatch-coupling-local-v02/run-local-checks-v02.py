"""Freeze and run the fixed three coupling tests once; retain every raw result."""
from pathlib import Path
import json
import re
import subprocess
import sys
from dependencies import closure, descriptor

here = Path(__file__).resolve().parent
r = here.parent
proposal = r / 'wholeflow-dispatch-coupling-proposal-v02'
dest = here / 'proof-002'
assert not dest.exists(), 'Single-use proof directory; no automatic retry or overwrite'
before = json.loads((here / 'preservation-before.json').read_text('utf8'))
prior = json.loads((here / 'verifier-correction.json').read_text('utf8'))['prior_failed_proof_preserved']

def preserved():
    return all(descriptor(Path(item['record_ref'])) == item for item in [*before['files'], *prior])

def write_json(name, value):
    with (dest / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

assert preserved(), 'Existing coupling, current production, or prior proof changed before execution'
test_file = proposal / 'coupling.test.mjs'
fixed_tests = [
    'candidate conversation uses bound dispatch factory for all seven roles and retains exact receipts',
    'baseline conversation uses the same dispatch factory and its own five-role history',
    'outer control pause after meaning bytes blocks adoption and every later role',
]
assert re.findall(r"^test\('([^']+)'", test_file.read_text('utf8'), re.M) == fixed_tests
dependencies = closure(r, [test_file])
bindings = dependencies['files'] + [descriptor(here / name) for name in [
    'dependencies.py', 'run-local-checks-v02.py', 'run-local-checks.py', 'prepare-version.py', 'verifier-correction.json',
    'preservation-before.json', 'fixture-source.json',
]]
bindings = list({item['record_ref']: item for item in bindings}.values())
command = ['node', '--test', '--test-reporter=tap', '--test-concurrency=1', 'coupling.test.mjs']
plan = {
    'schema_version': 'M1-DISPATCH-COUPLING-LOCAL-PLAN-0.2',
    'scope': 'Reviewed conversation-v04 through unchanged bound transport factory and receipt audit, with authored/replayed synthetic outputs.',
    'command': command,
    'working_directory': str(proposal),
    'tests': ['coupling.test.mjs'],
    'fixed_test_names': fixed_tests,
    'expected_tests': 3,
    'repetitions': 1,
    'automatic_retry': False,
    'source_bindings': bindings,
    'source_sha256': {item['record_ref']: item['sha256'] for item in bindings},
    'covered_roles': ['dispatch_coupling'],
    'actual_model_calls': 0,
    'simulation_only': True,
    'production_files_created_or_modified': 0,
    'not_live_execution_freeze': True,
}
dest.mkdir()
write_json('test-dependencies.json', dependencies)
write_json('plan.json', plan)
# No test code is invoked until the complete plan and source hashes are saved.
result = subprocess.run(command, cwd=proposal, capture_output=True)
for name, body in [('stdout.tap', result.stdout), ('stderr.txt', result.stderr)]:
    with (dest / name).open('xb') as stream:
        stream.write(body)
text = result.stdout.decode('utf8', errors='replace').replace('\r\n', '\n')
keys = ['tests', 'suites', 'pass', 'fail', 'cancelled', 'skipped', 'todo']
matches = {key: re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) for key in keys}
counts = {key: int(values[0]) if len(values) == 1 else None for key, values in matches.items()}
rows = re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M)
tap_plans = re.findall(r'^1\.\.(\d+)\s*$', text, re.M)
strict_tap = (
    text.startswith('TAP version 13\n')
    and all(len(values) == 1 for values in matches.values())
    and counts['tests'] == counts['pass'] == 3
    and all(counts[key] == 0 for key in ['suites', 'fail', 'cancelled', 'skipped', 'todo'])
    and rows == [('ok', str(index), name) for index, name in enumerate(fixed_tests, 1)]
    and tap_plans == ['3']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I)
)
after = [descriptor(Path(item['record_ref'])) for item in before['files']]
changed = [old['record_ref'] for old, new in zip(before['files'], after) if old != new]
preservation = {
    'schema_version': 'M1-DISPATCH-COUPLING-PRESERVATION-AFTER-0.2',
    'before': descriptor(here / 'preservation-before.json'),
    'status': 'passed' if not changed else 'failed',
    'counts': before['counts'],
    'files': after,
    'changed_files': changed,
    'production_files_created_or_modified': 0 if not changed else None,
}
write_json('preservation-after.json', preservation)
unchanged = not changed and preserved() and all(descriptor(Path(item['record_ref'])) == item for item in bindings)
status = 'passed' if result.returncode == 0 and strict_tap and unchanged else 'failed'
summary = {
    'status': status,
    'exit_code': result.returncode,
    'counts': counts,
    'expected_tests': 3,
    'complete_fixed_suite': strict_tap,
    'source_unchanged': unchanged,
    'source_bindings': len(bindings),
    'preserved_files': len(after),
    'preservation_status': preservation['status'],
    'prior_failed_proof_preserved': all(descriptor(Path(item['record_ref'])) == item for item in prior),
    'actual_model_calls': 0,
    'actual_probe_calls': 0,
    'simulation_only': True,
    'production_files_created_or_modified': 0 if not changed else None,
    'no_eight_role_live_proof_issued': True,
    'M1_complete': False,
    'R3_B': 'undetermined',
    'user_final': 'not_run',
    'approval_expanded': False,
    'artifacts': {name: descriptor(dest / name) for name in [
        'plan.json', 'stdout.tap', 'stderr.txt', 'test-dependencies.json', 'preservation-after.json',
    ]},
}
write_json('summary.json', summary)
print(json.dumps({key: summary[key] for key in [
    'status', 'exit_code', 'counts', 'expected_tests', 'source_unchanged',
    'source_bindings', 'preserved_files', 'actual_model_calls', 'production_files_created_or_modified',
]}))
sys.exit(0 if status == 'passed' else 1)
