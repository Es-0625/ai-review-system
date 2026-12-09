"""Read-only quality probes; only fresh temporary stores are mutated."""
from pathlib import Path
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from doc_service.dispatcher import Service

ASSETS = ROOT.parent / 'bundle' / 'assets'


def hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.glob('doc_service/*.py'))}


def unicode_probe():
    with tempfile.TemporaryDirectory(prefix='p1r-quality-unicode-') as directory:
        command = [sys.executable, '-B', '-X', 'utf8', '-m', 'doc_service',
                   '--assets', str(ASSETS), '--state-dir', directory]
        payload = b'{"request_id":"\\ud800","token":"synthetic-P01-token","op":"list","args":{}}\n'
        completed = subprocess.run(command, cwd=ROOT, input=payload,
                                   capture_output=True, timeout=30)
        return {'input_utf8': payload.decode('utf-8'), 'returncode': completed.returncode,
                'stdout': completed.stdout.decode('utf-8', errors='replace'),
                'stderr': completed.stderr.decode('utf-8', errors='replace'),
                'output_protocol_preserved': completed.returncode in (0, 2)
                    and b'Traceback' not in completed.stderr}


def commit_failure_probe():
    with tempfile.TemporaryDirectory(prefix='p1r-quality-commit-') as directory:
        service = Service(ASSETS, directory)
        count = 0
        def call(op, args):
            nonlocal count
            count += 1
            return service.dispatch({'request_id': str(count), 'token': 'synthetic-P01-token',
                                     'op': op, 'args': args})
        def ready(doc):
            assert call('ingest', {'path': f'assets/pdf/{doc}.pdf', 'client_document_id': doc})['ok']
            assert call('process', {'doc_id': doc, 'expected_version': 1})['ok']
        try:
            ready('D001')
            assert call('backup', {'snapshot_name': 'earlier'})['ok']
            ready('D002')
            ready('D003')
            original_paths = [service.repo.blob_path('P01', service.repo.get_document('P01', doc)['original_sha256'])
                              for doc in ('D002', 'D003')]
            baseline = service.inspect()
            observation = {'commit_denials': 0}
            def authorizer(action, first, second, database, trigger):
                if action == sqlite3.SQLITE_TRANSACTION and first == 'COMMIT' and not observation['commit_denials']:
                    observation['commit_denials'] += 1
                    observation['both_removed_before_commit'] = all(not p.exists() for p in original_paths)
                    return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK
            service.hooks['restore_before_promote'] = lambda svc, ctx: service.repo.connection.set_authorizer(authorizer)
            request = {'request_id': 'quality-commit-denial', 'token': 'synthetic-P01-token',
                       'op': 'restore', 'args': {'snapshot_name': 'earlier'}}
            response = service.dispatch(request)
            service.repo.connection.set_authorizer(None)
            service.hooks.clear()
            observation.update(response=response, baseline_unchanged=baseline == service.inspect(),
                               restored_files_present=all(p.exists() for p in original_paths),
                               depth=service.repo.depth, in_transaction=service.repo.connection.in_transaction,
                               pending_callbacks=len(service.repo.commits) + len(service.repo.rollbacks))
            retry = service.dispatch(request)
            observation['retry'] = retry
            observation['removed_after_retry'] = all(not p.exists() for p in original_paths)
            observation['passed'] = (response['error']['code'] == 'RESTORE_INTERRUPTED'
                                     and observation['commit_denials'] == 1
                                     and observation['both_removed_before_commit']
                                     and observation['baseline_unchanged']
                                     and observation['restored_files_present']
                                     and observation['depth'] == 0 and not observation['in_transaction']
                                     and observation['pending_callbacks'] == 0 and retry['ok']
                                     and observation['removed_after_retry'])
            return observation
        finally:
            service.close()


before = hashes()
result = {'unicode_transport': unicode_probe(), 'commit_failure_rollback': commit_failure_probe()}
result['production_sha256_before'] = before
result['production_unchanged'] = before == hashes()
target = ROOT / 'reports' / 'quality-review-probes.json'
with target.open('x', encoding='utf-8') as stream:
    json.dump(result, stream, ensure_ascii=True, indent=2)
print(json.dumps({key: value for key, value in result.items() if key != 'production_sha256_before'}, ensure_ascii=True))
