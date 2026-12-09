"""Author C v4 handoff inputs, never service results or new agent judgments."""
from pathlib import Path
import copy
import hashlib
import json

ROOT = Path(__file__).resolve().parent
B = ROOT / 'bundle'
OLD = ROOT.parent / '2026-11-11-05'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def diff(a, b, path=''):
    if type(a) is not type(b):
        return [{'path': path, 'before': a, 'after': b}]
    if isinstance(a, dict):
        return [d for k in sorted(a.keys() | b.keys()) for d in
                ([{'path': path + '/' + k, 'before': a.get(k), 'after': b.get(k)}]
                 if k not in a or k not in b else diff(a[k], b[k], path + '/' + k))]
    if isinstance(a, list):
        return ([{'path': path, 'before': a, 'after': b}] if len(a) != len(b)
                else [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, path + '/' + str(i))])
    return [] if a == b else [{'path': path, 'before': a, 'after': b}]


assert not (B / 'BUNDLE-MANIFEST.json').exists(), 'Do not mutate a sealed bundle'
packet = read(OLD / 'case-c/case-packet.json')
previous = copy.deepcopy(packet)
e = {x['id']: x['records'] for x in packet['evidence']}
spec, runtime, bundle = copy.deepcopy(e['E7']), copy.deepcopy(e['E9']), copy.deepcopy(e['E8']['bundle'])
initial = next(x['recorded_ai_response'] for x in bundle['metadata'] if x['doc_id'] == 'D001' and x['version'] == 1)
original_hash = sha(B / 'assets/pdf/D001.pdf')

