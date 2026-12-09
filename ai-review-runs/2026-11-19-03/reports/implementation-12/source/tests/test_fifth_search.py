import unittest
from doc_service.search import explain

def answer(query,body):
    return explain(query,dict(text=body,metadata=dict(title='',category='',summary='',tags=[])))

class CurrentWorkTests(unittest.TestCase):
    def test_seller_and_permission_are_different_predicates(self):
        result=answer('관람 허가증 정리에 쓴 비닐의 구입처 상호를 알려 주세요.','담당자는 관람 허가증 정리를 허가했다.')
        self.assertNotEqual(result['decision'],'supported')

    def test_action_subject_needs_no_alias_declaration(self):
        q='11월 7일 점검 시점에 대여 접시 열일곱 벌 전체의 세척은 마무리됐나요?'
        body='11월 7일 주방 인계장. 대여 접시 열일곱 벌 중 첫 여섯 벌의 세척을 마쳤다. 대여 접시 열일곱 벌 전체의 세척은 아직 완료하지 못했다.'
        result=answer(q,body)
        self.assertEqual(result['decision'],'supported')
        self.assertEqual(result['evidence'][0]['state'],'not_done')
        self.assertEqual(result['evidence'][0]['claim_scope']['quantity'],17)
        self.assertNotEqual(answer(q.replace('대여 접시','분리 찻잔'),body)['decision'],'supported')

    def test_quoted_aliases_support_the_value_not_just_the_declaration(self):
        b="‘주방 통로 표시 교체’가 이번 업무의 정식 이름이다. ‘통로 새칠’과 ‘선 교체’도 같은 일을 뜻한다. 작업 결과 사진을 담은 봉투 색은 보라색이다."
        q='‘통로 새칠’ 작업 결과 사진은 무슨 색 봉투에 넣었나요?'
        result=answer(q,b)
        self.assertEqual(result['decision'],'supported')
        self.assertIn('보라색',result['evidence'][0]['quote'])
        self.assertNotEqual(answer(q,b.split(' 작업 결과')[0])['decision'],'supported')

    def test_role_of_person_and_receipt_clock(self):
        b='한울 회관 창호 교체 협의록. 작업 중 통행 안내를 맡을 사람은 운영 담당 서하늘이다. 7월 4일 오후 3시에 창호 전체 교체를 마쳤다는 보고서가 7월 5일 오전 9시에 회관에 도착했다.'
        self.assertIn('서하늘',str(answer('한울 회관 창호 교체 중 통행 안내를 맡을 사람은 누구였나요?',b)['evidence']))
        x=answer('창호 교체 결과서는 회관에 언제 도착했나요? 날짜와 시각이 함께 적힌 자료를 찾아 주세요.',b)
        self.assertEqual(x['decision'],'supported')
        self.assertEqual(tuple(x['evidence'][0]['date_value']),(7,5))

    def test_different_work_location_and_failed_completion_report(self):
        q='가람 정원 안내판 교체가 끝났는지 확인해 주세요.'
        for b in ('가람 정원 안내판 교체를 논의했다. 바다 마당 안내판 교체를 마쳤다.',
                  '가람 정원 안내판 교체를 검토했지만 바다 마당 안내판 교체를 완료했다.',
                  '가람 정원 안내판 교체를 마쳤다는 보고가 접수되지 않았다.'):
            with self.subTest(b=b):self.assertNotEqual(answer(q,b)['decision'],'supported')
        self.assertEqual(answer(q,'가람 정원 안내판 교체를 마쳤다는 보고가 접수되었다.')['decision'],'supported')

    def test_status_and_scope_are_query_only(self):
        for q,kind,n in [('반납 접시 열일곱 벌 전체의 세척은 마무리됐나요?','done',17),
                         ('앞쪽 두 대의 측정기를 바꾼 날이 언제인지 찾아 주세요.','done',2)]:
            for b in ('소음 측정 메모.','북측에서 접시 세척을 허가했다.'):
                with self.subTest(q=q,b=b):
                    c=answer(q,b)['query_constraints']
                    self.assertEqual((c['question_mode'],c['state_kind'],c['state_requirement'],c['requested_scope']['quantity']),('inquiry',kind,None,n))

    def test_narrative_and_alias_declarations_need_distinct_evidence(self):
        q='‘바닥 손보기’ 허가 기록'
        prefix='‘서관 바닥 연마’를 ‘바닥 손보기’라고 부른다. '
        self.assertNotEqual(answer(q,prefix)['decision'],'supported')
        r=answer(q,prefix+'관리반은 서관 바닥 연마를 허가했다.')
        self.assertEqual(r['decision'],'supported')
        self.assertIn('허가했다',r['evidence'][0]['quote'])

    def test_companion_and_receipt_arguments(self):
        b='동부 수장고 창호 교체 기록. 창호 교체 중 통행 안내를 맡을 사람은 김하늘이다.'
        self.assertNotEqual(answer('창호 교체 중 통행 안내를 맡을 사람과 기계 번호를 알려 주세요.',b)['decision'],'supported')
        q='여나래의 창호 교체 완료보고가 수장고에 접수된 날짜와 시각을 찾아 주세요.'
        b='창호 전체 교체를 5월 1일 오전 10시에 마쳤다는 송은솔의 완료보고가 5월 2일 오전 9시에 수장고에 접수되었다.'
        self.assertNotEqual(answer(q,b)['decision'],'supported')
        self.assertNotEqual(answer(q.replace('여나래','송은솔').replace('수장고에','안내소에'),b)['decision'],'supported')
        self.assertEqual(answer(q.replace('여나래','송은솔'),b)['decision'],'supported')

    def test_an_unlisted_nominal_action_has_source_arguments(self):
        q='9월 2일 당직 시점에 풍향 깃대 열한 대 전체의 방청은 마무리됐나요?'
        line='풍향 깃대 열한 대 전체의 방청은 아직 마무리하지 못했다.'
        b='9월 2일 당직 인계장. '+line
        r=answer(q,b)
        self.assertEqual(r['decision'],'supported')
        self.assertEqual((r['evidence'][0]['target_expression'],r['evidence'][0]['operation']),('깃대','방청'))
        self.assertNotEqual(answer(q,b.replace('깃대','기둥'))['decision'],'supported')
        self.assertNotEqual(answer(q,b.replace('방청','도색'))['decision'],'supported')

    def test_attribute_comes_from_its_own_act_and_scope(self):
        q='풍향 깃대 방청의 검수처는 어디인가요?'
        good='풍향 깃대 방청의 검수처는 서쪽 시험실이다.'
        bad='풍향 깃대 방청을 논의했다. 배수관 도색의 검수처는 서쪽 시험실이다.'
        r=answer(q,good)
        self.assertEqual(r['decision'],'supported')
        self.assertIn('서쪽 시험실',r['evidence'][0]['quote'])
        self.assertNotEqual(answer(q,bad)['decision'],'supported')
        self.assertNotEqual(answer(q,good.replace('이다.','일 수도 있다.'))['decision'],'supported')

    def test_explicit_bearer_change_breaks_an_elliptical_role(self):
        q='남문 깃대 교체 중 통행 안내를 맡을 사람은 누구였나요?'
        intro='남문 깃대 교체를 논의했다. '
        field='작업 중 통행 안내를 맡을 사람은 신주연이다.'
        self.assertNotEqual(answer(q,intro+'경비실 경보기 교체를 시작했다. '+field)['decision'],'supported')
        self.assertEqual(answer(q,intro+field)['decision'],'supported')

    def test_local_observation_conflict_precedes_polarity(self):
        q='깃대 열한 대 전체의 방청을 마쳤다는 기록을 찾아 주세요.'
        first='5월 8일 오전 10시 현재 깃대 열한 대 전체의 방청을 마쳤다.'
        other='5월 8일 오전 10시 현재 깃대 열한 대 전체의 방청은 마무리하지 못했다.'
        for b in (first+' '+other,other+' '+first):
            r=answer(q,b)
            self.assertEqual(r['decision'],'ambiguous')
            self.assertEqual({e['state'] for e in r['conflicts']},{'done','not_done'})
            self.assertEqual({e['quote'] for e in r['conflicts']},{first,other})
        for changed in (other.replace('오전 10시','오전 9시'),other.replace('5월 8일','5월 7일'),other.replace('열한 대 전체','열한 대 중 첫 두 대'),other.replace('깃대','표주박')):
            self.assertEqual(answer(q,first+' '+changed)['decision'],'supported')

    def test_selected_record_requires_requested_state_and_value(self):
        q='깃대 방청이 승인된 기록에서 통행 안내를 맡을 사람은 누구인가요?'
        field='깃대 방청 중 통행 안내를 맡을 사람은 당직 강보리이다.'
        self.assertNotEqual(answer(q,'담당자는 깃대 방청을 불허했다. '+field)['decision'],'supported')
        r=answer(q,'담당자는 깃대 방청을 승인했다. '+field)
        self.assertEqual(r['decision'],'supported')
        self.assertIn('승인했다',str(r['evidence'][0]['condition_evidence']))

    def test_seller_owns_the_request_material_and_is_not_its_maker(self):
        q='깃대 교체에 쓴 종이의 구입처 상호를 알려 주세요.'
        heading='깃대 교체 구매 내역. '
        good=heading+'종이 구입처 상호는 다온상사이다.'
        self.assertEqual(answer(q,good)['decision'],'supported')
        self.assertNotEqual(answer(q,good.replace('종이 구입처','천막 구입처'))['decision'],'supported')
        self.assertNotEqual(answer('깃대 교체에 쓴 종이를 제작한 업체 이름을 알려 주세요.',good)['decision'],'supported')

    def test_different_times_are_distinct_across_two_public_records(self):
        from pathlib import Path
        import hashlib
        import tempfile
        from doc_service.dispatcher import Service
        from doc_service.search import rebuild
        q='남문 공방 깃대 열한 대 전체의 방청은 마무리됐나요?'
        yes='5월 8일 오전 10시 현재 남문 공방 깃대 열한 대 전체의 방청을 마쳤다.'
        no='5월 8일 오전 9시 현재 남문 공방 깃대 열한 대 전체의 방청은 마무리하지 못했다.'
        with tempfile.TemporaryDirectory() as temp:
            svc=Service(Path(__file__).resolve().parents[1]/'current-dev/bundle/assets',Path(temp),search_mode='improved')
            try:
                def put(id,body):
                    d={'owner_id':'P01','doc_id':id,'version':1,'state':'ready','text':body,
                       'metadata':{'category':'','title':'','summary':'','tags':[]},'created_at':svc.repo.now(),
                       'original_sha256':hashlib.sha256(body.encode()).hexdigest(),'size_bytes':len(body.encode())}
                    svc.repo.put('documents','P01',id,d)
                    rebuild(svc,d)
                def search(id,question):
                    return svc.dispatch({'request_id':id,'op':'search','token':'synthetic-P01-token','args':{'query':question,'limit':20}})['data']
                put('first',yes);put('other',no)
                self.assertEqual(search('clock-separate',q)['answer_status'],'supported')
                put('other',no.replace('오전 9시','오전 10시'))
                wanted='남문 공방 깃대 열한 대 전체의 방청을 마쳤다는 기록을 찾아 주세요.'
                same=search('clock-equal',wanted)
                self.assertEqual(same['answer_status'],'ambiguous')
                self.assertEqual(same['results'],[])
                self.assertEqual({e['state'] for r in same['conflicts'] for e in r['evidence']},{'done','not_done'})
            finally:svc.repo.close()
