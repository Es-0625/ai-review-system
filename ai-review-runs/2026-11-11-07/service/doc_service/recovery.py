"""Verified account snapshots, with current lifecycle/clock/revocations overlay."""
import copy
import json
import shutil
import sqlite3
import uuid
from .errors import ServiceError
from .lifecycle import BACKUP_SECONDS, DOCUMENT_SECONDS, advance_ledger, purge, record_history
from .provider import validate_metadata
from .repository import encode, sha
from .search import rebuild, tokens
from collections import Counter


SNAPSHOT_TABLES = ('documents', 'history', 'jobs', 'search_index')


def backup(service, owner, name):
    repo = service.repo
    if repo.get('snapshots', owner, name): raise ServiceError('SNAPSHOT_EXISTS')
    stage = repo.temp_path('backup-' + uuid.uuid4().hex)
    target = repo.snapshot_path(owner, name)
    stage.mkdir()
    try:
        (stage / 'blobs').mkdir()
        connection = sqlite3.connect(stage / 'account.sqlite3')
        try:
            for table in SNAPSHOT_TABLES:
                connection.execute(f'CREATE TABLE {table}(owner_id TEXT NOT NULL, entity_id TEXT NOT NULL, doc_id TEXT, data TEXT NOT NULL, PRIMARY KEY(owner_id,entity_id))')
                rows = repo.connection.execute(f'SELECT owner_id,entity_id,doc_id,data FROM {table} WHERE owner_id=?', (owner,)).fetchall()
                connection.executemany(f'INSERT INTO {table} VALUES (?,?,?,?)', [tuple(r) for r in rows])
            connection.commit()
        finally:
            connection.close()
        documents = repo.rows('documents', owner)
        for doc in documents:
            source = repo.blob_path(owner, doc['original_sha256'])
            if sha(source) != doc['original_sha256']: raise ServiceError('ORIGINAL_CORRUPT')
            shutil.copyfile(source, stage / 'blobs' / source.name)
        manifest = {'format_version': 1, 'owner_id': owner, 'snapshot_name': name, 'created_at': repo.now(),
                    'expires_at': repo.now() + BACKUP_SECONDS,
                    'document_versions': {d['doc_id']: d['version'] for d in documents},
                    'files': {p.relative_to(stage).as_posix(): sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}}
        (stage / 'manifest.json').write_text(encode(manifest), encoding='utf-8')
        manifest_hash = sha(stage / 'manifest.json')
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists(): raise ServiceError('SNAPSHOT_EXISTS')
        target = repo.snapshot_path(owner, name)
        stage.replace(target)
        repo.rollbacks.append(lambda: repo.remove_path(target))
        marker = {'owner_id': owner, 'snapshot_name': name, 'created_at': repo.now(), 'expires_at': repo.now() + BACKUP_SECONDS,
                  'state': 'active', 'manifest_sha256': manifest_hash}
        repo.put('snapshots', owner, name, marker)
        return {'snapshot_name': name, 'owner_id': owner, 'snapshot_owner': owner, 'created_at': marker['created_at'], 'expires_at': marker['expires_at'], 'document_count': len(documents)}
    except ServiceError: raise
    except Exception as exc: raise ServiceError('BACKUP_FAILED', retryable=True) from exc
    finally:
        if stage.exists(): repo.remove_path(stage)


def validated_snapshot(service, owner, name, marker, stage):
    source = service.repo.snapshot_path(owner, name)
    if not source.is_dir() or sha(source / 'manifest.json') != marker['manifest_sha256']:
        raise ValueError('Invalid manifest')
    if any(p.is_symlink() or not p.resolve().is_relative_to(source.resolve()) for p in source.rglob('*')):
        raise ValueError('Snapshot path escape')
    shutil.copytree(source, stage)
    manifest = json.loads((stage / 'manifest.json').read_text(encoding='utf-8'))
    for key in ('owner_id', 'snapshot_name', 'created_at', 'expires_at'):
        if manifest[key] != marker[key]: raise ValueError('Snapshot identity mismatch')
    if manifest['format_version'] != 1: raise ValueError('Snapshot version mismatch')
    actual = {p.relative_to(stage).as_posix(): sha(p) for p in stage.rglob('*') if p.is_file() and p.name != 'manifest.json'}
    if actual != manifest['files']: raise ValueError('Snapshot hash mismatch')
    connection = sqlite3.connect((stage / 'account.sqlite3').as_uri() + '?mode=ro', uri=True)
    try:
        connection.execute('PRAGMA trusted_schema=OFF')
        if connection.execute('PRAGMA integrity_check').fetchone()[0] != 'ok': raise ValueError('Invalid database')
        payload = {}
        for table in SNAPSHOT_TABLES:
            payload[table] = []
            for row_owner, entity_id, doc_id, data in connection.execute(f'SELECT owner_id,entity_id,doc_id,data FROM {table} ORDER BY rowid'):
                obj = json.loads(data)
                if row_owner != owner or obj['owner_id'] != owner or obj['doc_id'] != doc_id: raise ValueError('Snapshot owner mismatch')
                payload[table].append((entity_id, obj))
    finally:
        connection.close()
    docs = {obj['doc_id']: obj for _, obj in payload['documents']}
    if manifest['document_versions'] != {key: doc['version'] for key, doc in docs.items()}: raise ValueError('Snapshot version mismatch')
    if set(actual) != {'account.sqlite3'} | {'blobs/' + d['original_sha256'] + '.pdf' for d in docs.values()}: raise ValueError('Unexpected snapshot file')
    indices = {obj['doc_id']: obj for _, obj in payload['search_index']}
    for doc_id, doc in docs.items():
        if type(doc['version']) is not int or doc['version'] < 1: raise ValueError('Invalid document version')
        ledger = service.repo.get('lifecycle', owner, doc_id)
        if not ledger or ledger['created_at'] != doc['created_at']: raise ValueError('Registration history mismatch')
        fixture = service.allowlist.get(doc['original_path'])
        if not fixture or fixture['owner'] != owner or fixture['sha256'] != doc['original_sha256']: raise ValueError('Original owner mismatch')
        blob = stage / 'blobs' / (doc['original_sha256'] + '.pdf')
        if sha(blob) != doc['original_sha256'] or blob.stat().st_size != doc['size_bytes']: raise ValueError('Original mismatch')
        if doc['state'] == 'ready':
            validate_metadata(doc['metadata'])
            row = indices.get(doc_id)
            expected = Counter(tokens(' '.join([doc['text'], doc['metadata']['title'], doc['metadata']['category'], *doc['metadata']['tags']])))
            if not row or row['version'] != doc['version'] or row['tokens'] != dict(expected): raise ValueError('Index mismatch')
        elif doc_id in indices: raise ValueError('Inactive snapshot index')
    if set(indices) - set(docs): raise ValueError('Dangling index')
    for table in ('history', 'jobs'):
        if any(obj['doc_id'] not in docs for _, obj in payload[table]): raise ValueError('Dangling record')
    return payload


