from collections import Counter
import unicodedata
from .errors import ServiceError
from .search_intent import explain


def tokens(text):
    return [t for t in unicodedata.normalize('NFKC', text).lower().split() if t != '문서']


tokenize = tokens


def score(query, content):
    counts = Counter(tokens(content))
    return sum(counts.get(token, 0) for token in tokens(query))


def index_content(service, document):
    metadata = document['metadata']
    return document['text'] if service.search_mode == 'body' else ' '.join([document['text'], metadata['title'], metadata['category'], *metadata['tags']])


def rebuild(service, document):
    owner, doc_id = document['owner_id'], document['doc_id']
    try:
        service.hook('index_before', {'owner_id': owner, 'doc_id': doc_id, 'version': document['version']})
        if document['state'] == 'ready':
            metadata = document['metadata']
            counts = Counter(tokens(index_content(service, document)))
            service.repo.put('search_index', owner, doc_id, {'owner_id': owner, 'doc_id': doc_id, 'version': document['version'], 'tokens': dict(counts)})
        else:
            service.repo.remove('search_index', owner, doc_id)
    except Exception as exc:
        if isinstance(exc, ServiceError) and exc.code == 'INDEX_FAILED': raise
        raise ServiceError('INDEX_FAILED', retryable=True) from exc


def search(service, owner, args, request_id):
    query = tokens(args['query'])
    if not query: raise ServiceError('EMPTY_QUERY')
    already_counted = service.repo.connection.execute('SELECT 1 FROM query_receipts WHERE owner_id=? AND request_id=?', (owner, request_id)).fetchone()
    if not already_counted and service.repo.usage(owner)['monthly_queries'] >= service.quotas['monthly_queries']:
        raise ServiceError('QUOTA_EXCEEDED')
    results = []
    for row in service.repo.rows('search_index', owner):
        document = service.repo.get_document(owner, row['doc_id'])
        if not document or document['state'] != 'ready' or document['version'] != row['version']: continue
        score = explain(args['query'], document)['score'] if service.search_mode == 'improved' else sum(row['tokens'].get(t, 0) for t in query)
        if score > 0:
            results.append({'doc_id': row['doc_id'], 'version': row['version'], 'indexed_version': row['version'], 'score': score, 'metadata': document['metadata']})
    results.sort(key=lambda r: (-r['score'], r['doc_id']))
    if not already_counted:
        service.repo.count_usage(owner, 'queries')
        service.repo.connection.execute('INSERT INTO query_receipts VALUES (?,?)', (owner, request_id))
    return {'results': results[:args.get('limit', 20)]}
