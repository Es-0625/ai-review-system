"""Read-only audit of the preserved P2 attempt. Never starts test processes."""
from pathlib import Path, PureWindowsPath
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import hashlib
import json
import os
import re

root = Path(__file__).resolve().parents[1]
workspace = root.parents[1]
records = root / 'records/run-v01'
base = workspace / 'ai-review-implementations/n05-aux-p2-v01'
run = base / 'records/p2-v01/process-run-01'


def ext(p):
    s = str(p.resolve())
    return Path(s if s.startswith('\\\\?\\') else '\\\\?\\' + s) if os.name == 'nt' else p


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(p):
    return json.loads(ext(p).read_text(encoding='utf-8'))


def write(p, v):
    with p.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(v, f, ensure_ascii=False, indent=2)
        f.write('\n')


def fingerprint(p, relative_to):
    b = ext(p).read_bytes()
    return {'path': p.relative_to(relative_to).as_posix(), 'bytes': len(b), 'sha256': sha(b)}


def verify(row):
    b = ext(workspace / row['path']).read_bytes()
    assert len(b) == row['bytes'] and sha(b) == row['sha256'], row['path']


before = read(records / 'preservation-before.json')
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(verify, before['files']))
for a in before['aliases']:
    p = workspace / a['path']
    assert (p.is_symlink() or p.is_junction()) and os.readlink(p) == a['target']

coordinates = read(records / 'run-coordinates.json')
plan_bytes = (base / coordinates['plan']['path']).read_bytes()
assert sha(plan_bytes) == coordinates['plan']['sha256']
plan = json.loads(plan_bytes)
for row in plan['required_files']:
    b = ext(base / row['path']).read_bytes()
    assert len(b) == row['bytes'] and sha(b) == row['sha256'], row['path']
for name in ['node', 'python']:
    assert sha(ext(Path(plan[name]['path'])).read_bytes()) == plan[name]['sha256']
auth_bytes = (base / coordinates['authorization']['path']).read_bytes()
assert sha(auth_bytes) == coordinates['authorization']['sha256']
auth = json.loads(auth_bytes)
assert auth['approved'] is True and auth['case_ids'] == plan['case_ids']
assert auth['plan_sha256'] == coordinates['plan']['sha256']
assert sha((workspace / auth['source_ref']).read_bytes()) == auth['source_sha256']

