"""Call current09 search from a private, ready, owner-scoped synthetic index."""
import hashlib,json,sys
from pathlib import Path
from tempfile import TemporaryDirectory
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'service'))
from doc_service import search,work_records,language_details
from doc_service.dispatcher import Service
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=read(ROOT/'reports/specification-05/review.json')
for module in [search,work_records,language_details]:
    path=Path(module.__file__).resolve()
    assert path.is_relative_to(ROOT/'service') and digest(path)==spec['approval_bindings']['code_sha256'][path.relative_to(ROOT).as_posix()]
cases=[]
for filename in ('public-api','sister-api'):
    for x in read(ROOT/f'reports/quality-04/{filename}.json')['cases']:
        cases.append((x['label'],x['query'],x['source'],x['expected_support'],'quality04',x['raw_response']['data']['results'] if x['expected_support'] else None))
pre=read(ROOT/'reports/specification-preflight-09/public-controls.json')
for x in pre:
    if bool(x['public']['results'])!=x['expected']:
        cases.append((x['label'],x['query'],x['body'],x['expected'],'pre09',None))
assert len(cases)==33
def case(label,q,b,want,group):cases.append((label,q,b,want,group,None))
for role,q,kind,verb in [('rental','나들방 장비실의 조명기 대여료가 얼마야?','대여료','대여했다'),
                          ('freight','나들방에서 조명기를 보낼 때 운송료가 얼마야?','운송료','보냈다')]:
    for owner,expected in [('조명기',True),('인쇄기',False),('인쇄기와 조명기',False)]:
        case(role+owner,q,'나들방 장비실에서는 '+owner+'를 '+verb+'. '+kind+'는 2만 1천 원이었다.',expected,'single_joint')
    jointq=q.replace('조명기','인쇄기와 조명기')
    case(role+'_two_requested',jointq,'나들방 장비실에서는 조명기를 '+verb+'. '+kind+'는 2만 1천 원이었다.',False,'query_owner')
q='솔무대 음향함을 맡겼던 수리점에서 얼마 부른 거죠?'
for owners,want in [('음향함',True),('보관함과 음향함',False),('음향함과 보관함',False)]:
    case('estimate_'+owners,q,'솔무대 '+owners+'을 수리점에 맡겼고 견적은 3만 2천 원이었다.',want,'estimate')
case('estimate_two_requested',q.replace('음향함','보관함과 음향함'),'솔무대 음향함을 수리점에 맡겼고 견적은 3만 2천 원이었다.',False,'query_owner')
outputs=[]
with TemporaryDirectory() as td:
    svc=Service(ROOT/'current-dev/bundle/assets',Path(td)/'state',search_mode='improved')
    try:
        owner='P01'
        token=next(k for k,v in svc.tokens.items() if v==owner)
        for i,(name,q,b,want,group,oldhits) in enumerate(cases):
            d={'doc_id':'review','owner_id':owner,'version':1,'state':'ready','original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode()),'created_at':svc.repo.now(),'text':b,'metadata':{'title':'업무일지','category':'기록','tags':[]}}
            with svc.repo.transaction():
                svc.repo.put('documents',owner,'review',d)
                search.rebuild(svc,d)
            req={'request_id':f'q{i}','token':token,'op':'search','args':{'query':q,'limit':3}}
            resp=svc.dispatch(req)
            assert resp['ok'],resp
            data=resp['data']
            if oldhits is not None: assert [r['evidence'] for r in oldhits]==json.loads(json.dumps([r['evidence'] for r in data['results']])),name
            def walk(v):
                if isinstance(v,dict):
                    if 'quote' in v: assert b[v['start']:v['end']]==v['quote']
                    for w in v.values():walk(w)
                elif isinstance(v,list):
                    for w in v:walk(w)
            walk(data['results'])
            ok=bool(data['results'])==want
            if not ok:print('MISMATCH',name,b,flush=True)
            outputs.append(dict(label=name,group=group,query=q,source=b,expected_support=want,matched=ok,raw_response=resp))
    finally:svc.close()
print('matches',sum(x['matched'] for x in outputs),'of',len(outputs))
with (OUT/'public-api.json').open('x',encoding='utf8') as f:json.dump(outputs,f,ensure_ascii=False,indent=2)


