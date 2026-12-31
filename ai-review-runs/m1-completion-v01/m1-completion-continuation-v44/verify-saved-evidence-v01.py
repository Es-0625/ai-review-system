"""Audit saved C44 evidence and preserved inputs without running the product."""
from pathlib import Path
import hashlib
import json
import re

C = Path(__file__).resolve().parent


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def pin(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def verify(ref):
    actual = pin(ref['record_ref'])
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes'], ref['record_ref']
    return Path(ref['record_ref']).read_bytes()


h = load(C / 'IMPLEMENTATION-HANDOFF-v01.json')
assert pin(C / 'IMPLEMENTATION-HANDOFF-v01.json')['sha256'] == '07d59cfbf5800691f58af646bc429017fb3d206054d1349e11865b225539f290'
before = load(C / 'PRESERVATION-BEFORE-v01.json')
old = {}
for group in ['current_sources', 'source_bindings', 'original_task07_preparation', 'closed_c43_evidence']:
    for ref in before[group]:
        verify(ref)
        key = str(Path(ref['record_ref']).resolve()).casefold()
        if key in old:
            assert old[key]['sha256'] == ref['sha256']
        old[key] = ref
assert len(old) == 715
assert len(h['final_sources']) == 88
for ref in h['final_sources'] + h['new_helper_test_files']:
    verify(ref)
for row in h['changed_owned_files']:
    verify(row['original'])
    verify(row['current'])
    assert row['original']['sha256'] != row['current']['sha256']
assert len(h['changed_owned_files']) == 18 and len(h['unchanged_owned_files']) == 70

P, N = Path(h['new_source_root']), Path(h['original_source_root'])
manifest = load(P / 'source-manifest.json')
assert len(manifest['files']) == 625
for ref in manifest['files']:
    verify(ref)
old_plan, new_plan = load(N / 'prepared-plan.json'), load(P / 'prepared-plan.json')
assert old_plan['schedule'] == new_plan['schedule'] and len(new_plan['schedule']) == 156
assert old_plan['cases'] == new_plan['cases'] and len(new_plan['cases']) == 26
for key, expected in [('automatic_retries', 0), ('R3_B', 'undetermined'), ('user_final', 'not_run'), ('approval_expanded', False)]:
    assert h[key] == expected and new_plan[key] == expected
assert h['M1_complete'] is False and h['closed_trial_resume'] is False

final_runs, names, rows = set(h['final_verification_runs']), [], []
for run in h['test_runs']:
    for key in ['command', 'process_result', 'raw_stdout', 'raw_stderr', 'source_snapshot']:
        verify(run[key])
    for ref in run['guards']:
        verify(ref)
    for row in load(run['source_snapshot']['record_ref']):
        verify(row['snapshot'])
        assert row['source']['sha256'] == row['snapshot']['sha256']
        if run['run'] in final_runs:
            verify(row['source'])
    if run['harness_snapshot']:
        verify(run['harness_snapshot'])
        for row in load(run['harness_snapshot']['record_ref']):
            verify(row['snapshot'])
            assert row['source']['sha256'] == row['snapshot']['sha256']
            if run['run'] in final_runs:
                verify(row['source'])
    if run['run'] not in final_runs:
        continue
    process = load(run['process_result']['record_ref'])
    assert process['exit_code'] == 0 and process['source_unchanged'] is True
    assert verify(run['raw_stderr']) == b''
    raw = verify(run['raw_stdout']).decode('utf-8')
    counts = {}
    for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']:
        values = re.findall(r'^# ' + key + r' (\d+)\s*$', raw, re.M)
        assert len(values) == 1
        counts[key] = int(values[0])
    assert counts == run['counts']
    assert counts['tests'] == counts['pass'] and counts['tests'] > 0
    assert all(counts[key] == 0 for key in ['fail', 'cancelled', 'skipped', 'todo'])
    if run['run'] in ['green-connected-v04', 'production-rejection-v02']:
        assert process['harness_unchanged'] is True and run['harness_snapshot']
    for ref in run['guards']:
        guard = load(ref['record_ref'])
        for key in ['attempts', 'forbidden_attempts']:
            if key in guard:
                assert guard[key] == []
        for key in ['model_calls', 'probe_calls', 'auth_reads', 'actual_model_calls', 'actual_probe_calls', 'actual_auth_reads', 'actual_child_invocations']:
            if key in guard:
                assert guard[key] == 0
    names += re.findall(r'^# Subtest: (.+)$', raw, re.M)
    rows.append(dict(run=run['run'], counts=counts, process_result=run['process_result'], guards=run['guards']))
assert len(names) == len(set(names)) == sum(row['counts']['tests'] for row in rows) == 98

red = (C / 'red-connected-v02/stdout.tap').read_text(encoding='utf-8')
assert 'M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0.1' in red
assert 'M1-STAGE-EVALUATION-AUTHORIZATION-0.1' in red
assert load(C / 'red-connected-v02/process-result.json')['exit_code'] == 1
assert '# fail 1' in red
guard = load(C / 'green-connected-v04/no-model-guard.json')
assert guard['forbidden_attempts'] == [] and guard['negative_cases'] == 28
assert guard['restoration']['restored'] is True and len(guard['substitutions']) == 4
negative = sorted((C / 'green-connected-v04').glob('negative-*.json'))
assert len(negative) == 28
assert all(load(path)['intended_gate_verified'] is True for path in negative)

audit = load(C / 'IMPLEMENTATION-PRESERVATION-v01.json')
assert len(audit['controls']) == 6
for control in audit['controls']:
    raw = verify(control['evaluation_control'])
    assert raw == verify(control['original_snapshot'])
    value = json.loads(raw)
    assert value['action'] == 'pause' and value['authorized'] is False
    probe = json.loads(verify(control['probe_control']))
    assert probe['action'] == 'pause' and probe['authorized'] is False
    run_dir = Path(control['run_directory'])
    assert not (run_dir / 'evaluation').exists() and not (run_dir / 'report').exists()

closed = load(Path(before['closed_run']) / 'runtime-records/execution-result-v01.json')
assert closed['actual_model_calls'] is None
assert not (Path(before['closed_run']) / 'evaluation').exists()
runtime = load(C / 'RUNTIME-AVAILABILITY-v01.json')
verify(runtime['selection'])
assert runtime['selected_executable_exists'] is False
assert runtime['runtime_selection_changed'] is False

result = dict(
    schema_version='M1-C44-PARENT-EVIDENCE-VERIFICATION-0.1',
    status='passed_saved_local_evidence_and_preservation_verification',
    method='independent_read_only_hash_raw_tap_and_control_audit',
    handoff=pin(C / 'IMPLEMENTATION-HANDOFF-v01.json'),
    preserved_unique_original_descriptors=len(old),
    final_owned_sources=88, final_manifest_descriptors=625,
    changed_owned_files=18, unchanged_owned_files=70,
    final_runs=rows, final_tests=98, final_pass=98,
    intended_negative_gates=28, actual_execution_granted=False,
    test_only_substitutions=4, full_production_proof_issued=False,
    fresh_environment_probe=False, actual_model_evaluation='not_run',
    observed_conversations=0, planned_conversations=156,
    guarded_test_model_calls=0, host_work_usage='not_measured',
    original_C43_model_call_count=None, restored_synthetic_controls=6,
    fixed_cases_unchanged=True, fixed_schedule_unchanged=True,
    runtime_availability=pin(C / 'RUNTIME-AVAILABILITY-v01.json'),
    earlier_intermediate_harness_snapshots='incomplete_preserved_without_reconstruction',
    R3_B='undetermined', user_final='not_run', approval_expanded=False,
    M1_complete=False, closed_trial_resume=False, automatic_retries=0,
)
with (C / 'RESULT-VERIFICATION-v01.json').open('x', encoding='utf-8', newline='\n') as out:
    out.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({key: result[key] for key in ['status', 'final_tests', 'intended_negative_gates', 'preserved_unique_original_descriptors', 'restored_synthetic_controls']}))