def restore(service, owner, name):
    repo = service.repo
    marker = repo.get('snapshots', owner, name)
    if not marker: raise ServiceError('NOT_FOUND')
    if marker['state'] == 'expired' or repo.now() >= marker['expires_at']: raise ServiceError('RETENTION_EXPIRED')
    stage = repo.temp_path('restore-' + uuid.uuid4().hex)
    try:
        try:
            payload = validated_snapshot(service, owner, name, marker, stage)
        except Exception as exc:
            raise ServiceError('CORRUPT_SNAPSHOT') from exc
        try:
            service.hook('restore_before_promote', {'owner_id': owner, 'snapshot_name': name, 'staging_dir': str(stage)})
        except Exception as exc:
            raise ServiceError('RESTORE_INTERRUPTED', retryable=True) from exc
        documents = {obj['doc_id']: obj for _, obj in payload['documents']}
        current = {d['doc_id']: d for d in repo.rows('documents', owner)}
        restored = {}
        # Lifecycle data is never copied from the account snapshot.
        for doc_id, doc in current.items():
            if doc_id not in documents and doc['state'] != 'deleted':
                purge(service, doc, 'recovery_removal')
        for doc_id, saved in documents.items():
            ledger = repo.get('lifecycle', owner, doc_id)
            if ledger['state'] in ('deleted', 'purged'): continue
            if repo.now() >= ledger['created_at'] + DOCUMENT_SECONDS:
                if doc_id in current: purge(service, current[doc_id], 'document_retention')
                continue
            live = current.get(doc_id)
            doc = copy.deepcopy(saved)
            doc['created_at'] = ledger['created_at']
            doc['version'] = max(saved['version'], live['version'] if live else 0, ledger['version_floor']) + 1
            # A successful undelete in the authoritative ledger cannot be reversed
            # by a snapshot taken during an earlier deletion grace period.
            if doc['state'] == 'deleted': doc['state'] = doc['pre_delete_state']
            if doc['state'] == 'processing':
                doc['state'] = 'failed'
                doc['error'] = {'code': 'PROCESS_INTERRUPTED', 'message': 'Process interrupted', 'retryable': True}
            doc['deleted_at'], doc['pre_delete_state'], doc['latest_edit_id'], doc['last_mutation'] = None, None, None, 'restore'
            destination = repo.blob_path(owner, doc['original_sha256'])
            if destination.exists():
                if sha(destination) != doc['original_sha256']: raise ServiceError('CORRUPT_SNAPSHOT')
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(stage / 'blobs' / destination.name, destination)
                repo.rollbacks.append(lambda p=destination: repo.remove_path(p))
            # Preserve retained append-only audit history, merging snapshot records
            # only when absent. No snapshot can restore an undo entitlement.
            for table in ('history', 'jobs'):
                for entity_id, record in payload[table]:
                    if record['doc_id'] != doc_id: continue
                    if not repo.get(table, owner, entity_id): repo.put(table, owner, entity_id, record)
            for job in repo.rows('jobs', owner, doc_id):
                if job['status'] == 'processing':
                    job['status'], job['failure'] = 'cancelled', 'PROCESS_INTERRUPTED'
                    repo.put('jobs', owner, job['job_id'], job)
            record_history(service, owner, live or saved, doc, 'restore')
            rebuild(service, doc)
            repo.put('documents', owner, doc_id, doc)
            advance_ledger(service, doc, 'active', 'restored')
            restored[doc_id] = doc['version']
        repo.commits.append(repo.collect_orphan_blobs)
        return {'snapshot_name': name, 'owner_id': owner, 'restored_document_versions': restored, 'restored_document_count': len(restored)}
    except ServiceError: raise
    except Exception as exc: raise ServiceError('RESTORE_INTERRUPTED', retryable=True) from exc
    finally:
        if stage.exists(): repo.remove_path(stage)