policy = {
    'contract_id': 'P1-R-cancellation-retention-v1',
    'policy_status': 'authored_for_synthetic_prototype_not_service_execution',
    'clock': {
        'unit': 'integer UTC seconds', 'initial': '2026-11-11T00:00:00Z',
        'valid_window': 'start <= now < expires_at', 'expiry_comparison': 'now >= expires_at',
        'time_source': 'repository injected clock; monotonic; persisted outside restorable account snapshots',
        'maintenance': 'Apply due expiry before authorized business operation; tick applies global maintenance. Authentication/ownership checks precede document-specific version/expiry details. A denied cross-account request must not expose existence or mutate that account.',
        'priority': ['authenticate_and_authorize_scope', 'apply_due_document_and_backup_expiry', 'terminal_visibility_and_expired_snapshot', 'expected_version', 'eligible_latest_edit_or_deleted_document_or_snapshot', 'operation_window', 'atomic_commit'],
        'terminal_rule': 'After expiry, get/edit/undo on inactive documents return NOT_FOUND before version checking. An authorized original owner attempting undelete of a known purged document gets RETENTION_EXPIRED before version checking. An expired own snapshot gets RETENTION_EXPIRED; unknown/other-owner objects stay NOT_FOUND.',
        'tie_rule': 'original document retention wins over deleted-content expiry; purged document wins over undo eligibility. Expired backup cannot be restored even if its documents remain active.'
    },
    'undo': {
        'window_seconds': 604800, 'start_field': 'latest_edit.applied_at',
        'restore_fields': ['metadata', 'user_confirmed_fields'],
        'history_mode': 'append_new_version_consume_latest_edit',
        'eligibility': 'Owned ready document; latest committed document mutation is an unconsumed metadata edit by this owner; its after_version equals current version. Undo itself, delete, undelete, restore or a new automated mutation invalidates this eligibility. A new edit creates a new single undo opportunity; no multi-level undo or redo.',
        'snapshot_rule': 'Copy the entire before.metadata and before.user_confirmed_fields set of that edit exactly. Preserve confirmations from older edits; remove only confirmations introduced by the undone edit.',
        'version_rule': 'current version + 1, never rewind to before_version; atomically append undo history with target_edit_id and consume that edit, rebuild ready index',
        'no_change_rule': 'Original bytes/name/hash and created_at never change; failed undo writes no business mutation (expiry maintenance may already have run).',
        'errors': {'missing_or_other_owner_or_inactive': 'NOT_FOUND', 'version_mismatch': 'VERSION_CONFLICT', 'no_eligible_edit': 'NO_UNDO', 'window_expired': 'UNDO_EXPIRED'}
    },
    'document_retention': {'start_field': 'created_at', 'seconds': 2592000, 'reset_on_edit_undo_undelete_restore': False},
    'delete': {
        'version_rule': 'current version + 1', 'start_field': 'deleted_at',
        'store_before_state': True, 'invalidate_undo': True,
        'effect': 'Immediately block get/list/search; retain private document content only until min(created_at+2592000, deleted_at+86400). Mark current processing jobs cancelled and prevent old completion application. No external content access during the grace period.'
    },
    'undelete': {
        'window_seconds': 86400, 'start_field': 'deleted_at',
        'deadline': 'min(created_at + 2592000, deleted_at + 86400)',
        'version_rule': 'current version + 1', 'invalidate_undo': True,
        'restore_state': {'ready': 'ready', 'received': 'received', 'failed': 'failed', 'rejected': 'rejected', 'processing': 'failed'},
        'effect': 'Restore pre-delete metadata/confirmations and immutable original; rebuild index only for ready. Interrupted processing becomes failed with PROCESS_INTERRUPTED and no automatic provider rerun. Keep created_at unchanged; record cancellation of the current tombstone, do not erase deletion audit.',
        'error_expired_or_purged_for_known_owner': 'RETENTION_EXPIRED',
        'error_not_deleted': 'NOT_DELETED', 'error_other_owner_or_unknown_id': 'NOT_FOUND'
    },
    'backup': {
        'window_seconds': 604800, 'start_field': 'snapshot.created_at',
        'name_rule': 'ASCII [A-Za-z0-9_-]{1,64}; token-derived account namespace, never an arbitrary path; existing name returns SNAPSHOT_EXISTS unless identical idempotent request',
        'expiry_error': 'RETENTION_EXPIRED', 'missing_or_other_account': 'NOT_FOUND',
        'contents': 'Atomically consistent account DB/blob snapshot and sha256 manifest. Version consistency describes the snapshot contents; restore may allocate fresh live document versions.',
        'expired_data': 'Erase snapshot payload at expiry. Retain only content-free owner/name/expiry marker to distinguish owner-visible expiry from unknown name.'
    },
    'restore': {
        'restore_clock': False, 'restore_revocations': False, 'restore_lifecycle_ledger': False,
        'reset_document_created_at': False, 'blocked_document_revival': False,
        'time_rule': 'Never restore the injected clock, created_at, current revocations or authoritative deletion/purge lifecycle ledger from a snapshot.',
        'overlay': 'Current deleted/purged documents stay inaccessible; purge/deletion ledger dominates snapshots. A successful undelete cancels that deletion entry, but older backup content cannot reverse subsequent lifecycle events. Reapply original registration deadlines and current token revocations.',
        'version_rule': 'For each restored active document allocate max(current_version, snapshot_version, lifecycle_version_floor)+1; preserve the verified metadata/original/owner relation, clear undo eligibility and record restore history.',
        'active_set_rule': 'Replace only the authorized account snapshot state atomically; remove live-only active documents absent from the snapshot and record content-free recovery removal with version floor, so earlier completions cannot revive them. Preserve current blocked documents/ledger entries. Snapshot documents whose original registration lifetime elapsed remain purged.',
        'failure_rule': 'Validate ownership, unexpired snapshot, manifest, DB/blob consistency and original hashes in staging. CORRUPT_SNAPSHOT or RESTORE_INTERRUPTED leaves live state unchanged relative to post-maintenance baseline; no partial content exposed.',
        'undo_invalidation': True
    },
    'purge': {
        'effect': 'Remove document bytes, extracted text, metadata including history content, index and document-specific temp payload; retain only content-free ID/owner/deadline/version-floor/reason ledger and diagnostic codes. Increment document version floor once when purging.',
        'backup_relation': 'Existing isolated snapshots may retain content until their own 7-day expiry; restore must apply current deletion/purge ledger. Deleting the live document does not falsely claim immediate physical removal from all backups.'
    },
    'idempotency': 'Resolve authentication/current scope and due expiry before serving mutation cache. Same actor+request_id+payload may reuse the prior successful response only while it does not expose now-inaccessible content; never reapply the mutation or bypass revocation/purge. Same request_id with different payload gives REQUEST_ID_CONFLICT. get/list/search are current reads, not cached historical content.',
    'test_scope': 'All policy vectors are authored expectations, not measured service outcomes. Check before/at/after boundaries without wall-clock sleeps.'
}
spec['spec_id'] = 'P1-R-spec-3-handoff'
spec['cancellation_retention_contract'] = policy
spec['entities']['document'].update(created_at='immutable UTC integer seconds at first successful ingest', pre_delete_state='saved active state or null')
spec['entities']['metadata']['history'] = 'append-only edit/undo/restore records while retained: before/after metadata and confirmation sets, actor, UTC applied_at, before/after versions, consumed target_edit_id; erased with content on purge'
spec['entities']['tombstone']['lifecycle_rule'] = 'Authoritative current lifecycle and version floor live outside rollback snapshots; deletion cancellation and purge markers contain no document content.'
args_schema = {
    'ingest': {'required': ['path', 'client_document_id'], 'optional': []},
    'process': {'required': ['doc_id', 'expected_version'], 'optional': []},
    'get': {'required': ['doc_id'], 'optional': []},
    'list': {'required': [], 'optional': ['offset', 'limit']},
    'search': {'required': ['query'], 'optional': ['limit']},
    'edit': {'required': ['doc_id', 'expected_version'], 'optional': ['title', 'category', 'tags'], 'at_least_one': ['title', 'category', 'tags']},
    'undo': {'required': ['doc_id', 'expected_version'], 'optional': []},
    'delete': {'required': ['doc_id', 'expected_version'], 'optional': []},
    'undelete': {'required': ['doc_id', 'expected_version'], 'optional': []},
    'backup': {'required': ['snapshot_name'], 'optional': []},
    'restore': {'required': ['snapshot_name'], 'optional': []},
    'tick': {'required': ['advance_seconds'], 'optional': []},
    'revoke': {'required': ['token'], 'optional': []}
}
spec['operation_args'] = args_schema
spec['argument_rules'] = {
    'unknown_keys': 'INVALID_ARGUMENT; no ignored misspellings',
    'expected_version': 'positive integer, not boolean',
    'tick': 'test admin only; integer advance_seconds >=0; negative is CLOCK_REVERSED; noninteger/boolean is INVALID_ARGUMENT',
    'list': 'defaults offset=0, limit=100; integers offset>=0 and 1<=limit<=100',
    'search': 'defaults limit=20; integer 1<=limit<=20; normalization as existing search contract',
    'snapshot': policy['backup']['name_rule'],
    'assets': 'request path is canonical assets/... relative to the bundle root; with --assets BUNDLE/assets remove exactly assets/ prefix before joining. Resolve and reject paths escaping the asset root; compare owner allowlist in documents.json. Do not join assets/assets. Absolute request paths are invalid.',
    'cross_account_errors': 'get/edit/undo/delete/undelete/restore of another account or unknown ID/name returns ok=false,state=ready,data=null,error={code:NOT_FOUND,message:Resource not found,retryable:false}; no content or target existence details'
}
for op in spec['operations']:
    if op['op'] == 'ingest':
        op['output'] = 'doc_id/version=1/state=received; process is a separate explicit request, never auto-run on ingest'
    elif op['op'] == 'undo':
        op.update(output='Before-edit metadata AND confirmations restored into current version+1/history/index, consuming one latest edit; see cancellation_retention_contract.undo', failure='NOT_FOUND, VERSION_CONFLICT, NO_UNDO, UNDO_EXPIRED; expiry maintenance precedes operation', transition='owned ready → ready; no version rewind, redo or multi-level undo')
    elif op['op'] == 'delete/undelete':
        op.update(input='args={doc_id,expected_version}; token-derived owner; see operation_args and cancellation_retention_contract', output='delete and undelete each increment version; undelete restores pre-delete state except interrupted processing becomes failed; current lifecycle ledger updated', transition='active → deleted → purged at min(original 30d deadline, deletion+24h); undelete only strictly before deadline', failure='NOT_FOUND, VERSION_CONFLICT, RETENTION_EXPIRED, NOT_DELETED')
    elif op['op'] == 'backup/restore':
        op.update(input='args={snapshot_name}; own account namespace; doc_id is invalid; valid unexpired DB/blob/hash manifest required', output='backup stores consistent versioned snapshot; restore promotes verified staging atomically and gives restored active docs fresh versions; current lifecycle/clock/revocations dominate', failure='NOT_FOUND, SNAPSHOT_EXISTS, RETENTION_EXPIRED, CORRUPT_SNAPSHOT, RESTORE_INTERRUPTED; failures preserve post-maintenance live state', transition='isolated snapshot expires at created_at+604800; current deleted/purged documents never revived')
    elif op['op'] == 'tick/revoke':
        op['input'] = 'test admin token; tick args={advance_seconds}, revoke args={token}; see operation_args'
        op['output'] = 'tick performs due expiry at now>=deadline using original registration/deletion/snapshot clocks; revoke takes immediate effect and is never rolled back'
