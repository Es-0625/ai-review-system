from .errors import ServiceError


def authenticate(service, token):
    if not isinstance(token, str) or service.repo.connection.execute('SELECT 1 FROM revocations WHERE token=?', (token,)).fetchone():
        raise ServiceError('UNAUTHENTICATED')
    if token == service.admin_token: return 'admin'
    owner = service.tokens.get(token)
    if not owner: raise ServiceError('UNAUTHENTICATED')
    return owner


def authorize_scope(service, owner, op, args):
    if op in ('tick', 'revoke'):
        if owner != 'admin': raise ServiceError('FORBIDDEN')
        return
    if owner == 'admin': raise ServiceError('FORBIDDEN')
    if op in ('get', 'process', 'edit', 'undo', 'delete', 'undelete'):
        doc_id = args['doc_id']
        if not service.repo.get_document(owner, doc_id) and not service.repo.get('lifecycle', owner, doc_id):
            raise ServiceError('NOT_FOUND')
    if op == 'restore' and not service.repo.get('snapshots', owner, args['snapshot_name']):
        raise ServiceError('NOT_FOUND')
