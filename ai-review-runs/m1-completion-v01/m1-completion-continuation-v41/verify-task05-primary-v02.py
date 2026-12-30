"""Fresh saved-byte verification of Task5; never imports or runs product/model code."""
from pathlib import Path
import hashlib
import json
import re
import traceback

C = Path(__file__).resolve().parent
W = C.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
OUT = C / 'TASK05-PRIMARY-VERIFICATION-v02.json'
FLAGS = dict(R3_B='undetermined', user_final='not_run', approval_expanded=False, M1_complete=False)
checked = {}

def descriptor(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))

def projection(ref):
    return {key: ref[key] for key in ('record_ref', 'sha256', 'bytes')}

def verify(ref, *, snapshot=False):
    path = Path(ref['snapshot'] if snapshot else ref['record_ref'])
    raw = path.read_bytes()
    assert len(raw) == ref['bytes'], str(path)
    assert hashlib.sha256(raw).hexdigest() == ref['sha256'], str(path)
    key = str(path.resolve())
    row = dict(record_ref=key, sha256=ref['sha256'], bytes=ref['bytes'])
    assert key not in checked or checked[key] == row, 'Conflicting verified descriptors'
    checked[key] = row
    return raw

def read(ref):
    return json.loads(verify(ref).decode('utf-8'))

def flags(value, closed=False):
    for key, expected in FLAGS.items():
        assert value[key] == expected, key
    if closed:
        assert value['closed_trial_resume'] is False

def guard(ref, value=None):
    actual = read(ref)
    if value is not None:
        assert actual == value
    assert actual['forbidden_attempts'] == []
    for key in ('actual_model_calls', 'probe_calls', 'automatic_retries'):
        assert actual[key] == 0
    return actual

