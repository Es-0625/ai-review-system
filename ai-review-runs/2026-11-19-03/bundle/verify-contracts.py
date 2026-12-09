"""Static handoff contract checks. Does not implement or execute doc_service."""
from pathlib import Path
import argparse
import json
import re

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def validate(root=ROOT):
    root = Path(root).resolve()
    checks, detail = {}, {}
    def check(name, value):
        checks[name] = bool(value)
    try:
        packet = read(root / 'case-c/case-packet.json')
        evidence = {x['id']: x['records'] for x in packet['evidence']}
        spec = read(root / 'implementation-spec.json')
        runtime = read(root / 'runtime-contract.json')
        policy = read(root / 'cancellation-retention-policy.json')
        bundle = read(root / 'asset-bundle.json')
        access = read(root / 'assets/access-request-sequences.json')
        vectors = read(root / 'assets/undo-retention-vectors.json')
        provenance = read(root / 'handoff-provenance.json')
        check('current_case_v4_historical_review_v3', packet['case_id'] == 'DOC-203' and packet['context_version'] == 4 and provenance['source_context_version'] == 3 and provenance['new_model_runs'] == provenance['new_service_runs'] == 0)
        check('materialized_spec_runtime_policy_match', evidence['E7'] == spec and evidence['E9'] == runtime and spec['cancellation_retention_contract'] == policy)
        check('materialized_bundle_sequences_match', evidence['E8']['bundle'] == bundle and bundle['access_request_sequences'] == access and bundle['undo_retention_vectors'] == vectors and read(root / 'assets/access_recovery_scenarios.json') == bundle['access_recovery_scenarios'])
        check('asset_manifest_embedded_matches', evidence['E8']['manifest'] == read(root / 'assets/manifest.json'))
        check('authored_sequences_not_claimed_executed', all(x['synthetic'] is True and x['execution_status'] == 'not_executed' for x in [access, vectors]) and policy['policy_status'] == 'authored_for_synthetic_prototype_not_service_execution')
        references = spec['request_sequence_refs'] + runtime['request_sequence_refs'] + [runtime['policy_ref']]
        check('sequence_paths_stay_in_bundle', all(not Path(x).is_absolute() and (root / x).resolve().is_relative_to(root) and (root / x).is_file() for x in references))
        check('runtime_and_spec_sequence_refs_match', spec['request_sequence_refs'] == runtime['request_sequence_refs'] and runtime['policy_ref'] == 'cancellation-retention-policy.json')
        ops = spec['request_schema']['op'].split('|')
        schema = spec['operation_args']
        check('public_operations_and_argument_catalog', ops == ['ingest', 'get', 'list', 'process', 'search', 'edit', 'undo', 'delete', 'undelete', 'backup', 'restore', 'tick', 'revoke'] and set(schema) == set(ops))
        sequences = access['sequences'] + vectors['cases']
        by_id = {x['id']: x for x in sequences}
        check('sequence_ids_unique', len(by_id) == len(sequences) == 24)
        requests = [x['request'] for seq in sequences for x in seq['steps']]
        check('request_envelopes_and_actors', all(set(x) == {'request_id', 'token', 'op', 'args'} and isinstance(x['request_id'], str) and x['request_id'] and x['token'] in {**runtime['token_map'], runtime['test_admin_token']: 'admin'} and x['op'] in schema and isinstance(x['args'], dict) for x in requests))
        malformed = []
        for request in requests:
            operation, args = request['op'], request['args']
            rule = schema[operation]
            okay = set(rule['required']) <= set(args) <= set(rule['required'] + rule['optional'])
            if 'at_least_one' in rule:
                okay = okay and bool(set(args) & set(rule['at_least_one']))
            if 'expected_version' in args:
                okay = okay and type(args['expected_version']) is int and args['expected_version'] > 0
            if 'snapshot_name' in args:
                okay = okay and isinstance(args['snapshot_name'], str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', args['snapshot_name']) is not None
            if 'category' in args:
                okay = okay and args['category'] in ['업무보고', '회의록', '정산내역', '미분류']
            if 'tags' in args:
                okay = okay and isinstance(args['tags'], list) and 0 <= len(args['tags']) <= 10 and len(set(args['tags'])) == len(args['tags']) and all(isinstance(x, str) and 0 < len(x) <= 40 for x in args['tags'])
            if not okay:
                malformed.append(request['request_id'])
        check('request_args_match_contract', not malformed)
        detail['malformed_requests'] = malformed
        check('request_ids_unique_per_sequence', all(len({x['request']['request_id'] for x in s['steps']}) == len(s['steps']) for s in sequences))
        ac = {x['id']: x for x in access['sequences']}
        check('access_four_sequences', set(ac) == {'S05', 'S06-delete', 'S06-undelete', 'S06-restore'})
        outcomes, controls = [], []
        for ident, operation in [('S05', 'edit'), ('S06-delete', 'delete'), ('S06-undelete', 'undelete'), ('S06-restore', 'restore')]:
            seq = ac[ident]
            denied = [x for x in seq['steps'] if x['step_id'].startswith('other_')]
            owned = [x for x in seq['steps'] if x['step_id'].startswith('owner_')]
            valid = len(denied) == len(owned) == 1
            if valid:
                d, o = denied[0], owned[0]
                valid = d['request']['op'] == o['request']['op'] == operation and d['request']['token'] == 'synthetic-P02-token' and o['request']['token'] == 'synthetic-P01-token' and d['request']['args'] == o['request']['args']
                exp = d['expected']
                valid = valid and exp['ok'] is False and exp.get('error_code') == 'NOT_FOUND' and exp.get('data', 'missing') is None and exp.get('state') == 'ready' and exp.get('business_state_unchanged') is True
                controls.append(o['expected']['ok'] is True)
            else:
                controls.append(False)
            outcomes.append(valid)
        check('cross_account_denials_and_same_request_owner_controls', all(outcomes) and all(controls))
        edit_probe = next(x for x in ac['S05']['steps'] if x['step_id'] == 'other_edit')
        check('s05_category_and_tags_are_present', set(edit_probe['request']['args']) == {'doc_id', 'expected_version', 'category', 'tags'})
        restore = next(x for x in ac['S06-restore']['steps'] if x['step_id'] == 'other_restore')
        check('s06_snapshot_restore_uses_snapshot_name', set(restore['request']['args']) == {'snapshot_name'})
        check('fresh_access_preconditions', all(s['steps'][0]['request']['op'] == 'ingest' and s['steps'][0]['request']['args'] == {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'} and s['steps'][1]['request']['op'] == 'process' and s['steps'][1]['request']['args'] == {'doc_id': 'D001', 'expected_version': 1} and s['steps'][1]['expected']['state'] == 'ready' for s in access['sequences']))
        check('undo_snapshot_and_single_consumption_policy', policy['undo']['restore_fields'] == ['metadata', 'user_confirmed_fields'] and policy['undo']['history_mode'] == 'append_new_version_consume_latest_edit' and policy['undo']['start_field'] == 'latest_edit.applied_at')
        check('retention_event_clocks', policy['document_retention'] == {'start_field': 'created_at', 'seconds': 2592000, 'reset_on_edit_undo_undelete_restore': False} and policy['undelete']['start_field'] == 'deleted_at' and policy['backup']['start_field'] == 'snapshot.created_at' and [policy[k]['window_seconds'] for k in ['undo', 'undelete', 'backup']] == [604800, 86400, 604800])
        check('restore_does_not_rewind_lifecycle', all(policy['restore'][k] is False for k in ['restore_clock', 'restore_revocations', 'restore_lifecycle_ledger', 'reset_document_created_at', 'blocked_document_revival']) and policy['restore']['undo_invalidation'] is True)
        check('expiry_before_version_and_operation', policy['clock']['priority'].index('apply_due_document_and_backup_expiry') < policy['clock']['priority'].index('terminal_visibility_and_expired_snapshot') < policy['clock']['priority'].index('expected_version') < policy['clock']['priority'].index('operation_window'))
        boundary_ids = {k + '-' + t for k in ['undo', 'undelete', 'backup'] for t in ['before', 'at', 'after']}
        required_cases = boundary_ids | {'undo-confirmation-history', 'undo-no-edit', 'undo-version-conflict', 'undo-after-undelete', 'undo-after-restore', 'document-retention-before-undo', 'document-retention-before-undelete', 'restore-current-delete-overlay', 'restore-does-not-reset-lifetime', 'clock-reversed', 'clock-owner-forbidden'}
        check('policy_boundary_and_control_cases_complete', {x['id'] for x in vectors['cases']} == required_cases)
        boundary_ok = policy['clock']['valid_window'] == 'start <= now < expires_at' and policy['clock']['expiry_comparison'] == 'now >= expires_at'
        for ident in boundary_ids:
            case = by_id[ident]
            point = case['boundary']
            elapsed = sum(x['request']['args'].get('advance_seconds', 0) for x in case['steps'] if x['request']['op'] == 'tick')
            window = {'undo': 604800, 'undelete': 86400, 'backup': 604800}[point['kind']]
            allowed = point['start_offset'] <= point['probe_offset'] < point['start_offset'] + window
            expected = case['steps'][-1]['expected']
            boundary_ok = boundary_ok and point['probe_offset'] == elapsed and point['window_seconds'] == window and point['allowed'] == allowed and expected['ok'] == allowed
            if not allowed:
                boundary_ok = boundary_ok and expected['error_code'] == ('UNDO_EXPIRED' if point['kind'] == 'undo' else 'RETENTION_EXPIRED')
        check('half_open_boundaries', boundary_ok)
        history = by_id['undo-confirmation-history']['steps']
        meta = next(x['recorded_ai_response'] for x in bundle['metadata'] if x['doc_id'] == 'D001' and x['version'] == 1)
        prior = {**meta, 'title': history[2]['request']['args']['title']}
        check('undo_confirmation_snapshot', history[-2]['expected']['metadata'] == prior and history[-2]['expected']['user_confirmed_fields'] == ['title'] and history[-2]['expected']['version'] == 4 and history[-2]['expected']['undo_consumed'] is True and history[-1]['expected']['error_code'] == 'NO_UNDO')
        check('undo_conflict_and_invalidation_vectors', all(by_id[k]['steps'][-1]['expected']['error_code'] == code for k, code in [('undo-no-edit', 'NO_UNDO'), ('undo-version-conflict', 'VERSION_CONFLICT'), ('undo-after-undelete', 'NO_UNDO'), ('undo-after-restore', 'NO_UNDO')]))
        priorities = ['document-retention-before-undo', 'document-retention-before-undelete', 'restore-does-not-reset-lifetime']
        check('original_lifetime_wins_in_vectors', all(sum(x['request']['args'].get('advance_seconds', 0) for x in by_id[k]['steps'] if x['request']['op'] == 'tick') == 2592000 for k in priorities) and by_id[priorities[0]]['steps'][-1]['expected']['error_code'] == 'NOT_FOUND' and by_id[priorities[1]]['steps'][-1]['expected']['error_code'] == 'RETENTION_EXPIRED' and by_id[priorities[2]]['steps'][-2]['expected']['D001_state'] == 'purged')
        check('current_delete_overlays_old_snapshot', by_id['restore-current-delete-overlay']['steps'][-2]['expected']['restored_document_count'] == 0 and by_id['restore-current-delete-overlay']['steps'][-2]['expected']['D001_state'] == 'deleted')
        known = set(by_id) | {'S12'}
        selected = [x for x in bundle['access_recovery_scenarios'] if x['id'] in ['S05', 'S06', 'S11', 'S13', 'S14', 'S15']]
        e5 = {x['id']: x for x in evidence['E5']['tests']}
        check('scenario_links_and_observation_provenance', all(set(x['input']['sequence_ids']) <= known and x['new_sequence_executed'] is False and e5[x['id']]['sequence_input'] == x['input'] and e5[x['id']]['observed'] == x['observed'] == x['expected'] for x in selected))
        check('unchanged_s12_source_link', spec['s12_completion_contract']['sequence_ref'] == runtime['s12_test_harness']['sequence_ref'] == 'assets/s12-sequence.json' and spec['s12_completion_contract']['completion_handler'] == runtime['s12_test_harness']['target'] == 'doc_service.jobs.complete_job')
        detail.update(access_sequences=len(access['sequences']), policy_vectors=len(vectors['cases']), concrete_requests=len(requests), automatic_scope='Declared structured contracts, references and boundary expectations; not service execution or all prose semantics.')
    except (OSError, KeyError, TypeError, ValueError, StopIteration) as error:
        check('required_files_and_shapes', False)
        detail['exception'] = type(error).__name__ + ': ' + str(error)
    return {'pass': bool(checks) and all(checks.values()), 'checks': checks, 'errors': [k for k, v in checks.items() if not v], 'details': detail, 'scope': 'Static C v4 handoff contracts; no doc_service or security/lifecycle execution.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = validate()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result['pass'] else 1)
