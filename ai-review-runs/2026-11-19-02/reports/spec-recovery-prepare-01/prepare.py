"""Read-only preparation of stage21 recovery semantic review, no service imports."""
from pathlib import Path
import hashlib,json,collections
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
PARENT=ROOT.parent/'2026-11-19-01'
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
inputs=[]
for folder in ('bundle','annotations'):
    current=ROOT/'recovery-dev'/folder;old=PARENT/'holdout'/folder
    cp={p.relative_to(current).as_posix():p for p in current.rglob('*') if p.is_file()}
    pp={p.relative_to(old).as_posix():p for p in old.rglob('*') if p.is_file()}
    assert cp.keys()==pp.keys(),folder
    for name,p in cp.items():
        a=sha(p);b=sha(pp[name]);assert a==b,(folder,name)
        inputs.append({'path':str(p.resolve()),'sha256':a,'parent':str(pp[name].resolve()),'parent_sha256':b})
save('input-comparison.json',{'current':'recovery-dev','parent':'../2026-11-19-01/holdout','files':inputs,'count':len(inputs),'all_same':True,'note':'Existing recovery BC/BD only; never new BE/BF authoring/bundle. No original writes.'})
tasks=load(ROOT/'recovery-dev/bundle/tasks.json');focus={r['task_id']:r for r in load(ROOT/'recovery-dev/annotations/task-focus.json')['rows']}
docs={r['doc_id']:r for r in load(ROOT/'recovery-dev/bundle/assets/documents.json')}
meta={r['doc_id']:r['recorded_ai_response'] for r in load(ROOT/'recovery-dev/bundle/assets/metadata.json')}
responses={r['id']:r for r in load(ROOT/'reports/implementation-21/recovery-dev.json')}
def nested(x,path=''):
    out=[]
    if isinstance(x,dict):
        if {'start','end','quote'}<=x.keys():out.append({'path':path,'start':x['start'],'end':x['end'],'quote':x['quote']})
        for k,v in x.items():out+=nested(v,path+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x):out+=nested(v,path+'/'+str(i))
    return out
rows=[];counts=collections.Counter()
for task in tasks:
    tid=task['task_id'];response=responses[tid];counts['tasks']+=1
    for lane in ('results','conflicts'):
        for item in response['data'].get(lane,[]):
            counts[lane+'_documents']+=1
            assert item['metadata']=={k:v for k,v in meta[item['doc_id']].items() if k in item['metadata']}
            assert docs[item['doc_id']]['owner']==task['actor']
            for i,e in enumerate(item['evidence']):
                ns=nested(e);counts[lane+'_direct']+=1;counts[lane+'_nested']+=len(ns)-1
                for s in ns:assert docs[item['doc_id']]['expected_text'][s['start']:s['end']]==s['quote']
    rows.append({'task':task,'focus':focus[tid],'response':response})
save('prepared.json',{'review_type':'preparatory_only','formal_trial':False,'final_semantic_bindings_created':False,'stage21_response':ref(ROOT/'reports/implementation-21/recovery-dev.json'),'input_comparison':ref(OUT/'input-comparison.json'),'documents':docs,'metadata':meta,'rows':rows,'mechanical_counts':dict(counts),'semantic_judgments':'Not populated by this mechanical preparation; independent manual judgments are separate.'})
print(json.dumps({'input_files':len(inputs),'counts':dict(counts)},ensure_ascii=False))