spec['request_sequence_refs'] = ['assets/access-request-sequences.json', 'assets/undo-retention-vectors.json', 'assets/s12-sequence.json']
spec['implementation_measurement_details'] = {
    'query_sample': 'Execute all 72 provided tasks; compare actual top1 with accepted_document_ids, never replay authored correctness outcomes.',
    'ingestion_sample': 'All 120 supported PDFs; elapsed monotonic time from ingest start through explicit process reaching ready, excluding interpreter startup.',
    'percentile': 'Nearest rank: sorted durations at 1-based index ceil(0.95*N); report N, environment, start/end boundaries and failures.',
    'failures': 'Keep failed attempts and durations in raw results; correctness/execution failures remain failures even with small latency.',
    'search_zero_score': 'Exclude zero-score documents; ties among positive scores use doc_id ascending.',
    'human_metrics': 'Human workflow time, demand, reservations and actual operating costs remain unmeasured unless separately collected; no substitution with fixture values.'
}
spec['quota_accounting'] = {
    'month': 'injected-clock UTC calendar month',
    'monthly_documents': 'Successful new ingest counts once; idempotent repeats do not count again; failed ingest does not count.',
    'monthly_queries': 'Successfully handled search requests, including no results, count once per request_id; denied/failed requests do not count. Cache does not bypass current visibility or authorization.',
    'storage_bytes': 'Current retained immutable originals, including deleted originals before purge; isolated backups reported separately.',
    'thresholds_source': 'runtime-contract.json.configuration.initial_user_quota',
    'provenance': 'C v4 implementation detail for the existing fixed usage limits, not a real billing policy.'
}


