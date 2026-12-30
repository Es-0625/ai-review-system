"""Recheck the preserved root run using its observed Node spec reporter format."""
from pathlib import Path
import hashlib
import json
import re

directory = Path(__file__).resolve().parent
run = directory / 'root-task01-v01'
read = lambda path: json.loads(path.read_text(encoding='utf-8-sig'))

def pin(path):
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

original = read(run / 'result.json')
assert original['status'] == 'failed_root_task01_check'
assert original['exit_code'] == 0
assert original['counts'] == {key: None for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']}
for name in ['stdout', 'stderr']:
    assert pin(Path(original[name]['record_ref'])) == original[name]
text = (run / 'stdout.log').read_text(encoding='utf-8')
counts = {}
for name in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']:
    matches = re.findall(r'^(?:#|ℹ) ' + name + r' (\d+)\s*$', text, re.M)
    assert len(matches) == 1, f'Missing or duplicate reporter count: {name}'
    counts[name] = int(matches[0])
assert counts == {'tests': 13, 'pass': 13, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
assert len(re.findall(r'^✔ .+$', text, re.M)) == 13
assert (run / 'stderr.log').read_bytes() == b''
before, after = read(run / 'before.json'), read(run / 'after.json')
assert before == after
for expected in before:
    assert pin(Path(expected['record_ref'])) == expected
result = {'status': 'passed_saved_root_task01_verification', 'counts': counts,
          'original_verifier_result': pin(run / 'result.json'), 'original_verifier_failure_preserved': True,
          'failure_cause': 'The first parser expected TAP # lines; the actual Node spec reporter emitted ℹ lines.',
          'original_test_process_exit_code': 0, 'test_rerun_here': False,
          'stdout': pin(run / 'stdout.log'), 'stderr': pin(run / 'stderr.log'),
          'before': pin(run / 'before.json'), 'after': pin(run / 'after.json'),
          'descriptors_checked': len(before), 'source_preservation': True,
          'actual_model_calls': 0, 'actual_probe_calls': 0, 'automatic_retries': 0,
          'semantic_accuracy_tested': False, 'R3_B': 'undetermined', 'user_final': 'not_run',
          'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}
with (directory / 'TASK01-PRIMARY-VERIFICATION-v02.json').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'counts': counts, 'descriptors_checked': len(before), 'test_rerun_here': False}, ensure_ascii=False))
