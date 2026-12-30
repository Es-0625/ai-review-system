"""Describe structural output variation without changing frozen acceptance."""
from pathlib import Path
import hashlib
import json

C = Path(__file__).resolve().parent
read = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
summary = read(C / 'results-v01.json')
assert summary['observed'] == 57 and summary['counts']['valid'] == 57
rows = []
for row in summary['rows']:
    if row['phase'] != 'generation':
        continue
    ref = row['refs']['output']
    raw = Path(ref['record_ref']).read_bytes()
    assert len(raw) == ref['bytes'] and hashlib.sha256(raw).hexdigest() == ref['sha256']
    output = json.loads(raw)
    rows.append({
        'observation_id': row['observation_id'], 'case_id': row['case_id'],
        'output_ref': ref, 'scope': output['scope']['status'], 'decision': output['decision']['status'],
        'reason_code': output['decision']['reason_code'], 'question_count': len(output['questions']),
        'completion': {x['id']: x['result'] for x in output['completion']},
        'unknowns': [{key: x[key] for key in ['id','description','status','blocking','requirement_stage','affects','summary_ids']}
                     | {'resolution_method': x['resolution']['method']} for x in output['unknowns']]})
assert len(rows) == 27
data = {'schema_version':'C39-OUTPUT-STRUCTURE-OBSERVATIONS-0.1',
        'scope':'diagnostic only; no new pass criterion or semantic classifier',
        'frozen_acceptance_changed':False, 'natural_language_truth_automatically_verified':False,
        'raw_outputs_modified':False, 'user_final':'not_run', 'rows':rows}
with (C / 'output-structure-observations-v01.json').open('x',encoding='utf-8',newline='\n') as stream:
    stream.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'saved_rows':len(rows),
    'AG06':[x for x in rows if x['case_id']=='AG06'],
    'observed_ready_count':sum(x['decision']=='ready_for_review' for x in rows),
    'observed_zero_question_count':sum(x['question_count']==0 for x in rows)},ensure_ascii=False))
