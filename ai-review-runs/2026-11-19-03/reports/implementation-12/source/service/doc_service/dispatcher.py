"""Single dispatcher used by the JSON-lines CLI and all test requests."""
import copy
import hashlib
import json
from pathlib import Path
import re
from . import auth, ingest, jobs, lifecycle, recovery, search
from .errors import EnvelopeError, ServiceError, success
from .provider import RecordedProvider
from .repository import Repository, encode

OPERATIONS = {
    'ingest': ({'path', 'client_document_id'}, set()), 'process': ({'doc_id', 'expected_version'}, set()),
    'get': ({'doc_id'}, set()), 'list': (set(), {'offset', 'limit'}), 'search': ({'query'}, {'limit'}),
    'edit': ({'doc_id', 'expected_version'}, {'title', 'category', 'tags'}),
    'undo': ({'doc_id', 'expected_version'}, set()), 'delete': ({'doc_id', 'expected_version'}, set()),
    'undelete': ({'doc_id', 'expected_version'}, set()), 'backup': ({'snapshot_name'}, set()),
    'restore': ({'snapshot_name'}, set()), 'tick': ({'advance_seconds'}, set()), 'revoke': ({'token'}, set())}
READS = {'get', 'list', 'search'}


def validate_envelope(request):
    if not isinstance(request, dict) or set(request) != {'request_id', 'token', 'op', 'args'}:
        raise EnvelopeError('Malformed request envelope')
    if not isinstance(request['request_id'], str) or not request['request_id'].strip() or not isinstance(request['op'], str) or not isinstance(request['args'], dict):
        raise EnvelopeError('Malformed request envelope')
    try:
        # JSON escapes can decode to lone surrogates even when the incoming bytes
        # are valid UTF-8. Validate all nested values and keys before any mutation
        # or response can reach SQLite or strict UTF-8 stdout.
        encode(request).encode('utf-8', errors='strict')
    except (UnicodeError, TypeError, ValueError, RecursionError) as exc:
        raise EnvelopeError('Malformed request envelope') from exc


