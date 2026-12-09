"""Run the same independent dispatcher adapter against both 04 immutable snapshots."""
from pathlib import Path
P=Path(__file__).resolve().with_name('probes.py')
driver=P.read_text(encoding='utf-8-sig')
setup=driver.split("case('real_work'")[0]
setup=setup.replace("ROOT/'service'","ROOT/'reports/development-04/code-snapshot/service'")
adapter=driver[driver.index('outputs=[]'):].replace("OUT/'public-api.json'","OUT/'sister-api.json'")
exec(setup)
q='나들방 도면을 전부 복제한 날과 보고서를 작성한 날은 각각 언제야?'
for material,want in [('도면',True),('포스터',False)]:
    case('written_'+material,q,work+f'{material} 복제 보고서의 작성일은 5월 6일이다.',want)
    case('arrived_'+material,mq,work+report+f'5월 6일 {material} 복제 보고서가 운영실에 도착했다.',want)
    case('arrived_sentence_'+material,mq,work+report+f'{material} 복제 보고서가 5월 6일 운영실에 도착했다.',want)
    case('reported_explicit_'+material,mq,work+f'민들리는 5월 4일 {material} 복제 결과를 보고했다. '+receipt,want)
q='나들방 조명기를 보낼 때 운송료를 나눠 냈잖아. 두 번째로 낸 금액이 얼마야?'
for material,want in [('조명기',True),('인쇄기',False)]:
    case('installment_'+material,q,'나들방 조명기 운송료는 두 번 냈다. '+material+' 운송료의 둘째 몫은 2만 1천 원이었다.',want)
q='나들방 장비실의 조명기 대여료가 얼마야?'
for label,prefix in [('denied','조명기를 대여하지 않았다.'),('hypothetical','조명기를 대여했다면 알려 달라.'),('direct','조명기를 대여했다.')]:
    case('rental_antecedent_'+label,q,'나들방 장비실에서는 '+prefix+' 대여료는 2만 1천 원이었다.',label=='direct')
exec(adapter)

