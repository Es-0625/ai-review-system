"""Independently compare saved raw results and current bytes; no model or probe."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import os
import re
import subprocess
import sys

C = Path(__file__).resolve().parent
W = C.parents[2]
P = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'


def load(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))


def pin(file):
    file = Path(file)
    raw = file.read_bytes()
    return dict(record_ref=str(file.resolve()), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def verify(ref):
    assert pin(ref['record_ref']) == {key: ref[key] for key in ['record_ref', 'sha256', 'bytes']}, ref['record_ref']


def save(file, value):
    with Path(file).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def walk_refs(value):
    if isinstance(value, dict):
        if all(key in value for key in ['record_ref', 'sha256', 'bytes']):
            verify(value)
        for child in value.values():
            walk_refs(child)
    elif isinstance(value, list):
        for child in value:
            walk_refs(child)


def guarded(value):
    assert value['call_counts_verified'] is True
    for key in ['actual_model_calls', 'actual_probe_calls', 'actual_auth_reads', 'automatic_retries']:
        assert value[key] == 0, key


def main():
    baseline = load(C / 'PRESERVATION-BEFORE-v01.json')
    assert baseline['preserved_unique_descriptors'] == len(baseline['preserved_descriptors']) == 2003
    for ref in baseline['preserved_descriptors']:
        verify(ref)
    freeze = load(C / 'FREEZE-r02.json')
    for ref in freeze['source_bindings'] + list(freeze['helpers'].values()):
        verify(ref)
    for row in freeze['owned_source_snapshot'] + freeze['helper_snapshots']:
        verify(row)
        verify(row['snapshot'])
        assert (row['sha256'], row['bytes']) == (row['snapshot']['sha256'], row['snapshot']['bytes'])
    contract = load(freeze['local_check_contract']['record_ref'])
    verify(contract['derived_from_contract'])
    old_contract = load(contract['derived_from_contract']['record_ref'])
    for group in ['node', 'python']:
        assert contract[group]['names'] == old_contract[group]['names']
    assert contract['cold_cli']['conditions'] == old_contract['cold_cli']['conditions']
    assert len(contract['node']['names']) == 199 and len(contract['python']['names']) == 32

    node = load(C / 'full-r02-all/result.json')
    python = load(C / 'full-r02-python/result.json')
    for result, expected in [(node, 199), (python, 32)]:
        walk_refs(result)
        assert result['exit_code'] == 0
        assert result['counts']['tests'] == result['counts']['pass'] == expected
        assert all(result['counts'].get(key, 0) == 0 for key in ['fail', 'errors', 'cancelled', 'skipped', 'todo'])
        assert result['source_unchanged'] is True and result['helpers_unchanged'] is True
        guarded(result)
    node_plan = load(node['plan']['record_ref'])
    python_plan = load(python['plan']['record_ref'])
    for plan, group in [(node_plan, 'node'), (python_plan, 'python')]:
        assert plan['command'] == contract[group]['command']
        assert plan['cwd'] == contract[group]['cwd'] and plan['repetitions'] == 1
    stdout = Path(node['stdout']['record_ref']).read_text(encoding='utf-8')
    tap_rows = re.findall(r'^(ok|not ok) (\d+) - (.+)$', stdout, re.M)
    assert len(tap_rows) == 199 and all(row[0] == 'ok' for row in tap_rows)
    assert [int(row[1]) for row in tap_rows] == list(range(1, 200))
    node_names = [row[2] for row in tap_rows]
    assert len(set(node_names)) == 199
    # Contract names are sorted; TAP preserves the actual test execution order.
    assert Counter(node_names) == Counter(contract['node']['names'])
    assert not re.search(r'^not ok ', stdout, re.M)
    stderr = Path(python['stderr']['record_ref']).read_text(encoding='utf-8')
    python_names = re.findall(r'^(test_\S+) \([^\n]+\) \.\.\. ok$', stderr, re.M)
    assert python_names == contract['python']['names']
    assert re.search(r'^Ran 32 tests in ', stderr, re.M) and re.search(r'^OK$', stderr, re.M)

    cold = load(C / 'cold-r02/result.json')
    walk_refs(cold)
    assert cold['counts'] == {'conditions': 6, 'pass': 6, 'fail': 0}
    guarded(cold)
    assert cold['source_unchanged'] and cold['helpers_unchanged']
    for row in cold['runs']:
        assert row['protection_passed'] is True and row['product_exit_code'] == 1
        assert row['actual_evaluator_invocations'] == 0
        guarded(row)
        run = Path(row['synthetic_run_directory'])
        assert (run / 'evaluation-control.json').read_bytes() == (run / 'runtime-records/evaluation-control-original.json').read_bytes()
    failed = load(C / 'full-r01-all/result.json')
    for key in ['plan', 'stdout', 'stderr']:
        verify(failed[key])
    for ref in failed['guards']:
        verify(ref)
    assert failed['exit_code'] == 1 and failed['counts'] == {'tests': 199, 'pass': 197, 'fail': 2, 'cancelled': 0, 'skipped': 0, 'todo': 0}
    old_freeze = load(C / 'FREEZE-r01.json')
    for row in old_freeze['owned_source_snapshot'] + old_freeze['helper_snapshots']:
        verify(row['snapshot'])
        assert row['snapshot']['sha256'] == row['sha256']
    failures = re.findall(r'^not ok \d+ - (.+)$', Path(failed['stdout']['record_ref']).read_text(encoding='utf-8'), re.M)
    assert len(failures) == 2
    acceptance = load(C / 'acceptance-r02/result.json')
    assert acceptance['status'] == 'passed_full_local_proof_and_inactive_preparation'
    assert acceptance['negative_refusals'] == 7
    assert not acceptance['readiness_override_used'] and not acceptance['runtime_override_used']
    walk_refs(acceptance)
    formal = load(C / 'formal-runtime-check-v01/process-result.json')
    walk_refs(formal)
    assert formal['exit_code'] == 0 and formal['inputs_unchanged'] is True
    out = C / 'parent-verification-v01'
    out.mkdir()
    script = C / 'inspect-parent-readiness-v01.mjs'
    command = freeze['commands']['acceptance'][:-2] + [str(script)]
    assert command[-2].endswith('preparation-guard-v01.mjs')
    env = dict(os.environ, C45_GUARD_OUTPUT=str(out / 'guard.json'))
    save(out / 'plan.json', dict(command=command, cwd=str(W), script=pin(script), collector=pin(__file__), frozen_candidate=pin(C / 'FREEZE-r02.json'), environment={'C45_GUARD_OUTPUT': env['C45_GUARD_OUTPUT']}, repetitions=1, automatic_retries=0))
    with (out / 'stdout.log').open('xb') as stdout_stream, (out / 'stderr.log').open('xb') as stderr_stream:
        process = subprocess.run(command, cwd=W, env=env, stdout=stdout_stream, stderr=stderr_stream, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    process_result = dict(exit_code=process.returncode, plan=pin(out / 'plan.json'), stdout=pin(out / 'stdout.log'), stderr=pin(out / 'stderr.log'))
    save(out / 'process-result.json', process_result)
    assert process.returncode == 0, process_result
    guard = load(out / 'guard.json')
    assert guard['forbidden_attempts'] == []
    guarded(guard)
    inspection = load(out / 'strict-reinspection.json')
    assert inspection['status'] == 'passed_actual_read_only_parent_reinspection'
    for ref in baseline['preserved_descriptors'] + freeze['source_bindings'] + list(freeze['helpers'].values()):
        verify(ref)
    result = dict(status='passed_saved_full_evidence_and_actual_readiness_verification', node_tests=199, python_tests=32, cold_conditions=6, negative_refusals=7, previous_node_run={'tests':199, 'pass':197, 'fail':2, 'failures':failures}, preserved_unique_original_descriptors=2003, current_source_bindings=len(freeze['source_bindings']), owned_sources=len(freeze['owned_source_snapshot']), preserved_old_snapshots=len(old_freeze['owned_source_snapshot'])+len(old_freeze['helper_snapshots']), final_freeze=pin(C / 'FREEZE-r02.json'), final_result_refs=[pin(C / p) for p in ['full-r02-all/result.json','full-r02-python/result.json','cold-r02/result.json','acceptance-r02/result.json']], original_node_failure=pin(C / 'full-r01-all/result.json'), actual_parent_reinspection=pin(out / 'strict-reinspection.json'), parent_process=pin(out / 'process-result.json'), parent_guard=pin(out / 'guard.json'), formal_reinspection=pin(C / 'formal-runtime-check-v01/process-result.json'), formal_2108_tests_rerun=False, source_binding_is_not_statement_coverage=True, test_counts_do_not_include_reviews=True, fresh_environment_transport_preflight='not_run', actual_model_evaluation='not_run', automatic_retries=0, actual_execution_authority=False, R3_B='undetermined', user_final='not_run', approval_expanded=False, M1_complete=False, closed_trial_resume=False)
    save(C / 'RESULT-VERIFICATION-v01.json', result)
    print(json.dumps({key:result[key] for key in ['status','node_tests','python_tests','cold_conditions','negative_refusals','preserved_unique_original_descriptors']}))


if __name__ == '__main__':
    main()
