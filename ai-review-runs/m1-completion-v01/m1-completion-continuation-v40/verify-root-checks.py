"""Bind the primary worker's completed local checks to their saved source/log bytes."""
from pathlib import Path
import hashlib
import json
import re

directory = Path(__file__).resolve().parent
read = lambda path: json.loads(Path(path).read_text(encoding='utf-8'))
digest = lambda raw: hashlib.sha256(raw).hexdigest()
def descriptor(path):
    raw = path.read_bytes()
    return {'record_ref': str(path.resolve()), 'sha256': digest(raw), 'bytes': len(raw)}

pins = {}
def verify(value):
    if isinstance(value, dict):
        if {'record_ref', 'sha256', 'bytes'} <= value.keys():
            pin = {key: value[key] for key in ['record_ref', 'sha256', 'bytes']}
            actual = descriptor(Path(pin['record_ref']))
            assert actual == pin, pin['record_ref']
            previous = pins.get(pin['record_ref'])
            assert previous is None or previous == pin
            pins[pin['record_ref']] = pin
        for item in value.values():
            verify(item)
    elif isinstance(value, list):
        for item in value:
            verify(item)

labels = ['root-body-v02', 'root-startup-v02', 'root-log-contract-v02', 'root-closed-pipe-v01']
results = {}
refs = {}
for label in labels:
    folder = directory / 'checks' / label
    result = read(folder / 'result.json')
    results[label] = result
    refs[label] = descriptor(folder / 'result.json')
    verify(result)
    command = folder / 'command.json'
    if command.exists():
        verify(read(command))
    assert result['automatic_retries'] == 0

node = results['root-body-v02']
assert node['exit_code'] == 0
assert node['counts'] == {'tests': 44, 'pass': 44, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
tap = (directory / 'checks/root-body-v02/stdout.tap').read_text(encoding='utf-8')
for key, expected in node['counts'].items():
    assert re.search(r'^# ' + key + r' ' + str(expected) + r'\s*$', tap, re.M), key
assert node['stderr']['bytes'] == 0
for label, expected in [('root-startup-v02', 26), ('root-log-contract-v02', 4)]:
    result = results[label]
    assert result['tests'] == expected
    assert all(result[key] == 0 for key in ['failures', 'errors', 'skipped', 'actual_subprocess_calls'])
    log = directory / 'checks' / label / 'unittest.txt'
    text = log.read_text(encoding='utf-8')
    assert f'Ran {expected} tests' in text and re.search(r'^OK\s*$', text, re.M)
    if 'log_sha256' in result:
        assert digest(log.read_bytes()) == result['log_sha256']
        pins[str(log.resolve())] = descriptor(log)

pipe = results['root-closed-pipe-v01']
assert pipe['exit_code'] == 0
assert read(pipe['stderr']['record_ref']) == {
    'status': 'passed_local_closed_stdout_test', 'error_code': 'EPIPE',
    'retained_error_listener_count': 0, 'actual_model_calls': 0,
    'actual_probe_calls': 0, 'forbidden_attempts': []}
source_review = read(directory / 'self-review-v03.json')
verify(source_review['production_sources'])
result = {'status': 'passed_primary_local_verification', 'results': refs,
          'verified_descriptors': len(pins), 'pins': list(pins.values()),
          'node_tests': 44, 'python_boundary_tests': 26, 'python_log_contract_tests': 4,
          'closed_stdout_pipe': 'passed_EPIPE_caught_no_listener_leak',
          'overlapping_test_purposes': True, 'actual_model_calls': 0, 'actual_probe_calls': 0,
          'C39_application': 'not_applied', 'R3_B': 'undetermined', 'user_final': 'not_run',
          'approval_expanded': False, 'M1_complete': False}
with (directory / 'primary-verification-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ['status', 'verified_descriptors', 'node_tests',
                 'python_boundary_tests', 'python_log_contract_tests', 'closed_stdout_pipe',
                 'actual_model_calls', 'actual_probe_calls']}, ensure_ascii=False))
