from pathlib import Path
import json
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
a=read(ROOT/'analysis/aggregate-results.json')
displays=[]
for point in a['model_points']:
    if not point.get('result_ref'):continue
    d=read(point['result_ref']);report=d.get('modelReport') or d.get('report') or {}
    display=d.get('display','')
    displays.append({'slot_id':point['slot_id'],'event':point['event_number'],'report_semantic':report.get('semantic'),
        'external_ai_result':point.get('ai_semantic'),'status_lines':[s for s in display.splitlines() if '의미' in s or '검사' in s],
        'result_ref':point['result_ref']})
last=[]
for slot in read(ROOT/'execution/batch-summary.json')['results']:
    points=[p for p in a['model_points'] if p['slot_id']==slot['slot_id'] and p.get('output_ref')]
    if not points:continue
    p=points[-1];o=read(p['output_ref'])
    last.append({'slot_id':slot['slot_id'],'last_model_decision':o.get('decision'),
        'unresolved_nonblocking':[u for u in o.get('unknowns',[]) if u.get('status')=='open' and not u.get('blocking')],
        'c05':next((c for c in o.get('completion',[]) if c.get('id')=='F01-C05'),None),'output_ref':p['output_ref']})
controls=[]
for p in a['control_points']:
    if not p.get('result_ref'):continue
    d=read(p['result_ref']);s=d.get('state',{})
    controls.append({'slot_id':p['slot_id'],'event':p['event_number'],'notice':d.get('notice'),
        'state':{k:s.get(k) for k in ['revision','effective_status','workflow_state','control','control_generation','pause_sequence']},
        'new_model_calls':p.get('new_model_calls'),'new_deliveries':p.get('new_deliveries'),'revision_delta':p.get('revision_delta')})
result={'meaning_labels_generated':False,'display_status_evidence':displays,'last_model_content':last,'control_evidence':controls,
        'last_model_decision_counts':dict(Counter(p['last_model_decision']['status'] for p in last)),
        'control_reason_counts':dict(Counter(p['notice']['reason_code'] for p in controls))}
with (ROOT/'analysis/report-evidence.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'displays':len(displays),'last_model_decision_counts':result['last_model_decision_counts'],'control_reason_counts':result['control_reason_counts']},ensure_ascii=False))
