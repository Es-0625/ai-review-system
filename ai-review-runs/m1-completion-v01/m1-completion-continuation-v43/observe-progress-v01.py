"""Read bounded progress records without importing or changing the controller."""
from pathlib import Path
from collections import Counter
import json

C=Path(__file__).resolve().parent
context=json.loads((C/'RUN-CONTEXT-v01.json').read_text(encoding='utf-8'))
run=Path(context['runDirectory'])
coordinates=json.loads(Path(context['preparationRef']['record_ref']).read_text(encoding='utf-8'))
plan=json.loads(Path(coordinates['plan']['record_ref']).read_text(encoding='utf-8'))
evaluation=run/'evaluation'
records=evaluation/'records'
progress=[]
if records.is_dir():
    for file in sorted(records.glob('*-progress.json')):
        try:
            row=json.loads(file.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        progress.append(row)
latest=progress[-1] if progress else None
observed=[row['latest'] for row in progress if isinstance(row.get('latest'),dict)]
created=[slot['slot_id'] for slot in plan['schedule'] if (evaluation/slot['slot_id']).is_dir()]
result_file=run/'runtime-records/execution-result-v01.json'
final=None
if result_file.exists():
    final=json.loads(result_file.read_text(encoding='utf-8'))
result=dict(
    planned_conversations=len(plan['schedule']), recorded_completed_rows=latest.get('completed_rows',0) if latest else 0,
    progress_records=len(progress), observed_status_counts=dict(Counter(row.get('status') for row in observed)),
    quality_status_counts=dict(Counter((row.get('observation') or {}).get('quality_status','not_recorded') for row in observed)),
    last_completed_slot=observed[-1]['slot_id'] if observed else None,
    most_recent_created_slot=created[-1] if created else None,
    stop_reason=latest.get('stop_reason') if latest else None,
    controller_result=final,
    model_evaluation_directory_created=evaluation.exists(),
    R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,
)
print(json.dumps(result,ensure_ascii=False))
