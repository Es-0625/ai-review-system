"""Only the explicitly requested Q1 and prior specification regression controls."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
PARENT=ROOT.parent/'2026-11-19-01'
sys.path.insert(0,str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import rebuild

def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
svc=Service(ROOT/'current-dev/bundle/assets',OUT/'regression-state',search_mode='improved')
rows=[];sources={}
for filename in ('spec19-actual.json','quality6-actual.json'):
    p=PARENT/'reports/implementation-24'/filename;sources[str(p)]=sha(p)
    for prior in load(p):
        q=prior['request']['args']['query'];body=prior['body']
        doc={'owner_id':'P01','doc_id':'case','version':1,'state':'ready','text':body,'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
        svc.repo.put('documents','P01','case',doc);rebuild(svc,doc)
        request={'request_id':'reg-'+str(len(rows)),'op':'search','token':'synthetic-P01-token','args':{'query':q,'limit':20}}
        response=svc.dispatch(request);assert response['ok']
        current_e=[e for r in response['data']['results'] for e in r['evidence']]
        prior_e=[e for r in prior['response']['data']['results'] for e in r['evidence']]
        same_e=json.loads(json.dumps(current_e))==prior_e
        match=bool(response['data']['results'])==prior['expected'] and not response['data'].get('conflicts')
        rows.append({'source':str(p),'case':prior['case'],'expected_public':prior['expected'],'query':q,'body':body,'request':request,'response':response,'same_evidence_as_stage24':same_e,'passed':match and same_e})
svc.repo.close()
save('regression-actual.json',{'source_sha256':sources,'rows':rows,'calls':len(rows),'passed':all(r['passed'] for r in rows),'failed':[r['case'] for r in rows if not r['passed']]})
comparison=[]
for ds in ('current-dev','promoted-dev','expanded-dev'):
    pp=PARENT/'reports/implementation-24'/f'{ds}.json';cp=ROOT/'reports/implementation-10'/f'{ds}.json'
    old={r['id']:r for r in load(pp)};new={r['id']:r for r in load(cp)}
    changed=[k for k in old if k not in new or old[k]['data']!=new[k]['data']]
    comparison.append({'dataset':ds,'parent':str(pp),'parent_sha256':sha(pp),'current':str(cp),'current_sha256':sha(cp),'rows':len(new),'same_ids':set(old)==set(new),'changed_response_data':changed,'method':'JSON data object exact equality including every public result, candidate, conflict, nested evidence, score and field; not JSON-file byte equality.'})
held=load(ROOT/'reports/implementation-10/source-sha256.json')
source=[{'path':r['path'],'held':r['sha256'],'current':sha(ROOT/r['path']),'snapshot':sha(ROOT/'reports/implementation-10/source'/r['path'])} for r in held]
save('saved-comparisons.json',{'datasets':comparison,'held_files':source,'held_unchanged':all(r['held']==r['current']==r['snapshot'] for r in source)})
print(json.dumps({'regression_calls':len(rows),'regression_passed':sum(r['passed'] for r in rows),'failed':[r['case'] for r in rows if not r['passed']],'unchanged_data_rows':sum(r['rows'] for r in comparison if r['same_ids'] and not r['changed_response_data']),'held_unchanged':all(r['held']==r['current']==r['snapshot'] for r in source)},ensure_ascii=False))
