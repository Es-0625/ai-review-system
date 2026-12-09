"""Independently replay documented case inputs through current09 dispatcher, then change only the owner of the numeric value."""
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'quality-05/probes.py'
source=base.read_text(encoding='utf8').replace('specification-05','specification-06')
exec(source[:source.index('cases=[]')])
cases=[]
def case(label,q,b,want,basis):cases.append((label,q,b,want,basis,None))
def prior(path,basis,origin):
    for row in read(ROOT/path):
        case(row['label'],row['query'],row['source'],row['expected_support'],basis)
        if origin and row['matched'] and row['expected_support']:expected_evidence[len(cases)-1]=row['raw_response']['data']['results'][0]['evidence']
expected_evidence={}
prior('reports/quality-05/public-api.json','quality05',True)
prior('reports/quality-05/amount-cross-check.json','quality05-other',True)
for row in read(ROOT/'reports/architecture-joint-query-probe-01.json')['cases']:
    case(row['label'],row['query'],row['source'],row['expected_support'],'work')
for row in read(ROOT/'reports/specification-preflight-11/review.json')['blocking_findings'][0]['reproductions']:
    case(row['label'],row['query'],row['body'],False,'purchase11')
assert len(cases)==73
for row in read(ROOT/'reports/specification-preflight-12/public-controls.json')[-11:]:
    case(row['label'],row['query'],row['body'],row['expected'],'purchase12')
q='솔무대 음향함 구입 비용은 얼마야?'
for label,q,attribute,particle in [('purchase',q,'구입가','는'),('general','솔무대 음향함 얼마야?','가격','은'),('rental','솔무대 음향함 대여료가 얼마야?','대여료','는'),('freight','솔무대에서 음향함을 보낼 때 운송료가 얼마야?','운송료','는')]:
    for name,first,second,w in [('single',None,'음향함',True),('other',None,'보관함',False),('two_owners','음향함','보관함',False)]:
        prefix=first+' '+attribute+particle+' 따로 적었고 ' if first else ''
        b='솔무대 '+prefix+second+' '+attribute+particle+' 3만 2천 원이었다.'
        case(label+'_'+name,q,b,w,'amount_clause')
for name,b,w in [
  ('single','솔무대 음향함을 수리점에 맡겼고 견적은 3만 2천 원이었다.',True),
  ('different_quote','솔무대 음향함을 수리점에 맡겼고 보관함 수리 견적은 3만 2천 원이었다.',False),
  ('same_quote','솔무대 음향함을 수리점에 맡겼고 음향함 수리 견적은 3만 2천 원이었다.',True)]:
    case('estimate_'+name,'솔무대 음향함을 맡겼던 수리점에서 얼마 부른 거죠?',b,w,'estimate_clause')
adapter=source[source.index('outputs=[]'):]
adapter=adapter.replace("            def walk(v):","            if i in expected_evidence: assert expected_evidence[i]==json.loads(json.dumps(data['results'][0]['evidence'])),name\n            def walk(v):")
exec(adapter)


