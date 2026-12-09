from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'quality-05/probes.py').read_text(encoding='utf8').replace('specification-05','specification-07')
setup=source[:source.index('cases=[]')].replace("ROOT/'service'","ROOT/'reports/development-07/code-snapshot/service'").replace("path.relative_to(ROOT).as_posix()","path.relative_to(ROOT/'reports/development-07/code-snapshot').as_posix()")
exec(setup)
cases=[]
q='솔무대 음향함 구입 비용은 얼마야?'
for key,paid in [('mixed','2만 4천 원'),('digits','24000원'),('comma','24,000원')]:
    for label,amount in [('equal','2만 4천 원'),('conflict','3만 2천 원')]:
        b=f'솔무대 음향함을 {paid}에 샀다. 음향함 가격은 {amount}이었다.'
        cases.append((key+'_'+label,q,b,None,'purchase_format',None))
adapter=source[source.index('outputs=[]'):].replace("OUT/'public-api.json'","OUT/'amount-format.json'")
adapter=adapter.replace("            if not ok:","            values=[e.get('amount_krw') for r in data['results'] for e in r['evidence']]\n            ok=not values or values==[24000]\n            if not ok:")
adapter=adapter.replace('expected_support=want,matched=ok','expected_support=want,only_supported_amount=24000,matched=ok')
exec(adapter)

