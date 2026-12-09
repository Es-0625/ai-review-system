import copy
import uuid
from .errors import ServiceError
from .provider import FIELDS, validate_metadata
from .search import rebuild

DOCUMENT_SECONDS = 2592000
UNDO_SECONDS = BACKUP_SECONDS = 604800
DELETE_SECONDS = 86400


def active_document(service, owner, doc_id):
    doc = service.repo.get_document(owner, doc_id)
    if not doc or doc['state'] in ('deleted', 'purged'): raise ServiceError('NOT_FOUND')
    return doc


def version_check(doc, expected):
    if doc['version'] != expected: raise ServiceError('VERSION_CONFLICT', state=doc['state'])


def record_history(service, owner, before, after, kind, target_edit_id=None):
    history_id = str(uuid.uuid4())
    record = {'history_id': history_id, 'owner_id': owner, 'actor_id': owner, 'doc_id': after['doc_id'],
              'kind': kind, 'before_metadata': copy.deepcopy(before['metadata']), 'after_metadata': copy.deepcopy(after['metadata']),
              'before_confirmations': list(before['user_confirmed_fields']), 'after_confirmations': list(after['user_confirmed_fields']),
              'before_version': before['version'], 'after_version': after['version'], 'applied_at': service.repo.now(),
              'consumed': False, 'target_edit_id': target_edit_id}
    service.repo.put('history', owner, history_id, record)
    return history_id


def advance_ledger(service, doc, state='active', reason=None):
    ledger = service.repo.get('lifecycle', doc['owner_id'], doc['doc_id'])
    ledger['version_floor'] = max(ledger['version_floor'], doc['version'])
    ledger['state'] = state
    if reason: ledger['reason'] = reason
    service.repo.put('lifecycle', doc['owner_id'], doc['doc_id'], ledger)
    return ledger


def edit(service, owner, args):
    doc = active_document(service, owner, args['doc_id'])
    version_check(doc, args['expected_version'])
    if doc['state'] != 'ready': raise ServiceError('INVALID_STATE', state=doc['state'])
    before = copy.deepcopy(doc)
    for field in FIELDS:
        if field in args: doc['metadata'][field] = copy.deepcopy(args[field])
    validate_metadata(doc['metadata'])
    doc['user_confirmed_fields'] = [f for f in FIELDS if f in set(doc['user_confirmed_fields']) | set(args)]
    doc['version'] += 1
    doc['last_mutation'] = 'edit'
    doc['latest_edit_id'] = record_history(service, owner, before, doc, 'edit')
    rebuild(service, doc)
    service.repo.put('documents', owner, doc['doc_id'], doc)
    advance_ledger(service, doc)
    return doc


def undo(service, owner, args):
    doc = active_document(service, owner, args['doc_id'])
    version_check(doc, args['expected_version'])
    edit_row = service.repo.get('history', owner, doc['latest_edit_id']) if doc['latest_edit_id'] else None
    if doc['state'] != 'ready' or doc['last_mutation'] != 'edit' or not edit_row or edit_row['consumed'] or edit_row['after_version'] != doc['version'] or edit_row['actor_id'] != owner:
        raise ServiceError('NO_UNDO', state=doc['state'])
    if service.repo.now() >= edit_row['applied_at'] + UNDO_SECONDS: raise ServiceError('UNDO_EXPIRED')
    before = copy.deepcopy(doc)
    doc['metadata'] = copy.deepcopy(edit_row['before_metadata'])
    doc['user_confirmed_fields'] = list(edit_row['before_confirmations'])
    doc['version'] += 1
    doc['last_mutation'], doc['latest_edit_id'] = 'undo', None
    edit_row['consumed'] = True
    service.repo.put('history', owner, edit_row['history_id'], edit_row)
    record_history(service, owner, before, doc, 'undo', edit_row['history_id'])
    rebuild(service, doc)
    service.repo.put('documents', owner, doc['doc_id'], doc)
    advance_ledger(service, doc)
    return doc


