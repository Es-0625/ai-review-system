from collections import Counter
import unicodedata
from .errors import ServiceError
from .verified_search import explain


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
    candidates = []
    ambiguous = False
    query_mode = 'question'
    for row in service.repo.rows('search_index', owner):
        document = service.repo.get_document(owner, row['doc_id'])
        if not document or document['state'] != 'ready' or document['version'] != row['version']: continue
        explanation = explain(args['query'], document) if service.search_mode == 'improved' else None
        score = explanation['score'] if explanation else sum(row['tokens'].get(t, 0) for t in query)
        if score > 0:
            item = {'doc_id': row['doc_id'], 'version': row['version'], 'indexed_version': row['version'], 'score': score, 'metadata': document['metadata']}
            if explanation:
                candidates.append(item)
                query_mode = explanation['query_mode']
                ambiguous |= explanation['decision'] == 'ambiguous'
                if explanation['decision'] == 'supported':
                    results.append({**item, 'evidence': explanation['evidence']})
            else:
                results.append(item)
    results.sort(key=lambda r: (-r['score'], r['doc_id']))
    if not already_counted:
        service.repo.count_usage(owner, 'queries')
        service.repo.connection.execute('INSERT INTO query_receipts VALUES (?,?)', (owner, request_id))
    limit = args.get('limit', 20)
    if service.search_mode == 'improved':
        candidates.sort(key=lambda r: (-r['score'], r['doc_id']))
        # A single-answer question returns the strongest grounded reading.
        # A browse/plural request can return multiple matching documents.
        if query_mode == 'question' and not any(word in args['query'] for word in ('모아', '모든 자료', '자료들')):
            if len(results)>1 and results[0]['score']==results[1]['score']:
                results = []
                ambiguous = True
            else:
                results = results[:1]
        return {'results': results[:limit], 'candidates': candidates[:limit], 'query_mode': query_mode,
                'answer_status': 'supported' if results else 'ambiguous' if ambiguous else 'insufficient_evidence'}
    return {'results': results[:limit]}
