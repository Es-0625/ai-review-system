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
