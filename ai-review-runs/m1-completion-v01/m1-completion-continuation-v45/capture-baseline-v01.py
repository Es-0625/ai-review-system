"""Capture explicit original descriptors without scanning historical fixture trees."""
from pathlib import Path
import hashlib
import json

C = Path(__file__).resolve().parent
H = C.parent
W = H.parent.parent
previous = H / 'm1-completion-continuation-v44'


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def pin(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


refs = {}


def add(ref):
    actual = pin(ref['record_ref'])
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes']
    key = str(Path(ref['record_ref']).resolve()).casefold()
    if key in refs:
        assert refs[key]['sha256'] == ref['sha256']
    refs[key] = ref


old = load(previous / 'PRESERVATION-BEFORE-v01.json')
for key in ['current_sources', 'source_bindings', 'original_task07_preparation', 'closed_c43_evidence']:
    for ref in old[key]:
        add(ref)
h = load(previous / 'IMPLEMENTATION-HANDOFF-v01.json')
for ref in h['final_sources'] + h['new_helper_test_files']:
    add(ref)
source = Path(h['new_source_root'])
for ref in load(source / 'source-manifest.json')['files']:
    add(ref)
for run in h['test_runs']:
    for key in ['command', 'process_result', 'raw_stdout', 'raw_stderr', 'source_snapshot', 'harness_snapshot']:
        if run.get(key):
            add(run[key])
    for ref in run['guards']:
        add(ref)
    for snapshot_key in ['source_snapshot', 'harness_snapshot']:
        if run.get(snapshot_key):
            for row in load(run[snapshot_key]['record_ref']):
                add(row['snapshot'])
for control in load(previous / 'IMPLEMENTATION-PRESERVATION-v01.json')['controls']:
    for key in ['evaluation_control', 'probe_control', 'original_snapshot']:
        add(control[key])
for path in previous.iterdir():
    if path.is_file():
        add(pin(path))
add(pin(H / 'START-HERE-v150.md'))
result = dict(
    schema_version='M1-C45-PRESERVATION-BASELINE-0.1',
    original_source_root=str(source),
    new_source_root=str(source.parent / 'wholeflow-runtime-proof-v01'),
    owned_sources=h['final_sources'],
    preserved_descriptors=list(refs.values()),
    preserved_unique_descriptors=len(refs),
    preserved_scope='Explicit historical source/closure/failure records, C44 final sources, original raw runs and prelaunch snapshots; no recursive execution-tree copying',
    previous_handoff=pin(previous / 'IMPLEMENTATION-HANDOFF-v01.json'),
    previous_closure=pin(previous / 'CLOSURE-v02.json'),
    R3_B='undetermined', user_final='not_run', approval_expanded=False,
    M1_complete=False, closed_trial_resume=False, automatic_retries=0,
)
with (C / 'PRESERVATION-BEFORE-v01.json').open('x', encoding='utf-8', newline='\n') as out:
    out.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(dict(preserved_unique_descriptors=len(refs), owned_sources=len(h['final_sources']))))
