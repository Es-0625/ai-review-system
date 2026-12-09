"""Check remaining amount consumers and the same property using ordinary digit notation."""
from pathlib import Path
source=Path(__file__).resolve().with_name('probes.py').read_text(encoding='utf-8-sig')
base=source[:source.index('cases=[]')].replace("ROOT/'service'","ROOT/'reports/development-05/code-snapshot/service'")
base=base.replace("path.relative_to(ROOT).as_posix()","path.relative_to(ROOT/'reports/development-05/code-snapshot').as_posix()")
exec(base)
cases=[]
def case(label,q,b,w):cases.append((label,q,b,w,'other_amount_consumers',None))
for name,q,source_label in [('purchase','솔무대 음향함 구입 비용은 얼마야?','구입가'),('price','솔무대 음향함 얼마야?','가격')]:
    for notation in ('3만 2천 원','32000원'):
        for name2,q2,owner,w in [('single',q,'음향함',True),('joint_source',q,'보관함과 음향함',False),('joint_query',q.replace('음향함','보관함과 음향함'),'음향함',False)]:
            case(name+notation+name2,q2,'솔무대 '+owner+' '+source_label+('는 ' if name=='purchase' else '은 ')+notation+'이었다.',w)
for x in read(OUT/'public-api.json'):
    if x['matched'] or x['group'] not in ('estimate','query_owner'):continue
    b=x['source'].replace('3만 2천 원','32000원').replace('2만 1천 원','21000원')
    case(x['label']+'_digits',x['query'],b,False)
exec(source[source.index('outputs=[]'):].replace("OUT/'public-api.json'","OUT/'amount-cross-check.json'"))