def validate_args(op, args):
    if op not in OPERATIONS: raise ServiceError('INVALID_ARGUMENT')
    required, optional = OPERATIONS[op]
    if not required <= args.keys() or set(args) - required - optional: raise ServiceError('INVALID_ARGUMENT')
    for field in ('doc_id', 'client_document_id'):
        if field in args and (not isinstance(args[field], str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', args[field])):
            raise ServiceError('INVALID_ARGUMENT')
    if 'expected_version' in args and (type(args['expected_version']) is not int or args['expected_version'] < 1): raise ServiceError('INVALID_ARGUMENT')
    if 'snapshot_name' in args and (not isinstance(args['snapshot_name'], str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', args['snapshot_name'])): raise ServiceError('INVALID_ARGUMENT')
    if op == 'ingest' and not isinstance(args['path'], str): raise ServiceError('INVALID_PATH')
    if op == 'edit' and not any(f in args for f in ('title', 'category', 'tags')): raise ServiceError('INVALID_ARGUMENT')
    if op in ('list', 'search'):
        maximum = 100 if op == 'list' else 20
        limit = args.get('limit', maximum)
        if type(limit) is not int or not 1 <= limit <= maximum: raise ServiceError('INVALID_ARGUMENT')
    if op == 'list' and (type(args.get('offset', 0)) is not int or args.get('offset', 0) < 0): raise ServiceError('INVALID_ARGUMENT')
    if op == 'search' and not isinstance(args['query'], str): raise ServiceError('INVALID_ARGUMENT')
    if op == 'tick':
        if type(args['advance_seconds']) is not int: raise ServiceError('INVALID_ARGUMENT')
        if args['advance_seconds'] < 0: raise ServiceError('CLOCK_REVERSED')
    if op == 'revoke' and not isinstance(args['token'], str): raise ServiceError('INVALID_ARGUMENT')


class Service:
    def __init__(self, assets, state_dir, clock='2026-11-11T00:00:00Z', provider='recorded', *, search_mode='metadata'):
        if search_mode not in ('body', 'metadata', 'improved'):
            raise ValueError('Invalid search mode')
        self.search_mode = search_mode
        self.assets = Path(assets).resolve()
        state_dir = Path(state_dir).resolve()
        if provider != 'recorded' or not self.assets.is_dir() or state_dir.is_relative_to(self.assets.parent) or self.assets.is_relative_to(state_dir):
            raise ValueError('Invalid startup configuration')
        runtime = json.loads((self.assets.parent / 'runtime-contract.json').read_text(encoding='utf-8-sig'))
        self.tokens, self.admin_token = runtime['token_map'], runtime['test_admin_token']
        self.quotas = dict(runtime['configuration']['initial_user_quota'])
        documents = json.loads((self.assets / 'documents.json').read_text(encoding='utf-8-sig'))
        self.allowlist = {d['path']: d for d in documents}
        self.fixture_ids = {d['doc_id']: d for d in documents}
        for unsupported in json.loads((self.assets / 'unsupported_inputs.json').read_text(encoding='utf-8-sig')):
            self.allowlist[unsupported['path']] = dict(unsupported, owner='P01')
        self.provider = RecordedProvider(self.assets)
        self.hooks = {}
        self.repo = Repository(state_dir, clock)
        try:
            with self.repo.transaction():
                saved_mode = self.repo.connection.execute("SELECT value FROM settings WHERE key='search_mode'").fetchone()
                if saved_mode and saved_mode['value'] != search_mode:
                    raise ValueError('Search mode is pinned to this state directory; use a new directory')
                if not saved_mode:
                    # A legacy populated state used the original metadata index.
                    if search_mode != 'metadata' and self.repo.rows('documents'):
                        raise ValueError('Legacy state uses metadata search; use a new directory')
                    self.repo.connection.execute('INSERT INTO settings VALUES (?,?)', ('search_mode', search_mode))
        except BaseException:
            self.repo.close()
            raise

    def close(self):
        self.repo.close()

    def inspect(self, owner_id=None, doc_id=None):
        return self.repo.inspect(owner_id, doc_id)

    def hook(self, name, context):
        callback = self.hooks.get(name)
        if callback: callback(self, context)

    @staticmethod
    def public_document(doc):
        return {key: copy.deepcopy(value) for key, value in doc.items() if key not in ('text', 'latest_edit_id', 'last_mutation')}

    @staticmethod
    def content_free_receipt(response):
        allowed = {'doc_id', 'version', 'owner_id', 'job_id', 'completion_outcome', 'snapshot_name', 'snapshot_owner',
                   'restored_document_versions', 'restored_document_count', 'document_count', 'created_at', 'expires_at', 'now', 'revoked'}
        receipt = {key: copy.deepcopy(value) for key, value in response.items() if key != 'data'}
        receipt['data'] = {key: copy.deepcopy(value) for key, value in response['data'].items() if key in allowed}
        return receipt

    def dispatch(self, request):
        validate_envelope(request)
        request_id, op, args, token = (request[k] for k in ('request_id', 'op', 'args', 'token'))
        with self.repo.lock:
            try:
                owner = auth.authenticate(self, token)
                # Administrative scope precedes clock-specific details.
                if op in ('tick', 'revoke') and owner != 'admin': raise ServiceError('FORBIDDEN')
                validate_args(op, args)
                auth.authorize_scope(self, owner, op, args)
                if op == 'ingest': ingest.resolve_asset(self, owner, args['path'])
                with self.repo.transaction():
                    lifecycle.maintain(self, None if owner == 'admin' else owner)
                fingerprint = hashlib.sha256(encode({'op': op, 'args': args}).encode('utf-8')).hexdigest()
                previous = self.repo.connection.execute('SELECT * FROM requests WHERE owner_id=? AND request_id=?', (owner, request_id)).fetchone()
                if previous and previous['payload_hash'] != fingerprint: raise ServiceError('REQUEST_ID_CONFLICT')
                # A cache hit can never bypass current terminal visibility.
                safe_delete_replay = op == 'delete' and previous and previous['succeeded'] and self.repo.get_document(owner, args['doc_id'])
                if op in ('get', 'process', 'edit', 'undo', 'delete') and not safe_delete_replay:
                    lifecycle.active_document(self, owner, args['doc_id'])
                if op == 'undelete' and not self.repo.get_document(owner, args['doc_id']): raise ServiceError('RETENTION_EXPIRED')
                if op in ('backup', 'restore'):
                    marker = self.repo.get('snapshots', owner, args['snapshot_name'])
                    if marker and marker['state'] == 'expired': raise ServiceError('RETENTION_EXPIRED')
                if previous and previous['succeeded'] and op not in READS:
                    refs = json.loads(previous['refs'])
                    visible = all((doc := self.repo.get_document(owner, d)) is not None and doc['state'] != 'deleted' for d in refs)
                    if visible or op == 'delete':
                        cached = previous['response'] or previous['receipt']
                        if cached: return json.loads(cached)
                        raise ServiceError('REQUEST_ALREADY_APPLIED')
                    raise ServiceError('NOT_FOUND')
                if not previous:
                    with self.repo.transaction():
                        self.repo.connection.execute('INSERT INTO requests(owner_id,request_id,payload_hash,operation,snapshot_name) VALUES (?,?,?,?,?)', (owner, request_id, fingerprint, op, args.get('snapshot_name')))
                with self.repo.transaction():
                    response = self._operate(owner, token, op, args, request_id)
                    if response['ok'] and op not in READS:
                        refs = []
                        if isinstance(response['data'], dict):
                            if 'doc_id' in response['data']: refs.append(response['data']['doc_id'])
                            refs.extend(response['data'].get('restored_document_versions', {}).keys())
                        receipt = self.content_free_receipt(response)
                        self.repo.connection.execute('UPDATE requests SET response=?,refs=?,succeeded=1,receipt=? WHERE owner_id=? AND request_id=?', (encode(response), encode(refs), encode(receipt), owner, request_id))
                    return response
            except ServiceError as exc:
                return exc.response(request_id)
            except Exception:
                # Never emit source paths, tokens, provider output or document text.
                code = 'RESTORE_INTERRUPTED' if op == 'restore' else 'INTERNAL_ERROR'
                return ServiceError(code, retryable=True).response(request_id)

    def _operate(self, owner, token, op, args, request_id):
        if op == 'ingest':
            doc = ingest.ingest(self, owner, args)
            return success(request_id, self.public_document(doc), doc['state'])
        if op == 'process':
            doc, job_id, outcome, error = jobs.process(self, owner, token, args)
            if error: return error.response(request_id)
            data = self.public_document(doc)
            data.update(job_id=job_id, completion_outcome=outcome)
            return success(request_id, data, doc['state'])
        if op == 'get':
            doc = lifecycle.active_document(self, owner, args['doc_id'])
            return success(request_id, self.public_document(doc), doc['state'])
        if op == 'list':
            documents = sorted((d for d in self.repo.rows('documents', owner) if d['state'] != 'deleted'), key=lambda d: d['doc_id'])
            offset = args.get('offset', 0)
            return success(request_id, {'documents': [self.public_document(d) for d in documents[offset:offset + args.get('limit', 100)]], 'total': len(documents), 'usage': self.repo.usage(owner)})
        if op == 'search': return success(request_id, search.search(self, owner, args, request_id))
        if op in ('edit', 'undo', 'delete', 'undelete'):
            doc = getattr(lifecycle, op)(self, owner, args)
            data = {'doc_id': doc['doc_id'], 'version': doc['version']} if op == 'delete' else self.public_document(doc)
            return success(request_id, data, doc['state'])
        if op == 'backup': return success(request_id, recovery.backup(self, owner, args['snapshot_name']))
        if op == 'restore': return success(request_id, recovery.restore(self, owner, args['snapshot_name']))
        if op == 'tick':
            new_time = self.repo.now() + args['advance_seconds']
            # Ensure representable UTC calendar time before updating the clock.
            from datetime import datetime, timezone
            try: datetime.fromtimestamp(new_time, timezone.utc)
            except (ValueError, OverflowError, OSError): raise ServiceError('INVALID_ARGUMENT')
            self.repo.connection.execute("UPDATE settings SET value=? WHERE key='clock'", (str(new_time),))
            lifecycle.maintain(self)
            return success(request_id, {'now': new_time})
        if op == 'revoke':
            if args['token'] not in self.tokens and args['token'] != self.admin_token: raise ServiceError('INVALID_ARGUMENT')
            self.repo.connection.execute('INSERT OR IGNORE INTO revocations VALUES (?,?)', (args['token'], self.repo.now()))
            return success(request_id, {'revoked': True})
        raise ServiceError('INVALID_ARGUMENT')
