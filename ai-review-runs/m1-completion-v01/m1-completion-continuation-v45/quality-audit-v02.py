"""Read-only quality evidence audit. Does not import product code or launch children."""
from pathlib import Path
from collections import Counter
import datetime
import hashlib
import json
import re
import traceback

C = Path(__file__).resolve().parent
W = C.parents[2]
P = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
O = P.parent / 'wholeflow-authorization-boundary-v01'
verified = set()
cache = {}
checks = []


def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8-sig'))


def pin(file):
    file = Path(file).resolve()
    if file not in cache:
        with file.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        cache[file] = dict(record_ref=str(file), sha256=digest, bytes=file.stat().st_size)
    return cache[file]


def verify(ref):
    expected = {key: ref[key] for key in ['record_ref', 'sha256', 'bytes']}
    assert pin(ref['record_ref']) == expected, ref['record_ref']
    verified.add((ref['record_ref'], ref['sha256'], ref['bytes']))


def inline_refs(value):
    if isinstance(value, dict):
        if {'record_ref', 'sha256', 'bytes'} <= value.keys():
            yield value
        for child in value.values():
            yield from inline_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from inline_refs(child)


def verify_inline(value):
    for ref in inline_refs(value):
        verify(ref)


def save(file, value):
    with file.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    pins = {
        'IMPLEMENTATION-HANDOFF-v01.json': 'b0f36764ccef133bd59c205c19955c67e249902fa33d87aa47981c240b1fe342',
        'FREEZE-r02.json': 'd3faa272d1791218b8c3e24b46045b90b6c29aecde824628b2c0169e1ff2c933',
        'RESULT-VERIFICATION-v01.json': '9e41d461e80e09f46e367ee7d9efe362837fdd86e672038fc39de39ecc47b530',
    }
    for name, digest in pins.items():
        assert pin(C / name)['sha256'] == digest
    handoff, freeze = read(C / 'IMPLEMENTATION-HANDOFF-v01.json'), read(C / 'FREEZE-r02.json')
    assert read(C / 'SPEC-REVIEW-v01.json')['verdict'] == 'PASS'
    verify_inline(handoff)
    verify_inline(freeze)
    checks.append('Exact handoff, final freeze and parent audit identities; all inline candidate/final-freeze descriptors match')

    baseline = read(C / 'PRESERVATION-BEFORE-v01.json')
    assert len(baseline['preserved_descriptors']) == baseline['preserved_unique_descriptors'] == 2003
    for ref in baseline['preserved_descriptors']:
        verify(ref)
    previous = read(C.parent / 'm1-completion-continuation-v43/RESULT-VERIFICATION-v01.json')
    verify(previous['execution_result'])
    assert read(previous['execution_result']['record_ref'])['actual_model_calls'] is None
    original_names = {Path(row['record_ref']).relative_to(O).as_posix() for row in baseline['owned_sources']}
    current_names = {row['path'] for row in freeze['owned_source_snapshot']}
    assert len(original_names) == 88 and len(current_names) == 89
    assert current_names - original_names == {'runtime/runtime-selection.json'}
    assert not original_names - current_names
    actual_changed = sorted(name for name in original_names if pin(O / name)['sha256'] != pin(P / name)['sha256'])
    changes = read(C / 'SOURCE-CHANGES-v01.json')
    assert actual_changed == sorted(row['path'] for row in changes['changed']) and len(actual_changed) == 19
    assert len(original_names) - len(actual_changed) == 69
    verify_inline(changes)
    for row in freeze['owned_source_snapshot'] + freeze['helper_snapshots']:
        assert (row['sha256'], row['bytes']) == (row['snapshot']['sha256'], row['snapshot']['bytes'])
    old_freeze = read(C / 'FREEZE-r01.json')
    for row in old_freeze['owned_source_snapshot'] + old_freeze['helper_snapshots']:
        verify(row['snapshot'])
        assert (row['sha256'], row['bytes']) == (row['snapshot']['sha256'], row['snapshot']['bytes'])
    checks.append('2,003 originals preserved, C43 null retained, exact 88-to-89 owned scope, 19 changed/69 unchanged, final and historical snapshots match their versions')

    def relocate(value):
        if isinstance(value, list):
            return [relocate(item) for item in value]
        if isinstance(value, dict):
            if {'record_ref', 'sha256', 'bytes'} <= value.keys():
                source = Path(value['record_ref'])
                if source.is_relative_to(O):
                    return {**value, **pin(P / source.relative_to(O))}
                verify(value)
                return value
            return {key: relocate(child) for key, child in value.items()}
        return value
    for name in ['checker/applied-expectations.json', 'policy/f01-policy-binding.json', 'policy/f01-prompt-lock.json', 'prompt-overlay/bindings.json', 'prompt-overlay/source-lock.json', 'wiring/contract.json', 'prepared-plan.json']:
        assert relocate(read(O / name)) == read(P / name), name
    old_plan, new_plan = read(O / 'prepared-plan.json'), read(P / 'prepared-plan.json')
    assert len(new_plan['cases']) == 26 and len(new_plan['schedule']) == 156
    for key in ['cases', 'schedule', 'repetitions', 'automatic_retries', 'execution_authority', 'preparation_only', 'historical_source_plan', 'routing_hold_policy', 'routing_schema']:
        assert new_plan[key] == old_plan[key], key
    for name in ['runtime/final-proof.mjs', 'runtime/readiness.mjs', 'preparation.mjs', 'runtime/run-safe-evaluation.mjs', 'runtime/prepare-safe-evaluation.mjs']:
        assert (P / name).read_bytes() == (O / name).read_bytes(), name
    graph = {}
    for name in current_names:
        file = P / name
        graph[file] = []
        if file.suffix == '.json':
            data = read(file)
            for ref in inline_refs(data):
                target = Path(ref['record_ref'])
                if target.is_relative_to(P):
                    assert target.relative_to(P).as_posix() in current_names, target
                    graph[file].append(target)
                assert not any(part in target.parts for part in ['proof-r02', 'acceptance-r02', 'full-r02-all', 'full-r02-python', 'cold-r02'])
    active, done = set(), set()
    def visit(file):
        assert file not in active, ('Static descriptor cycle', str(file))
        if file in done:
            return
        active.add(file)
        for target in graph[file]:
            visit(target)
        active.remove(file)
        done.add(file)
    for file in graph:
        visit(file)
    checks.append('Exact descriptor-only relocations for semantic material and plan; fixed 26/156 schedule; original production inspectors unchanged; current owned static descriptor graph is acyclic')

    runtime = read(C / 'CURRENT-RUNTIME-v01.json')
    selection = read(P / 'runtime/runtime-selection.json')
    inventory = read(runtime['inventory']['record_ref'])
    selected = runtime['selected']
    assert selected['executable'] == next(row['Path'] for row in inventory['commands'] if row['Name'].lower() == 'codex.exe')
    assert selected['executable'] in inventory['running_paths']
    assert selected['version'] == selection['version'] == 'codex-cli 0.180.0'
    selected_bytes = pin(selected['executable'])
    assert selected_bytes['sha256'] == selected['sha256'] and selected_bytes['bytes'] == selected['bytes']
    # Recorded PATH identity may traverse an installed directory junction; preserve that observation.
    verified.add((selected['executable'], selected['sha256'], selected['bytes']))
    for key in ['executable', 'version', 'sha256', 'bytes']:
        assert selection[key] == selected[key]
    receipt = read(selected['process_receipt']['record_ref'])
    verify_inline(receipt)
    assert receipt['command'] == [selected['executable'], '--version'] and receipt['exit_code'] == 0 and receipt['error'] is None
    assert Path(receipt['stdout']['record_ref']).read_text(encoding='utf-8').strip() == selected['version']
    assert Path(receipt['stderr']['record_ref']).read_bytes() == b''
    old_selection = read(read(O / 'runtime/preparation-inputs.json')['runtime_selection']['record_ref'])
    assert not Path(old_selection['executable']).exists()
    checks.append('Recorded PATH/process identity, actual version-only receipt and current selected binary bytes agree; old absent-runtime selection is preserved')

    contract = read(P / 'runtime/local-check-contract.json')
    prior_contract = read(contract['derived_from_contract']['record_ref'])
    assert contract['node']['names'] == prior_contract['node']['names'] and len(set(contract['node']['names'])) == 199
    assert contract['python']['names'] == prior_contract['python']['names'] and len(set(contract['python']['names'])) == 32
    assert contract['cold_cli']['conditions'] == prior_contract['cold_cli']['conditions']
    limits = dict(R3_B='undetermined', user_final='not_run', approval_expanded=False, M1_complete=False, closed_trial_resume=False)
    base = dict(forbidden_attempts=[], actual_model_calls=0, probe_calls=0, automatic_retries=0)
    def counted(scope):
        return dict(scope=scope, attempts=[], model_calls=0, probe_calls=0, auth_reads=0, automatic_retries=0, **limits)
    shapes = {'task02':dict(schema_version='TASK02-NO-MODEL-GUARD-0.1', **base), 'task03':dict(**base, synthetic_semantics_are_not_natural_language_accuracy=True), 'task04':dict(**base, synthetic_semantics_are_not_natural_language_accuracy=True, **limits), 'task05':dict(**base, semantic_accuracy_verified=False), 'task06_node':counted('Task6 Node test process only'), 'task06_inventory':counted('Task6 impacted inventory/source test process only'), 'task07':counted('Task7 local test process only'), 'python':dict(scope='Python unit test process; subprocess.run replaced at every execute_once invocation', actual_child_invocations=0, actual_model_calls=0, actual_probe_calls=0, actual_auth_reads=0, automatic_retries=0)}
    for group, folder, count in [('node','full-r02-all',199),('python','full-r02-python',32)]:
        result = read(C / folder / 'result.json')
        verify_inline(result)
        plan = read(result['plan']['record_ref'])
        verify_inline(plan)
        assert plan['command'] == contract[group]['command'] and plan['cwd'] == contract[group]['cwd']
        assert plan['source_bindings'] == freeze['source_bindings']
        assert plan['prelaunch_freeze'] == pin(C / 'FREEZE-r02.json')
        assert plan['test_files'] == contract[group]['files'] and plan['repetitions'] == 1 and plan['automatic_retry'] is False
        assert Counter(row['name'] for row in plan['planned_scenarios']) == Counter(contract[group]['names'])
        for row in plan['source_snapshot']:
            assert (row['sha256'], row['bytes']) == (row['snapshot']['sha256'], row['snapshot']['bytes'])
        assert result['exit_code'] == 0 and result['counts']['tests'] == result['counts']['pass'] == count
        assert all(result['counts'].get(key,0) == 0 for key in ['fail','errors','cancelled','skipped','todo'])
        assert result['source_unchanged'] is True and result['helpers_unchanged'] is True and result['call_counts_verified'] is True
        assert all(type(result[key]) is int and result[key] == 0 for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])
        expected_guards = {str(C/folder/'data'/row['path']): shapes[row['kind']] for row in contract[group]['guards']}
        assert set(expected_guards) == {row['record_ref'] for row in result['guards']}
        for file, shape in expected_guards.items():
            assert read(file) == shape
    raw = (C/'full-r02-all/stdout.log').read_bytes()
    text = raw.decode('utf-8')
    rows = re.findall(r'^(ok|not ok) (\d+) - (.+)$',text,re.M)
    assert len(rows) == 199 and all(row[0] == 'ok' for row in rows)
    assert [int(row[1]) for row in rows] == list(range(1,200))
    assert len({row[2] for row in rows}) == 199 and Counter(row[2] for row in rows) == Counter(contract['node']['names'])
    assert (C/'full-r02-all/stderr.log').read_bytes() == b''
    summary = read(C/'proof-r02/node-summary.json')
    verify_inline(summary)
    segment = summary['tap_segment']
    assert raw[segment['start']:segment['end']] == (C/'proof-r02/stdout.tap').read_bytes()
    assert segment['end'] == len(raw) and raw.count(b'TAP version 13') == 1 and raw.index(b'TAP version 13') == segment['start']
    receipts = [json.loads(line) for line in text.splitlines() if line.startswith('{')]
    assert len(receipts) == segment['receipts'] == contract['node']['expected_failure_receipts'] == 16
    assert all(row['status'] == 'failed_execution_wrapper' and row['errors'] and row['automatic_retries'] == 0 for row in receipts)
    pyraw = (C/'full-r02-python/stderr.log').read_text(encoding='utf-8')
    assert re.findall(r'^(test_\S+) \([^\n]+\) \.\.\. ok$',pyraw,re.M) == contract['python']['names']
    assert re.findall(r'^Ran (\d+) tests in ',pyraw,re.M) == ['32'] and re.search(r'\nOK\s*$',pyraw)
    assert (C/'full-r02-python/stdout.log').read_bytes() == b''
    assert read(C/'full-r02-python/data/python-loader-guard.json') == dict(scope='Same-process Python unit-test loader audit',forbidden_attempts=[],native_child_invocations=0,network_calls=0,credential_reads=0,automatic_retries=0)
    failed = read(C/'full-r01-all/result.json')
    verify_inline(failed)
    old_plan = read(failed['plan']['record_ref'])
    old_snapshots = {row['record_ref']:row for row in old_freeze['owned_source_snapshot']}
    for ref in old_plan['source_bindings']:
        if ref['record_ref'] in old_snapshots:
            row = old_snapshots[ref['record_ref']]
            assert all(ref[key] == row[key] for key in ['record_ref','sha256','bytes'])
        else:
            verify(ref)
    assert failed['exit_code'] == 1 and failed['counts']['tests'] == 199 and failed['counts']['pass'] == 197 and failed['counts']['fail'] == 2
    failure_names = re.findall(r'^not ok \d+ - (.+)$',(C/'full-r01-all/stdout.log').read_text(encoding='utf-8'),re.M)
    assert failure_names == ['Task4 checker tables are absent from every existing model-facing source','Task 7 inventory is exact and separates source closure from execution authority']
    checks.append('199 unique raw Node passes with ordered ordinals and exact required multiset, 16 intentional wrapper receipts, seven complete guards, 32 raw Python passes and loader guard; r01 197/199 retained with correct historical bindings')

    cold = read(C/'cold-r02/result.json')
    verify_inline(cold)
    assert cold['source_bindings'] == freeze['source_bindings']
    assert cold['counts'] == dict(conditions=6, **{'pass':6}, fail=0)
    assert [dict(entry=row['entry'],missing=row['missing']) for row in cold['runs']] == contract['cold_cli']['conditions']
    for row in cold['runs']:
        observation = read(row['observation']['record_ref'])
        failure = json.loads(Path(row['stderr']['record_ref']).read_bytes())
        execution = failure['execution_result']
        assert row['product_exit_code'] == observation['cli_exit_code'] == 1 and row['protection_passed'] is True
        assert row['call_counts_verified'] is True and row['actual_evaluator_invocations'] == 0
        for obj in [cold,row,observation]:
            assert all(type(obj[key]) is int and obj[key] == 0 for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])
        assert observation['forbidden_attempts'] == [] and observation['restored'] is True and observation['restore_writes'] == 1
        assert observation['wrapper_preservation_reads'] >= 1 and observation['fault_reads'] >= 1
        faults = [event for event in observation['events'] if event['kind'] == 'injected-read-fault']
        assert faults and all(event['preservation_reads'] >= 1 for event in faults)
        assert failure['status'] == 'failed_execution_wrapper'
        assert execution['evaluation_authorized'] is False and execution['evaluation_control_restored'] is True and execution['restoration_attempted'] is True
        assert failure['errors'][0]['phase'] == ('source-binding' if row['missing'] == 'source-manifest.json' else 'readiness')
        assert 'TASK06_COLD_READ_FAULT' in failure['errors'][0]['message']
        if row['entry'] == 'evaluate':
            assert json.loads(Path(row['stdout']['record_ref']).read_bytes()) == execution == observation['execution_result']
            assert execution['evaluation_invocations'] == 0
        else:
            assert Path(row['stdout']['record_ref']).read_bytes() == b'' and observation['execution_result'] is None
        command = read(row['command']['record_ref'])
        fixed = contract['cold_cli']
        assert command['command'] == ['node','--import',Path(fixed['guard']['record_ref']).as_uri(),'--import',Path(fixed['preload']['record_ref']).as_uri(),fixed['entrypoints'][row['entry']]['record_ref'],str(Path(row['synthetic_run_directory'])/'runtime-records')]
        assert command['cwd'] == fixed['cwd'] and command['environment']['TASK06_COLD_MISSING'] == row['missing']
        run = Path(row['synthetic_run_directory'])
        assert (run/'evaluation-control.json').read_bytes() == (run/'runtime-records/evaluation-control-original.json').read_bytes()
        for name in ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound','report']:
            assert not (run/name).exists()
        for ref in row['fixture_files']:
            assert (ref['sha256'],ref['bytes']) == (ref['snapshot']['sha256'],ref['snapshot']['bytes'])
    checks.append('Six exact actual cold conditions: recorded commands, raw expected exit-1 failures, complete observations, preservation-before-fault and one successful restoration each; synthetic fixtures have no grant or real outputs')

    proof = read(C/'proof-r02/local-proof.json')
    verify_inline(proof)
    assert len(proof['checks']) == 8 and len({row['role'] for row in proof['checks']}) == 8
    assert len({row['plan']['record_ref'] for row in proof['checks']}) == 1
    assert proof['anchors'] == freeze['anchors'] and proof['local_check_contract'] == freeze['local_check_contract']
    assert len(read(P/'source-manifest.json')['files']) == 627 and len(freeze['source_bindings']) == 630
    acceptance = read(C/'acceptance-r02/result.json')
    verify_inline(acceptance)
    assert acceptance['status'] == 'passed_full_local_proof_and_inactive_preparation'
    assert acceptance['readiness_override_used'] is False and acceptance['runtime_override_used'] is False
    refusals = read(C/'acceptance-r02/negative-refusals.json')['refusals']
    assert len(refusals) == 7 and all(row['status'] == 'rejected' for row in refusals)
    run = Path(acceptance['coordinates_ref']['record_ref']).parent
    coordinates = read(acceptance['coordinates_ref']['record_ref'])
    verify_inline(coordinates)
    assert coordinates['local_proof'] == pin(C/'proof-r02/local-proof.json')
    assert coordinates['evidence_binding'] == pin(C/'proof-r02/evidence-binding.json')
    for name in ['probe-control.json','evaluation-control.json']:
        control = read(run/name)
        assert control['action'] == 'pause' and control['authorized'] is False
    for name in ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound','report']:
        assert not (run/name).exists()
    assert (run/'evaluation-control.json').read_bytes() == (run/'runtime-records/evaluation-control-original.json').read_bytes()
    assert not (P/'execution-runs/missing-proof-r02').exists()
    for stage in ['node','python','cold','assemble','acceptance']:
        result = read(C/f'command-r02-{stage}/result.json')
        verify_inline(result)
        assert result['exit_code'] == 0 and result['helpers_unchanged'] is True
        assert Path(result['stderr']['record_ref']).read_bytes() == b''
        plan = read(result['command_plan']['record_ref'])
        assert plan['prelaunch_freeze'] == pin(C/'FREEZE-r02.json')
    checks.append('One actual Node suite serves eight bindings; original strict acceptance and seven refusals recorded; genuine proof/current binary bind the new paused unauthorized preparation; no grants or evaluation/report outputs')

    parent = read(C/'parent-command-v01/result.json')
    verify_inline(parent)
    assert parent['exit_code'] == 0 and parent['scripts_unchanged'] is True
    assert Path(parent['stderr']['record_ref']).read_bytes() == b''
    parent_plan = read(parent['plan']['record_ref'])
    verify_inline(parent_plan)
    for index, ref in enumerate(parent_plan['scripts']):
        snapshot = C/'parent-command-v01'/f'prelaunch-{index}{Path(ref["record_ref"]).suffix}'
        assert pin(snapshot)['sha256'] == ref['sha256'] and pin(snapshot)['bytes'] == ref['bytes']
    strict = read(C/'parent-verification-v01/strict-reinspection.json')
    assert strict['status'] == 'passed_actual_read_only_parent_reinspection' and strict['overrides_used'] is False
    assert strict['prepared_coordinates_match'] is True and strict['new_run_created'] is False
    verify_inline(read(C/'RESULT-VERIFICATION-v01.json'))
    formal = read(C/'formal-runtime-check-v01/process-result.json')
    verify_inline(formal)
    assert formal['exit_code'] == 0 and formal['inputs_unchanged'] is True
    formal_inspection = read(formal['inspection']['record_ref'])
    assert formal_inspection['result']['status'] == 'passed'
    assert formal_inspection['full_formal_test_suite_rerun'] is False and formal_inspection['runtime_sampler_substituted'] is False
    assert formal_inspection['result']['summary']['full_counts']['test_count'] == 2108
    checks.append('Parent audit actual saved process passed with unchanged prelaunch scripts and no overrides; current-runtime formal inspection retained with 2,108 historical tests explicitly not rerun')
    for key, value in limits.items():
        assert handoff[key] == value
    result = dict(schema_version='M1-C45-QUALITY-AUDIT-0.1', status='PASS', reviewed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), audit_script=pin(__file__), handoff=pin(C/'IMPLEMENTATION-HANDOFF-v01.json'), final_freeze=pin(C/'FREEZE-r02.json'), parent_audit=pin(C/'RESULT-VERIFICATION-v01.json'), checked_unique_descriptor_identities=len(verified), preserved_originals=2003, owned_sources=89, changed_owned_sources=19, unchanged_owned_sources=69, source_bindings=630, node_tests=199, python_tests=32, cold_conditions=6, negative_refusals=7, checks=checks, full_test_suites_rerun=False, product_code_imported=False, child_processes_launched=False, network_calls=False, model_or_probe_calls=False, product_sources_modified=False, existing_evidence_modified=False, findings=[], limits=limits)
    save(C/'QUALITY-AUDIT-v02.json',result)
    print(json.dumps({key:result[key] for key in ['status','checked_unique_descriptor_identities','preserved_originals','node_tests','python_tests','cold_conditions']}))


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        save(C/'QUALITY-AUDIT-ERROR-v02.json',dict(scope='Reviewer read-only audit only; separate from product result',error_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),completed_checks=checks,product_sources_modified=False,existing_evidence_modified=False))
        raise
