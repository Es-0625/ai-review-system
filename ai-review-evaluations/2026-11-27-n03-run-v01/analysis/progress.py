"""Read-only progress view. It neither evaluates nor modifies any response."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1] / 'execution'
ended = []
for path in (root / 'slots').glob('*/slot-result.json'):
    try:
        ended.append(json.loads(path.read_text(encoding='utf-8')))
    except json.JSONDecodeError:
        pass  # A result may be in the process of being written; next view will include it.
requests = sorted((root / 'decisions').glob('*.request.json'), key=lambda p: p.stat().st_mtime)
pending = [p.name for p in requests if not p.with_name(p.name.replace('.request.json', '.response.json')).exists()]
active = [p.name for p in (root / 'slots').iterdir() if p.is_dir() and not (p / 'slot-result.json').exists()] if (root / 'slots').exists() else []
print(json.dumps({
    'ended_started_slots': sum(s['started'] for s in ended),
    'normal_path_completed': sum(s['completed'] for s in ended),
    'recorded_model_responses': len(requests),
    'review_responses': len(list((root / 'decisions').glob('*.response.json'))),
    'ended_statuses': {state: sum(s['status'] == state for s in ended) for state in ['failed', 'incomplete', 'not_run']},
    'active_slots': active,
    'pending_ai_reviews': pending,
    'failures': [{'slot_id': s['slot_id'], 'reason': s['reason'], 'observed': s['model_observations'], 'planned': len(s['planned_observations'])} for s in ended if s['status'] == 'failed'],
    'batch_summary_exists': (root / 'batch-summary.json').exists()
}, ensure_ascii=False))
