"""Cross-domain positive/negative pairs for normal improved search."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'service'))
from doc_service.search import explain


def answer(query,body):
    result=explain(query,{'text':body,'metadata':{'title':'업무 기록','category':'기록','tags':[]}})
    for entry in result['evidence']:
        assert body[entry['start']:entry['end']]==entry['quote']
    return result


class GroundedLanguageTests(unittest.TestCase):
    def test_a_completed_corrective_clause_keeps_its_replacement_before_the_next_field(self):
        q='솔무대 음향함 구입 비용은 얼마야?'
        for proof in ('솔무대 음향함 구입가는 2만 4천 원이었다.','솔무대 음향함을 24,000원에 샀다.'):
            for continuation in ('이었고','이었으며'):
                for value,want in (('16,000',False),('24,000',True)):
                    corrected=f'솔무대 음향함 구입가는 32,000원이 아니라 {value}원{continuation} 보관함 구입가는 8,000원이었다.'
                    for parts in ((proof,corrected),(corrected,proof)):
                        b=' '.join(parts)
                        with self.subTest(b=b):
                            self.assertEqual([proof] if want else [],[e['quote'] for e in answer(q,b)['evidence']])

    def test_a_corrected_purchase_cost_constrains_only_its_own_scope(self):
        q='솔무대 음향함 구입 비용은 얼마야?'
        for proof in ('솔무대 음향함 구입가는 2만 4천 원이었다.','솔무대 음향함을 24,000원에 샀다.'):
            for item,first,second,want in (('음향함','24,000','16,000',False),
                                           ('음향함','32,000','24,000',True),
                                           ('음향함','32,000','16,000',False),
                                           ('보관함','32,000','16,000',True),
                                           ('음향함 두 대','32,000','16,000',True),
                                           ('음향함 개당','32,000','16,000',True)):
                source=f'솔무대 {item} 구입가는 {first}원이 아니라 {second}원이었다.'
                for sentences in ((proof,source),(source,proof)):
                    b=' '.join(sentences)
                    with self.subTest(b=b):
                        evidence=answer(q,b)['evidence']
                        self.assertEqual([proof] if want else [],[entry['quote'] for entry in evidence])

    def test_explicit_purchase_amount_exclusion_has_one_item_scope_and_value(self):
        q='솔무대 음향함 구입 비용은 얼마야?'
        base='솔무대 음향함을 샀다. 음향함 가격은 3만 2천 원이었다. '
        confirmed='음향함 구입가는 2만 4천 원이었다.'
        for note,want in (('음향함 구입가는 24,000원이 아니었다.',False),
                          ('음향함 구입가는 24,000원이 아니라 16,000원이었다.',False),
                          ('보관함 구입가는 24,000원이 아니었다.',True),
                          ('음향함 구입가는 16,000원이 아니었다.',True),
                          ('음향함 두 대 구입가는 24,000원이 아니었다.',True),
                          ('음향함 구입가는 따로 적었다.',True),
                          ('음향함 구입가가 24,000원이 아니라면 연락해 달라.',True)):
            for parts in ((confirmed,note),(note,confirmed)):
                b=base+' '.join(parts)
                with self.subTest(b=b):
                    result=answer(q,b)
                    self.assertEqual(want,result['decision']=='supported')
                    if want:self.assertEqual(24000,result['evidence'][0]['amount_krw'])

        actual='솔무대 음향함을 24,000원에 샀다.'
        for amount,want in (('24,000원',False),('16,000원',True)):
            b=f'{actual} 음향함 구입가는 {amount}이 아니었다.'
            with self.subTest(b=b):
                ev=answer(q,b)['evidence']
                self.assertEqual([actual] if want else [],[x['quote'] for x in ev])

    def test_unresolved_direct_cost_blocks_retail_only_for_its_own_item(self):
        q='솔무대 음향함 구입 비용은 얼마야?'
        bought='솔무대 음향함을 샀다.'
        retail='음향함 가격은 3만 2천 원이었다.'
        for unresolved in ('음향함 구입가는 미정이었다.','음향함 구입 비용은 확인하지 못했다.',
                           '음향함 구입가는 2만 4천 원이 아니었다.','음향함 구입가는 2만 4천 원일 수도 있다.',
                           '음향함 구입가에 대한 답을 기다린다.'):
            for b in (' '.join((bought,retail,unresolved)),' '.join((bought,unresolved,retail))):
                with self.subTest(b=b):self.assertNotEqual('supported',answer(q,b)['decision'])
        for direct in ('음향함 구입가는 2만 4천 원이었고 보관함 가격은 미정이었다.',
                       '보관함 구입가는 미정이었고 음향함 구입가는 2만 4천 원이었다.',
                       '음향함 구입가는 2만 4천 원이었다. 보관함 구입가는 미정이었다.'):
            for b in (' '.join((bought,retail,direct)),' '.join((bought,direct,retail))):
                with self.subTest(b=b):self.assertEqual(24000,answer(q,b)['evidence'][0]['amount_krw'])
        b=' '.join((bought,'보관함 구입가는 미정이었다.',retail))
        self.assertEqual(32000,answer(q,b)['evidence'][0]['amount_krw'])

    def test_direct_purchase_facts_precede_generic_prices_in_any_order(self):
        query='솔무대 음향함 구입 비용은 얼마야?'
        purchase='솔무대 음향함을 샀다.'
        retail='음향함 가격은 3만 2천 원이었다.'
        for heading in ('구입가는','구입 비용은','구매 비용은'):
            direct=f'음향함 {heading} 2만 4천 원이었다.'
            for statements in ((direct,retail),(retail,direct)):
                b=' '.join((purchase,)+statements)
                with self.subTest(b=b):
                    ev=answer(query,b)['evidence']
                    self.assertEqual([direct],[e['quote'] for e in ev])
                    self.assertEqual(24000,ev[0]['amount_krw'])
        for first,second in (('2만 4천 원','1만 6천 원'),('24,000원','1만 6천 원'),('24000원','16000원')):
            for a,b in ((first,second),(second,first)):
                text=f'{purchase} 음향함 구입가는 {a}이었다. 음향함 구입가는 {b}이었다.'
                with self.subTest(text=text):self.assertNotEqual('supported',answer(query,text)['decision'])
        for x,y in (('2만 4천 원','1만 6천 원'),('16,000원','24,000원')):
            b=f'솔무대 음향함을 {x}에 샀다. 음향함을 {y}에 샀다. 음향함 가격은 {y}이었다.'
            with self.subTest(b=b):self.assertNotEqual('supported',answer(query,b)['decision'])
        for direct_paid in ('음향함을 2만 4천 원에 샀다.','음향함을 24,000원에 샀다.'):
            for body in (' '.join((purchase,retail,direct_paid)), ' '.join((direct_paid,purchase,retail))):
                with self.subTest(body=body):
                    for e in answer(query,body)['evidence']:
                        self.assertTrue(e.get('amount_krw')==24000 or e['quote']==direct_paid)
        direct='음향함 구입가는 2만 4천 원이었다.'
        for other in ('보관함 구입가는 1만 6천 원이었다.','보관함 수리 견적은 1만 6천 원이었다.'):
            body=' '.join((purchase,other,retail,direct))
            with self.subTest(body=body):self.assertEqual([direct],[e['quote'] for e in answer(query,body)['evidence']])

    def test_purchase_proof_preserves_the_actual_price_and_predicate_offsets(self):
        from doc_service.language_details import purchase_context
        from doc_service.verified_text import passages
        body='솔무대 음향함 가격은 2만 4천 원이었다. 솔무대에서 운송료 3만 2천 원을 지불했고 음향함을 2만\n4천 원에 구입하고 보관함을 점검했다.'
        r=answer('솔무대 음향함 구입 비용은 얼마야?',body)
        self.assertEqual('supported',r['decision'])
        proof=purchase_context(body,passages(body),0,'음향함')
        self.assertEqual((1,'음향함',24000),(proof.passage_index,proof.owner,proof.purchase_amount))
        self.assertEqual('2만\n4천 원',body[slice(*proof.amount_span)])
        self.assertEqual('구입하고',body[slice(*proof.predicate_span)])

    def test_a_generic_price_cannot_replace_an_explicit_purchase_amount(self):
        q='솔무대 음향함 구입 비용은 얼마야?'
        for purchase in ('2만 4천 원','24,000원','24000원'):
            for price,amount in (('2만 4천 원',24000),('3만 2천 원',32000)):
                for b in (f'솔무대 음향함을 {purchase}에 샀다. 음향함 가격은 {price}이었다.',
                          f'솔무대 음향함 가격은 {price}이었고 음향함을 {purchase}에 샀다.'):
                    with self.subTest(b=b):
                        result=answer(q,b)
                        if amount==24000:self.assertEqual('supported',result['decision'])
                        for e in result['evidence']:
                            if 'amount_krw' in e:self.assertEqual(24000,e['amount_krw'])
                            else:self.assertIn(purchase+'에 샀다',e['quote'])
        for b in ('솔무대에서 음향함을 구입했고 보관함 가격은 3만 2천 원이었다. 음향함 가격은 2만 4천 원이었다.',
                  '솔무대에서 운송료 3만 2천 원을 지불했고 음향함을 2만 4천 원에 구입했다. 음향함 가격은 2만 4천 원이었다.'):
            with self.subTest(b=b):self.assertEqual(24000,answer(q,b)['evidence'][0]['amount_krw'])

    def test_an_implicit_charge_has_one_matching_preceding_transaction(self):
        estimate='솔무대의 {item}을 맡겼던 수리점에서 얼마 부른 거죠?'
        for first,second in (('음향함','보관함'),('보관함','음향함')):
            b=f'솔무대 {first}을 수리점에 맡겼고 {second}을 수리점에 맡겼고 견적은 3만 2천 원이었다.'
            for item in (first,second):
                with self.subTest(b=b,item=item):self.assertNotEqual('supported',answer(estimate.format(item=item),b)['decision'])
        q='솔무대에서 음향함을 보낼 때 운송료가 얼마야?'
        for note,want in (('음향함 운송료를 지불했다.',True),
                          ('음향함 운송료는 따로 적었고 보관함 대여료를 지불했다.',False)):
            b=f'솔무대 {note} 운송료는 3만 2천 원이었다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_unit_and_installment_are_properties_of_the_amount_field(self):
        forms=(
            ('솔무대 보관함 하나에 얼마야? 개당 값이 궁금해.',
             '상자 개당 값', '보관함 가격','보관함 개당 값','상자 가격'),
            ('솔무대 보관함을 보낼 때 운송료를 나눠 냈잖아. 두 번째로 낸 금액이 얼마야?',
             '상자 운송료의 둘째 몫','보관함 운송료','보관함 운송료의 둘째 몫','상자 운송료'),
        )
        for q,foreign,plain,qualified,other in forms:
            for first,second,want in ((foreign,plain,None),(plain,foreign,None),
                                      (other,qualified,32000),(qualified,other,12000)):
                first_case='는' if first.endswith('료') else '은'
                second_case='는' if second.endswith('료') else '은'
                b=f'솔무대 {first}{first_case} 1만 2천 원이었고 {second}{second_case} 3만 2천 원이었다.'
                with self.subTest(q=q,b=b):
                    a=answer(q,b)
                    self.assertEqual(want,[e.get('amount_krw') for e in a['evidence']][0] if a['evidence'] else None)

        q='솔무대 보관함 두 대 구입 비용은 얼마야?'
        for heading,want in (('보관함 두 대',True),('보관함 세 대',False),('보관함',False)):
            b=f'솔무대 상자 두 대 구입가는 1만 2천 원이었고 {heading} 구입가는 3만 2천 원이었다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_each_value_belongs_to_its_own_field_and_material(self):
        for role,q in (('구입가','솔무대 보관함 구입 비용은 얼마야?'),('가격','솔무대 보관함 얼마야?'),
                       ('대여료','솔무대 보관함 대여료는 얼마야?'),('운송료','솔무대 보관함 운송료는 얼마야?')):
            for item,field,want in (('상자',role,False),('상자','수리 견적',False),
                                    ('보관함','수리 견적',False),('보관함',role,True)):
                particle='은' if role=='가격' else '는'
                other='은' if field in ('수리 견적','가격') else '는'
                b=f'솔무대 보관함 {role}{particle} 따로 적었고 {item} {field}{other} 3만 2천 원이었다.'
                with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
            b=f'솔무대 상자 {role}{particle} 1만 2천 원이었고 보관함 {role}{particle} 3만 2천 원이었다.'
            with self.subTest(b=b):self.assertEqual(32000,answer(q,b)['evidence'][0]['amount_krw'])
        q='솔무대 보관함을 맡겼던 수리점에서 얼마 부른 거죠?'
        for owner,want in (('상자 수리 ',False),('보관함 수리 ',True),('',True)):
            b=f'솔무대 보관함을 수리점에 맡겼고 {owner}견적은 3만 2천 원이었다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_generic_price_uses_the_object_of_an_asserted_purchase(self):
        query='솔무대 보관함 구입 비용은 얼마야?'
        fee='보관함 가격은 3만 2천 원이었다.'
        for transaction,want in (
            ('솔무대에서 보관함을 구입했다.',True),
            ('솔무대에서 상자를 점검하고 보관함을 구입했다.',True),
            ('솔무대에서 보관함을 구입하고 상자를 점검했다.',True),
            ('솔무대에서 보관함을 점검하고 상자를 구입했다.',False),
            ('솔무대에서 상자를 구입하고 보관함을 점검했다.',False),
            ('솔무대에서 보관함을 대여했고 상자만 구입했다.',False),
            ('솔무대에서 보관함과 상자를 구입했다.',False),
            ('솔무대에서 보관함을 구입할 예정이다.',False),
            ('솔무대에서 보관함을 구입했다면 신청한다.',False),
            ('솔무대에서 보관함을 구입하지 않았다.',False),
        ):
            with self.subTest(transaction=transaction):
                self.assertEqual(want,answer(query,transaction+' '+fee)['decision']=='supported')
        for end,want in (('이 보관함을 구매했다.',True),('상자만 구매했다.',False),
                         ('보관함을 구매한다면 기록한다.',False)):
            body='솔무대 보관함 가격은 3만 2천 원이었고 '+end
            with self.subTest(body=body):self.assertEqual(want,answer(query,body)['decision']=='supported')

    def test_a_single_work_cannot_stand_for_a_joint_batch_in_query_or_source(self):
        body='가람방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. 민들리는 5월 4일 도면 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.'
        for q in ('가람방 도면 복제 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?',
                  '가람방 도면 여섯 장을 전부 복제 완료한 기록을 찾아줘.'):
            self.assertEqual('supported',answer(q,body)['decision'])
            for owners in ('도면과 포스터','포스터와 도면','포스터 및 도면','포스터, 도면'):
                with self.subTest(q=q,owners=owners):
                    self.assertNotEqual('supported',answer(q.replace('도면',owners),body)['decision'])
                    self.assertNotEqual('supported',answer(q,body.replace('도면 여섯',owners+' 여섯'))['decision'])

    def test_monetary_questions_and_values_require_one_material(self):
        forms=(
            ('솔무대 {item} 대여료가 얼마야?', '솔무대에서 {item}을 대여했다. 대여료는 3만 2천 원이었다.'),
            ('솔무대에서 {item}을 보낼 때 운송료가 얼마야?', '솔무대에서 {item}을 보냈다. 운송료는 3만 2천 원이었다.'),
            ('솔무대 {item}을 맡겼던 수리점에서 얼마 부른 거죠?', '솔무대 {item}을 수리점에 맡겼고 견적은 3만 2천 원이었다.'),
            ('솔무대 {item} 구입 비용은 얼마야?', '솔무대 {item} 구입가는 3만 2천 원이었다.'),
            ('솔무대 {item} 얼마야?', '솔무대 {item} 가격은 3만 2천 원이었다.'),
        )
        for query,body in forms:
            for other in ('운반함과 보관함','보관함과 운반함','운반함 및 보관함','운반함, 보관함'):
                for asked,source,want in (('보관함','보관함',True),('보관함',other,False),(other,'보관함',False)):
                    q=query.format(item=asked);b=body.format(item=source)
                    with self.subTest(q=q,b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_a_joint_transaction_never_assigns_its_unallocated_fee_to_one_item(self):
        forms=(('녹음기','를',True),('스캐너와 녹음기','를',False),('녹음기와 스캐너','를',False),
               ('서랍과 녹음기','를',False),('녹음기 및 서랍','을',False),('스캐너 및 녹음기','를',False),
               ('스캐너, 녹음기','를',False),('녹음기, 스캐너','를',False),('스캐너·녹음기','를',False))
        for q,action,fee in (('나들방 장비실의 녹음기 대여료가 얼마야?','대여했다','대여료'),
                             ('나들방에서 녹음기를 보낼 때 운송료가 얼마야?','보냈다','운송료')):
            for objects,particle,want in forms:
                for b in (f'나들방에서 {objects}{particle} {action}. {fee}는 2만 1천 원이었다.',
                          f'나들방에서 {objects}{particle} {action[:-1]}고 {fee}는 2만 1천 원이었다.',
                          f'나들방에서 {objects}의 {fee}는 2만 1천 원이었다.'):
                    with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
            b=f'나들방에서 녹음기를 {action}. 이어서 녹음기와 스캐너를 함께 {action}. {fee}는 2만 1천 원이었다.'
            with self.subTest(b=b):self.assertNotEqual('supported',answer(q,b)['decision'])

    def test_explicit_material_in_query_writing_and_arrival_dates_is_binding(self):
        work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        report='민들리는 5월 4일 도면 복제 결과를 보고했다. '
        for item,want in (('도면',True),('지도',False)):
            q=f'나들방 {item} 복제 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
            with self.subTest(q=q):self.assertEqual(want,answer(q,work+report+'운영실은 5월 6일 이 보고서를 받았다.')['decision']=='supported')
            obj='도면을' if item=='도면' else '지도를'
            q=f'나들방 {obj} 복제한 뒤 남긴 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
            with self.subTest(q=q):self.assertEqual(want,answer(q,work+report+'운영실은 5월 6일 이 보고서를 받았다.')['decision']=='supported')
            for end in (f'5월 6일 {item} 복제 보고서가 운영실에 도착했다.',f'{item} 복제 보고서가 5월 6일 운영실에 도착했다.'):
                q='나들방 도면 복제 실적지는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
                with self.subTest(end=end):self.assertEqual(want,answer(q,work+report+end)['decision']=='supported')
            q='나들방 도면을 전부 복제한 날과 보고서를 작성한 날은 각각 언제야?'
            with self.subTest(written=item):self.assertEqual(want,answer(q,work+f'{item} 복제 보고서의 작성일은 5월 6일이다.')['decision']=='supported')

    def test_mixed_currency_fees_only_inherit_a_real_matching_transaction(self):
        q='나들방 장비실의 녹음기 대여료가 얼마야?'
        for owner,want in (('녹음기',True),('스캐너',False)):
            b='나들방 장비실에서는 녹음기를 대여했다. '+owner+' 대여료는 2만 1천 원이었다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
        for prior,want in (('대여했다.',True),('대여했다면 알려 달라.',False),('대여하려 한다.',False),('대여하지 않았다.',False)):
            b=f'나들방 장비실에서는 녹음기를 {prior} 대여료는 2만 1천 원이었다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
        for s in ('나들방 녹음기 대여료를 알아보려 한다. 대여료는 2만 1천 원이었다.',
                  '나들방 녹음기와 스캐너는 장비실에 있다. 스캐너와 녹음기의 대여료는 2만 1천 원이었다.'):
            with self.subTest(s=s):self.assertNotEqual('supported',answer(q,s)['decision'])
        for q,tail in (('나들방에서 녹음기를 보낼 때 운송료가 얼마야?','운송료는'),
                       ('나들방 녹음기를 보낼 때 운송료를 나눠 냈잖아. 두 번째로 낸 금액이 얼마야?','운송료의 둘째 몫은')):
            for owner,want in (('녹음기',True),('스캐너',False)):
                b=f'나들방 녹음기 운송료는 두 번 냈다. {owner} {tail} 2만 1천 원이었다.'
                with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_report_chain_keeps_the_specific_occurrence_of_repeated_work(self):
        work=('나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
              '민들리는 5월 4일 도면 두 장을 전부 복제했다. ')
        for document,count,day in (('그 작업의 결과','여섯',None),('그 작업의 결과','두','5월 4일'),
                                   ('도면 복제 결과','여섯',None),('도면 복제 결과','두','5월 4일'),
                                   ('도면 여섯 장 복제 결과','여섯','5월 3일'),
                                   ('도면 여섯 장 복제 결과','두',None)):
            q=f'나들방 도면 {count} 장을 전부 복제한 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
            b=work+f'민들리는 5월 5일 {document}를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.'
            with self.subTest(document=document,count=count):
                x=answer(q,b)
                self.assertEqual(day is not None,x['decision']=='supported')
                if day:self.assertIn(day,x['evidence'][0]['work_context']['quote'])
        parts=('나들방에서 민들리가 5월 3일 첫째 서랍의 도면 두 장만 복제했다. '
               '민들리는 5월 4일 둘째 서랍의 도면 두 장만 복제했다. '
               '민들리는 5월 5일 그 작업의 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.')
        for scope,want in (('첫째 서랍의 도면 두 장만',False),('둘째 서랍의 도면 두 장만',True),
                           ('둘째 서랍의 도면 두 묶음만',False),('둘째 서랍의 도면 두 장 전부',False)):
            q=f'나들방 {scope} 복제한 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
            with self.subTest(scope=scope):
                x=answer(q,parts)
                self.assertEqual(want,x['decision']=='supported')
                if want:self.assertIn('둘째 서랍',x['evidence'][0]['work_context']['quote'])

    def test_another_material_starts_a_new_work_report_chain(self):
        source=('나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
                '나들방에서 민들리가 5월 4일 전단 네 장을 전부 복제했다. '
                '민들리는 5월 5일 그 작업의 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.')
        for material,want in (('도면',False),('전단',True)):
            q=f'나들방 {material} 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
            with self.subTest(material=material):self.assertEqual(want,answer(q,source)['decision']=='supported')
    def test_report_and_receipt_link_the_specific_work_material(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        for material,record,want in (('도면','이 보고서',True),('포스터','이 보고서',False),
                                     ('도면','포스터 복제 보고서',False),('도면','도면 복제 보고서',True)):
            b=work+f'민들리는 5월 4일 {material} 복제 결과를 보고했다. 운영실은 5월 6일 {record}를 받았다.'
            with self.subTest(material=material,record=record):self.assertEqual(want,answer(q,b)['decision']=='supported')
        q='나들방 도면 복제 보고서를 운영실에서 넘겨받은 건 며칠이었어?'
        b=work+'민들리는 5월 4일 포스터 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.'
        self.assertNotEqual('supported',answer(q,b)['decision'])
        for other_material in ('종이','색종이'):
            with self.subTest(other_material=other_material):
                self.assertNotEqual('supported',answer(q,b.replace('포스터',other_material))['decision'])

    def test_the_full_owner_of_a_signature_field_must_name_the_same_work(self):
        q='민들리가 나들방 도면 전부 복제했다고 수량 칸에 서명한 건 접수 며칠 뒤였나요?'
        head='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. 운영실은 5월 4일 이 보고서를 받았다. '
        for owner,want in (('도면 복제 확인장',True),('도면 복제 확인장의',True),
                           ('같은 보고서의',True),('도면복제확인장',True),
                           ('장갑 세척표',False),('장갑 세척표의',False),
                           ('장갑 세척 완료 보고서의',False),('장갑 복제 완료 보고서의',False),
                           ('도면 세척 완료 보고서',False),('다른 장부의',False)):
            b=head+'민들리는 5월 5일 '+owner+' 수량 확인 칸에 서명했다.'
            with self.subTest(owner=owner):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_a_signature_attaches_to_its_actual_field(self):
        q='민들리가 나들방 도면 전부 복제했다고 수량 칸에 서명한 건 접수 며칠 뒤였나요?'
        head='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. 운영실은 5월 4일 이 보고서를 받았다. '
        for s,want in (
            ('민들리는 소담이가 수량 확인 칸을 작성한 장부를 옆에 두고 5월 5일 반납표에 서명했다.',False),
            ('민들리는 수량 확인 칸을 살펴보고 5월 5일 반납표에 서명했다.',False),
            ('민들리는 수량 확인 칸을 살펴보고 5월 5일 별도 검수란에 서명했다.',False),
            ('민들리는 5월 5일 열쇠 반납표의 수량 확인 칸에 서명했다.',False),
            ('민들리는 소담이가 반납표를 작성한 장부를 옆에 두고 5월 5일 수량 확인 칸에 서명했다.',True),
            ('민들리는 소담이가 작성한 장부의 수량 확인 칸에 5월 5일 서명했다.',True),
            ('민들리는 인수증을 읽고 5월 5일 수량 확인 칸 바로 밑에 서명했다.',True),
            ('민들리의 5월 5일 서명은 전부 복제했다는 수량 확인 칸에 있다.',True),
            ('민들리의 5월 5일 서명은 수량 확인 칸을 살펴본 뒤 넘겨받은 반납표에 있다.',False)):
            with self.subTest(s=s):self.assertEqual(want,answer(q,head+s)['decision']=='supported')

    def test_signature_title_can_identify_the_named_signer_in_its_main_clause(self):
        q='휘람반의 편지 네 장을 전부 봉인한 실제 실적에 자료실장 확인이 남아 있나?'
        prefix='휘람반 담당자는 5월 2일 편지 네 장 전부를 봉인했다. '
        for tail,want in (('자료실장 주하가 5월 4일 네 장의 봉인 완료 실적란에 서명했다.',True),
                          ('자료실장 주하가 작성한 완료 실적란에 보조원 새림이 5월 4일 서명했다.',False)):
            with self.subTest(tail=tail):self.assertEqual(want,answer(q,prefix+tail)['decision']=='supported')

    def test_dated_report_uses_the_main_predicate_day_and_year(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        for report,receipt,want in (
                ('민들리는 소담이가 5월 4일 작성한 같은 보고서에 복제 결과를 보고했다.','5월 8일',None),
                ('민들리는 5월 4일 소담이가 작성한 같은 보고서에 복제 결과를 보고했다.','5월 8일',None),
                ('5월 4일 작성한 같은 보고서에 민들리가 복제 결과를 보고했다.','5월 8일',None),
                ('민들리는 소담이가 검토한 보고서에 5월 6일 복제 결과를 보고했다.','5월 8일',2),
                ('민들리는 소담이가 2025년 5월 4일 작성한 보고서에 2026년 5월 6일 복제 결과를 보고했다.','2026년 5월 8일',2)):
            b=work+report+' 운영실은 '+receipt+' 이 보고서를 받았다.'
            with self.subTest(report=report):
                x=answer(q,b)
                self.assertEqual(want is not None,x['decision']=='supported')
                if want:
                    self.assertEqual(want,x['evidence'][-1]['calculation']['days'])
                    self.assertEqual((5,6),tuple(x['evidence'][0]['date_value']))
        reported='민들리는 5월 6일 복제 결과를 보고했다. '
        for day,want in (('',None),('5월 9일 ',3)):
            receipt='운영실은 소담이가 5월 7일 작성한 보고서를 '+day+'받았다.'
            x=answer(q,work+reported+receipt)
            with self.subTest(receipt=receipt):
                self.assertEqual(want is not None,x['decision']=='supported')
                if want:self.assertEqual(want,x['evidence'][-1]['calculation']['days'])

    def test_embedded_document_authors_and_custodians_do_not_own_main_dates(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        report='민들리는 5월 4일 복제 결과를 보고했다. '
        receipt='운영실은 5월 6일 이 보고서를 받았다.'
        for main,inner,want in (('민들리','소담이',True),('소담이','민들리',False)):
            for modifier in ('작성한','따로 검토했던','다시 보내 준','검토하지 않은'):
                s=f'{main}는 {inner}가 {modifier} 같은 보고서에 5월 4일 복제 결과를 보고했다. '
                with self.subTest(s=s):self.assertEqual(want,answer(q,work+s+receipt)['decision']=='supported')
        for text in ('민들리는 소담이가 작성한 대장에 5월 4일 복제 결과를 보고하지 않았다.',
                     '민들리는 소담이가 작성한 대장에 5월 4일 복제 결과를 보고했다면 수당을 받는다.',
                     '민들리는 소담이가 작성한 대장에 5월 4일 전단 회수 사실을 보고했다.'):
            with self.subTest(text=text):self.assertNotEqual('supported',answer(q,work+text+' '+receipt)['decision'])
        for main,inner,want in (('운영실','별관',True),('별관','운영실',False)):
            s=f'{main}은 {inner}이 보관하던 그 보고서를 5월 6일 접수했다.'
            with self.subTest(s=s):self.assertEqual(want,answer(q,work+report+s)['decision']=='supported')
        dated='운영실에서 이 보고서를 받은 날로 기록된 날짜는 5월 6일이다.'
        self.assertEqual('supported',answer(q,work+report+dated)['decision'])
        for place,want in (('운영실',True),('별관',False)):
            received=f'서무실이 보관하던 보고서를 {place}은 5월 6일 접수했다.'
            with self.subTest(received=received):self.assertEqual(want,answer(q,work+report+received)['decision']=='supported')
        sq='민들리가 나들방 도면 전부 복제했다고 수량 칸에 서명한 건 접수 며칠 뒤였나요?'
        for main,inner,want in (('민들리','소담이',True),('소담이','민들리',False)):
            s=f'{main}는 {inner}가 고쳐 쓴 수량 확인 칸에 5월 7일 서명했다.'
            with self.subTest(s=s):self.assertEqual(want,answer(sq,work+receipt+' '+s)['decision']=='supported')

    def test_reporter_and_receiving_office_must_own_the_requested_date_roles(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        work='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        report='민들리는 5월 4일 복제 결과를 보고했다. '
        receipt='운영실은 5월 6일 이 보고서를 받았다.'
        for body,want in ((work+report+receipt,True),
                          (work+report.replace('민들리는','소담이는')+receipt,False),
                          (work+report+receipt.replace('운영실은','별도업체는'),False),
                          (work+report.replace('민들리는','민들리 옆에서 소담이는')+receipt,False),
                          (work+report+receipt.replace('운영실은','운영실 옆에서 별도업체는'),False),
                          (work+report+'별도업체는 5월 6일 운영실이 보낸 보고서를 받았다.',False)):
            with self.subTest(body=body):self.assertEqual(want,answer(q,body)['decision']=='supported')

    def test_signature_day_checks_the_named_signer_even_before_a_counted_work_clause(self):
        q='민들리가 나들방 도면 전부 복제했다고 수량 칸에 서명한 건 접수 며칠 뒤였나요?'
        head=('나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
              '운영실은 5월 4일 이 보고서를 받았다. ')
        for who,want in (('민들리',True),('소담이',False)):
            with self.subTest(who=who):
                b=head+who+'의 5월 5일 서명은 도면 여섯 장 전부를 복제했다는 수량 확인 칸에 있다.'
                self.assertEqual(want,answer(q,b)['decision']=='supported')
        for field,want in (('완료 기재',False),('완료 기재의 수량 확인 칸',True)):
            b=head+'5월 5일 민들리는 도면 복제가 끝났다는 '+field+'에 확인 서명을 남겼다.'
            with self.subTest(field=field):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_an_alias_does_not_date_a_ledger_by_the_work_it_describes(self):
        q='솔무대 음향함손보기라고 적힌 통행로 장부는 며칠자예요?'
        alias=' 솔무대에서 음향함손보기는 스피커함 점검과 같은 일이다.'
        for header,want in (('5월 3일 통행로를 점검하고 장부를 꺼냈다.',False),
                            ('5월 3일자 통행로 장부이다.',True),
                            ('안내 장부의 작성일은 5월 3일이다. 통행로 장부도 있다.',False)):
            with self.subTest(header=header):
                self.assertEqual(want,answer(q,header+alias)['decision']=='supported')

    def test_decision_day_needs_a_dated_decision_instead_of_a_dated_summary(self):
        q='솔내 모형틀 회수가 한 번 막히고 나서 다시 승인된 날이 언제야?'
        header='담당자는 5월 8일 재개 수첩에 승인 사실을 썼다. '
        for s,want in (('운영실은 솔내 모형틀 회수를 재승인했다.',False),
                       ('운영실은 5월 4일 솔내 모형틀 회수를 재승인했다.',True)):
            with self.subTest(s=s):self.assertEqual(want,answer(q,header+s)['decision']=='supported')
        granted='솔내 모형틀 회수는 5월 2일 승인하고 야외 선반은 건드리지 말라고 메모했다.'
        actual=answer('솔내 모형틀 회수 첫 승인은 몇 월 며칠이야?',granted)['evidence']
        self.assertEqual((5,2),tuple(actual[0]['date_value']) if actual else ())

    def test_period_endpoints_cite_only_requested_roles_and_mark_the_difference_as_derived(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        b=('나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
           '민들리는 5월 4일 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.')
        proofs=answer(q,b)['evidence']
        self.assertEqual(['reported','received'],[e.get('date_role') for e in proofs])
        self.assertEqual([(5,4),(5,6)],[tuple(e['date_value']) for e in proofs])
        derived=proofs[-1]['calculation']
        self.assertEqual(('calendar_day_difference',2,'reported','received'),
                         (derived['operation'],derived['days'],derived['from_role'],derived['to_role']))
        self.assertEqual('5월 3일' in proofs[0]['work_context']['quote'],True)
        self.assertFalse(any('elapsed_days' in e for e in proofs))
        across_years=b.replace('5월 4일','2025년 5월 4일').replace('5월 6일','2026년 5월 6일')
        other=answer(q,across_years)
        self.assertFalse(any(e.get('calculation',{}).get('days')==2 for e in other['evidence']))

    def test_indirect_state_question_keeps_document_type_without_assuming_outcome(self):
        cases=(
            ('정산서에서 솔내 모형의 정산이 완료됐는지 알려줘.','inquiry',None,'payment'),
            ('회의록에서 솔내 모형 검수 완료 여부를 알려줘.','inquiry',None,'meeting'),
            ('솔내 모형 검수가 끝났는지 알려줘.','inquiry',None,None),
            ('솔내 모형 추가 요금이 승인됐는지 알려줘.','inquiry',None,None),
            ('솔내 모형 추가 요금이 승인된 문서를 찾아줘.','filter','approved',None),
        )
        for query,mode,state,role in cases:
            for body in ('솔내 모형 추가 요금은 승인됐다.','솔내 모형 추가 요금은 승인되지 않았다.'):
                with self.subTest(query=query,body=body):
                    constraints=answer(query,body)['query_constraints']
                    self.assertEqual((mode,state,role),(constraints['question_mode'],constraints['state_requirement'],
                                                        constraints['document_role_requirement']))

    def test_unverified_proposal_does_not_keep_a_supported_full_question_status(self):
        q='모형판 봉인 취소 건 옆에 있던 솔내 모형판 배부 안건만 보려고 해. 모형판을 먼저 나눠 주자는 제안이 허가되지 않았다고 쓴 회의 기록 있어?'
        b='솔내 당번회의를 열었다. 솔내 모형판 봉인은 허가하지 않았다. 별도인 서류 회수도 반려했다.'
        x=answer(q,b)
        self.assertNotEqual('supported',x['decision'])
        self.assertNotEqual('supported',x['state']['status'])
    def test_native_work_nominalization_and_its_actual_past_predicate(self):
        q='솔내에서 안내 종이 네 장을 모두 접는 일을 끝냈나요?'
        for b,want in (
                ('솔내 당번이 안내 종이 네 장 전부를 접었다.',True),
                ('솔내 당번이 안내 종이 네 장을 전부 접었다면 정산을 한다.',False),
                ('솔내 당번이 안내 종이 네 장을 옮겼다. 별도의 봉투 네 장을 접었다.',False)):
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_partial_and_whole_scope_preserve_the_source_label(self):
        for q,expected in (
                ('첫째 서랍의 안내 종이 네 장을 접어 둔 실제 기록이 있어?',('part',4,'첫째 서랍')),
                ('이야기 묶음 네 장을 복제한 실제 실적을 찾아줘.',('part',4,'이야기 묶음')),
                ('안내 종이 네 장을 온전히 복제한 실제 기록을 찾아줘.',('whole',4,None))):
            s=answer(q,'별도의 서류다.')['query_constraints']['requested_scope']
            with self.subTest(q=q):self.assertEqual(expected,(s['extent'],s['quantity'],s['part_label']))
    def test_a_price_belongs_to_its_repaired_material_and_its_assertion(self):
        q='솔무대 음향함을 맡겼던 수리점에서 얼마 부른 거죠?'
        for wrong in ('솔무대 음향함 옆의 보관함을 수리점에 맡겼고 견적은 3만 2천 원이었다.',
                      '솔무대 음향함을 수리점에 맡겼고 견적은 3만 2천 원이 될 수도 있다.'):
            with self.subTest(wrong=wrong):self.assertNotEqual('supported',answer(q,wrong)['decision'])

    def test_an_approval_date_cannot_come_from_document_arrival_or_a_purchase(self):
        q='솔내 모형판 복제 첫 승인은 몇 월 며칠이야?'
        for wrong in ('솔내 반장은 4월 1일 구매한 안내표를 보고 솔내 모형판 복제를 승인했다.',
                      '4월 1일 다른 상자를 받았다. 솔내 모형판 복제를 승인했다.'):
            with self.subTest(wrong=wrong):self.assertNotEqual('supported',answer(q,wrong)['decision'])

    def test_document_roles_do_not_transfer_across_separate_operations(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        b='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. 민들리는 5월 4일 복제 결과를 보고했다. 운영실은 5월 6일 냉각기 교체 보고서를 받았다.'
        self.assertNotEqual('supported',answer(q,b)['decision'])

    def test_an_unrelated_location_cannot_establish_an_owner_despite_an_alias(self):
        q='솔무대 음향함손보기라고 부르는 작업에서 음향함 설명서는 어디 뒀대?'
        b='솔무대에서 음향함 손보기는 스피커함 점검과 같은 일이다. 카메라 설명서는 빨간 서랍에 있다.'
        self.assertNotEqual('supported',answer(q,b)['decision'])
    def test_question_scope_and_form_are_independent_of_the_document(self):
        q='4월 3일 달마루 객석등, 뒤쪽 여덟 자리까지 달았나?'
        first='달마루 당번이 4월 3일 작업일지를 썼다. 앞쪽 네 자리의 객석등 부착을 마쳤다. 뒤쪽 여덟 자리의 객석등은 그날 하나도 달지 못했다.'
        for b in (first,'다른 방 회의 기록이다.'):
            x=answer(q,b);c=x['query_constraints']
            self.assertEqual(('inquiry','done',None),tuple(c.get(k) for k in ('question_mode','state_kind','state_requirement')))
            self.assertEqual(8,c['requested_scope']['quantity'])
        r=answer(q,first)
        self.assertEqual('not_done',r['evidence'][0]['state'])
        self.assertEqual(8,r['evidence'][0]['claim_scope']['quantity'])

    def test_productive_work_verb_does_not_require_a_registered_business(self):
        q='해솔판 네 장 전부를 천공한 실제 기록을 보여줘.'
        for b,want in (('해솔판 네 장 전부를 천공했다.',True),
                ('해솔판 네 장 전부를 운반했다. 옆의 알림판을 천공했다.',False)):
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
    def test_decision_history_browse_requires_a_real_decision_about_that_work(self):
        q='솔내 전시실 인쇄 허가 경과'
        for b,want in (
                ('솔내 전시실에서 4월 1일 도안 인쇄를 승인했다.',True),
                ('솔내 전시실에서 4월 1일 도안 인쇄를 마쳤다. 인쇄기의 전원 교체를 승인했다.',False)):
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_progress_before_noon_requires_that_observation_period(self):
        q='4월 3일 점심 전 솔내 모형틀 회수는 어디까지 해 놓은 거야?'
        prefix='솔내 당번은 4월 3일 아침 창고의 서편부터 돌았다. '
        for period,want in (('정오를 넘기기 전에',True),('오후에',False)):
            b=prefix+period+' 왼쪽 선반의 모형틀 세 칸을 걷어 냈다.'
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')
    def test_a_month_limit_and_confirmation_of_performance_are_material(self):
        q='4월에 비단방 끈 네 묶음을 전부 봉인했다고 작업자가 직접 확인한 문서를 찾아줘.'
        for body,want in (
                ('비단방 작업자는 4월 3일 끈 네 묶음을 전부 봉인했다.',True),
                ('비단방 작업자는 5월 3일 끈 네 묶음을 전부 봉인했다.',False),
                ('비단방 작업자는 4월 3일 끈 네 묶음을 전부 봉인하지 못했다.',False)):
            with self.subTest(body=body):self.assertEqual(want,answer(q,body)['decision']=='supported')

    def test_a_report_of_work_is_not_an_additional_performance_on_reporting_day(self):
        q='비단방 작업자가 4월 5일 도면 네 장을 전부 복제했나요?'
        b='비단방 작업자는 4월 3일 도면 네 장을 전부 복제했다. 4월 5일 도면 네 장 전부의 복제 수행 내역을 보고했다.'
        self.assertNotEqual('supported',answer(q,b)['decision'])

    def test_decision_dates_distinguish_a_grant_and_its_later_revocation(self):
        b='솔내 현장. 4월 1일 솔내 모형틀 회수를 승인했다. 4월 5일 솔내 모형틀 회수 허가를 철회했다.'
        for q,phrase in (('솔내 모형틀 회수 첫 승인은 몇 월 며칠이야?','4월 1일'),('솔내 모형틀 회수 허가는 며칠에 거둬들였어?','4월 5일')):
            with self.subTest(q=q):
                x=answer(q,b)
                self.assertEqual('supported',x['decision'])
                self.assertTrue(any(phrase in e['quote'] for e in x['evidence']))
    def test_counted_action_is_not_its_other_section_or_document_signature(self):
        q='휘람반의 편지 네 장을 전부 봉인한 실제 실적에 확인 서명이 남았나요?'
        for b,want in (
                ('휘람반 담당자는 5월 2일 편지 네 장 전부를 봉인했다. 5월 4일 팀장이 네 장의 봉인 완료 실적란에 서명했다.',True),
                ('휘람반 담당자는 5월 2일 편지 네 장 전부를 봉인했다. 5월 4일 팀장이 테이프 인수증에 서명했다.',False),
                ('휘람반 담당자는 5월 2일 편지 두 장만 봉인했다. 5월 4일 팀장이 두 장의 봉인 완료 실적란에 서명했다.',False)):
            with self.subTest(b=b):self.assertEqual(want,answer(q,b)['decision']=='supported')

    def test_elapsed_receipt_and_reporting_need_both_dates_of_the_same_record(self):
        q='나들방 도면 복제 보고서는 민들리가 보고하고 며칠 지나 운영실에서 받았어?'
        a='나들방에서 민들리가 5월 3일 도면 여섯 장을 전부 복제했다. '
        for s,want in (
                ('민들리는 5월 4일 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받았다.',True),
                ('민들리는 5월 4일 복제 결과를 보고했다. 운영실은 5월 6일 새 책상을 받았다.',False),
                ('민들리는 5월 4일 복제 결과를 보고했다. 운영실은 5월 6일 이 보고서를 받지 않았다.',False)):
            with self.subTest(s=s):self.assertEqual(want,answer(q,a+s)['decision']=='supported')
    def test_a_polite_request_with_a_constraint_is_a_question(self):
        query='초소의 운반 얘기는 봤고요. 달무리 모형틀 회수는 기둥 옆에서만 다시 해도 된다는 자료가 필요해요.'
        for body,want in (
                ('달무리 모형틀 회수를 기둥 옆에서만 다시 허가했다.',True),
                ('달무리 모형틀 회수는 처음에 허가됐고 이후 승인을 철회했다.',False),
                ('달무리 모형틀을 전량 회수했다.',False)):
            with self.subTest(body=body):
                result=answer(query,body)
                self.assertEqual('question',result['query_mode'])
                self.assertEqual(want,result['decision']=='supported')

    def test_changed_proposal_needs_the_asked_route_and_its_decision(self):
        q='달무리 모형틀 회수에 뒷문만 쓰는 변경안이 통과됐나요?'
        for body,want in (
                ('달무리 모형틀 회수 승인을 철회했다. 뒷문만 쓰자는 변경안도 반려했다.',True),
                ('달무리 모형틀 회수 승인을 철회했다.',False),
                ('달무리 모형틀 회수 승인을 철회했다. 정문만 쓰자는 변경안은 승인했다.',False)):
            with self.subTest(body=body):
                x=answer(q,body)
                self.assertEqual(want,x['decision']=='supported')
                if want:self.assertIn('뒷문',x['evidence'][0]['quote'])

    def test_an_explicit_alias_and_the_answer_refer_to_the_same_job(self):
        q='솔무대 음향함손보기라고 부르는 작업에서 고정끈은 어디 뒀대?'
        for b,expected in (
                ('솔무대에서 음향함 손보기는 스피커함 점검과 같은 일이다. 고정끈은 기록실 파란 통에 있다.',True),
                ('솔무대에서 음향함 손보기는 스피커함 점검과 같은 일이다. 장갑은 기록실 파란 통에 있다.',False)):
            with self.subTest(b=b):self.assertEqual(expected,answer(q,b)['decision']=='supported')

    def test_mixed_won_amounts_keep_material_transaction_and_payment_number(self):
        q='솔무대 음향함을 맡겼던 수리점에서 얼마 부른 거죠?'
        for b,expected in (
                ('솔무대 음향함을 수리점에 맡겼고 견적은 3만 2천 원이었다.',True),
                ('솔무대 음향함을 수리점에 맡겼고 운송비는 3만 2천 원이었다.',False),
                ('솔무대 음향함을 운반했다. 수리점의 수레 견적은 3만 2천 원이었다.',False)):
            with self.subTest(b=b):self.assertEqual(expected,answer(q,b)['decision']=='supported')
