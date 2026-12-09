"""Replay quality08 inputs through the active candidate and check the changed clause endings using two synthetic products."""
from pathlib import Path
source=Path(__file__).resolve().parents[1].joinpath('quality-08/probes.py').read_text(encoding='utf8').replace('specification-08','specification-09')
exec(source[:source.index('cases=[]')])
cases=[];expected={};prior_positive={}
for group,file in [('raw08','public-api'),('qualified08','qualification')]:
    for x in read(ROOT/f'reports/quality-08/{file}.json'):
        if group=='raw08' and len(cases)<193:
            expected[len(cases)]=[r['evidence'] for r in x['raw_response']['data']['results']]
        cases.append((x['label'],x['query'],x['source'],x['expected_support'],group))
q='솔무대 조명함 구입 비용은 얼마야?'
for source_kind,record in [('paid','솔무대 조명함을 43,000원에 샀다.'),('price','솔무대 조명함 구입가는 4만 3천 원이었다.')]:
    for connective in ('이었고','이었으며'):
        for relation,owner,amount,allowed in [('equal','조명함','43,000',True),('conflict','조명함','28,000',False),('other','계기함','28,000',True)]:
            correction=f'솔무대 {owner} 구입가는 34,000원이 아니고 {amount}원{connective} 보관함 구입가는 5,000원이었다.'
            for rev in (False,True):
                if allowed:prior_positive[len(cases)]=record
                body=' '.join((correction,record) if rev else (record,correction))
                cases.append((f'{source_kind}/{connective}/{relation}/{rev}',q,body,allowed,'separate_review'))
adapter=source[source.index('outputs=[]'):]
adapter=adapter.replace("            if i not in expected and ev and want:ok=ok and all(e.get('amount_krw',24000)==24000 and '24,000원' in e['quote'] for block in ev for e in block)","            if i in prior_positive:ok=ok and [e['quote'] for block in ev for e in block]==[prior_positive[i]]")
exec(adapter)

