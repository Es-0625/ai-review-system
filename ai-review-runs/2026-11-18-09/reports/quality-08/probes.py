"""Run current candidate in a temporary private repository with real search and exact raw citations."""
import hashlib,json,sys,re,collections
from pathlib import Path
from tempfile import TemporaryDirectory
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'service'))
from doc_service import search,work_records,language_details,verified_search
from doc_service.dispatcher import Service
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=read(ROOT/'reports/specification-08/review.json')
for module in [search,work_records,language_details,verified_search]:
    path=Path(module.__file__).resolve()
    assert path.is_relative_to(ROOT/'service') and sha(path)==spec['approval_bindings']['code_sha256'][path.relative_to(ROOT).as_posix()]
cases=[]
expected={}
prev=read(ROOT/'reports/specification-preflight-19/public-controls.json')
by_input={(x['query'],x['body']):x for x in prev}
for filename in ('public-api','amount-format-checked'):
    for x in read(ROOT/f'reports/quality-07/{filename}.json'):
        prior=by_input[(x['query'],x['source'])]
        expected[len(cases)]=[r['evidence'] for r in prior['public']['results']]
        cases.append((x['label'],x['query'],x['source'],bool(expected[len(cases)]),'quality07/'+filename))
keys={(x[1],x[2]) for x in cases}
for n,basis in [(15,'purchase-own-proof'),(16,'purchase-field-order'),(17,'same-purchase-status'),(18,'same-purchase-correction'),(19,'purchase-payment-and-corrected-value')]:
    for x in read(ROOT/f'reports/specification-preflight-{n}/public-controls.json'):
        key=(x['query'],x['body'])
        if x['basis']!=basis or key in keys:continue
        keys.add(key)
        expected[len(cases)]=[r['evidence'] for r in by_input[key]['public']['results']]
        cases.append((x['label'],*key,bool(expected[len(cases)]),'recent/'+basis))
q='솔무대 음향함 구입 비용은 얼마야?'
for fact in ['actual','field']:
    stated='솔무대 음향함을 24,000원에 샀다.' if fact=='actual' else '솔무대 음향함 구입가는 24,000원이었다.'
    for label,end,want in [('match','24,000원',True),('different','16,000원',False)]:
        for form,clause in [('alone',f'음향함 구입가는 32,000원이 아니라 {end}이었다.'),('then_other_field',f'음향함 구입가는 32,000원이 아니라 {end}이었고 보관함 구입가는 8,000원이었다.')]:
            for rev in (False,True):
                b=' '.join([clause,stated] if rev else [stated,clause])
                cases.append((f'{fact}/{label}/{form}/{rev}',q,b,want,'owned_correction'))
outputs=[]
with TemporaryDirectory() as td:
    svc=Service(ROOT/'current-dev/bundle/assets',Path(td)/'state',search_mode='improved')
    try:
        owner='P01'
        token=next(k for k,v in svc.tokens.items() if v==owner)
        for i,(label,q,b,want,group) in enumerate(cases):
            d={'doc_id':'review','owner_id':owner,'version':1,'state':'ready','original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode()),'created_at':svc.repo.now(),'text':b,'metadata':{'title':'업무일지','category':'기록','tags':[]}}
            with svc.repo.transaction():
                svc.repo.put('documents',owner,'review',d)
                search.rebuild(svc,d)
            req={'request_id':f'q{i}','token':token,'op':'search','args':{'query':q,'limit':3}}
            resp=svc.dispatch(req);assert resp['ok'],resp
            data=resp['data']
            ev=json.loads(json.dumps([r['evidence'] for r in data['results']]))
            def walk(v):
                if isinstance(v,dict):
                    if 'quote' in v:assert b[v['start']:v['end']]==v['quote']
                    for x in v.values():walk(x)
                elif isinstance(v,list):
                    for x in v:walk(x)
            walk(ev)
            ok=expected[i]==ev if i in expected else bool(ev)==want
            if i not in expected and ev and want:ok=ok and all(e.get('amount_krw',24000)==24000 and '24,000원' in e['quote'] for block in ev for e in block)
            if not ok:print('MISMATCH',label,group)
            outputs.append(dict(label=label,group=group,query=q,source=b,expected_support=want,matched=ok,raw_response=resp))
    finally:svc.close()
print(collections.Counter((r['group'],r['matched']) for r in outputs))
with (OUT/'public-api.json').open('x',encoding='utf8') as f:json.dump(outputs,f,ensure_ascii=False,indent=2)

