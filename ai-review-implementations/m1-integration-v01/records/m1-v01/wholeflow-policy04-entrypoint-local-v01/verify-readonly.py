"""Read-only source/proof reinspection. Does not execute either entrypoint or tests."""
from pathlib import Path
import hashlib
import json
import re

here = Path(__file__).resolve().parent
r = here.parent

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def read(path):
    return json.loads(path.read_text('utf8'))

def verify():
    proof = here / 'proof-001'
    summary, plan = read(proof / 'summary.json'), read(proof / 'plan.json')
    assert summary['status'] == 'passed' and summary['exit_code'] == 0 and summary['source_unchanged']
    assert summary['counts'] == {'tests': 10, 'suites': 0, 'pass': 10, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
    assert plan['expected_tests'] == 10 and plan['repetitions'] == 1 and plan['automatic_retry'] is False
    for item in plan['source_bindings']:
        assert descriptor(item['record_ref']) == item
    for name, item in summary['artifacts'].items():
        assert descriptor(proof / name) == item
    text = (proof / 'stdout.tap').read_text('utf8').replace('\r\n', '\n')
    assert re.findall(r'^(ok|not ok) (\d+) - (.+)$', text, re.M) == [('ok', str(index), name) for index, name in enumerate(plan['fixed_test_names'], 1)]
    assert re.findall(r'^1\.\.(\d+)\s*$', text, re.M) == ['10']
    assert not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b', text, re.M | re.I)
    for key, value in summary['counts'].items():
        assert re.findall(r'^# ' + key + r' (\d+)\s*$', text, re.M) == [str(value)]
    scenarios = read(proof / 'scenario-index.json')
    assert len(scenarios) == 10
    for item in scenarios:
        assert descriptor(item['record_ref']) == item
        result = read(Path(item['record_ref']))
        assert result['source'] == descriptor(r / 'execute-policy04-wholeflow-v01.mjs')
        assert result['exact_source_executed_without_rewriting'] is True
        assert result['actual_model_calls'] == result['actual_probe_calls'] == result['actual_auth_reads'] == 0
        assert result['real_runtime_modules_loaded'] == 0 and result['error'] is None
        expected = 0 if result['scenario'] == 'success' else 1
        assert result['exit_code'] == expected and result['summary']['execution_completed'] == (expected == 0)
        for saved in result['snapshots']:
            actual = descriptor(saved['saved_path'])
            assert actual['sha256'] == saved['sha256'] and actual['bytes'] == saved['bytes']
    before = read(here / 'preservation-before.json')
    for item in before['files']:
        assert descriptor(item['record_ref']) == item
    for folder in before['complete_folders']:
        assert {str(path.resolve()) for path in Path(folder).rglob('*') if path.is_file()} == {
            item['record_ref'] for item in before['files'] if Path(item['record_ref']).is_relative_to(Path(folder))}
    assert not (r / 'wholeflow-u04-actual-v01').exists() and not (r / 'wholeflow-policy04-actual-v01').exists()
    return {'status': 'passed_read_only_reinspection', 'entrypoint_tests': 10, 'preserved_files': len(before['files']),
        'runtime_modules_added': 0, 'runtime_source_count': len(read(r / 'wholeflow-policy04-source-freeze-v01/manifest.json')['files']), 'old_suites_rerun': [],
        'actual_model_calls': 0, 'actual_probe_calls': 0, 'tests_executed': 0,
        'wholeflow_prepared': False, 'wholeflow_started': False}

if __name__ == '__main__':
    print(json.dumps(verify()))