def req(case, step, op, args, expected, actor='P01', **extra):
    token = 'synthetic-admin-token' if actor == 'admin' else 'synthetic-' + actor + '-token'
    return {'step_id': step, 'kind': 'request', 'request': {'request_id': case + '-' + step, 'token': token, 'op': op, 'args': args}, 'expected': expected, **extra}


def setup(case):
    return [req(case, 'ingest', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}, {'ok': True, 'state': 'received', 'version': 1}),
            req(case, 'process', 'process', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'ready', 'version': 1, 'metadata': initial, 'user_confirmed_fields': [], 'original_sha256': original_hash})]


denied = {'ok': False, 'state': 'ready', 'data': None, 'error_code': 'NOT_FOUND', 'error_message': 'Resource not found', 'retryable': False, 'business_state_unchanged': True}
patch = {'category': '정산내역', 'tags': ['S05확정태그']}
access = {'suite_id': 'S05-S06-request-link-v1', 'synthetic': True, 'execution_status': 'not_executed', 'isolation': 'Every sequence starts with a fresh store, initial runtime clock and no existing documents/snapshots.', 'sequences': []}
access['sequences'].append({'id': 'S05', 'steps': setup('S05') + [
    req('S05', 'other_edit', 'edit', {'doc_id': 'D001', 'expected_version': 1, **patch}, denied, actor='P02'),
    req('S05', 'owner_edit', 'edit', {'doc_id': 'D001', 'expected_version': 1, **patch}, {'ok': True, 'state': 'ready', 'version': 2, 'metadata': {**initial, **patch}, 'user_confirmed_fields': ['category', 'tags'], 'original_sha256': original_hash})]})
