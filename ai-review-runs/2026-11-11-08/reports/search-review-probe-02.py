"""Small contract probes against temporary state; no benchmark inputs/results."""
import copy
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service import search
from doc_service.dispatcher import Service


def call(svc, rid, op, args):
    return svc.dispatch({'request_id': rid, 'token': 'synthetic-P01-token', 'op': op, 'args': args})


out = {}
with tempfile.TemporaryDirectory(prefix='p1r-review-legacy-') as temp:
    state = Path(temp) / 'state'
    svc = Service(ROOT / 'dev/bundle/assets', state)
    out['default'] = svc.search_mode
    assert call(svc, 'i', 'ingest', {'path': 'assets/pdf/R031.pdf', 'client_document_id': 'R031'})['ok']
    assert call(svc, 'p', 'process', {'doc_id': 'R031', 'expected_version': 1})['ok']
    svc.repo.connection.execute("DELETE FROM settings WHERE key='search_mode'")
    svc.close()
    try:
        unexpected = Service(ROOT / 'dev/bundle/assets', state, search_mode='improved')
    except ValueError as exc:
        out['populated_legacy_improved'] = str(exc)
    else:
        unexpected.close()
        raise AssertionError('Legacy populated mode switch accepted')
    svc = Service(ROOT / 'dev/bundle/assets', state)
    out['legacy_reopen'] = call(svc, 'q', 'search', {'query': '해오름'})
    out['legacy_pinned_mode'] = svc.repo.connection.execute("SELECT value FROM settings WHERE key='search_mode'").fetchone()[0]
    svc.close()

out['filter_sort'] = {}
for mode in ('body', 'metadata', 'improved'):
    with tempfile.TemporaryDirectory(prefix='p1r-review-sort-') as temp:
        svc = Service(ROOT / 'dev/bundle/assets', Path(temp) / 'state', search_mode=mode)
        base = {'owner_id': 'P01', 'doc_id': 'z', 'version': 1, 'state': 'ready',
                'text': '모란 작업 완료', 'metadata': {'title': '모란 작업 완료', 'category': '업무', 'tags': ['모란']}}
        for key in ('z', 'a', 'stale', 'inactive', 'foreign', 'missing'):
            document = copy.deepcopy(base)
            document['doc_id'] = key
            if key == 'foreign':
                document['owner_id'] = 'P02'
            svc.repo.put('documents', document['owner_id'], key, document)
            search.rebuild(svc, document)
            if key == 'stale':
                document['version'] = 2
                svc.repo.put('documents', 'P01', key, document)
            if key == 'inactive':
                document['state'] = 'processing'
                svc.repo.put('documents', 'P01', key, document)
            if key == 'missing':
                svc.repo.remove('documents', 'P01', key)
        # Avoid lifecycle operations on these hand-built filter-only records.
        svc.quotas['monthly_queries'] = 100
        original_usage = svc.repo.usage
        svc.repo.usage = lambda owner: {'monthly_queries': 0}
        result = search.search(svc, 'P01', {'query': '모란'}, 'sort')
        svc.repo.usage = original_usage
        out['filter_sort'][mode] = [(r['doc_id'], r['score']) for r in result['results']]
        assert [r['doc_id'] for r in result['results']] == ['a', 'z']
        svc.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
