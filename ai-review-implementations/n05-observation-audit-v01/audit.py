"""Read-only historical evidence audit. Never starts a product, Node or model run.

Run from the workspace: python -X utf8 <this file> prepare|analyze|verify
Each phase writes exclusive new files. Original evidence is required locally.
The public repository omits that evidence; this is not a standalone reproduction.
"""
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
WORK = OUT.parent.parent
OLD = WORK / 'ai-review-implementations/n05-formal-v01'
NEW = WORK / 'ai-review-implementations/n05-observer-connection-v01'
FULL = OLD / 'records/formal-v01/actual-formal-01/full'
REC = OUT / 'records/gap-audit-v01'
REC.mkdir(parents=True, exist_ok=True)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.resolve().relative_to(WORK).as_posix()


def write(path, data):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def selected():
    roots = [OLD / 'candidate', NEW / 'candidate', FULL,
             OLD / 'records/runtime-tests', OLD / 'records/transport-cases',
             OLD / 'records/live-connection-v01/latency-tests',
             OLD / 'records/v03-tests/case-mqyrZC/copy/records',
             NEW / 'records/connection-v01/local-run-01']
    paths = {p for root in roots for p in root.rglob('*') if p.is_file()}
    paths.update([NEW / 'observer-connection-evidence-v01.json',
                  NEW / 'START-HERE-observer-connection-v01.md',
                  NEW / 'results-and-remaining-observer-connection-v01.md',
                  OLD / 'formal-evidence-summary-v01.json',
                  OLD / 'results-and-remaining-formal-v01.md'])
    return sorted(paths)


