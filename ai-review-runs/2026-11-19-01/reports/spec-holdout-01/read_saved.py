"""Read-only access to the single completed fresh run; no search/audit execution."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REPORT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write,code_files
from closure_audit import verify_run_inventory,load_dataset

def canon(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')

run=ROOT/'reports/holdout-01'
docs={r['doc_id']:r for r in load(ROOT/'holdout/bundle/assets/documents.json')}
tasks={r['task_id']:r for r in load(ROOT/'holdout/bundle/tasks.json')}
focus={r['task_id']:r for r in load(ROOT/'holdout/annotations/task-focus.json')['rows']}
metadata={r['doc_id']:r['recorded_ai_response'] for r in load(ROOT/'holdout/bundle/assets/metadata.json')}
paired={r['task_id']:r for r in rows(run/'paired-results.jsonl')}

if sys.argv[1]=='prepare':
    inventory,inputs,codeset=verify_run_inventory(ROOT,run,'holdout',load(run/'run-input-manifest.json'))
    load_dataset(ROOT,'holdout',inputs)
    assert load(run/'summary.json')['status']=='completed' and not (run/'failure.json').exists()
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    assert len(code)==144 and {p:inventory[p]['sha256'] for p in codeset}==code
    sealed={r['path']:r['sha256'] for r in load(ROOT/'reports/closure-code-seal.json')['files']}
    assert sealed==code
    assert code==load(ROOT/'reports/specification-02/review.json')['approval_bindings']['code_sha256']
    total_spans=0;direct=0;docpairs=0;conflicts=0
    def spans(v,body):
        global total_spans
        if isinstance(v,dict):
            if {'quote','start','end'}<=v.keys() and v.get('source')!='metadata.tags':
                assert body[v['start']:v['end']]==v['quote'];total_spans+=1
            for x in v.values():spans(x,body)
        elif isinstance(v,list):
            for x in v:spans(x,body)
    for tid,p in paired.items():
        data=p['improved']['response']['data']
        for lane in ('results','conflicts','candidates'):
            for item in data.get(lane,[]):
                d=docs[item['doc_id']]
                assert d['owner']==tasks[tid]['actor']
                assert item['version']==item['indexed_version']==d['version']==1
                assert canon(item['metadata'])==canon(metadata[item['doc_id']])
                if lane!='candidates':
                    spans(item,d['expected_text']);direct+=len(item['evidence'])
                    if lane=='results':docpairs+=1
                    else:conflicts+=1
    missing=[t for t,x in tasks.items() if x['answerability']=='answerable' and not paired[t]['improved']['response']['data']['results']]
    falsepositive=[t for t,x in tasks.items() if x['answerability']=='unanswerable' and paired[t]['improved']['response']['data']['results']]
    artifact_names=['closure-code-seal.json','closure-holdout-first-open.json','closure-input-build.json','closure-input-seal.json','closure-holdout-attempt.json']
    result={'dataset':'holdout','bindings':{n:sha(run/n) for n in ('run-input-manifest.json','paired-results.jsonl')},
      'code_files':len(code),'input_files_in_run':len(inputs),'tasks':len(tasks),'source_documents':len(docs),
      'public_task_document_pairs':docpairs,'direct_evidence_items':direct,'all_body_spans':total_spans,
      'nested_body_spans':total_spans-direct,'conflict_documents':conflicts,'all_body_spans_exact':True,
      'candidate_and_public_metadata_equal_input':True,'source_matches_code_seal_and_specification02':True,
      'missing_answerable_task_ids':missing,'unanswerable_public_task_ids':falsepositive,
      'artifacts':{n:sha(ROOT/'reports'/n) for n in artifact_names},'search_or_audit_calls':0}
    write(REPORT/'prepared.json',result)
    print(json.dumps(result,ensure_ascii=False))
else:
    family='AD'+sys.argv[1]
    start=int(next((a[8:] for a in sys.argv if a.startswith('--start=')),'0'))
    count=int(next((a[8:] for a in sys.argv if a.startswith('--count=')),'99'))
    if '--no-docs' not in sys.argv:
        for d in docs.values():
            if d['family_id']==family:print(json.dumps({'doc_id':d['doc_id'],'text':d['expected_text'],'metadata':metadata[d['doc_id']]},ensure_ascii=False))
    for t in [x for x in tasks.values() if x['family_id']==family][start:start+count]:
        tid=t['task_id'];p=paired[tid];data=p['improved']['response']['data'];ex=p['improved']['candidate_explanations']
        constraints=[e['query_constraints'] for e in ex.values()]
        scope=constraints[0].get('requested_scope')
        gold_explanations=[]
        for did in t['accepted_document_ids']:
            e=ex[did]
            gold_explanations.append({'doc_id':did,'decision':e.get('decision'),'answer_type':e.get('answer_type'),
              'parser_status':e.get('parser_status'),'state':{k:e.get('state',{}).get(k) for k in ('status','reason')},
              'time':{k:e.get('time',{}).get(k) for k in ('status','reason')},
              'candidate_rank':next((i+1 for i,c in enumerate(data.get('candidates',[])) if c['doc_id']==did),None)})
        print(json.dumps({'task_id':tid,'query':t['query'],'form':t['question_form'],'requested_state':t['requested_state'],
          'answerability':t['answerability'],'gold':t['accepted_document_ids'],
          'expected_scope':focus[tid].get('requested_scope'),'actual_scope':scope,
          'scope_all_owner_docs_same':all(c.get('requested_scope')==scope for c in constraints),
          'answer_status':data['answer_status'],'query_mode':data['query_mode'],
          'results':[{'doc_id':r['doc_id'],'evidence':r['evidence']} for r in data['results']],
          'conflicts':data.get('conflicts',[]),'gold_explanations':gold_explanations},ensure_ascii=False))
