"""Check the same adjacent-value issue when the two source price labels have different roles."""
from pathlib import Path
source=(Path(__file__).resolve().parents[1]/'quality-05/probes.py').read_text(encoding='utf8').replace('specification-05','specification-06')
setup=source[:source.index('cases=[]')].replace("ROOT/'service'","ROOT/'reports/development-06/code-snapshot/service'")
setup=setup.replace("path.relative_to(ROOT).as_posix()","path.relative_to(ROOT/'reports/development-06/code-snapshot').as_posix()")
exec(setup)
cases=[]
def case(label,q,b,w):cases.append((label,q,b,w,'different_attribute_labels',None))
for q,label,attr,particle in [('솔무대 음향함 대여료가 얼마야?','rental','대여료','는'),('솔무대에서 음향함을 보낼 때 운송료가 얼마야?','freight','운송료','는'),('솔무대 음향함 구입 비용은 얼마야?','purchase','구입가','는'),('솔무대 음향함 얼마야?','general','가격','은')]:
    for value_word,value,expected in [('other_role','보관함 수리 견적은',False),('other_role_same_item','음향함 수리 견적은',False),('direct',None,True)]:
        b='솔무대 음향함 '+attr+particle+(' 따로 적었고 '+value if value else '')+' 3만 2천 원이었다.'
        case(label+'_'+value_word,q,b,expected)
exec(source[source.index('outputs=[]'):].replace("OUT/'public-api.json'","OUT/'value-labels.json'"))

