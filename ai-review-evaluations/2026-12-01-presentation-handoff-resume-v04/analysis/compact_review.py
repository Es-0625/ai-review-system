from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
def load(p): return json.loads(p.read_bytes())
def compact(v):
    if isinstance(v,dict):
        if set(v)=={'source_id','line_start','line_end'}: return f"{v['source_id']}:L{v['line_start']}-{v['line_end']}"
        return {k:compact(x) for k,x in v.items()}
    if isinstance(v,list):return [compact(x) for x in v]
    return v
def out(k,v):print(k,json.dumps(compact(v),ensure_ascii=False,separators=(',',':')))
pending=[p for p in sorted((root/'execution/decisions').glob('*.request.json')) if not p.with_name(p.name.replace('.request.json','.response.json')).exists()]
out('PROGRESS',{'conversations':len(list((root/'execution/slots').glob('*/slot-result.json'))),'outputs':len(list((root/'execution/slots').glob('*/transport-*/output.raw.json'))),'pending':len(pending)})
if (root/'records/live-exit.json').exists():out('PROCESS_EXIT',load(root/'records/live-exit.json'))
if not pending:
    print((root/'records/live-controller.stdout.jsonl').read_text(encoding='utf-8')[-500:]);raise SystemExit()
p=pending[0];r=load(p);out('REQUEST',p.name)
checkpoint=r['current_checkpoint'].copy()
if checkpoint.get('semantic_stage') in ['initial','delivered_reply_routing']:
    checkpoint['mandatory_semantics']=[x['item_id'] for x in checkpoint['mandatory_semantics']]
out('CHECKPOINT',checkpoint)
out('EXPECTATIONS',r['expectation_report'] if any(e.get('status')!='passed' for e in r['expectation_report']) else {'all_passed':[e['key'] for e in r['expectation_report']]})
out('ANSWERS',r['answers_supplied'])
if r['phase']=='routing':
    out('QUESTIONS',r['output']['questions']);out('ANSWER',r['routing_answer']);out('STATE',{k:r['state'][k] for k in ['revision','effective_status','control','question_log','delivery_records']})
else:
    out('RUNTIME',r['input'].get('runtime'))
    for s in r['input']['sources']:out('SOURCE '+s['id'],s['lines'])
    for k,v in r['output'].items():out('OUT '+k,v)