summary = read(run / 'summary.json')
assert summary['evidence_origin'] == 'actual_local_process_execution'
assert [r['case_id'] for r in summary['outcomes']] == plan['case_ids']
assert summary['automatic_retries'] == 0 and summary['actual_model_calls'] == 0
assert summary['R3_B'] == 'undetermined' and summary['approval_expanded'] is False
assert summary['approval_ids_only'] == ['DEC01', 'DEC02', 'DEC03']
assert summary['user_final_semantic_review'] == 'not_run'
assert summary['P3'] == summary['P4'] == 'not_run'
assert summary['M1'] == 'incomplete' and summary['full_proof_issued'] is False
rows, raw_references = [], []
for case, outcome in zip(plan['cases'], summary['outcomes']):
    cid = case['id']
    d = run / cid
    collected = read(d / 'collected.json')
    job = read(d / 'job-summary.json')
    expected = read(base / case['expectation_ref']['path'])
    result = read(d / 'case-result.json') if (d / 'case-result.json').exists() else None
    assert collected['job'] == job
    for ref in collected['raw']:
        p = (d / ref['path']).resolve()
        assert p.is_relative_to(d.resolve())
        b = p.read_bytes()
        assert len(b) == ref['bytes'] and sha(b) == ref['sha256'], str(p)
        raw_references.append({'case_id': cid, **ref})
    # No replay, reclassification or replacement of the external verdict.
    errors = outcome.get('errors', [])
    outer_file = d / 'outer-assessment.json'
    if outer_file.exists():
        outer = read(outer_file)
        assert outer['status'] == outcome['status'] and outer['errors'] == errors
        assert outer['case_result_sha256'] == sha((d / 'case-result.json').read_bytes())
    else:
        assert result is None and outcome['error']['code'] == 'ENOENT'
    images = Counter(PureWindowsPath(p['image']).name.lower() for p in job['processes'])
    assert sum(images.values()) == job['total_processes']
    spec = (d / 'raw.spec.txt').read_text('utf-8')
    environment_mismatch = None
    if result is None:
        actual = re.search(r"\+\s+key_names_sha256: '([0-9a-f]{64})'", spec)
        wanted = re.search(r"-\s+key_names_sha256: '([0-9a-f]{64})'", spec)
        assert actual and wanted and actual[1] != wanted[1]
        assert wanted[1] == case['environment']['key_names_sha256']
        environment_mismatch = {'expected_sha256': wanted[1], 'actual_sha256': actual[1],
                                'individual_key_difference': 'not_recorded',
                                'protocol_scenario': 'not_reached'}
    aux = collected.get('auxiliary_evidence', [])
    refs = [fingerprint(d / n, d) for n in ['input.json', 'job-summary.json', 'collected.json',
            'raw.spec.txt', 'raw.stderr.txt', 'native-events.jsonl', 'case-result.json',
            'outer-assessment.json'] if (d / n).exists()]
    rows.append({'case_id': cid, 'mode': case.get('mode'), 'profile': case['environment']['profile'],
        'external_status': outcome['status'], 'external_expectation': outcome['outer_expectation'],
        'external_errors': errors, 'external_exception': outcome.get('error', {}).get('code'),
        'native_counts': collected['counts'], 'collection_status': collected['status'],
        'collection_errors': [e['code'] for e in collected['errors']],
        'expected_collection_status': expected['expected_collection_status'],
        'expected_job_processes': expected['expected_job_processes'],
        'observed_job_processes': job['total_processes'], 'observed_image_counts': dict(sorted(images.items())),
        'job_assigned_before_resume': job['assigned_before_resume'], 'job_kill_on_close': job['kill_on_close'],
        'job_root_exit_code': job['root_exit_code'], 'job_complete': job['owned_tree_observation_complete'],
        'job_quiescent': job['quiescent'], 'job_active_processes': job['active_processes'],
        'job_intervention_count': len(job['interventions']), 'job_errors': job['errors'],
        'safety': outcome['safety'], 'case_result_present': result is not None,
        'outer_assessment_present': outer_file.exists(),
        'host_assertions': result['host_assertions'] if result else 'not_reported',
        'local_child_spawn_observed': result.get('spawn_observed') if result else None,
        'local_child_spawn_error': result.get('spawn_error') if result else None,
        'local_child_close': result.get('close') if result else None,
        'local_child_kill_calls': result.get('kill_calls') if result else None,
        'journal_status': result.get('journal', {}).get('status') if result else None,
        'journal_storage_errors': result.get('journal', {}).get('errors', []) if result else [],
        'auxiliary_evidence_statuses': [a['evidence_status'] for a in aux],
        'auxiliary_functional_statuses': [a['functional']['status'] for a in aux],
        'environment_mismatch': environment_mismatch,
        'max_listeners_warning_count': (d / 'raw.stderr.txt').read_text('utf-8').count('MaxListenersExceededWarning'),
        'raw_references_checked': len(collected['raw']), 'private_evidence_fingerprints': refs})

run_files = []
for d, dirs, files in os.walk(run, followlinks=False):
    for name in dirs:
        p = Path(d) / name
        assert not p.is_symlink() and not p.is_junction(), str(p)
    for name in files:
        p = Path(d) / name
        assert not p.is_symlink()
        run_files.append(fingerprint(p, workspace))
frozen = run_files + [fingerprint(base / coordinates['authorization']['path'], workspace),
                      fingerprint(workspace / auth['source_ref'], workspace)]
write(records / 'actual-run-seal.json', {'scope': 'actual run directory plus exact run authorization and its source',
      'files': sorted(frozen, key=lambda r: r['path']), 'file_count': len(frozen),
      'bytes': sum(r['bytes'] for r in frozen)})
write(records / 'preservation-after.json', {'status': 'passed', 'original_files_unchanged': len(before['files']),
      'original_bytes_unchanged': before['bytes'], 'original_aliases_unchanged': len(before['aliases']),
      'fixed_dependency_files_verified': len(plan['required_files']), 'candidate_modified': False,
      'plan_unchanged': True, 'runtimes_unchanged': True, 'actual_run_seal': fingerprint(records / 'actual-run-seal.json', root),
      'actual_run_files': len(run_files), 'collection_raw_references_verified': len(raw_references)})
write(records / 'raw-reference-audit.json', {'status': 'passed', 'references': raw_references})