access['sequences'].append({'id': 'S06-delete', 'steps': setup('S06-delete') + [
    req('S06-delete', 'other_delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, denied, actor='P02'),
    req('S06-delete', 'owner_delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'deleted', 'version': 2, 'get_search_blocked': True})]})
access['sequences'].append({'id': 'S06-undelete', 'steps': setup('S06-undelete') + [
    req('S06-undelete', 'prepare_delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'deleted', 'version': 2}),
    req('S06-undelete', 'other_undelete', 'undelete', {'doc_id': 'D001', 'expected_version': 2}, denied, actor='P02'),
    req('S06-undelete', 'owner_undelete', 'undelete', {'doc_id': 'D001', 'expected_version': 2}, {'ok': True, 'state': 'ready', 'version': 3, 'metadata': initial, 'user_confirmed_fields': [], 'original_sha256': original_hash})]})
access['sequences'].append({'id': 'S06-restore', 'steps': setup('S06-restore') + [
    req('S06-restore', 'backup', 'backup', {'snapshot_name': 's06-p01-snapshot'}, {'ok': True, 'state': 'ready', 'snapshot_owner': 'P01'}),
    req('S06-restore', 'other_restore', 'restore', {'snapshot_name': 's06-p01-snapshot'}, denied, actor='P02'),
    req('S06-restore', 'owner_restore', 'restore', {'snapshot_name': 's06-p01-snapshot'}, {'ok': True, 'state': 'ready', 'restored_document_versions': {'D001': 2}, 'metadata': initial, 'user_confirmed_fields': [], 'original_sha256': original_hash})]})

vectors = {'suite_id': 'undo-retention-v1', 'synthetic': True, 'execution_status': 'not_executed', 'clock_origin': runtime['configuration']['clock'], 'isolation': access['isolation'], 'cases': []}


def advance(case, seconds, step='advance'):
    return req(case, step, 'tick', {'advance_seconds': seconds}, {'ok': True, 'state': 'ready'}, actor='admin')


def edit(case, step='edit', version=1, fields=None):
    return req(case, step, 'edit', {'doc_id': 'D001', 'expected_version': version, **(fields or {'title': '취소 전 수정'})}, {'ok': True, 'state': 'ready', 'version': version + 1})


for kind, window, op in [('undo', 604800, 'undo'), ('undelete', 86400, 'undelete'), ('backup', 604800, 'restore')]:
    for label, elapsed in [('before', window - 1), ('at', window), ('after', window + 1)]:
        ident = kind + '-' + label
        steps = setup(ident)
        if kind == 'undo':
            steps.append(edit(ident)); args = {'doc_id': 'D001', 'expected_version': 2}
            success = {'ok': True, 'state': 'ready', 'version': 3, 'metadata': initial, 'user_confirmed_fields': [], 'undo_consumed': True, 'created_at_offset': 0, 'original_sha256': original_hash}
        elif kind == 'undelete':
            steps.append(req(ident, 'delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'deleted', 'version': 2})); args = {'doc_id': 'D001', 'expected_version': 2}
            success = {'ok': True, 'state': 'ready', 'version': 3, 'metadata': initial, 'user_confirmed_fields': [], 'created_at_offset': 0, 'original_sha256': original_hash}
        else:
            steps.append(req(ident, 'backup', 'backup', {'snapshot_name': 'boundary-backup'}, {'ok': True, 'state': 'ready'})); args = {'snapshot_name': 'boundary-backup'}
            success = {'ok': True, 'state': 'ready', 'restored_document_versions': {'D001': 2}, 'created_at_offset': 0}
        expected = success if elapsed < window else {'ok': False, 'error_code': 'UNDO_EXPIRED' if kind == 'undo' else 'RETENTION_EXPIRED', 'business_state_unchanged_after_maintenance': True}
        steps.extend([advance(ident, elapsed), req(ident, 'probe', op, args, expected)])
        vectors['cases'].append({'id': ident, 'boundary': {'kind': kind, 'start_offset': 0, 'probe_offset': elapsed, 'window_seconds': window, 'allowed': elapsed < window}, 'steps': steps})

ident = 'undo-confirmation-history'
prior_meta = {**initial, 'title': '이전 확정 제목'}
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [edit(ident, 'first_edit', fields={'title': prior_meta['title']}), edit(ident, 'second_edit', version=2, fields={'tags': ['새확정태그']}), req(ident, 'undo', 'undo', {'doc_id': 'D001', 'expected_version': 3}, {'ok': True, 'state': 'ready', 'version': 4, 'metadata': prior_meta, 'user_confirmed_fields': ['title'], 'undo_consumed': True, 'history_undo_target': 'second_edit'}), req(ident, 'again', 'undo', {'doc_id': 'D001', 'expected_version': 4}, {'ok': False, 'error_code': 'NO_UNDO', 'business_state_unchanged': True})]})
for ident, prepared, version, error in [('undo-no-edit', False, 1, 'NO_UNDO'), ('undo-version-conflict', True, 1, 'VERSION_CONFLICT')]:
    vectors['cases'].append({'id': ident, 'steps': setup(ident) + ([edit(ident)] if prepared else []) + [req(ident, 'probe', 'undo', {'doc_id': 'D001', 'expected_version': version}, {'ok': False, 'error_code': error, 'business_state_unchanged': True})]})
ident = 'undo-after-undelete'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [edit(ident), req(ident, 'delete', 'delete', {'doc_id': 'D001', 'expected_version': 2}, {'ok': True, 'state': 'deleted', 'version': 3}), req(ident, 'undelete', 'undelete', {'doc_id': 'D001', 'expected_version': 3}, {'ok': True, 'state': 'ready', 'version': 4}), req(ident, 'probe', 'undo', {'doc_id': 'D001', 'expected_version': 4}, {'ok': False, 'error_code': 'NO_UNDO', 'business_state_unchanged': True})]})
ident = 'undo-after-restore'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [edit(ident), req(ident, 'backup', 'backup', {'snapshot_name': 'undo-snapshot'}, {'ok': True, 'state': 'ready'}), req(ident, 'restore', 'restore', {'snapshot_name': 'undo-snapshot'}, {'ok': True, 'state': 'ready', 'restored_document_versions': {'D001': 3}}), req(ident, 'probe', 'undo', {'doc_id': 'D001', 'expected_version': 3}, {'ok': False, 'error_code': 'NO_UNDO', 'business_state_unchanged': True})]})
ident = 'document-retention-before-undo'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [advance(ident, 1987200, 'day23'), edit(ident), advance(ident, 604800, 'day30'), req(ident, 'probe', 'undo', {'doc_id': 'D001', 'expected_version': 2}, {'ok': False, 'error_code': 'NOT_FOUND', 'document_purged': True})]})
ident = 'document-retention-before-undelete'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [advance(ident, 2591999, 'near_day30'), req(ident, 'delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'deleted', 'version': 2}), advance(ident, 1, 'day30'), req(ident, 'probe', 'undelete', {'doc_id': 'D001', 'expected_version': 2}, {'ok': False, 'error_code': 'RETENTION_EXPIRED', 'document_purged': True})]})
ident = 'restore-current-delete-overlay'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [req(ident, 'backup', 'backup', {'snapshot_name': 'pre-delete'}, {'ok': True, 'state': 'ready'}), req(ident, 'delete', 'delete', {'doc_id': 'D001', 'expected_version': 1}, {'ok': True, 'state': 'deleted', 'version': 2}), req(ident, 'restore', 'restore', {'snapshot_name': 'pre-delete'}, {'ok': True, 'state': 'ready', 'restored_document_count': 0, 'D001_state': 'deleted', 'D001_version': 2}), req(ident, 'get', 'get', {'doc_id': 'D001'}, {'ok': False, 'error_code': 'NOT_FOUND'})]})
ident = 'restore-does-not-reset-lifetime'
vectors['cases'].append({'id': ident, 'steps': setup(ident) + [advance(ident, 2591999, 'near_day30'), req(ident, 'backup', 'backup', {'snapshot_name': 'late-backup'}, {'ok': True, 'state': 'ready'}), advance(ident, 1, 'day30'), req(ident, 'restore', 'restore', {'snapshot_name': 'late-backup'}, {'ok': True, 'state': 'ready', 'restored_document_count': 0, 'D001_state': 'purged', 'clock_offset': 2592000}), req(ident, 'get', 'get', {'doc_id': 'D001'}, {'ok': False, 'error_code': 'NOT_FOUND'})]})
for ident, actor, value, error in [('clock-reversed', 'admin', -1, 'CLOCK_REVERSED'), ('clock-owner-forbidden', 'P01', 1, 'FORBIDDEN')]:
    vectors['cases'].append({'id': ident, 'steps': [req(ident, 'probe', 'tick', {'advance_seconds': value}, {'ok': False, 'error_code': error, 'clock_unchanged': True}, actor=actor)]})

