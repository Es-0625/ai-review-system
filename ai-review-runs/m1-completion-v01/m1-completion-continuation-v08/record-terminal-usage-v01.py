"""Aggregate reported usage of this terminated trial only; never estimate charges."""
from pathlib import Path
from datetime import datetime
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
DEST = HERE / 'terminal-usage-v01.json'
assert not DEST.exists()


def read(path):
    return json.loads(path.read_bytes())


def ref(path):
    data = path.read_bytes()
    return {'path': path.resolve().relative_to(W).as_posix(),
            'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


summary = read(A / 'driver-summary.json')
native_exit = read(HERE / 'fixed156-v01/execute/exit.json')
coordinates = read(A / 'coordinates.json')
plan_ref = coordinates['args']['planRef']
plan_path = Path(plan_ref['record_ref'])
assert ref(plan_path)['sha256'] == plan_ref['sha256']
plan = read(plan_path)
keys = ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens', 'total_tokens')
rows = []
for slot in plan['schedule']:
    for path in sorted((A / 'execution' / slot['slot_id'] / 'transports').glob('role-*/transport.json')):
        wire = read(path)
        assert wire['status'] == 'completed' and wire['execution_mode'] == 'live'
        assert wire['actual_model_calls'] == wire['turn_start_dispatch_count'] == 1
        assert wire['automatic_retries'] == wire['simulated_model_calls'] == 0
        usage = wire['usage']
        for key in keys:
            value = usage.get(key)
            assert value is None or (type(value) is int and value >= 0)
        if all(usage.get(key) is not None for key in ('input_tokens', 'output_tokens', 'total_tokens')):
            assert usage['total_tokens'] == usage['input_tokens'] + usage['output_tokens']
        if all(usage.get(key) is not None for key in ('cached_input_tokens', 'input_tokens')):
            assert usage['cached_input_tokens'] <= usage['input_tokens']
        if all(usage.get(key) is not None for key in ('reasoning_output_tokens', 'output_tokens')):
            assert usage['reasoning_output_tokens'] <= usage['output_tokens']
        rows.append({'slot_id': slot['slot_id'], 'role': path.parent.name,
                     'transport': ref(path), 'reported_usage': {key: usage.get(key) for key in keys},
                     'cost': usage.get('cost'), 'cost_unavailable_reason': usage.get('cost_unavailable_reason')})
assert len(rows) == summary['actual_model_calls'] == 102
totals = {key: sum(row['reported_usage'][key] for row in rows)
          if all(row['reported_usage'][key] is not None for row in rows) else None for key in keys}
assert all(row['cost'] is None for row in rows)
elapsed = (datetime.fromisoformat(native_exit['finished_at']) - datetime.fromisoformat(native_exit['started_at'])).total_seconds()
result = {
    'schema_version': 'M1-ACTUAL-V03-REPORTED-USAGE-0.1',
    'source_bindings': {'summary': ref(A / 'driver-summary.json'), 'plan': plan_ref,
                        'native_exit': ref(HERE / 'fixed156-v01/execute/exit.json'), 'script': ref(Path(__file__))},
    'actual_model_calls': len(rows), 'automatic_retries': 0, 'reported_token_totals': totals,
    'missing_usage_counts': {key: sum(row['reported_usage'][key] is None for row in rows) for key in keys},
    'cached_input_is_subset_not_additional': True, 'reasoning_output_is_subset_not_additional': True,
    'native_execution_elapsed_seconds': elapsed,
    'native_duration_includes_protocol_and_waiting': True,
    'charge': None, 'charge_reason': 'App Server reports token counts, not a measured charge; no price or subscription assumption is applied.',
    'rows': rows, 'prior_trial_and_root_analysis_usage_included': False,
    'new_model_calls_for_this_aggregation': 0, 'originals_modified': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
with DEST.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ['actual_model_calls', 'reported_token_totals',
                 'missing_usage_counts', 'native_execution_elapsed_seconds', 'charge']}, ensure_ascii=False))
