"""Focused independent verification; preserve all original failure evidence."""
from pathlib import Path
import hashlib
import json
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports'
sys.path.insert(0, str(ROOT))
from doc_service.dispatcher import Service

initial = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (
    REPORTS / 'spec-review-repro.json', REPORTS / 'spec-review-atomicity.json')}

for name in ('repro', 'atomicity'):
    source = REPORTS / f'spec-review-{name}.py'
    original = source.read_text(encoding='utf-8')
    output = f"output = Path(__file__).with_name('spec-review-{name}-after-fixes.json')"
    modified = original.replace("output = Path(__file__).with_suffix('.json')", output)
    assert modified != original
    exec(compile(modified, str(source), 'exec'), {'__file__': str(source), '__name__': '__main__'})

repro = json.loads((REPORTS / 'spec-review-repro-after-fixes.json').read_text(encoding='utf-8'))
atomic = json.loads((REPORTS / 'spec-review-atomicity-after-fixes.json').read_text(encoding='utf-8'))
assert repro['purged_alias_ingest_replay']['after_document_count'] == 0
assert repro['purged_alias_ingest_replay']['replay']['error']['code'] == 'NOT_FOUND'
assert repro['restore_reapplied_after_undelete']['business_state_unchanged']
assert repro['restore_reapplied_after_undelete']['current']['data']['version'] == 5
assert repro['restore_reapplied_after_undelete']['current']['data']['metadata']['title'] == 'new user-confirmed title'
assert repro['invalid_utf8']['returncode'] == 2 and 'Traceback' not in repro['invalid_utf8']['stderr']
assert not repro['state_junction_escape']['outside_blob_files']
assert not repro['state_junction_escape']['outside_snapshot_files']
assert atomic['business_state_unchanged']
assert atomic['restore_response']['error']['code'] == 'RESTORE_INTERRUPTED'
assert atomic['repeat_response']['error']['code'] == 'RESTORE_INTERRUPTED'

def call(service, name, op, args):
    return service.dispatch({'request_id': name, 'token': 'synthetic-P01-token', 'op': op, 'args': args})

with tempfile.TemporaryDirectory(prefix='p1r-spec-multi-rollback-') as temporary:
    service = Service(ROOT.parent / 'bundle/assets', Path(temporary) / 'state')
    readonly = None
    try:
        for doc in ('D001', 'D002', 'D003'):
            assert call(service, 'ingest-' + doc, 'ingest', {'path': f'assets/pdf/{doc}.pdf', 'client_document_id': doc})['ok']
            assert call(service, 'process-' + doc, 'process', {'doc_id': doc, 'expected_version': 1})['ok']
            if doc == 'D001': assert call(service, 'backup', 'backup', {'snapshot_name': 'one-doc'})['ok']
        removed_paths = [service.repo.blob_path('P01', service.repo.get_document('P01', doc)['original_sha256']) for doc in ('D002', 'D003')]
        first, readonly = sorted(removed_paths)
        original_bytes = {str(path): path.read_bytes() for path in removed_paths}
        readonly.chmod(stat.S_IREAD)
        baseline_modes = {str(path): stat.S_IMODE(path.stat().st_mode) for path in removed_paths}
        baseline = service.inspect()
        removals = []
        original_remove = service.repo.remove_path
        def observe_remove(path):
            path = Path(path)
            if path in removed_paths: removals.append({'name': path.name, 'phase': 'attempt', 'present_before': path.exists()})
            result = original_remove(path)
            if path in removed_paths: removals.append({'name': path.name, 'phase': 'returned', 'present_after': path.exists()})
            return result
        # Observe the real removal function; do not replace the filesystem outcome.
        service.repo.remove_path = observe_remove
        response = call(service, 'restore', 'restore', {'snapshot_name': 'one-doc'})
        after = service.inspect()
        request_record = dict(service.repo.connection.execute('SELECT succeeded,response,receipt FROM requests WHERE owner_id=? AND request_id=?', ('P01', 'restore')).fetchone())
        unchanged_bytes = all(path.read_bytes() == original_bytes[str(path)] for path in removed_paths)
        unchanged_modes = all(stat.S_IMODE(path.stat().st_mode) == baseline_modes[str(path)] for path in removed_paths)
        assert response['error']['code'] == 'RESTORE_INTERRUPTED'
        assert baseline == after and unchanged_bytes and unchanged_modes
        assert any(event['name'] == first.name and event['phase'] == 'returned' and not event['present_after'] for event in removals)
        assert request_record == {'succeeded': 0, 'response': None, 'receipt': None}
        readonly.chmod(stat.S_IREAD | stat.S_IWRITE)
        retry = call(service, 'restore', 'restore', {'snapshot_name': 'one-doc'})
        assert retry['ok'] and retry['data']['restored_document_versions'] == {'D001': 2}
        assert all(not path.exists() for path in removed_paths)
        multi = {'response': response, 'business_state_unchanged': baseline == after,
            'bytes_restored': unchanged_bytes, 'modes_restored': unchanged_modes,
            'actual_removal_observations': removals, 'failed_request_record': request_record,
            'retry_after_repair': retry, 'retry_removed_both_blobs': all(not path.exists() for path in removed_paths)}
    finally:
        service.close()
        if readonly is not None and readonly.exists(): readonly.chmod(stat.S_IREAD | stat.S_IWRITE)

final = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (
    REPORTS / 'spec-review-repro.json', REPORTS / 'spec-review-atomicity.json')}
assert initial == final
report = {'all_assertions_passed': True, 'initial_failure_evidence_unchanged': initial == final,
    'initial_failure_sha256': initial, 'multi_file_atomicity': multi,
    'source_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / 'doc_service').glob('*.py'))},
    'scope': 'single process exception rollback and real Windows readonly unlink failure; no arbitrary power-loss or multi-process claim'}
(REPORTS / 'spec-review-rerecheck-result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'all_assertions_passed': True, 'initial_failure_evidence_unchanged': True,
    'multi_file_rollback_unchanged': baseline == after, 'retry_after_repair_ok': retry['ok']}))