fresh = read(run / 'environment-preflight/environment.json')
driver = read(records / 'execution-driver.json')
aggregate = {'execution_attempts': summary['actual_reproduction_cases_requested'],
    'owned_runs_started': summary['actual_reproduction_cases_started'],
    'native_tests': sum(r['native_counts']['test_count'] for r in rows),
    'native_passed': sum(r['native_counts']['passed'] for r in rows),
    'native_failed': sum(r['native_counts']['failed'] for r in rows),
    'external_passed': sum(r['external_status'] == 'passed' for r in rows),
    'external_failed': sum(r['external_status'] == 'failed' for r in rows),
    'collection_status_counts': dict(sorted(Counter(r['collection_status'] for r in rows).items())),
    'safety_settled': sum(r['safety'] == 'settled' for r in rows),
    'job_observed_process_entries': sum(r['observed_job_processes'] for r in rows),
    'local_fixture_children_spawned': sum(r['local_child_spawn_observed'] is True for r in rows),
    'missing_case_reports': sum(not r['case_result_present'] for r in rows),
    'missing_outer_reports': sum(not r['outer_assessment_present'] for r in rows),
    'warning_cases': sum(r['max_listeners_warning_count'] > 0 for r in rows)}
evidence = {'schema_version': 'N05-AUX-P2-ACTUAL-RUN-REPORT-0.1', 'status': summary['status'],
    'evidence_origin': summary['evidence_origin'], 'current_plan': coordinates['plan'],
    'actual_output_relative_path': coordinates['output'], 'repeats_per_case': 1, 'concurrency': 1,
    'actual_model_calls': 0, 'automatic_retries': 0, 'candidate_modified': False,
    'fixed_expectations_modified': False, 'results_rewritten': False,
    'runtime': {n: {k: v for k, v in plan[n].items() if k != 'path'} for n in ['node', 'python']},
    'fresh_environment_preflight': {k: fresh[k] for k in ['status', 'platform', 'pointer_bits', 'empty_job_probe',
         'journal_fault_probe', 'process_assignment_tested', 'fixture_processes_started', 'model_calls', 'errors']},
    'driver': {k: driver[k] for k in ['status', 'exit_code', 'elapsed_seconds', 'automatic_retry']},
    'aggregate': aggregate, 'cases': rows,
    'continuation': {'actual_stop_reason': summary['stop_reason'],
        'boundary_failures_recorded_by_runner': summary['boundary_failures'],
        'binding_stop_rule_fulfilled': False,
        'observed_gap': 'R03/R04 environment-binding assertions precede report creation; generic collection codes and missing case-result do not trigger the binding stop matcher. R04-R08 were started after R03.',
        'subsequent_cases_retroactively_marked_not_run': False},
    'preservation': {'original_files_unchanged': len(before['files']), 'original_bytes_unchanged': before['bytes'],
        'original_aliases_unchanged': len(before['aliases']), 'fixed_dependencies_verified': len(plan['required_files']),
        'actual_run_files': len(run_files), 'actual_run_bytes': sum(r['bytes'] for r in run_files),
        'collection_raw_references_verified': len(raw_references),
        'local_actual_run_seal_sha256': sha((records / 'actual-run-seal.json').read_bytes())},
    'diagnosis_limits': ['Per-stage inherited environment key lists were not captured; the differing key is unknown.',
        'conhost.exe entries are observed Job members, not retrospectively trusted exceptions.',
        'R03/R04 target protocol scenarios were not reached.',
        'One attempt per case does not establish repeated consistency.',
        'MaxListenersExceededWarning appeared in 8 cases; no memory-leak diagnosis or causal conclusion was made.'],
    'P2': 'failed', 'P3': 'not_run', 'P4': 'not_run', 'M1': 'incomplete',
    'R3_B': 'undetermined', 'approval_ids_only': ['DEC01', 'DEC02', 'DEC03'],
    'approval_expanded': False, 'user_final_semantic_review': 'not_run', 'full_proof_issued': False}
write(root / 'p2-actual-evidence-v01.json', evidence)
write(root / 'analysis-source-snapshot-v01.json', {'scope': 'read-only analysis and execution wrapper fingerprints; raw inputs remain local',
      'published_source': [fingerprint(Path(__file__).resolve(), root)],
      'private_execution_wrapper_fingerprints': [fingerprint(records / n, root) for n in ['prepare-run.py', 'execute-once.py']]})
print(json.dumps({'status': 'audit_passed', 'actual_run_status': evidence['status'], 'aggregate': aggregate,
                 'preservation': evidence['preservation']}, ensure_ascii=False))
