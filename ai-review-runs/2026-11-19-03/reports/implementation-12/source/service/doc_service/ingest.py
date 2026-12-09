from pathlib import Path, PurePosixPath
import shutil
import uuid
from .errors import ServiceError
from .extract import validate_pdf
from .repository import sha


def resolve_asset(service, owner, logical):
    if not isinstance(logical, str) or not logical.startswith('assets/') or '\\' in logical:
        raise ServiceError('INVALID_PATH')
    parts = PurePosixPath(logical).parts
    if any(p in ('.', '..') for p in parts) or PurePosixPath(logical).as_posix() != logical:
        raise ServiceError('INVALID_PATH')
    path = (service.assets / logical[len('assets/'):]).resolve()
    if not path.is_relative_to(service.assets) or path == service.assets or not path.is_file():
        raise ServiceError('INVALID_PATH')
    fixture = service.allowlist.get(logical)
    if not fixture: raise ServiceError('INVALID_PATH')
    if fixture['owner'] != owner: raise ServiceError('FORBIDDEN')
    return path, fixture


def ingest(service, owner, args):
    path, fixture = resolve_asset(service, owner, args['path'])
    client_document_id = args['client_document_id']
    canonical = service.fixture_ids.get(client_document_id)
    if canonical and canonical['path'] != args['path']: raise ServiceError('INVALID_ARGUMENT')
    if any(d.get('client_document_id') == client_document_id for d in service.repo.rows('documents', owner)):
        raise ServiceError('DOCUMENT_EXISTS')
    doc_id = client_document_id if canonical else str(uuid.uuid4())
    if service.repo.get_document(owner, doc_id): raise ServiceError('DOCUMENT_EXISTS')
    if service.repo.get('lifecycle', owner, doc_id): raise ServiceError('RETENTION_EXPIRED')
    validate_pdf(path)
    digest = sha(path)
    if digest != fixture['sha256']: raise ServiceError('ASSET_HASH_MISMATCH', state='rejected')
    size = path.stat().st_size
    usage = service.repo.usage(owner)
    blob = service.repo.blob_path(owner, digest)
    additional_bytes = 0 if blob.exists() else size
    if usage['monthly_documents'] >= service.quotas['monthly_docs'] or usage['storage_bytes'] + additional_bytes > service.quotas['storage_bytes']:
        raise ServiceError('QUOTA_EXCEEDED')
    staged = service.repo.temp_path(uuid.uuid4().hex + '.pdf')
    try:
        shutil.copyfile(path, staged)
        if sha(staged) != digest: raise ServiceError('INGEST_INTERRUPTED', retryable=True)
        service.hook('ingest_after_staging', {'owner_id': owner, 'doc_id': doc_id, 'staged_path': str(staged)})
        blob = service.repo.blob_path(owner, digest)
        blob.parent.mkdir(parents=True, exist_ok=True)
        if blob.exists():
            if sha(blob) != digest: raise ServiceError('ORIGINAL_CORRUPT')
        else:
            blob = service.repo.blob_path(owner, digest)
            staged.replace(blob)
            service.repo.rollbacks.append(lambda: service.repo.remove_path(blob))
        document = {'doc_id': doc_id, 'client_document_id': client_document_id, 'owner_id': owner, 'version': 1, 'state': 'received',
                    'original_sha256': digest, 'original_name': path.name, 'original_path': args['path'], 'size_bytes': size,
                    'created_at': service.repo.now(), 'deleted_at': None, 'pre_delete_state': None,
                    'metadata': None, 'user_confirmed_fields': [], 'text': '', 'error': None,
                    'latest_edit_id': None, 'last_mutation': 'ingest'}
        service.repo.put('documents', owner, doc_id, document)
        service.repo.put('lifecycle', owner, doc_id, {'owner_id': owner, 'doc_id': doc_id, 'state': 'active',
            'created_at': document['created_at'], 'deadline': document['created_at'] + 2592000,
            'version_floor': 1, 'reason': 'registered', 'events': []})
        service.repo.count_usage(owner, 'documents')
        return document
    except ServiceError: raise
    except Exception as exc: raise ServiceError('INGEST_INTERRUPTED', retryable=True) from exc
    finally:
        if staged.exists(): service.repo.remove_path(staged)
