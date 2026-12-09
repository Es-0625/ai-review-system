"""Independent review reproductions. Production code and input bundle are read-only."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from doc_service.dispatcher import Service

ASSETS = ROOT.parent / 'bundle/assets'
RESULT = {}

def call(service, name, op, args, owner='P01'):
    return service.dispatch({'request_id': name, 'token': f'synthetic-{owner}-token', 'op': op, 'args': args})

with tempfile.TemporaryDirectory(prefix='p1r-spec-review-') as temporary:
    root = Path(temporary)
    service = Service(ASSETS, root / 'alias')
    try:
        args = {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'alias'}
        first = call(service, 'ingest-once', 'ingest', args)
        call(service, 'expire', 'tick', {'advance_seconds': 2592000}, 'admin')
        baseline = service.inspect()
        replay = call(service, 'ingest-once', 'ingest', args)
        RESULT['purged_alias_ingest_replay'] = {'first': first, 'replay': replay,
            'before_document_count': len(baseline['documents']),
            'after_document_count': len(service.inspect()['documents']),
            'old_ledger': service.repo.get('lifecycle', 'P01', first['data']['doc_id'])}
    finally:
        service.close()

    service = Service(ASSETS, root / 'restore')
    try:
        call(service, 'ingest', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})
        call(service, 'process', 'process', {'doc_id': 'D001', 'expected_version': 1})
        call(service, 'backup', 'backup', {'snapshot_name': 'b'})
        first = call(service, 'restore-once', 'restore', {'snapshot_name': 'b'})
        call(service, 'delete', 'delete', {'doc_id': 'D001', 'expected_version': 2})
        call(service, 'undelete', 'undelete', {'doc_id': 'D001', 'expected_version': 3})
        edit = call(service, 'edit', 'edit', {'doc_id': 'D001', 'expected_version': 4, 'title': 'new user-confirmed title'})
        baseline = service.inspect()
        replay = call(service, 'restore-once', 'restore', {'snapshot_name': 'b'})
        current = call(service, 'get', 'get', {'doc_id': 'D001'})
        RESULT['restore_reapplied_after_undelete'] = {'first': first, 'edit': edit, 'replay': replay, 'current': current,
            'business_state_unchanged': baseline == service.inspect()}
    finally:
        service.close()

    command = [sys.executable, '-X', 'utf8', '-m', 'doc_service', '--assets', str(ASSETS), '--state-dir', str(root / 'utf8')]
    completed = subprocess.run(command, cwd=ROOT, input=b'\xff\n', capture_output=True, timeout=30)
    RESULT['invalid_utf8'] = {'returncode': completed.returncode, 'stdout': completed.stdout.decode('utf-8', errors='replace'),
        'stderr': completed.stderr.decode('utf-8', errors='replace')}

    service = Service(ASSETS, root / 'junction-state')
    junctions = []
    try:
        for kind in ('blobs', 'snapshots'):
            outside = root / ('outside-' + kind)
            outside.mkdir()
            link = service.repo.root / kind / 'P01'
            # Both paths are generated under this test's private temporary directory.
            assert link.is_relative_to(root) and outside.is_relative_to(root)
            expression = "New-Item -ItemType Junction -Path $args[0] -Target $args[1] | Out-Null"
            process = subprocess.run(['powershell.exe', '-NoProfile', '-Command',
                "New-Item -ItemType Junction -Path '" + str(link).replace("'", "''") + "' -Target '" + str(outside).replace("'", "''") + "' | Out-Null"],
                capture_output=True, timeout=30)
            if process.returncode:
                raise RuntimeError(process.stderr.decode('utf-8', errors='replace'))
            junctions.append(link)
        ingested = call(service, 'ingest', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'})
        backed_up = call(service, 'backup', 'backup', {'snapshot_name': 'b'})
        RESULT['state_junction_escape'] = {'ingest': ingested, 'backup': backed_up,
            'outside_blob_files': [p.name for p in (root / 'outside-blobs').iterdir()],
            'outside_snapshot_files': [p.relative_to(root / 'outside-snapshots').as_posix() for p in (root / 'outside-snapshots').rglob('*') if p.is_file()]}
    finally:
        service.close()
        for link in junctions:
            # Remove only the junction itself before TemporaryDirectory cleanup.
            os.rmdir(link)

output = Path(__file__).with_suffix('.json')
output.write_text(json.dumps(RESULT, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'report': str(output), 'cases': list(RESULT),
    'alias_reapplied': RESULT['purged_alias_ingest_replay']['after_document_count'] == 1,
    'restore_reapplied': not RESULT['restore_reapplied_after_undelete']['business_state_unchanged'],
    'utf8_returncode': RESULT['invalid_utf8']['returncode'],
    'outside_blob_written': bool(RESULT['state_junction_escape']['outside_blob_files']),
    'outside_snapshot_written': bool(RESULT['state_junction_escape']['outside_snapshot_files'])}, ensure_ascii=False))
