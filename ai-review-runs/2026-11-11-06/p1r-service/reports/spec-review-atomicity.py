"""Restore cleanup failure at real Windows filesystem boundary, temp state only."""
from pathlib import Path
import json
import os
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from doc_service.dispatcher import Service

def call(service, name, op, args):
    return service.dispatch({'request_id': name, 'token': 'synthetic-P01-token', 'op': op, 'args': args})

with tempfile.TemporaryDirectory(prefix='p1r-spec-atomicity-') as temporary:
    service = Service(ROOT.parent / 'bundle/assets', Path(temporary) / 'state')
    retained = None
    try:
        for doc in ('D001', 'D002'):
            assert call(service, 'ingest-' + doc, 'ingest', {'path': f'assets/pdf/{doc}.pdf', 'client_document_id': doc})['ok']
            assert call(service, 'process-' + doc, 'process', {'doc_id': doc, 'expected_version': 1})['ok']
            if doc == 'D001':
                assert call(service, 'backup', 'backup', {'snapshot_name': 'one-doc'})['ok']
        current = service.repo.get_document('P01', 'D002')
        retained = service.repo.blob_path('P01', current['original_sha256'])
        os.chmod(retained, stat.S_IREAD)
        baseline = service.inspect()
        response = call(service, 'restore', 'restore', {'snapshot_name': 'one-doc'})
        after = service.inspect()
        result = {'restore_response': response, 'business_state_unchanged': baseline == after,
            'before_versions': {d['doc_id']: d['version'] for d in baseline['documents']},
            'after_versions': {d['doc_id']: d['version'] for d in after['documents']},
            'removed_document_ledger': service.repo.get('lifecycle', 'P01', 'D002'),
            'removed_document_blob_still_present': retained.exists(),
            'repeat_response': call(service, 'restore', 'restore', {'snapshot_name': 'one-doc'})}
    finally:
        service.close()
        if retained is not None and retained.exists(): os.chmod(retained, stat.S_IREAD | stat.S_IWRITE)

output = Path(__file__).with_suffix('.json')
output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