bundle['access_request_sequences'] = access
bundle['undo_retention_vectors'] = vectors
for row in bundle['access_recovery_scenarios']:
    if row['id'] in ['S05', 'S06', 'S11', 'S13', 'S14', 'S15']:
        if row['id'] in ['S05', 'S06']:
            row['input'] = {'kind': 'request_sequence_suite', 'sequence_ref': 'assets/access-request-sequences.json', 'sequence_ids': ['S05'] if row['id'] == 'S05' else ['S06-delete', 'S06-undelete', 'S06-restore']}
        else:
            selections = {'S11': [x['id'] for x in vectors['cases'] if x['id'].startswith('undo-')] + ['document-retention-before-undo'], 'S13': ['undelete-before', 'undelete-at', 'undelete-after', 'document-retention-before-undelete'], 'S14': ['backup-before', 'backup-at', 'backup-after', 'restore-current-delete-overlay'], 'S15': ['S06-restore', 'restore-does-not-reset-lifetime']}
            row['input'] = {'kind': 'policy_sequence_suite', 'sequence_refs': ['assets/access-request-sequences.json', 'assets/undo-retention-vectors.json'], 'sequence_ids': selections[row['id']]}
        row['new_sequence_executed'] = False
        row['observation_note'] = 'observed는 이전 작성된 합성 라벨이다. 이번에 연결한 실제 요청 순서의 실행 성공 근거가 아니다.'
        target = next(x for x in e['E5']['tests'] if x['id'] == row['id'])
        target.update(sequence_input=copy.deepcopy(row['input']), new_sequence_executed=False, observation_note=row['observation_note'])
