import json,sys,hashlib
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.search import explain
stage=Path(sys.argv[1])
for folder,prior in [('expanded-dev','holdout-01'),('current-dev','development-08'),('promoted-dev','promoted-08')]:
 def get(p):return json.loads(p.read_text('utf8'))
 b=Path(folder)/'bundle'; ds=get(b/'assets/documents.json'); md={m['doc_id']:m['recorded_ai_response'] for m in get(b/'assets/metadata.json')}
 tasks=get(b/'tasks.json'); focus={r['task_id']:r for r in get(Path(folder)/'annotations/task-focus.json')['rows']}
 records=get(stage/(folder+'.json'))
 baseline=[json.loads(l) for l in Path('../2026-11-18-09/reports',prior,'paired-results.jsonl').read_text('utf8').splitlines()]
 forms=[]; offsets=[]; counts=Counter();changes=[]
 all_docs={d['doc_id']:d['expected_text'] for d in ds}
 def check(obj,body):
  if isinstance(obj,list):
   for v in obj:check(v,body)
  elif isinstance(obj,dict):
   if 'quote' in obj and obj.get('source')!='metadata.tags':
    offsets.append(body[obj['start']:obj['end']]==obj['quote'])
   for v in obj.values():check(v,body)
 for task,record,old in zip(tasks,records,baseline):
  k=task['task_id'];an=focus[k]
  for res in record['data']['results']:check(res['evidence'],all_docs[res['doc_id']])
  if old['improved']['response']['data']!=record['data']:changes.append(k)
  expected=task['question_form']
  if expected not in ('approval_filter','approval_inquiry','completion_filter','completion_inquiry'):continue
  sk,mode=expected.split('_');sk='approved' if sk=='approval' else 'done'
  qcs={};labels=[]
  for d in ds:
   if d['owner']!=task['actor']:continue
   result=explain(task['query'],{'text':d['expected_text'],'metadata':md[d['doc_id']]})
   c=result['query_constraints']
   qcs[d['doc_id']]={key:c.get(key) for key in ('state_kind','question_mode','state_requirement','requested_scope')}
   if d['doc_id'] in task['accepted_document_ids']:labels.append(qcs[d['doc_id']])
  ref=labels[0] if labels else next(iter(qcs.values()))
  correct=(ref['state_kind'],ref['question_mode'],ref['state_requirement'])==(sk,mode,task['requested_state'])
  scope=an.get('requested_scope') or {}
  scope_ok=all(v==ref['requested_scope'].get(key) for key,v in scope.items() if key not in ('expression',) and v is not None)
  unanimous=len({json.dumps(v,sort_keys=True,ensure_ascii=False) for v in qcs.values()})==1
  counts['question_forms']+=1;counts['modes_correct']+=correct;counts['document_independent']+=unanimous
  if scope.get('quantity') is not None or scope.get('extent') in ('whole','part'):
   counts['explicit_scopes']+=1;counts['scopes_correct']+=scope_ok
  forms.append({'id':k,'mode_correct':correct,'scope_correct':scope_ok,'unanimous':unanimous,'expected':an,'saved_queries':qcs})
 rows={'counts':dict(counts),'offsets_checked':len(offsets),'offset_errors':len(offsets)-sum(offsets),'actual_data_changed':changes,'state_forms':forms}
 (stage/(folder+'-forms.json')).write_text(json.dumps(rows,indent=1,ensure_ascii=False),'utf8')
 print(folder,dict(counts),rows['offset_errors'],[(r['id'],r['mode_correct'],r['scope_correct'],r['unanimous']) for r in forms if not(r['mode_correct'] and r['scope_correct'] and r['unanimous'])])

