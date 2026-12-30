"""Verify one primary-host Task 3 run from raw evidence; never rerun tests."""
from pathlib import Path
import hashlib
import json
import re
import sys

C = Path(__file__).resolve().parent
W = C.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
run_file = N / 'local-checks/task03-fix-green-003/result.json'
out_file = C / 'TASK03-PRIMARY-VERIFICATION-v02.json'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def pin(p):
    p = Path(p).resolve()
    raw = p.read_bytes()
    return {'record_ref': str(p), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
def verify(ref, p=None):
    actual = pin(p or ref['record_ref'])
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes'], actual['record_ref']
    return actual
result = {'schema_version': 'M1-TASK03-PRIMARY-VERIFICATION-0.2', 'status': 'failed',
          'actual_model_calls': 0, 'probe_calls': 0, 'automatic_retries': 0,
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
          'M1_complete': False, 'closed_trial_resume': False}
try:
    r = read(run_file)
    expected = {'tests': 64, 'pass': 64, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
    stdout = Path(verify(r['stdout'])['record_ref']).read_text(encoding='utf-8')
    verify(r['stderr'])
    assert r['exit_code'] == 0 and r['stderr']['bytes'] == 0
    counts = {k: int(v) for k, v in re.findall(r'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)\s*$', stdout, re.M)}
    assert counts == r['counts'] == expected
    assert '--test-reporter=tap' in r['command'] and '--test-isolation=none' in r['command']
    preload = r['command'][r['command'].index('--import') + 1]
    assert preload == (N.parent / 'wholeflow-attribution-preflight-v01/tests/no-model.mjs').as_uri()
    assert r['command'][-3:] == [str(N / 'tests' / name) for name in ['policy.test.mjs', 'f01-binding.test.mjs', 'prompt-wire.test.mjs']]
    guard_ref = verify(r['guard'])
    assert Path(guard_ref['record_ref']).parent == Path(r['environment']['TASK03_PROOF_DIR'])
    guard = read(guard_ref['record_ref'])
    assert guard['forbidden_attempts'] == []
    for key in ['actual_model_calls', 'probe_calls', 'automatic_retries']:
        assert guard[key] == 0
    assert guard['synthetic_semantics_are_not_natural_language_accuracy'] is True
    prior_file = N / 'local-checks/task03-fix-green-004/result.json'
    prior = read(prior_file)
    assert prior['counts'] == expected and prior['exit_code'] == 0
    for ref in prior['source_snapshot']:
        verify(ref, ref['snapshot'])
    prior_sources = {x['record_ref']: (x['sha256'], x['bytes']) for x in prior['source_snapshot']}
    current_sources = {}
    for ref in r['source_snapshot']:
        verify(ref)
        verify(ref, ref['snapshot'])
        current_sources[ref['record_ref']] = (ref['sha256'], ref['bytes'])
    assert current_sources == prior_sources and len(current_sources) == 34
    manifest = read(N / 'source-files.json')
    assert manifest['final_wholeflow_closure'] is False
    manifested = {str((N / ref['path']).resolve()): (ref['sha256'], ref['bytes']) for ref in manifest['files']}
    assert len(manifested) == 33
    assert {k: v for k, v in current_sources.items() if Path(k).name != 'source-files.json'} == manifested
    before_file = C / 'TASK03-before-v01/before.json'
    before = read(before_file)
    for group, count in [('original_sources', 49), ('protected_task1', 4), ('task03_originals', 68)]:
        assert len(before[group]) == count
        for ref in before[group]:
            verify(ref)
            verify(ref, ref['snapshot'])
    assert len(before['current_sources']) == 19
    for ref in before['current_sources']:
        verify(ref, ref['snapshot'])
    old_task3 = read(N / 'local-checks/task03-green-003/result.json')
    assert old_task3['counts']['tests'] == old_task3['counts']['pass'] == 59
    assert old_task3['exit_code'] == 0 and len(old_task3['source_snapshot']) == 34
    for ref in old_task3['source_snapshot']:
        verify(ref, ref['snapshot'])
    initial_failure = read(N / 'local-checks/task03-green-001/result.json')
    assert initial_failure['exit_code'] != 0
    assert initial_failure['counts']['tests'] == 59
    assert initial_failure['counts']['pass'] == 55 and initial_failure['counts']['fail'] == 4
    verify(initial_failure['stdout'])
    verify(initial_failure['stderr'])
    result['original_task3_source_snapshots_preserved'] = 34
    result['initial_task3_failure_preserved'] = True
    result['prior_59_pass_does_not_prove_new_enum_mapping'] = True
    fix_before_file = C / 'TASK03-fix-before-v01/before.json'
    fix_before = read(fix_before_file)
    assert len(fix_before['sources']) == 34 and len(fix_before['extra_originals']) == 3
    for ref in fix_before['sources']:
        verify(ref, ref['snapshot'])
    for ref in fix_before['extra_originals']:
        verify(ref)
        verify(ref, ref['snapshot'])
    for ref in fix_before['prior_documents']:
        verify(ref)
    result['fix_before'] = pin(fix_before_file)
    result['extra_originals_preserved'] = 3
    deps = read(N / 'dependency-files.json')['files']
    for ref in deps: verify(ref)
    assert len(deps) == 64
    for key, value in {'actual_model_calls': 0, 'probe_calls': 0, 'automatic_retries': 0,
                       'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
                       'M1_complete': False, 'closed_trial_resume': False}.items():
        assert r[key] == value
    result.update(status='passed_primary_task03_verification', counts=counts,
                  local_run=pin(run_file), prior_final_run=pin(prior_file),
                  before=pin(before_file), stdout=verify(r['stdout']), stderr=verify(r['stderr']),
                  guard=guard_ref, current_source_count=34, external_pin_count=64,
                  originals_preserved=49, protected_task1_preserved=4, task03_originals_preserved=68,
                  prior_task02_source_snapshots_preserved=19,
                  source_manifest=pin(N / 'source-files.json'),
                  all_source_snapshots_match=True, same_sources_as_implementer_final=True,
                  preservation_groups_overlap=True, test_runs_are_overlapping_not_added=True,
                  semantic_accuracy='not_established_by_local_tests')
except Exception as error:
    result['error'] = {'type': type(error).__name__, 'message': str(error)}
with out_file.open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: result.get(k) for k in ['status', 'counts', 'current_source_count', 'external_pin_count', 'error']}, ensure_ascii=False))
sys.exit(0 if result['status'] == 'passed_primary_task03_verification' else 1)
