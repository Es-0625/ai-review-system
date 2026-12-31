"""Capture an actual read-only inspection, including its original streams and inputs."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess

C = Path(__file__).resolve().parent
W = C.parent.parent.parent
B = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
D = C / 'formal-runtime-check-v01'
D.mkdir()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def pin(path):
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def save(name, value):
    with (D / name).open('x', encoding='utf-8', newline='\n') as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


runtime = load(C / 'CURRENT-RUNTIME-v01.json')
plan = load(B / 'formal-plan-09/plan.json')
assert runtime['node']['version'] == plan['runtime']['node_version']
assert runtime['node']['identity']['sha256'] == plan['runtime']['node_sha256']
assert runtime['python']['identity']['sha256'] == plan['runtime']['python_sha256']
files = [C / 'inspect-formal-core-v01.mjs', Path(__file__),
         B / 'wholeflow-controller-proposal-v10/preflight.mjs',
         B / 'formal-plan-09/plan.json', B / 'formal-plan-09/bindings.json',
         B / 'formal-run-09/summary.json', B / 'formal-run-09/full-local-proof.json']
inputs = [pin(path) for path in files]
snapshot = D / 'inputs'
snapshot.mkdir()
saved = []
for index, file in enumerate(files):
    dest = snapshot / (str(index) + file.suffix)
    dest.write_bytes(file.read_bytes())
    saved.append(dict(source=inputs[index], snapshot=pin(dest)))
command = [runtime['node']['executable'], str(C / 'inspect-formal-core-v01.mjs')]
save('plan.json', dict(command=command, cwd=str(W), input_snapshots=saved,
                      purpose='read-only current-runtime reinspection of existing formal core',
                      runtime_sampler='original function, including original Python version subprocess',
                      production_test_suite_requested=False, model_task_requested=False,
                      app_server_requested=False, automatic_retries=0))
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
with (D / 'stdout.txt').open('xb') as stdout, (D / 'stderr.txt').open('xb') as stderr:
    result = subprocess.run(command, cwd=W, stdout=stdout, stderr=stderr,
                            creationflags=subprocess.CREATE_NO_WINDOW)
unchanged = all(pin(Path(ref['record_ref'])) == ref for ref in inputs)
record = dict(exit_code=result.returncode, inputs_unchanged=unchanged,
              started_at_utc=started, finished_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              command=pin(D / 'plan.json'), stdout=pin(D / 'stdout.txt'), stderr=pin(D / 'stderr.txt'),
              inspection=pin(D / 'inspection.json') if (D / 'inspection.json').is_file() else None,
              model_task_requested=False, app_server_requested=False,
              native_process_syscalls_audited=False, automatic_retries=0)
save('process-result.json', record)
print(json.dumps(dict(exit_code=result.returncode, inputs_unchanged=unchanged,
                     status=load(D / 'inspection.json')['status'] if record['inspection'] else 'failed')))
raise SystemExit(result.returncode if result.returncode else 0 if unchanged else 1)
