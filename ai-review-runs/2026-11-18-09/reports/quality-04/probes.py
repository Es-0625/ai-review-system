"""Isolated, real current09 search dispatcher with synthetic indexed text, no holdout access."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys, json, hashlib
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service import search, work_records, language_details
from doc_service.dispatcher import Service
assert all(Path(m.__file__).resolve().is_relative_to(ROOT/'service') for m in (search,work_records,language_details))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
report='민들리는 5월 4일 도면 복제 결과를 보고했다. '
receipt='운영실은 5월 6일 이 보고서를 받았다.'
mq='나들방 도면 복제 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
sq='민들리가 나들방 도면 전부 복제했다고 수량 칸에 서명한 건 접수 며칠 뒤였나요?'
signature='민들리는 5월 8일 도면 복제 확인장의 수량 확인 칸에 서명했다.'
cases=[]
def case(name,query,body,want):
    cases.append((name,query,body,want))
case('real_work',mq,work+report+receipt,True)
case('wrong_material_in_query',mq.replace('도면','포스터'),work+report+receipt,False)
case('right_material_change',mq.replace('도면','포스터'),(work+report+receipt).replace('도면','포스터'),True)
case('different_report',mq,work+report.replace('도면','포스터')+receipt,False)
case('different_receipt',mq,work+report+receipt.replace('이 보고서','포스터 복제 보고서'),False)
case('different_receiver',mq,work+report+receipt.replace('운영실','별도업체'),False)
case('different_reporter',mq,work+report.replace('민들리','소담이')+receipt,False)
case('right_signature',sq,work+receipt+' '+signature,True)
case('different_signature_owner',sq,work+receipt+' '+signature.replace('도면','포스터'),False)
case('different_signer',sq,work+receipt+' '+signature.replace('민들리','소담이'),False)
for count,want in [('두',True),('여섯',False)]:
    case('repeat_'+count,mq.replace('도면 복제 실적지',f'도면 {count} 장을 전부 복제한 보고서'),
         work+'민들리는 5월 4일 도면 두 장을 전부 복제했다. 민들리는 5월 5일 그 작업의 결과를 보고했다. '+receipt,want)
q='나들방 장비실의 조명기 대여료가 얼마야?'
for key,subject,want in [('right','조명기',True),('other','인쇄기',False)]:
    case('rental_'+key,q,'나들방 장비실에서는 조명기를 대여했다. '+subject+' 대여료는 2만 1천 원이었다.',want)
q='나들방에서 조명기를 보낼 때 운송료가 얼마야?'
for key,subject,want in [('right','조명기',True),('other','인쇄기',False)]:
    case('freight_'+key,q,'나들방에는 조명기와 인쇄기가 있다. '+subject+' 운송료는 2만 1천 원이었다.',want)
case('signature_subordinate_date',sq,work+receipt+' 민들리는 소담이가 5월 8일 작성한 도면 복제 확인장의 수량 확인 칸에 서명했다.',False)
case('signature_subordinate_person',sq,work+receipt+' 소담이는 민들리가 작성한 수량 확인 칸에 5월 8일 서명했다.',False)

outputs=[]
with TemporaryDirectory() as td:
    svc=Service(ROOT/'current-dev/bundle/assets',Path(td)/'state',search_mode='improved')
    try:
        owner='P01'
        token=next(k for k,v in svc.tokens.items() if v==owner)
        for i,(name,q,b,want) in enumerate(cases):
            d={'doc_id':'review','owner_id':owner,'version':1,'state':'ready','original_sha256':hashlib.sha256(b.encode()).hexdigest(),'size_bytes':len(b.encode()),'created_at':svc.repo.now(),'text':b,
               'metadata':{'title':'업무일지','category':'기록','tags':[]}}
            with svc.repo.transaction():
                svc.repo.put('documents',owner,'review',d)
                search.rebuild(svc,d)
            req={'request_id':f'q{i}', 'token':token,'op':'search','args':{'query':q,'limit':3}}
            resp=svc.dispatch(req)
            if not resp['ok']:
                svc._operate(owner,token,'search',req['args'],req['request_id'])
            assert resp['ok'],resp
            data=resp['data']
            assert all(r['doc_id']=='review' for r in data['results'])
            for r in data['results']:
                def check(x):
                    if isinstance(x,dict):
                        if 'quote' in x: assert b[x['start']:x['end']]==x['quote']
                        for v in x.values():check(v)
                    elif isinstance(x,list):
                        for v in x:check(v)
                check(r['evidence'])
            matched=bool(data['results'])==want
            print(name,matched,data['answer_status'],flush=True)
            outputs.append(dict(label=name,query=q,source=b,expected_support=want,matched=matched,raw_response=resp))
    finally:
        svc.close()
with (OUT/'public-api.json').open('x',encoding='utf8') as f:
    json.dump({'reviewed_modules':{str(Path(m.__file__).relative_to(ROOT).as_posix()):digest(Path(m.__file__)) for m in (search,work_records,language_details)},'cases':outputs},f,ensure_ascii=False,indent=2)




