from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
pending=[p for p in sorted((root/'execution/decisions').glob('*.request.json')) if not p.with_name(p.name.replace('.request.json','.response.json')).exists()]
completed=list((root/'execution/slots').glob('*/slot-result.json'))
print('PROGRESS',json.dumps({'completed_conversations':len(completed),'pending_reviews':len(pending),'model_outputs':len(list((root/'execution/slots').glob('*/transport-*/output.raw.json')))}))
if not pending:
    log=(root/'records/live-controller.stdout.jsonl').read_text(encoding='utf-8')
    print(log[-1000:]);raise SystemExit()
p=pending[0];r=json.loads(p.read_bytes())
print('REQUEST',p.name)
for key in ['phase','slot_id','event_number','input_sha256','output_sha256','current_checkpoint','expectation_report','answers_supplied']:
    print(key,json.dumps(r[key],ensure_ascii=False))
if r['phase']=='semantic':
    print('SOURCES',json.dumps(r['input']['sources'],ensure_ascii=False))
    print('OUTPUT',json.dumps(r['output'],ensure_ascii=False))
else:
    print('QUESTIONS',json.dumps(r['output']['questions'],ensure_ascii=False))
    print('ANSWER',json.dumps(r['routing_answer'],ensure_ascii=False))
    print('STATE',json.dumps({k:r['state'][k] for k in ['revision','effective_status','control','question_log','delivery_records']},ensure_ascii=False))
