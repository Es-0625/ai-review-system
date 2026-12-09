"""Attribute the site to both statements. Serialize 24 controls from immutable formal08 code only."""
from pathlib import Path
s=Path(__file__).resolve().with_name('probes.py').read_text(encoding='utf8')
setup=s[:s.index('cases=[]')].replace("ROOT/'service'","ROOT/'reports/development-08/code-snapshot/service'").replace("path.relative_to(ROOT).as_posix()","path.relative_to(ROOT/'reports/development-08/code-snapshot').as_posix()")
exec(setup)
cases=[];expected={}
q='솔무대 음향함 구입 비용은 얼마야?'
for kind,stated in [('actual','솔무대 음향함을 24,000원에 샀다.'),('field','솔무대 음향함 구입가는 24,000원이었다.')]:
    for end,truth in [('24,000원',True),('16,000원',False)]:
        for shape in ['standalone','correction_first','correction_last']:
            correction=f'솔무대 음향함 구입가는 32,000원이 아니라 {end}이었다.'
            if shape=='correction_first':correction=correction[:-3]+'었고 보관함 구입가는 8,000원이었다.'
            if shape=='correction_last':correction='솔무대 보관함 구입가는 8,000원이었고 '+correction
            assert '원이었고' in correction or shape=='standalone'
            for reverse in [False,True]:
                b=' '.join([correction,stated] if reverse else [stated,correction])
                cases.append((f'{kind}/{end}/{shape}/{reverse}',q,b,truth,'both_venues'))
exec(s[s.index('outputs=[]'):].replace("OUT/'public-api.json'","OUT/'qualification.json'"))