def delete(service, owner, args):
    doc = active_document(service, owner, args['doc_id'])
    version_check(doc, args['expected_version'])
    doc['pre_delete_state'] = doc['state']
    doc['state'] = 'deleted'
    doc['deleted_at'] = service.repo.now()
    doc['version'] += 1
    doc['latest_edit_id'], doc['last_mutation'] = None, 'delete'
    service.repo.put('documents', owner, doc['doc_id'], doc)
    service.repo.remove('search_index', owner, doc['doc_id'])
    for job in service.repo.rows('jobs', owner, doc['doc_id']):
        if job['status'] == 'processing':
            job['status'], job['failure'] = 'cancelled', 'DOCUMENT_DELETED'
            service.repo.put('jobs', owner, job['job_id'], job)
    ledger = advance_ledger(service, doc, 'deleted', 'deleted')
    ledger['deleted_at'] = doc['deleted_at']
    ledger['deadline'] = min(doc['created_at'] + DOCUMENT_SECONDS, doc['deleted_at'] + DELETE_SECONDS)
    ledger['events'].append({'kind': 'delete', 'at': service.repo.now(), 'version': doc['version']})
    service.repo.put('lifecycle', owner, doc['doc_id'], ledger)
    service.repo.scrub_cached_document(owner, doc['doc_id'])
    return doc


def undelete(service, owner, args):
    doc = service.repo.get_document(owner, args['doc_id'])
    ledger = service.repo.get('lifecycle', owner, args['doc_id'])
    if not doc:
        if ledger and ledger['state'] == 'purged': raise ServiceError('RETENTION_EXPIRED')
        raise ServiceError('NOT_FOUND')
    version_check(doc, args['expected_version'])
    if doc['state'] != 'deleted': raise ServiceError('NOT_DELETED', state=doc['state'])
    if service.repo.now() >= min(doc['created_at'] + DOCUMENT_SECONDS, doc['deleted_at'] + DELETE_SECONDS):
        raise ServiceError('RETENTION_EXPIRED')
    doc['state'] = doc['pre_delete_state']
    if doc['state'] == 'processing':
        doc['state'] = 'failed'
        doc['error'] = {'code': 'PROCESS_INTERRUPTED', 'message': 'Process interrupted', 'retryable': True}
    doc['version'] += 1
    doc['deleted_at'], doc['pre_delete_state'], doc['latest_edit_id'] = None, None, None
    doc['last_mutation'] = 'undelete'
    rebuild(service, doc)
    service.repo.put('documents', owner, doc['doc_id'], doc)
    ledger = advance_ledger(service, doc, 'active', 'deletion_cancelled')
    ledger['deadline'] = doc['created_at'] + DOCUMENT_SECONDS
    ledger['events'].append({'kind': 'undelete', 'at': service.repo.now(), 'version': doc['version']})
    service.repo.put('lifecycle', owner, doc['doc_id'], ledger)
    return doc


def purge(service, doc, reason):
    owner, doc_id = doc['owner_id'], doc['doc_id']
    ledger = service.repo.get('lifecycle', owner, doc_id)
    if ledger['state'] == 'purged': return
    ledger['state'], ledger['reason'] = 'purged', reason
    ledger['version_floor'] = max(ledger['version_floor'], doc['version']) + 1
    ledger['purged_at'] = service.repo.now()
    service.repo.put('lifecycle', owner, doc_id, ledger)
    for table in ('documents', 'history', 'jobs', 'search_index'):
        service.repo.remove_for_document(table, owner, doc_id)
    service.repo.scrub_cached_document(owner, doc_id)
    service.repo.commits.append(service.repo.collect_orphan_blobs)


def maintain(service, owner=None):
    now = service.repo.now()
    for doc in service.repo.rows('documents', owner):
        original_deadline = doc['created_at'] + DOCUMENT_SECONDS
        if now >= original_deadline:
            purge(service, doc, 'document_retention')
        elif doc['state'] == 'deleted' and now >= doc['deleted_at'] + DELETE_SECONDS:
            purge(service, doc, 'deletion_retention')
    for snapshot in service.repo.rows('snapshots', owner):
        if snapshot['state'] == 'active' and now >= snapshot['expires_at']:
            snapshot = {k: snapshot[k] for k in ('owner_id', 'snapshot_name', 'created_at', 'expires_at')}
            snapshot['state'] = 'expired'
            service.repo.put('snapshots', snapshot['owner_id'], snapshot['snapshot_name'], snapshot)
            path = service.repo.snapshot_path(snapshot['owner_id'], snapshot['snapshot_name'])
            service.repo.commits.append(lambda p=path: service.repo.remove_path(p))
            service.repo.connection.execute('UPDATE requests SET response=NULL WHERE owner_id=? AND snapshot_name=?', (snapshot['owner_id'], snapshot['snapshot_name']))
