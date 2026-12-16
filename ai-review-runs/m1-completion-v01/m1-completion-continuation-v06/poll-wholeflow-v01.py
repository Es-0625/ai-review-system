"""Read-only progress view; never starts, repairs or retries an evaluation."""
from pathlib import Path
import json

W = Path(__file__).resolve().parents[3]
P = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01'
def read(path):
    return json.loads(path.read_text('utf-8'))

coordinates = read(P / 'coordinates.json')
plan = read(Path(coordinates['args']['planRef']['record_ref']))
progress_files = sorted((P / 'execution/records').glob('*-progress.json'))
observations = [read(path) for path in progress_files]
latest = observations[-1] if observations else None
done = latest['completed_rows'] if latest else 0
next_slot = plan['schedule'][done] if done < len(plan['schedule']) else None
roles = []
if next_slot:
    for role in sorted((P / 'execution' / next_slot['slot_id'] / 'transports').glob('role-*')):
        roles.append({'role': role.name, 'output_saved': (role / 'output.raw.json').exists(),
                      'transport_saved': (role / 'transport.json').exists()})
terminal = read(P / 'driver-summary.json') if (P / 'driver-summary.json').exists() else None
print(json.dumps({
    'planned': len(plan['schedule']), 'completed_positions': done,
    'observed_status_counts': {status: sum(x['latest']['status'] == status for x in observations)
                              for status in ['valid', 'invalid', 'unavailable']},
    'latest': {key: latest['latest'].get(key) for key in ['slot_id', 'status', 'actual_model_calls']} if latest else None,
    'stop_reason': latest['stop_reason'] if latest else None,
    'next_planned_slot': next_slot, 'roles_in_next_slot': roles,
    'terminal': {key: terminal.get(key) for key in ['status', 'counts', 'actual_model_calls', 'failure',
                'evaluation_status', 'execution_completed', 'M1_complete']} if terminal else None,
    'read_only': True, 'new_model_calls': 0,
}, ensure_ascii=False))
