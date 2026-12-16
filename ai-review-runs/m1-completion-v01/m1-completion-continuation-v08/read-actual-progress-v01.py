"""Read only the fixed trial's status metadata; never enumerate raw logs or alter control."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
def read(path):
    return json.loads(path.read_bytes())

terminal = A / 'driver-summary.json'
progress = sorted((A / 'execution/records').glob('*-progress.json'))
result = {'terminal_saved': terminal.exists(), 'completed_progress_records': len(progress),
          'latest_progress': read(progress[-1]) if progress else None}
if terminal.exists():
    d = read(terminal)
    result['terminal'] = {k: d.get(k) for k in ['status', 'counts', 'actual_model_calls', 'execution_completed', 'failure']}
else:
    plan = read(Path(read(A / 'coordinates.json')['args']['planRef']['record_ref']))
    active = [row for row in plan['schedule'] if (A / 'execution' / row['slot_id']).exists()]
    if active:
        slot = active[-1]['slot_id']
        roles = sorted((A / 'execution' / slot / 'transports').glob('role-*'))
        result['latest_created_slot'] = slot
        result['roles'] = [{'name': p.name, 'output_saved': (p / 'output.raw.json').exists(),
                            'transport_saved': (p / 'transport.json').exists()} for p in roles if p.is_dir()]
print(json.dumps(result, ensure_ascii=False))
