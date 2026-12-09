"""Read one already-exposed BB development family for independent semantics."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
family='AC'+sys.argv[1]
def load(p):return json.loads(p.read_text('utf8'))
docs=load(ROOT/'expanded-dev/bundle/assets/documents.json')
tasks=load(ROOT/'expanded-dev/bundle/tasks.json')
focus={r['task_id']:r for r in load(ROOT/'expanded-dev/annotations/task-focus.json')['rows']}
paired={r['task_id']:r for r in [json.loads(line) for line in (ROOT/'reports/expanded-01/paired-results.jsonl').read_text('utf8').splitlines()]}
if '--no-docs' not in sys.argv:
    for doc in docs:
        if doc['family_id']==family:print(json.dumps({'doc_id':doc['doc_id'],'text':doc['expected_text']},ensure_ascii=False))
selected=[t for t in tasks if t['family_id']==family]
offset=int(next((a[8:] for a in sys.argv if a.startswith('--start=')),'0'))
limit=int(next((a[8:] for a in sys.argv if a.startswith('--count=')),'99'))
for task in selected[offset:offset+limit]:
    if task['family_id']!=family:continue
    tid=task['task_id'];p=paired[tid];data=p['improved']['response']['data']
    constraints=[v['query_constraints'] for v in p['improved']['candidate_explanations'].values()]
    scope=constraints[0].get('requested_scope')
    print(json.dumps({'task_id':tid,'question_form':task['question_form'],'query':task['query'],
        'answerability':task['answerability'],'gold':task['accepted_document_ids'],
        'expected_scope':focus[tid].get('requested_scope'),'actual_scope':scope,
        'scope_same_all_owner_docs':all(c.get('requested_scope')==scope for c in constraints),
        'results':[{'doc_id':r['doc_id'],'evidence':r['evidence']} for r in data['results']],
        'conflicts':data.get('conflicts',[])},ensure_ascii=False))
