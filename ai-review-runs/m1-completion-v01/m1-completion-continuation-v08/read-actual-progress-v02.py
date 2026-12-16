"""Read bounded progress metadata, distinguishing valid rows from stopped/not-run rows."""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'


def read(path):
    return json.loads(path.read_bytes())


progress_paths = sorted((A / 'execution/records').glob('*-progress.json'))
progress = [read(path) for path in progress_paths]
observations = [item['latest'] for item in progress]
counts = Counter(item['status'] for item in observations)
calls = [item['actual_model_calls'] for item in observations]
result = {
    'recorded_progress_rows': len(progress), 'observed_status_counts': dict(counts),
    'calls_for_recorded_rows': sum(calls) if all(isinstance(value, int) for value in calls) else None,
    'in_flight_calls_excluded': True,
    'latest_slot': observations[-1]['slot_id'] if observations else None,
    'stop_reason': progress[-1].get('stop_reason') if progress else None,
}
terminal = A / 'driver-summary.json'
if terminal.exists():
    summary = read(terminal)
    result['terminal'] = {key: summary.get(key) for key in
                          ['status', 'counts', 'actual_model_calls', 'execution_completed', 'failure']}
else:
    result['terminal'] = None
    plan = read(Path(read(A / 'coordinates.json')['args']['planRef']['record_ref']))
    created = [row for row in plan['schedule'] if (A / 'execution' / row['slot_id']).exists()]
    if created:
        slot = created[-1]['slot_id']
        roles = [path for path in sorted((A / 'execution' / slot / 'transports').glob('role-*')) if path.is_dir()]
        result['active_slot'] = slot
        result['saved_role_outputs'] = sum((path / 'output.raw.json').exists() for path in roles)
        result['last_role'] = {'name': roles[-1].name, 'output_saved': (roles[-1] / 'output.raw.json').exists(),
                               'transport_saved': (roles[-1] / 'transport.json').exists()} if roles else None
print(json.dumps(result, ensure_ascii=False))
