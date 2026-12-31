"""Record installed command locations and version-only executions; no model request."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys

C = Path(__file__).resolve().parent
D = C / 'runtime-discovery-v01'
D.mkdir()
W = C.parent.parent.parent


def put(name, value):
    with (D / name).open('x', encoding='utf-8', newline='\n') as out:
        out.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def pin(path):
    path = Path(path)
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(record_ref=str(path), sha256=digest, bytes=path.stat().st_size)


inventory_command = [
    'powershell', '-NoProfile', '-NonInteractive', '-Command',
    "$commands=@(Get-Command codex,node,python -All -ErrorAction SilentlyContinue | Select-Object Name,CommandType,Source,Path); "
    "$packages=@(Get-AppxPackage '*Codex*' | Select-Object Name,Version,PackageFullName,InstallLocation); "
    "$running=@(Get-Process -Name Codex -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Path -Unique); "
    '[pscustomobject]@{commands=$commands;packages=$packages;running_paths=$running} | ConvertTo-Json -Depth 5'
]


def execute(label, command):
    put(label + '-command.json', dict(command=command, cwd=str(W), purpose='inventory_or_version_only', model_task_requested=False, app_server_requested=False))
    began = datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        result = subprocess.run(command, cwd=W, capture_output=True, timeout=30,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        stdout, stderr, exit_code, error = result.stdout, result.stderr, result.returncode, None
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, exit_code, error = exc.stdout or b'', exc.stderr or b'', None, 'version_or_inventory_command_timeout'
    (D / (label + '-stdout.txt')).write_bytes(stdout)
    (D / (label + '-stderr.txt')).write_bytes(stderr)
    row = dict(command=command, exit_code=exit_code, error=error, began_at_utc=began,
               finished_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               stdout=pin(D / (label + '-stdout.txt')), stderr=pin(D / (label + '-stderr.txt')))
    put(label + '-result.json', row)
    assert exit_code == 0 and error is None, label
    return stdout.decode('utf-8-sig').strip(), row


raw, _ = execute('inventory', inventory_command)
inventory = json.loads(raw)
put('inventory.json', inventory)
commands = inventory['commands']
codex_path = next(row['Path'] for row in commands if row['Name'].lower() == 'codex.exe')
node_path = next(row['Path'] for row in commands if row['Name'].lower() == 'node.exe')
assert codex_path in inventory['running_paths'], 'Current PATH candidate is not the observed running Codex path'
app = next(row for row in inventory['packages'] if row['Name'] == 'OpenAI.Codex')
packaged = str(Path(app['InstallLocation']) / 'app/resources/codex.exe')
candidates = []
for label, executable in [('current-path-codex', codex_path), ('packaged-codex', packaged)]:
    identity = pin(executable)
    version, receipt = execute(label, [executable, '--version'])
    assert version.startswith('codex-cli '), 'Unexpected non-CLI version output'
    assert pin(executable) == identity, 'Binary changed during version observation'
    candidates.append(dict(label=label, executable=executable, version=version,
                           sha256=identity['sha256'], bytes=identity['bytes'],
                           process_receipt=pin(D / (label + '-result.json'))))
node_version, _ = execute('node-version', [node_path, '--version'])
python_version, _ = execute('python-version', [sys.executable, '--version'])
selected = candidates[0]
result = dict(
    schema_version='M1-C45-CURRENT-RUNTIME-OBSERVATION-0.1',
    selection_basis='Exact PATH resolution equals the observed running Codex process path; CLI --version and file identity verified',
    selected=selected, other_observed_candidates=candidates[1:],
    node=dict(executable=node_path, version=node_version, identity=pin(node_path)),
    python=dict(executable=sys.executable, version=python_version, identity=pin(sys.executable)),
    inventory=pin(D / 'inventory.json'),
    existing_runtime_selection_modified=False, installed_or_updated=False,
    model_task_requested=False, app_server_requested=False,
    environment_transport_preflight='not_run',
    authorization_file_read_by_this_script=False,
    native_process_file_or_network_syscalls_audited=False,
    actual_execution_authority=False, M1_complete=False, approval_expanded=False,
    R3_B='undetermined', user_final='not_run', automatic_retries=0,
)
with (C / 'CURRENT-RUNTIME-v01.json').open('x', encoding='utf-8', newline='\n') as out:
    out.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(dict(selected_version=selected['version'], selected_sha256=selected['sha256'],
                     node=node_version, python=python_version, environment_transport_preflight='not_run')))