def main():
    pins_ref = descriptor(C / 'TASK05-PINS-v01.json')
    assert pins_ref['sha256'] == '576fe91b8abcf65ad293c6d5c51d4fc6fe59e1fccba159f5e6417f0016d56d17'
    pins = read(pins_ref)
    self_review = read(pins['self_review'])
    run = read(pins['final_full_run'])
    for value in (pins, self_review, run):
        flags(value, closed=True)
    assert pins['final_full_run'] == self_review['full_run']
    assert run['exit_code'] == 0
    expected_counts = dict(tests=123, **{'pass':123}, fail=0, cancelled=0, skipped=0, todo=0)
    assert run['counts'] == self_review['counts'] == expected_counts
    assert pins['counts'] == dict(current_source_count=64, external_pin_count=213, direct_external_import_count=65, runtime_manifest_file_count=544, phase_source_manifest_count=544, wiring_runtime_dependency_count=543)
    stdout = verify(run['stdout']).decode('utf-8')
    assert verify(run['stderr']) == b''
    assert len(re.findall(r'^ok \d+ - ', stdout, re.M)) == 123
    assert not re.search(r'^not ok ', stdout, re.M)
    for key, value in expected_counts.items():
        assert re.findall(r'^# ' + key + r' (\d+)$', stdout, re.M) == [str(value)]
    for key in ('actual_model_calls', 'probe_calls', 'automatic_retries'):
        assert run[key] == 0
    expected_tests = ['policy.test.mjs', 'f01-binding.test.mjs', 'prompt-wire.test.mjs',
                      'expectations.test.mjs', 'report.test.mjs', 'fullflow.test.mjs']
    assert sorted(Path(arg).name for arg in run['command'] if arg.endswith('.test.mjs')) == sorted(expected_tests)
    assert '--test-isolation=none' in run['command'] and '--test-reporter=tap' in run['command']
    assert any(arg.endswith('wholeflow-attribution-preflight-v01/tests/no-model.mjs') for arg in run['command'])

    assert len(run['guards']) == 4 and run['guards'] == pins['guards']
    assert pins['all_final_guard_records'] == self_review['all_final_guard_records']
    assert [row['ref'] for row in pins['all_final_guard_records']] == run['guards']
    assert any(Path(ref['record_ref']).parent.name == 'f01' for ref in run['guards'])
    for row in pins['all_final_guard_records']:
        guard(row['ref'], row['value'])
    assert run['source_snapshot'] == pins['current_sources'] == self_review['current_sources']
    assert len(pins['current_sources']) == 64 and len(pins['dependencies']) == 213
    for ref in pins['current_sources']:
        verify(ref)
        verify(ref, snapshot=True)
    for ref in pins['dependencies'] + pins['documents_and_helpers']:
        verify(ref)

    before = read(pins['before_snapshot'])
    assert pins['preserved'] == self_review['preserved'] == run['preserved']
    actual_changed = set()
    for ref in before['sources']:
        verify(ref, snapshot=True)
        if descriptor(ref['record_ref']) != projection(ref):
            actual_changed.add(Path(ref['record_ref']).relative_to(N).as_posix())
    assert actual_changed == {row['path'] for row in pins['changed_existing_files']}
    assert len(actual_changed) == 10
    assert len({ref['record_ref'] for ref in pins['current_sources']} - {ref['record_ref'] for ref in before['sources']}) == 24
    for row in pins['changed_existing_files']:
        verify(row['before'], snapshot=True)
        verify(row['after'])
        verify(row['diff'])
    for key in ('dependencies', 'documents', 'prior_test_evidence', 'original_sources', 'protected_task1', 'task03_originals', 'extra_originals'):
        assert len(before[key]) == pins['preserved'][key]
        for ref in before[key]:
            verify(ref)
            if 'snapshot' in ref:
                verify(ref, snapshot=True)
    prior = read(before['prior_pins'])
    assert {tuple(projection(r).values()) for r in before['sources']} == {tuple(projection(r).values()) for r in prior['current_sources']}
    assert {tuple(projection(r).values()) for r in before['dependencies']} == {tuple(projection(r).values()) for r in prior['dependencies']}
    verify(before['prior_final'])
    copied_originals = 0
    for ref in pins['original_snapshots']:
        for source in read(ref):
            verify(source)
            verify(source, snapshot=True)
            copied_originals += 1
    assert copied_originals == 25

    expected_runs = {'task05-red-001', 'task05-red-002', *('task05-green-%03d' % i for i in range(1, 8))}
    assert {row['label'] for row in pins['runs']} == expected_runs
    assert pins['runs'] == self_review['runs']
    for row in pins['runs']:
        saved = read(row['result'])
        assert saved['counts'] == row['counts'] and saved['exit_code'] == row['exit_code']
        assert saved['stdout'] == row['stdout'] and saved['stderr'] == row['stderr']
        text = verify(saved['stdout']).decode('utf-8')
        verify(saved['stderr'])
        for ref in saved['source_snapshot']:
            verify(ref, snapshot=True)
        for ref in saved['guards']:
            verify(ref)
        for record in row['all_available_guard_records']:
            assert read(record['ref']) == record['value']
        if row['label'] in ('task05-green-003', 'task05-green-005'):
            assert row['status'] == 'operator_stopped_incomplete'
            assert saved['exit_code'] == 4294967295 and saved['counts'] == {}
            assert not re.search(r'^# tests ', text, re.M)
            if row['label'] == 'task05-green-005':
                assert len(re.findall(r'^not ok \d+ - ', text, re.M)) == 2

    metadata = {name: read(ref) for name, ref in pins['phase_metadata'].items()}
    profile = metadata['profile.json']
    assert profile['final_wholeflow_closure'] is False and profile['actual_execution_authority'] is False
    source_rows = metadata['source-files.json']['files']
    assert len(source_rows) == 63
    listed = {str((N / row['path']).resolve()) for row in source_rows} | {str((N / 'source-files.json').resolve())}
    assert listed == {ref['record_ref'] for ref in pins['current_sources']}
    for row in source_rows:
        verify(dict(record_ref=str((N / row['path']).resolve()), sha256=row['sha256'], bytes=row['bytes']))
    manifest = metadata['source-manifest.json']['files']
    runtime = metadata['wiring/runtime-dependencies.json']['files']
    assert len(manifest) == 544 and len(runtime) == 543
    assert {tuple(projection(r).values()) for r in manifest} == {tuple(projection(r).values()) for r in runtime + [pins['phase_metadata']['wiring/runtime-dependencies.json']]}
    for ref in manifest:
        verify(ref)
    plan = metadata['prepared-plan.json']
    historical = read(plan['historical_source_plan'])
    assert len(plan['cases']) == 26 and len(plan['schedule']) == 156
    assert plan['cases'] == historical['cases'] and plan['schedule'] == historical['schedule']
    assert plan['preparation_only'] is True and plan['execution_authority'] is False
    flags(plan, closed=True)

    evidence = read(pins['evidence_index'])
    assert evidence['full_run'] == pins['final_full_run'] and len(evidence['flows']) == 5
    aggregates = {}
    for flow in evidence['flows']:
        evaluation = read(flow['evaluation'])
        base, report, sidecar = (read(flow[key]) for key in ('base_report', 'main_report', 'sidecar'))
        verify(flow['markdown'])
        for value in (evaluation, base, report, sidecar):
            flags(value)
        assert {key: value for key, value in report.items() if key != 'expectation_sidecar'} == base
        assert report['expectation_coverage'] == base['expectation_coverage']
        assert report['expectation_sidecar']['ref'] == flow['sidecar']
        assert sidecar['base_report'] == flow['base_report']
        assert [row['status'] for row in evaluation['rows']] == flow['states']
        assert report['unique_important_error_causes'] is None
        for ref in sidecar['consumed_refs']:
            verify(ref)
        aggregates[flow['kind']] = evaluation['actual_model_calls']
        assert evaluation['automatic_retries'] == 0
    assert aggregates['generic_format_failure'] is None
    assert all(value == 0 for key, value in aggregates.items() if key != 'generic_format_failure')
    collector = evidence['eligible_prior_pair_collector']
    read(collector['index'])
    guard(collector['guard']['ref'], collector['guard']['value'])
    assert {row['case_id'] for row in collector['proofs']} == {'P02', 'X01'}
    for row in collector['proofs']:
        sidecar = read(row['sidecar'])
        assert sidecar['checker']['applied']['eligible_fields'] == row['eligible_fields'] == 1
        assert sidecar['checker']['applied']['mismatches'] == row['mismatches'] == 1
        for ref in sidecar['consumed_refs']:
            verify(ref)
    verify(pins['collector_execution'])
    return dict(status='passed_primary_task05_saved_evidence_verification', pins=pins_ref,
                full_run=pins['final_full_run'], counts=expected_counts, stdout=run['stdout'], stderr=run['stderr'],
                guards=pins['guards'], source_count=64, external_pin_count=213, phase_manifest_count=544,
                before=pins['before_snapshot'], preserved=pins['preserved'], preserved_runs=9,
                incomplete_runs=['task05-green-003', 'task05-green-005'], changed_existing_files=10, new_source_files=24,
                saved_wholeflow_sets=5, derived_prior_pair_sidecars=2, product_aggregate_calls=aggregates,
                unique_verified_descriptors=len(checked), verified_descriptors=list(checked.values()),
                product_tests_rerun=False, no_product_imports=True, semantic_accuracy_verified=False,
                actual_model_calls=0, probe_calls=0, automatic_retries=0, final_wholeflow_closure=False,
                closed_trial_resume=False, **FLAGS)

if __name__ == '__main__':
    assert not OUT.exists(), 'Never overwrite a verification attempt'
    try:
        result = main()
    except Exception as error:
        result = dict(status='failed_primary_task05_saved_evidence_verification', error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc(), product_tests_rerun=False,
                      no_product_imports=True, actual_model_calls=0, probe_calls=0, automatic_retries=0, **FLAGS)
    with OUT.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'counts', 'source_count', 'external_pin_count', 'error') if key in result}))
    raise SystemExit(0 if result['status'].startswith('passed_') else 1)
