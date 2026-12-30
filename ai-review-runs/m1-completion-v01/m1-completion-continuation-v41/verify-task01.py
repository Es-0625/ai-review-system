"""Run the final reviewed Task 1 test once; retain exact sources and raw results."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[3]
package = root / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
guard = package.parent / 'wholeflow-attribution-preflight-v01/tests/no-model.mjs'
label = sys.argv[1]
assert re.fullmatch(r'root-task01-v[0-9]+', label)
records = Path(__file__).resolve().parent / label
records.mkdir()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def pin(path):
    value = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(value).hexdigest(), 'bytes': len(value)}

def save(name, value):
    with (records / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

manifest = read(package / 'source-files.json')
source_paths = [package / 'source-files.json'] + [package / row['path'] for row in manifest['files']]
originals = read(package / 'base-pins.json')['files']
dependencies = read(package / 'dependency-files.json')['files']
all_paths = list(dict.fromkeys(source_paths + [Path(row['record_ref']) for row in originals + dependencies] + [guard]))
before = [pin(path) for path in all_paths]
save('before.json', before)
for path in source_paths:
    destination = records / 'sources' / path.relative_to(package)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(path.read_bytes())
command = ['node', '--import', guard.as_uri(), 'tests/policy.test.mjs']
save('command.json', {'command': command, 'cwd': str(package), 'entrypoint': pin(Path(__file__)), 'automatic_retries': 0})
completed = subprocess.run(command, cwd=package, capture_output=True, check=False)
for name, data in [('stdout.log', completed.stdout), ('stderr.log', completed.stderr)]:
    with (records / name).open('xb') as stream:
        stream.write(data)
text = completed.stdout.decode('utf-8', errors='replace')
counts = {name: int(match.group(1)) if (match := re.search(r'^# ' + name + r' (\d+)\s*$', text, re.M)) else None
          for name in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']}
after = [pin(path) for path in all_paths]
save('after.json', after)
valid = completed.returncode == 0 and before == after and counts == {'tests': 13, 'pass': 13, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
result = {'status': 'passed_root_task01_check' if valid else 'failed_root_task01_check',
          'exit_code': completed.returncode, 'counts': counts, 'source_preservation': before == after,
          'descriptors_checked': len(before), 'stdout': pin(records / 'stdout.log'), 'stderr': pin(records / 'stderr.log'),
          'actual_model_calls': 0, 'actual_probe_calls': 0, 'automatic_retries': 0,
          'semantic_accuracy_tested': False, 'R3_B': 'undetermined', 'user_final': 'not_run',
          'approval_expanded': False, 'M1_complete': False}
save('result.json', result)
print(json.dumps(result, ensure_ascii=False))
sys.exit(0 if valid else 1)
