"""Snapshot the reviewed v01 and create v02 entrypoints without executing them."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
r = here.parent
assert not (r / 'prepare-u04-wholeflow-v02.mjs').exists()
assert not (r / 'execute-u04-wholeflow-v02.mjs').exists()
assert not (r / 'wholeflow-u04-actual-v02').exists()

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def write(path, text):
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)

def dump(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

scope = json.loads((here / 'scope-plan.json').read_text('utf8'))
assert scope['expected_tests'] == len(scope['fixed_tests']) == 10
folders = [r / name for name in ['wholeflow-policy-integration-local-v03', 'wholeflow-n05-policy-runtime-local-v01',
    'wholeflow-dispatch-coupling-local-v03', 'wholeflow-u04-source-freeze-v01', 'wholeflow-u04-local-proof-v01']]
files = {p.resolve() for folder in folders for p in folder.rglob('*') if p.is_file()}
runtime = json.loads((r / 'wholeflow-u04-source-freeze-v01/manifest.json').read_text('utf8'))['files']
assert len(runtime) == 130
for item in runtime:
    assert descriptor(item['record_ref']) == item
    files.add(Path(item['record_ref']))
files.update([r / 'prepare-u04-wholeflow-v01.mjs', r / 'execute-u04-wholeflow-v01.mjs'])
dump(here / 'preservation-before.json', {'files': [descriptor(path) for path in sorted(files)],
    'complete_folders': [str(path) for path in folders], 'runtime_files': 130, 'live_actual18_included': False})

prepare = (r / 'prepare-u04-wholeflow-v01.mjs').read_text('utf8')
prepare = prepare.replace('prepare-u04-wholeflow-v01.mjs', 'prepare-u04-wholeflow-v02.mjs')
prepare = prepare.replace('execute-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v02.mjs')
prepare = prepare.replace('wholeflow-u04-actual-v01', 'wholeflow-u04-actual-v02')
write(r / 'prepare-u04-wholeflow-v02.mjs', prepare)
execute = (r / 'execute-u04-wholeflow-v01.mjs').read_text('utf8').replace('wholeflow-u04-actual-v01', 'wholeflow-u04-actual-v02')
write(r / 'execute-u04-wholeflow-v02.mjs', execute)
dump(here / 'initial-adapter-map.json', {'scope': descriptor(here / 'scope-plan.json'),
    'files': [{'original': descriptor(r / old), 'new_before_fix': descriptor(r / new)} for old, new in [
        ('prepare-u04-wholeflow-v01.mjs', 'prepare-u04-wholeflow-v02.mjs'),
        ('execute-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v02.mjs')]],
    'prepare_change': 'Only new script names and owned actual directory; the existing 26/156, current runtime, actual18 adoption and eight-role gates are unchanged.',
    'actual_model_calls': 0, 'actual_probe_calls': 0})
print(json.dumps({'preserved_files': len(files), 'new_entrypoints': 2, 'tests_declared': 10, 'actual_model_calls': 0}))
