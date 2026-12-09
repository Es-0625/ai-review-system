"""The normal process path and delayed delivery use this one completion handler."""
import copy
import uuid
from .auth import authenticate
from .errors import ServiceError
from .extract import extract_text
from .lifecycle import active_document, version_check, advance_ledger, maintain
from .provider import validate_metadata
from .repository import sha
from .search import rebuild


def complete_job(service, envelope):
    with service.repo.transaction():
        owner, doc_id = envelope.get('owner_id'), envelope.get('doc_id')
        job = service.repo.get('jobs', owner, envelope.get('job_id'))
        if not job or job['owner_id'] != owner or job['doc_id'] != doc_id:
            return {'outcome': 'inactive_ignored'}
        try:
            if authenticate(service, job['authorization_token']) != owner:
                return {'outcome': 'unauthorized_ignored'}
        except ServiceError:
            return {'outcome': 'unauthorized_ignored'}
        # Scope authorization precedes owner-only expiry maintenance.
        maintain(service, owner)
        doc = service.repo.get_document(owner, doc_id)
        if not doc or doc['state'] in ('deleted', 'purged'):
            return {'outcome': 'inactive_ignored'}
        # Version precedes already-applied status: S12 must report stale_ignored.
        if envelope.get('document_version') != doc['version']:
            return {'outcome': 'stale_ignored'}
        if job['document_version'] != envelope.get('document_version') or envelope.get('original_sha256') != doc['original_sha256'] or envelope.get('provider_key') != {'doc_id': doc_id, 'version': doc['version']}:
            return {'outcome': 'invalid_ignored'}
        if job['status'] == 'applied': return {'outcome': 'duplicate_ignored'}
        if doc['state'] != 'processing' or job['status'] != 'processing':
            return {'outcome': 'inactive_ignored'}
        validate_metadata(envelope.get('metadata'))
        doc['metadata'] = copy.deepcopy(envelope['metadata'])
        doc['user_confirmed_fields'] = []
        doc['state'], doc['error'], doc['latest_edit_id'], doc['last_mutation'] = 'ready', None, None, 'process'
        rebuild(service, doc)
        job['status'], job['step'], job['failure'], job['applied_at'] = 'applied', 'index', None, service.repo.now()
        service.repo.put('documents', owner, doc_id, doc)
        service.repo.put('jobs', owner, job['job_id'], job)
        advance_ledger(service, doc)
        return {'outcome': 'applied'}


def process(service, owner, token, args):
    doc = active_document(service, owner, args['doc_id'])
    version_check(doc, args['expected_version'])
    if doc['state'] not in ('received', 'failed'): raise ServiceError('INVALID_STATE', state=doc['state'])
    job = {'job_id': str(uuid.uuid4()), 'owner_id': owner, 'doc_id': doc['doc_id'],
           'document_version': doc['version'], 'status': 'processing', 'step': 'extract',
           'failure': None, 'authorization_token': token, 'created_at': service.repo.now(), 'applied_at': None}
    doc['state'], doc['error'], doc['latest_edit_id'], doc['last_mutation'] = 'processing', None, None, 'process'
    service.repo.put('documents', owner, doc['doc_id'], doc)
    service.repo.put('jobs', owner, job['job_id'], job)
    try:
        blob = service.repo.blob_path(owner, doc['original_sha256'])
        if sha(blob) != doc['original_sha256']: raise ServiceError('ORIGINAL_CORRUPT')
        doc['text'] = extract_text(blob)
        service.repo.put('documents', owner, doc['doc_id'], doc)
        job['step'] = 'metadata'
        service.repo.put('jobs', owner, job['job_id'], job)
        context = {'owner_id': owner, 'doc_id': doc['doc_id'], 'version': doc['version'], 'job_id': job['job_id']}
        try:
            service.hook('provider_before', context)
            metadata = service.provider.metadata(doc['doc_id'], doc['version'], doc['text'])
            service.hook('provider_after', dict(context, metadata=copy.deepcopy(metadata)))
        except ServiceError: raise
        except Exception as exc: raise ServiceError('PROVIDER_FAILED', retryable=True) from exc
        envelope = {'job_id': job['job_id'], 'owner_id': owner, 'doc_id': doc['doc_id'],
                    'document_version': doc['version'], 'provider_key': {'doc_id': doc['doc_id'], 'version': doc['version']},
                    'original_sha256': doc['original_sha256'], 'metadata': metadata}
        service.hook('completion_observer', copy.deepcopy(envelope))
        outcome = complete_job(service, envelope)
        current = service.repo.get_document(owner, doc['doc_id'])
        if outcome['outcome'] != 'applied':
            raise ServiceError('PROCESS_INTERRUPTED', retryable=True, state=current['state'] if current else 'failed')
        return current, job['job_id'], outcome['outcome'], None
    except Exception as exc:
        failure = exc if isinstance(exc, ServiceError) else ServiceError('PROCESS_INTERRUPTED', retryable=True)
        current = service.repo.get_document(owner, doc['doc_id'])
        current_job = service.repo.get('jobs', owner, job['job_id'])
        if current and current['state'] == 'processing' and current['version'] == job['document_version']:
            rejected = failure.code in ('UNSUPPORTED_SCAN', 'UNSUPPORTED_ENCRYPTED', 'UNSUPPORTED_FORMAT', 'LIMIT_EXCEEDED')
            current['state'] = 'rejected' if rejected else 'failed'
            current['error'] = {'code': failure.code, 'message': failure.message, 'retryable': failure.retryable}
            service.repo.put('documents', owner, doc['doc_id'], current)
            service.repo.remove('search_index', owner, doc['doc_id'])
            current_job['status'], current_job['failure'] = current['state'], failure.code
            service.repo.put('jobs', owner, current_job['job_id'], current_job)
        failure.state = current['state'] if current else 'failed'
        return current, job['job_id'], None, failure
