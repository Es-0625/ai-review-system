import json,sys,hashlib,collections
from pathlib import Path
sys.path[:0]=[str(Path.cwd()/'service'),str(Path.cwd()/'tests')]
from doc_service.search import explain
from doc_service.document_request import demand
stage=Path(sys.argv[1])
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(n,v):
    with (stage/n).open('x',encoding='utf8') as fp:json.dump(v,fp,ensure_ascii=False,indent=1)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
allsets={}
for dataset in ('current-dev','promoted-dev','expanded-dev','recovery-dev','refinement-dev'):
    rows=read(stage/(dataset+'.json'));bundle=Path(dataset)/'bundle'
    source=read(bundle/'assets/documents.json'); bodies={d['doc_id']:d['expected_text'] for d in source}
    metas={a['doc_id']:a['recorded_ai_response'] for a in read(bundle/'assets/metadata.json')}
    tasks=read(bundle/'tasks.json');anns=read(Path(dataset)/'annotations/task-focus.json')['rows']
    older=Path('../2026-11-19-02/reports/implementation-25' if dataset!='refinement-dev' else 'reports/implementation-01')/(dataset+'.json')
    previous=read(older)
    changed=[];form=[];offsets=[];wrong=[];partial=[];different=[];scope=[];filters=[];counts=collections.Counter()
    for t,a,r,old in zip(tasks,anns,rows,previous):
        if r['data']!=old['data']:changed.append(t['task_id'])
        f=t['question_form']
        if f!='other':
            mode=f.split('_')[1];want='approved' if f.startswith('approval') else 'done'
            constraints=[explain(t['query'],{'text':d['expected_text'],'metadata':metas[d['doc_id']]})['query_constraints'] for d in source if t['actor']==d['owner']]
            views=[(c.get('question_mode'),c.get('state_kind'),c.get('state_requirement')) for c in constraints]
            ok=set(views)=={(mode,want,t['requested_state'])}
            form.append((t['task_id'],ok))
            if len(set(views))>1:different.append((t['task_id'],list(dict.fromkeys(views))))
            if a.get('requested_scope') is not None:
                sc=a['requested_scope'];keys=[k for k in ('quantity','unit','total','extent','part_label') if k in sc]
                got=[all(c.get('requested_scope',{}).get(k)==sc[k] for k in keys) for c in constraints]
                scope.append((t['task_id'],all(got)))
            if f.endswith('filter') and t['accepted_document_ids']:filters.append((t['task_id'],r['rank']<=3))
        if r['gold']:counts[(r['kind'],r['rank']<=3)]+=1
        for lane in ('results','conflicts'):
            for result in r['data'].get(lane,[]):
                id=result['doc_id']
                if id not in r['gold']:wrong.append((t['task_id'],lane,id))
                def check(o):
                    if isinstance(o,dict):
                        if 'quote' in o and o.get('source')!='metadata.tags':
                            offsets.append(bodies[id][o['start']:o['end']]==o['quote'])
                        for v in o.values():check(v)
                    if isinstance(o,list):
                        for v in o:check(v)
                check(result['evidence'])
    allsets[dataset]={'changed_v_parent':changed,'modes':[sum(ok for _,ok in form),len(form)],'wrong_modes':[k for k,ok in form if not ok],'different_constraints':different,'scopes':[sum(ok for _,ok in scope),len(scope)],'wrong_scope':[k for k,ok in scope if not ok],'positive_filter_ids_in_public':[sum(ok for _,ok in filters),len(filters)],'wrong_result_or_conflict_doc':wrong,'offsets':[sum(offsets),len(offsets)],'bykind':{key:[counts[(key,True)],sum(n for (k,_),n in counts.items() if k==key)] for key in sorted({k for k,_ in counts})}}
    print(dataset,{k:v for k,v in allsets[dataset].items() if k not in ('different_constraints','bykind','changed_v_parent')},'changed',len(changed))
save('direct-diagnostics.json',allsets)
paths=[Path('service/doc_service')/n for n in ('work_mentions.py','work_properties.py','work_observations.py','local_work_search.py','verified_search.py','search.py')]+[Path('tests/test_fifth_search.py')]
save('source-sha256.json',[{'path':str(p),'sha256':digest(p),'equals_tested_snapshot':digest(p)==digest(stage/'source'/p)} for p in paths])
