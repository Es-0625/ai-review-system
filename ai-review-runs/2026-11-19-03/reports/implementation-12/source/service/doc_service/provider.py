import copy
import json
from .errors import ServiceError


FIELDS = ('title', 'category', 'tags')
CATEGORIES = ('업무보고', '회의록', '정산내역', '미분류')


def validate_metadata(metadata):
    if not isinstance(metadata, dict) or set(metadata) != set(FIELDS): raise ServiceError('INVALID_METADATA')
    title, category, tags = (metadata[f] for f in FIELDS)
    if not isinstance(title, str) or not title.strip() or len(title) > 120: raise ServiceError('INVALID_METADATA')
    if category not in CATEGORIES: raise ServiceError('INVALID_METADATA')
    if not isinstance(tags, list) or len(tags) > 10: raise ServiceError('INVALID_METADATA')
    if any(not isinstance(t, str) or not t.strip() or len(t) > 40 for t in tags): raise ServiceError('INVALID_METADATA')
    if len(set(tags)) != len(tags): raise ServiceError('INVALID_METADATA')


class RecordedProvider:
    def __init__(self, assets):
        rows = json.loads((assets / 'metadata.json').read_text(encoding='utf-8-sig'))
        self.entries = {(r['doc_id'], r['version']): r['recorded_ai_response'] for r in rows}
        self.calls = []

    def metadata(self, doc_id, version, text):
        self.calls.append({'doc_id': doc_id, 'version': version})
        if (doc_id, version) not in self.entries: raise ServiceError('REPLAY_ENTRY_MISSING', retryable=True)
        result = copy.deepcopy(self.entries[doc_id, version])
        validate_metadata(result)
        return result
