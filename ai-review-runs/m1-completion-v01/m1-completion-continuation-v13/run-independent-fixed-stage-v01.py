"""Run a pre-frozen verification/prepare/execute command once, preserving its exit and logs."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
RUN = HERE / 'independent-fixed156-v01'

def read(path):
    return json.loads(path.read_bytes())

def checked(ref):
    path = (W / ref['path']).resolve()
    path.relative_to(W)
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref['sha256'] and len(raw) == ref['bytes'], str(path)
    return path

def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2); f.write('\n')

assert len(sys.argv) == 2 and sys.argv[1] in ['verify', 'prepare', 'execute']
stage = sys.argv[1]
frozen = read(RUN / 'freeze.json')
assert frozen['status'] == 'frozen_before_actual_preparation'
assert frozen['local_checks'] == 'passed' and frozen['fixed_local_tests'] == 64
assert frozen['planned_conversations'] == 156 and frozen['automatic_retries'] == 0
assert frozen['M1_complete'] is False and frozen['approval_expanded'] is False
for ref in frozen['files']:
    checked(ref)
assert any((W / ref['path']).resolve() == Path(__file__).resolve() for ref in frozen['files'])
for previous in {'verify': [], 'prepare': ['verify'], 'execute': ['verify', 'prepare']}[stage]:
    assert read(RUN / previous / 'exit.json')['exit_code'] == 0, previous
actual = (W / frozen['actual_directory']).resolve()
actual.relative_to(W)
if stage in ['verify', 'prepare']:
    assert not actual.exists(), 'Never prepare over an existing actual directory'
else:
    assert (actual / 'coordinates.json').is_file()
    assert not (actual / 'driver-started.json').exists()
    coordinates = read(actual / 'coordinates.json')
    assert coordinates['planned_conversations'] == 156 and coordinates['actual_model_calls'] == 0
    assert coordinates['provenance']['execution_driver']['sha256'] == frozen['execute_sha256']
    plan_ref = coordinates['args']['planRef']
    raw = Path(plan_ref['record_ref']).read_bytes()
    assert len(raw) == plan_ref['bytes'] and hashlib.sha256(raw).hexdigest() == plan_ref['sha256']
    plan = json.loads(raw)
    assert plan['preparation_source']['sha256'] == frozen['next_plan_sha256']
    assert plan['execution_authority'] is True and plan['preparation_only'] is False
directory = RUN / stage
directory.mkdir()  # Exclusive: this wrapper never retries the same stage.
command = frozen['commands'][stage]
assert command[0] == 'node'
assert Path(command[1]).resolve() == checked(frozen['command_files'][stage])
started = datetime.now(timezone.utc).isoformat()
save(directory / 'command.json', {'argv': command, 'cwd': str(W), 'started_at': started, 'automatic_retries': 0})
with (directory / 'stdout.txt').open('xb') as out, (directory / 'stderr.txt').open('xb') as err:
    try:
        result = subprocess.run(command, cwd=W, stdout=out, stderr=err, check=False)
        code, error = result.returncode, None
    except OSError as exc:
        code, error = None, {'type': type(exc).__name__, 'message': str(exc)}
save(directory / 'exit.json', {'stage': stage, 'exit_code': code, 'launch_error': error,
                             'started_at': started, 'finished_at': datetime.now(timezone.utc).isoformat(),
                             'automatic_retries': 0})
print(json.dumps({'stage': stage, 'exit_code': code, 'launch_error': error, 'logs': str(directory)}))
sys.exit(code if code is not None and code >= 0 else 1)