def manifest():
    files = [{'path': rel(p), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in selected()]
    return {'scope': 'selected prior source, full failure, invocation families and prior 71-test evidence; not entire workspace',
            'files': files, 'file_count': len(files), 'bytes': sum(x['bytes'] for x in files)}


def analyze():
    assert (REC / 'preservation-before.json').is_file(), 'prepare must run first'
    c, j, common = [read(FULL / name) for name in ['collected.json', 'job-summary.json', 'common-report.json']]
    raw_checks = [{'path': x['path'], 'valid': (FULL / x['path']).is_file() and sha(FULL / x['path']) == x['sha256'] and (FULL / x['path']).stat().st_size == x['bytes']} for x in c['raw']]
    assert all(x['valid'] for x in raw_checks)
    contexts = {p.name: lines(p) for p in FULL.glob('context-*.jsonl')}
    mains = {rows[0]['pid']: (name, rows) for name, rows in contexts.items() if rows[0].get('thread_id') == 0}
    processes = {p['pid']: p for p in j['processes']}
    children = collections.defaultdict(list)
    for pid, (name, rows) in mains.items():
        children[rows[0].get('parent_pid')].append(pid)
    errors = [e for e in c['errors'] if e['code'] in ['HOST_EXIT_OR_OBSERVER_MISSING', 'NODE_DESCENDANT_CONTEXT_MISSING']]
    assert collections.Counter(e['code'] for e in errors) == {'HOST_EXIT_OR_OBSERVER_MISSING': 4, 'NODE_DESCENDANT_CONTEXT_MISSING': 46}
    aux_pids = {pid for a in c['auxiliary_controls'] for pid in a['pids']}
    rows = []
    for e in errors:
        pid = int(re.search(r'context-(\d+)-', e['detail'])[1]) if isinstance(e['detail'], str) else e['detail']
        p = processes[pid]
        own = mains.get(pid)
        row = {'original_error': e['code'], 'pid': pid,
               'kernel': {k: p[k] for k in ['created_ms', 'exit_ms', 'exit_code', 'exit_observation']},
               'own_context': own[0] if own else None,
               'parent_pid': own[1][0]['parent_pid'] if own else None,
               'observed_child_pids': sorted(children[pid]),
               'explicit_auxiliary_control': pid in aux_pids,
               'historical_error_resolved': False, 'exact_new_scenario_execution': 'not_run'}
        if e['code'] == 'HOST_EXIT_OR_OBSERVER_MISSING':
            start = own[1][0]
            assert len(own[1]) == 1 and start['event'] == 'context_start'
            instruction = next(a for a in start['argv'] if a.startswith('model_instructions_file='))
            artifact = Path(json.loads(instruction.split('=', 1)[1])).parent
            inv, transport = read(artifact / 'invocation.json'), read(artifact / 'transport.json')
            assert inv['args'] == start['argv'][1:] and inv['executable'] == start['argv'][0]
            parent_root = mains[start['parent_pid']][1][0]['root_file']
            row.update({'group': 'transport_context_start_without_exit', 'artifact': rel(artifact),
                        'parent_source': rel(Path(parent_root)), 'scenario': start['argv'][2],
                        'binding': 'exact context argv equals invocation; instructions file identifies artifact',
                        'transport_status': transport['status'], 'transport_error': transport['error'],
                        'transport_exit_code': transport['exit_code'],
                        'synthetic_dispatch_count': transport['turn_start_dispatch_count'],
                        'stop_intent_pid_result_recorded': False,
                        'current_nested_observer_applicability': 'different transport spawn and cleanup path'})
        elif children[pid]:
            assert pid == 21984 and children[pid] == [28280]
            child = mains[28280][1][0]
            copy_root = Path(child['root_file']).parents[2]
            ready_files = list((copy_root / 'records/test-runs').glob('readiness-child-ready-*.json'))
            assert len(ready_files) == 1
            ready = read(ready_files[0])
            assert ready['command'][-1] == child['root_file'] and ready['passed'] == 1 and ready['exit_code'] == 0
            launchers = [(p, rs[0]) for p, (n, rs) in mains.items() if (rs[0].get('root_file') or '') == str(copy_root / 'candidate/scripts/run-tests.mjs')]
            assert len(launchers) == 1
            launcher_pid, launcher = launchers[0]
            row.update({'group': 'nested_test_parent_same_patched_cli', 'child_source': rel(Path(child['root_file'])),
                        'artifact': rel(ready_files[0]), 'linked_launcher_pid': launcher_pid,
                        'launcher_parent_pid': launcher['parent_pid'],
                        'binding': 'child directly names target parent; unique sentinel command and copied CLI path link the route; direct launcher-to-target PID edge unavailable',
                        'current_nested_observer_applicability': 'same CLI mechanism patched; exact copied-readiness scenario not reexecuted'})
        else:
            row.update({'group': 'unlinked_node_context_missing',
                        'binding': 'kernel PID and exit only; no context, observed child or explicit auxiliary control',
                        'current_nested_observer_applicability': 'not established'})
        assert not row['explicit_auxiliary_control']
        rows.append(row)
    assert len(rows) == len({r['pid'] for r in rows}) == 50
    groups = dict(collections.Counter(r['group'] for r in rows))
    assert groups == {'transport_context_start_without_exit': 4, 'nested_test_parent_same_patched_cli': 1, 'unlinked_node_context_missing': 45}
    inventory = []
    for family in ['records/runtime-tests', 'records/transport-cases', 'records/live-connection-v01/latency-tests']:
        for path in sorted((OLD / family).rglob('invocation.json')):
            inv = read(path)
            tp = path.with_name('transport.json')
            transport = read(tp) if tp.is_file() else None
            script = next(a for a in inv['args'] if a.endswith('.mjs'))
            stdout = path.with_name('stdout.raw.jsonl')
            inventory.append({'family_directory': family, 'path': rel(path), 'sha256': sha(path),
                              'server': Path(script).name, 'scenario': inv['args'][1],
                              'spawn_count': transport['spawn_count'] if transport else None,
                              'transport_summary': 'present' if transport else 'directory_instead_of_file' if tp.is_dir() else 'missing',
                              'stdout_nonempty': stdout.is_file() and stdout.stat().st_size > 0,
                              'invocation_has_pid': any('pid' in k.lower() for k in inv),
                              'transport_has_pid': any('pid' in k.lower() for k in transport) if transport else False})
    assert len(inventory) == 50 and not any(x['invocation_has_pid'] or x['transport_has_pid'] for x in inventory)
    families = []
    for server in sorted({i['server'] for i in inventory}):
        found = [i for i in inventory if i['server'] == server]
        families.append({'server': server, 'invocations': len(found), 'spawn_one_records': sum(i['spawn_count'] == 1 for i in found),
                         'spawn_zero_records': sum(i['spawn_count'] == 0 for i in found),
                         'missing_summary_with_stdout': sum(i['spawn_count'] is None and i['stdout_nonempty'] for i in found),
                         'per_pid_binding': 'unavailable except four context-linked transport cases'})
    compared = ['test/m07-copy-readiness.test.mjs', 'test/m07-latency-transport.test.mjs', 'test/transport-live.test.mjs',
                'test/p3c-runtime.test.mjs', 'test/m07-latency-runtime-fixtures.mjs', 'transport/appserver.mjs',
                'transport-latency-v01/appserver.mjs', 'acceptance-v02/observe.mjs', 'acceptance-v02/job-guard.py',
                'scripts/run-tests.mjs', 'scripts/run-tests-latency-v01.mjs']
    compare = [{'path': f, 'old_sha256': sha(OLD / 'candidate' / f), 'current_sha256': sha(NEW / 'candidate' / f),
                'equal': sha(OLD / 'candidate' / f) == sha(NEW / 'candidate' / f)} for f in compared]
    prior = read(NEW / 'observer-connection-evidence-v01.json')
    assert prior['counts']['passed'] == 71
    assert 'm07-copy-readiness.test.mjs' not in prior['groups']
    for script in ['scripts/run-tests.mjs', 'scripts/run-tests-latency-v01.mjs']:
        assert '../acceptance-observer-v01/run.mjs' in (NEW / 'candidate' / script).read_text(encoding='utf-8')
    events = lines(FULL / 'job-events.jsonl')
    no_parent_commands = not any(any(k in ev for k in ['parent_pid', 'ppid', 'argv', 'command', 'command_line']) for ev in events)
    assert no_parent_commands
    summary = {'schema_version': 'N05-OBSERVATION-AUDIT-0.1', 'audit_status': 'completed',
               'scope': 'read-only comparison of existing 50 observation errors; no product or model execution',
               'run_id': c['bindings']['run_id'], 'original_error_counts': dict(collections.Counter(e['code'] for e in errors)),
               'groups': groups, 'unlinked_exit_codes': dict(collections.Counter(str(r['kernel']['exit_code']) for r in rows if r['group'] == 'unlinked_node_context_missing')),
               'raw_hash_verification': {'status': 'passed', 'files': len(raw_checks)},
               'original_full_result': {k: common[k] for k in ['native_status', 'native_counts', 'record_integrity', 'functional', 'performance', 'safety', 'full_proof_issued']},
               'kernel_total_processes': j['total_processes'], 'kernel_active_processes': j['active_processes'],
               'job_event_parent_command_fields_available': not no_parent_commands,
               'invocation_inventory': families, 'pid_rows': rows, 'source_comparison': compare,
               'previous_scoped_counts': prior['counts'], 'previous_scoped_files': list(prior['groups']),
               'actual_model_calls_this_audit': 0, 'product_test_runs_this_audit': 0,
               'historical_errors_reclassified_as_passed': 0, 'R3_B': 'undetermined',
               'user_final_semantic_review': 'not_run', 'approval_ids_only': ['DEC01', 'DEC02', 'DEC03'],
               'approval_expanded': False, 'M1': 'incomplete'}
    write(REC / 'raw-hash-verification.json', {'status': 'passed', 'files': raw_checks})
    write(REC / 'invocation-inventory.json', inventory)
    write(OUT / 'observation-audit-summary-v01.json', summary)
    print(json.dumps({'audit': 'completed', 'groups': groups, 'raw_files_verified': len(raw_checks), 'families': families, 'source_comparison': {i['path']: i['equal'] for i in compare}}, ensure_ascii=False))


def verify():
    before = read(REC / 'preservation-before.json')
    after = manifest()
    a, b = {x['path']: x for x in before['files']}, {x['path']: x for x in after['files']}
    changed = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
    write(REC / 'preservation-after.json', after)
    result = {'status': 'passed' if not changed else 'failed', 'scope': before['scope'],
              'files': len(a), 'bytes': before['bytes'], 'changed': changed,
              'R3_B': 'undetermined', 'approval_expanded': False, 'actual_model_calls': 0, 'product_test_runs': 0}
    write(OUT / 'audit-verification-v01.json', result)
    print(json.dumps(result, ensure_ascii=False))
    assert not changed


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        m = manifest()
        write(REC / 'preservation-before.json', m)
        print(json.dumps({'files': m['file_count'], 'bytes': m['bytes']}))
    elif mode == 'analyze':
        analyze()
    elif mode == 'verify':
        verify()
    else:
        raise ValueError('prepare|analyze|verify required')
