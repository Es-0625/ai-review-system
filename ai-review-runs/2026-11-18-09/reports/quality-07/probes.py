"""Replay previous raw source/question pairs in current09, bind positive results to exact evidence, and check the purchase amount explicitly stated."""
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'quality-05/probes.py'
source=base.read_text(encoding='utf8').replace('specification-05','specification-07')
exec(source[:source.index('cases=[]')])
cases=[]
evidence={}
for name in ('public-api','value-labels'):
    for row in read(ROOT/f'reports/quality-06/{name}.json'):
        i=len(cases)
        cases.append((row['label'],row['query'],row['source'],row['expected_support'],'quality06',None))
        if row['expected_support']:
            evidence[i]=row['raw_response']['data']['results'][0]['evidence']
assert len(cases)==111
for row in read(ROOT/'reports/specification-preflight-14/public-controls.json')[332:]:
    i=len(cases)
    cases.append((row['label'],row['query'],row['body'],row['expected'],row['basis'],None))
    if row['expected']:
        evidence[i]=row['public']['results'][0]['evidence']
allowed={}
q='솔무대 음향함 구입 비용은 얼마야?'
for label,body,value in [
  ('same_amount','솔무대 음향함을 2만 4천 원에 샀다. 음향함 가격은 2만 4천 원이었다.',24000),
  ('different_actual_cost','솔무대 음향함을 2만 4천 원에 샀다. 음향함 가격은 3만 2천 원이었다.',24000),
  ('explicit_retail_then_purchase','솔무대 음향함 가격은 3만 2천 원이었고 음향함을 2만 4천 원에 샀다.',24000),
  ('same_object_purchased_at_store','솔무대 음향함을 문구점에서 샀다. 음향함 가격은 3만 2천 원이었다.',32000),
  ('explicit_discount','솔무대 음향함을 할인받아 2만 4천 원에 샀다. 음향함 정가는 3만 2천 원이었다.',24000)]:
    allowed[len(cases)]=value
    cases.append((label,q,body,None,'actual_purchase_amount',None))
adapter=source[source.index('outputs=[]'):]
adapter=adapter.replace("            def walk(v):","            if i in evidence: assert evidence[i]==json.loads(json.dumps(data['results'][0]['evidence'])),name\n            def walk(v):")
adapter=adapter.replace("            if not ok:", "            if i in allowed:\n                values=[e.get('amount_krw') for r in data['results'] for e in r['evidence']]\n                ok=not values or values==[allowed[i]]\n            if not ok:")
adapter=adapter.replace("expected_support=want,matched=ok","expected_support=want,only_supported_amount=allowed.get(i),matched=ok")
exec(adapter)