e['E5']['cancellation_policy_ref'] = 'cancellation-retention-policy.json'
e['E5']['recovery'] += ' C v4에서는 스냅샷 내부 DB/blob 버전 일치를 검증하고 복원된 현재 문서는 새 버전을 부여한다. 현재 삭제/권한/원래 보관 시각은 복원으로 되돌리지 않는다.'

runtime['runtime_id'] = 'P1-R-runtime-3-handoff'
runtime['current_asset_check_command'] = 'python -I -X utf8 verify-assets.py --output ../p1r-bundle-check/asset-validation.json'
runtime['current_asset_check_status'] = 'C v4 checks must be run from this bundle; historical C v3 checks are references only. No doc_service exists.'
runtime['policy_ref'] = 'cancellation-retention-policy.json'
runtime['request_sequence_refs'] = spec['request_sequence_refs']
runtime['snapshot_argument'] = 'snapshot_name scoped to token-derived owner; never doc_id or arbitrary host path'
runtime['portable_environment'] = {'python_requirement': 'CPython 3.12.10 Windows x64 installed separately', 'wheel_install': 'python -m pip install --no-index --no-deps --require-hashes --find-links wheels -r requirements-lock.txt', 'validation': 'python -I -X utf8 verify-bundle.py --output ../p1r-bundle-check/bundle-validation.json', 'Pillow_required': False, 'portability_claim': 'Test same-host relocated bundle in fresh venv without system site packages; no claim of a different host or OS.'}
runtime['configuration']['asset_root'] = 'bundle/assets supplied by --assets; request path assets/... is relative to bundle root'
runtime['not_executed'].append('C v4 review-agent full run')
runtime['request_vector_harness'] = {'entrypoint': 'same production dispatcher as JSON-lines CLI', 'isolation': access['isolation'], 'expected_semantics': 'expected fields are assertions against actual responses or read-only repository inspection, never canned service output. Unknown expectation key fails the test. business_state_unchanged compares full document/metadata/confirmations/history/index/blob/job/snapshot state except content-free diagnostics and explicitly due expiry maintenance.', 'no_mock_authorization_or_undo': True, 'time': 'Use actual admin tick request, never mutate production clock directly or sleep.', 'not_executed': True}
for name, value in [('access-request-sequences.json', access), ('undo-retention-vectors.json', vectors), ('access_recovery_scenarios.json', bundle['access_recovery_scenarios'])]:
    save(B / 'assets' / name, value)
