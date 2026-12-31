"""Verify Task7 and create one new inactive run without changing prior evidence."""
from pathlib import Path
import hashlib
import json
import subprocess
import time

C = Path(__file__).resolve().parent
H = C.parent
W = H.parents[1]
PREVIOUS = H / 'm1-completion-continuation-v42'
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
RUN = N / 'execution-runs/c43-fixed156-v01'

def pin(file):
    file = Path(file).resolve()
    raw = file.read_bytes()
    return dict(record_ref=str(file), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))

def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))

def verify(ref):
    actual = pin(ref['record_ref'])
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes'], ref['record_ref']

def save(file, value):
    with Path(file).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')

assert not RUN.exists(), 'Never reuse an execution directory'
pins_ref = pin(PREVIOUS/'TASK07-PINS-v01.json')
assert pins_ref['sha256'] == '7e79afe69bedfb064744a3ab98c7ab87335b350f5c8433b45ef559892e75b63b'
p = read(pins_ref['record_ref'])
closure_ref = pin(PREVIOUS/'TASK07-CLOSURE-v01.json')
closure = read(closure_ref['record_ref'])
assert closure['status'] == 'completed_task07'
assert closure['pins'] == pins_ref
for ref in p['current_sources'] + p['final_source_bindings']:
    verify(ref)
for key in ['primary_verification', 'freeze', 'spec_handoff', 'quality_handoff', 'inactive_preparation']:
    verify(closure[key])
old_coordinates = read(closure['inactive_preparation']['record_ref'])
old = Path(old_coordinates['run_directory'])
assert old == N/'execution-runs/task07-ready-v06'
for sub in ['environment', 'bound', 'evaluation', 'report']:
    assert not (old/sub).exists()
old_files = []
for directory in [old, old/'records', old/'runtime-records']:
    old_files += [pin(f) for f in directory.iterdir() if f.is_file()]
assert len(old_files) == 9
initial = dict(schema_version='M1-C43-PRESERVATION-0.1', pins=pins_ref,
    closure=closure_ref, current_sources=p['current_sources'], source_bindings=p['final_source_bindings'],
    original_task07_preparation=old_files, old_run_directory=str(old), new_run_directory=str(RUN),
    R3_B='undetermined', user_final='not_run', approval_expanded=False, M1_complete=False,
    closed_trial_resume=False, automatic_retries=0)
save(C/'PRESERVATION-BEFORE-v01.json', initial)
evidence = old_coordinates['evidence_binding']
verify(evidence)
cmd = ['node', str(N/'entrypoint/build-local.mjs'), str(RUN), evidence['record_ref'], evidence['sha256'], str(evidence['bytes'])]
save(C/'PREPARATION-COMMAND-v01.json', dict(command=cmd, cwd=str(W), automatic_retries=0))
started = time.monotonic()
with (C/'preparation-stdout-v01.txt').open('xb') as out, (C/'preparation-stderr-v01.txt').open('xb') as err:
    completed = subprocess.run(cmd, cwd=W, stdout=out, stderr=err,
        creationflags=subprocess.CREATE_NO_WINDOW if __import__('os').name == 'nt' else 0)
result = dict(exit_code=completed.returncode, elapsed_seconds=round(time.monotonic()-started,3),
    stdout=pin(C/'preparation-stdout-v01.txt'), stderr=pin(C/'preparation-stderr-v01.txt'), automatic_retries=0)
save(C/'PREPARATION-PROCESS-v01.json', result)
assert completed.returncode == 0, 'Inactive preparation failed; preserve raw output'
reply = read(C/'preparation-stdout-v01.txt')
assert reply['status'] == 'passed' and reply['actual_execution_authority'] is False
verify(reply['coordinates_ref'])
c = read(reply['coordinates_ref']['record_ref'])
assert c['run_directory'] == str(RUN)
assert c['planned_conversations'] == 156
assert c['evidence_binding'] == evidence
for key in ['controlFile', 'evaluationControlFile']:
    control = read(c['paths'][key])
    assert control['action'] == 'pause' and control['authorized'] is False
for ref in old_files + p['current_sources'] + p['final_source_bindings']:
    verify(ref)
context = dict(schema_version='M1-C43-RUN-CONTEXT-0.1', status='passed_inactive_preparation',
    runDirectory=str(RUN), recordDirectory=str(RUN/'runtime-records'), preparationRef=reply['coordinates_ref'],
    localProofRef=c['local_proof'], evidenceBindingRef=c['evidence_binding'],
    source_manifest=c['source_manifest'], planned_conversations=156, current_sources_unchanged=88,
    final_source_bindings_unchanged=629, original_preparation_files_unchanged=9,
    R3_B='undetermined', user_final='not_run', approval_expanded=False, M1_complete=False,
    closed_trial_resume=False, automatic_retries=0)
save(C/'RUN-CONTEXT-v01.json', context)
print(json.dumps(dict(status=context['status'], preparation=reply['coordinates_ref'],
    original_preparation_files_unchanged=9, automatic_retries=0)))
