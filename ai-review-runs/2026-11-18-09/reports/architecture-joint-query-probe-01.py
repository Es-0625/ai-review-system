"""Root reproductions on the immutable formal05 source, never current edits."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
SNAP=ROOT/'reports/development-05/code-snapshot'
sys.path.insert(0,str(SNAP/'service'))
from doc_service.dispatcher import Service
from doc_service import search

assert Path(search.__file__).resolve().is_relative_to(SNAP)
base='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. 민들리는 5월 4일 도면 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.'
dateq='나들방 도면 복제 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
doneq='나들방 도면 여섯 장을 전부 복제 완료한 기록을 찾아줘.'
cases=[('single_date',dateq,base,True),('single_done',doneq,base,True)]
for name,q in [('date',dateq),('done',doneq)]:
    for objects in ['도면과 포스터','포스터와 도면']:
        cases.append((name+'_joint_query_'+objects,q.replace('도면',objects),base,False))
for objects in ['포스터와 도면','도면과 포스터']:
    cases.append(('joint_source_'+objects,doneq,base.split(' 민들리는')[0].replace('도면',objects),False))
out=[]
with TemporaryDirectory() as temp:
    svc=Service(ROOT/'current-dev/bundle/assets',Path(temp)/'state',search_mode='improved')
    try:
        owner='P01'; token=next(k for k,v in svc.tokens.items() if v==owner)
        for i,(label,q,body,expected) in enumerate(cases):
            doc={'doc_id':'root-probe','owner_id':owner,'version':1,'state':'ready',
                 'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode()),
                 'created_at':svc.repo.now(),'text':body,'metadata':{'title':'업무일지','category':'기록','tags':[]}}
            with svc.repo.transaction():
                svc.repo.put('documents',owner,'root-probe',doc);search.rebuild(svc,doc)
            request={'request_id':f'root-probe-{i}','token':token,'op':'search','args':{'query':q,'limit':3}}
            response=svc.dispatch(request)
            assert response['ok']
            matched=bool(response['data']['results'])==expected
            out.append({'label':label,'query':q,'source':body,'expected_support':expected,
                        'matched':matched,'request':request,'response':response})
            print(label,matched)
    finally:svc.close()
with (ROOT/'reports/architecture-joint-query-probe-01.json').open('x',encoding='utf8') as f:
    json.dump({'source_snapshot':'reports/development-05/code-snapshot','cases':out,
               'matched':sum(x['matched'] for x in out),'total':len(out)},f,ensure_ascii=False,indent=2)