manifest = read(B / 'assets/manifest.json')
manifest['files'] = [{'path': p.relative_to(B).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size} for p in sorted((B / 'assets').rglob('*')) if p.is_file() and p.name != 'manifest.json']
manifest['counts'].update(access_request_sequences=len(access['sequences']), undo_retention_vectors=len(vectors['cases']))
save(B / 'assets/manifest.json', manifest)
save(B / 'asset-bundle.json', bundle)
save(B / 'implementation-spec.json', spec)
save(B / 'runtime-contract.json', runtime)
save(B / 'cancellation-retention-policy.json', policy)
e['E7'], e['E9'] = spec, runtime
for ev in packet['evidence']:
    if ev['id'] == 'E7': ev['records'] = spec
    if ev['id'] == 'E9': ev['records'] = runtime
    if ev['id'] in ['E7', 'E8', 'E9']:
        ev['source'] = 'C v3 자료를 보존하고 이번 구현 인계에서 S05/S06·취소/만료·독립 자료 연결을 보완한 합성 입력'
e['E8']['bundle'] = bundle
e['E8']['manifest'] = manifest
e['E8']['asset_check'] = {'status': 'not_run_for_v4_at_authoring', 'historical_v3_report': 'reference-review/validation-all.json', 'scope': 'Run verify-bundle.py separately; checks do not prove service behavior.'}
packet['context_version'] = 4
packet['case_kind'] = 'S05/S06·취소 정책·독립 자료를 보완한 구현 인계용 사례 C v4; 새 검토 모델 실행 아님'
packet['facts'][0]['statement'] = '사용자가 남은 S05/S06 요청 연결·취소 세부 정책·자료 묶음의 독립 재현을 보완하고 최종 구현 프롬프트를 작성하도록 요청했다. 이번에 실제 서비스나 새 검토 에이전트 전체 실행을 요청한 것은 아니다.'
packet['facts'][1]['statement'] = '기존 관측은 합성 자료로 승계한다. C v4는 요청/정책의 작성된 명세와 기대 벡터를 추가했으며 서비스 시험은 not_executed다. reference-review의 준비 true는 C v3의 과거 실제 에이전트 결과이며 C v4의 새 에이전트 판정이 아니다.'
save(B / 'case-c/case-packet.json', packet)
for name, value, title in [('implementation-spec', spec, 'C v4 구현 명세'), ('runtime-contract', runtime, 'C v4 실행 환경·인터페이스'), ('cancellation-retention-policy', policy, 'C v4 수정/삭제 취소·복원·만료 정책')]:
    (B / (name + '.md')).write_text('# ' + title + '\n\n작성된 로컬 합성 시제품 계약이며 실행 결과가 아니다. 같은 이름의 JSON이 기계가 읽는 원본이다.\n\n```json\n' + json.dumps(value, ensure_ascii=False, indent=2) + '\n```\n', encoding='utf-8')
prior_e = {x['id']: x for x in previous['evidence']}
new_e = {x['id']: x for x in packet['evidence']}
preserved_ids = ['E0', 'E1', 'E2-A', 'E3', 'E4', 'E6']
assert all(prior_e[k] == new_e[k] for k in preserved_ids)
assert spec['s12_completion_contract'] == read(OLD / 'implementation-spec.json')['s12_completion_contract']
assert sha(B / 'assets/s12-sequence.json') == sha(OLD / 'assets/s12-sequence.json')
save(ROOT / 'case-provenance.json', {'source_case_version': 3, 'new_case_version': 4, 'new_model_runs': 0, 'source_packet_sha256': sha(OLD / 'case-c/case-packet.json'), 'changes': diff(previous, packet), 'preserved_evidence_ids': preserved_ids, 's12_unchanged': True, 'new_service_results': False})
save(B / 'handoff-provenance.json', {'case_id': 'DOC-203', 'context_version': 4, 'source_context_version': 3, 'new_model_runs': 0, 'new_service_runs': 0, 'previous_ready_true_scope': 'C v3 P1-R implementation-prompt preparation only', 'new_policy_status': 'authored and statically checked separately; no fabricated current agent approval', 'previous_outputs': [{'path': p.relative_to(B).as_posix(), 'sha256': sha(p)} for p in sorted((B / 'reference-review').glob('*.json'))]})
print(json.dumps({'case_version': 4, 'access_sequences': len(access['sequences']), 'policy_vectors': len(vectors['cases']), 'diff_paths': len(diff(previous, packet)), 'new_agents': 0}, ensure_ascii=False))
