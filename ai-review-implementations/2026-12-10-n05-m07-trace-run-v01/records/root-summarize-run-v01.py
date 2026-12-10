"""Read-only post-run cross-check; write new summary records, never retry."""
from pathlib import Path
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
SESSION = ROOT / 'records/actual-md-session-v01'
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
def create(name, value):
    with (ROOT / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

plan = read(ROOT / 'plan/actual-md-plan.json')
result = read(SESSION / 'result.json')
issues = []
checks = []
def check(label, value):
    checks.append({'id': label, 'passed': bool(value)})
    if not value:
        issues.append(label)
check('fixed_schedule', [r['cell_id'] for r in result['state']['cells']] == [r['cell_id'] for r in plan['schedule']])
check('protected_state_unchanged', result['protected_state'] == plan['protected_state'])
check('final_protection', result['final_protection_complete'] is True)
check('no_model_readiness_upgrade', result['next_actual_evaluation_ready'] is False)
expected_names = [n for f in plan['files'] for n in f['expected_names']]
cells = []
for state in result['state']['cells']:
    cell_id = state['cell_id']
    directory = SESSION / 'cells' / cell_id
    if state['status'] == 'not_run':
        cells.append({'cell_id': cell_id, 'mode': state['mode'], 'status': 'not_run', 'valid': False})
        continue
    initial = read(directory / 'audit-initial.json')
    audit = read(directory / 'audit-at-close.json')
    outer = read(directory / 'outer/result.json')
    stdout = (directory / 'outer/stdout.log').read_bytes()
    stderr = (directory / 'outer/stderr.log').read_bytes()
    tap = stdout.decode('utf-8')
    names = re.findall(r'^ok \d+ - (.+)$', tap, re.M)
    summary = {key: float(value) if '.' in value else int(value)
               for key, value in re.findall(r'^# (tests|pass|fail|cancelled|skipped|todo|duration_ms) ([0-9.]+)\s*$', tap, re.M)}
    check(cell_id + ':raw_stdout_pin', pin(stdout) == outer['stdout'])
    check(cell_id + ':raw_stderr_pin', pin(stderr) == outer['stderr'])
    check(cell_id + ':audit_raw_summary', all(audit['tap']['summary'].get(k) == v for k, v in summary.items()))
    if audit['execution_outcome'] == 'passed':
        check(cell_id + ':43_exact_names', sorted(names) == sorted(expected_names) and len(set(names)) == 43)
        check(cell_id + ':43_pass_no_skip', summary.get('pass') == 43 and all(summary.get(k) == 0 for k in ['fail', 'cancelled', 'skipped', 'todo']))
        check(cell_id + ':parent_normal', all(outer[k]['code'] == 0 and outer[k]['signal'] is None for k in ['exit', 'close']))
        check(cell_id + ':4_files_normal', len(audit['lifecycle']['file_lifetimes']) == 4 and all(r['normal'] for r in audit['lifecycle']['file_lifetimes']))
    peer_windows = []
    peers = [r for r in audit['lifecycle']['file_lifetimes'] if r['role'] == 'peer']
    for w in audit['exposure_audit']['windows']:
        spanning = [p['pid'] for p in peers if int(p['start_ns']) <= int(w['start_ns']) and int(p['end_ns']) >= int(w['end_ns'])]
        check(cell_id + ':' + w['test_name'] + ':spanning', sorted(spanning) == sorted(w['fully_spanning_peer_pids']))
        peer_windows.append({'name': w['test_name'], 'fully_spanning_peers': len(spanning),
                             'duration_ms': (int(w['end_ns']) - int(w['start_ns'])) / 1_000_000})
    check(cell_id + ':closure_consistent', state['can_continue'] == (initial['can_continue'] and audit['can_continue']))
    cells.append({'cell_id': cell_id, 'mode': state['mode'], 'status': state['status'],
                  'execution_outcome': audit['execution_outcome'], 'valid': state['can_continue'],
                  'common_evidence': audit['common_evidence_status'], 'detail_trace': audit['detail_trace_status'],
                  'exposure': audit['exposure'], 'tap': summary, 'windows': peer_windows,
                  'file_processes': len(audit['lifecycle']['file_lifetimes']),
                  'parent_exit': outer['exit']['code'], 'parent_close': outer['close']['code'],
                  'preservation_complete': audit['preservation']['complete'],
                  'capture_complete': audit['capture']['complete'],
                  'audit_path': str((directory / 'audit-at-close.json').relative_to(ROOT)).replace('\\', '/')})
check('actual_count', result['actual_comparison_cells'] == len([c for c in cells if c['status'] != 'not_run']))
check('conditional_next', all(cells[i-1]['valid'] for i in range(1, len(cells)) if cells[i]['status'] != 'not_run'))
manifest = read(ROOT / 'records/source-preservation-before-v01.json')
source = Path(manifest['source'])
source_long = Path('\\\\?\\' + str(source.resolve()))
preservation_issues = []
expected_paths = {r['path'] for r in manifest['files']}
for row in manifest['files']:
    data = (source_long / row['path']).read_bytes()
    if pin(data) != {k: row[k] for k in ['bytes', 'sha256']}:
        preservation_issues.append({'path': row['path'], 'issue': 'changed'})
actual_paths = {str((Path(d) / n).relative_to(source_long)).replace('\\', '/')
                for d, _, files in os.walk(source_long) for n in files}
preservation_issues += [{'path': p, 'issue': 'added_or_missing'} for p in sorted(expected_paths ^ actual_paths)]
check('entire_previous_original_preserved', not preservation_issues)
preservation = {'status': 'passed' if not preservation_issues else 'failed', 'files': len(expected_paths),
                'source': str(source), 'issues': preservation_issues}
create('records/root-source-preservation-after-run-v01.json', preservation)
lock = read(ROOT / 'plan/connection-source-pins.json')
check('source_lock_unchanged', pin((ROOT / 'plan/connection-source-pins.json').read_bytes())['sha256'] == result['session']['source_pins_sha256'] if 'source_pins_sha256' in result['session'] else pin((ROOT / 'plan/connection-source-pins.json').read_bytes())['sha256'] == 'babed4a52037596ac5c58f2b3c3f51d85994e94a1cb4e86284fa861146180ee7')
for row in lock['files']:
    check('source:' + row['path'], pin((ROOT / row['path']).read_bytes()) == {k: row[k] for k in ['bytes', 'sha256']})
local = read(ROOT / 'records/approved-actual-md-local-validation.json')
facts = {'schema_version': 'M07-MD-ACTUAL-RUN-PUBLIC-SUMMARY-0.1', 'as_of': '2026-12-10',
         'result_status': result['status'], 'actual_cells': result['actual_comparison_cells'],
         'valid_cells': sum(c['valid'] for c in cells), 'planned_cells': 4, 'unique_test_names': 43,
         'observed_test_executions': sum(c.get('tap', {}).get('tests', 0) for c in cells),
         'passed_test_executions': sum(c.get('tap', {}).get('pass', 0) for c in cells),
         'cells': cells, 'local_unique_checks': local['unique_local_tests_supported'],
         'source_pin_files': len(lock['files']), 'previous_original_files_preserved': preservation['files'],
         'post_run_crosscheck_passed': not issues, 'post_run_check_count': len(checks),
         'final_protection_complete': result['final_protection_complete'],
         'execution_authorized_for_this_consumed_run': True, 'reservation_consumed': True,
         'automatic_retries': 0, 'replacement_cells': 0,
         'model_evaluations': 0, 'provider_calls_in_fixed_path': 0, 'external_transport_probes': 0,
         'network_wide_observation_performed': False, 'full95_executions': 0, 'old_C_reexecutions': 0,
         'original_failure_cause': 'undetermined', 'protected_state': result['protected_state']}
create('records/root-post-run-crosscheck-v01.json', {'status': 'passed' if not issues else 'failed', 'checks': checks, 'issues': issues})
create('actual-run-evidence-summary-v01.json', facts)
print(json.dumps({k:v for k,v in facts.items() if k != 'protected_state'}, ensure_ascii=False))
raise SystemExit(0 if not issues else 1)
