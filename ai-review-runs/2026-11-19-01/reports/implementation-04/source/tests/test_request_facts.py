import unittest

from doc_service.search import explain


def answer(query, text):
    return explain(query, {'text': text, 'metadata': {'tags': [], 'title': '', 'summary': '', 'category': ''}})


class RequestFactsTests(unittest.TestCase):
    def test_partial_count_and_source_date(self):
        text = ('작업일지 작성: 5월 7일 / 담당: 이서경\n'
                '솔빛 정원 선반 정비에서 선반 여덟 개 중 북문 줄 네 개의 받침 교체를 5월 6일 마쳤다고 보고했다.')
        result = answer('솔빛 정원 선반 정비에서 여덟 개 중 북문 줄 네 개의 받침 교체를 마쳤다고 보고한 자료를 찾아 주세요.', text)
        self.assertEqual(result['decision'], 'supported')
        f = result['evidence'][0]['claim_scope']
        self.assertEqual((f['extent'], f['quantity'], f['total'], f['unit'], f['part_label']), ('part',4,8,'개','북문 줄'))

    def test_alias_points_to_named_work(self):
        q = "일정표의 '해뜰 손질'은 어떤 정식 작업을 줄여 적은 이름인가요?"
        body = "솔빛 정원 선반 정비를 정식 이름으로 정했다. 일정표의 '해뜰 손질'도 같은 작업을 가리킨다."
        self.assertEqual(answer(q,body)['decision'],'supported')
        self.assertNotEqual(answer(q,body.replace('가리킨다','가리키지 않는다'))['decision'],'supported')

    def test_material_and_background_color_both_required(self):
        q = '솔빛 정원 안내판 교체에서 안내판을 어떤 재료로 만들고 바탕을 무슨 색으로 정했나요?'
        text = '솔빛 정원 안내판 교체를 허가했다. 새 안내판은 합판으로 만들고 노란색 바탕을 쓰기로 했다.'
        self.assertEqual(answer(q,text)['decision'],'supported')
        self.assertNotEqual(answer(q,text.replace('노란색 바탕을','검은 글씨를'))['decision'],'supported')

    def test_mixing_quantities_are_not_currency(self):
        q = '해솔 온실 통 세척의 배합표에는 물과 세정액을 각각 얼마씩 섞으라고 적었나요?'
        text = '해솔 온실 통 세척을 승인했다. 배합표에는 물 3리터에 세정액 20밀리리터를 섞는다고 적었다.'
        x = answer(q,text)
        self.assertEqual(x['decision'],'supported')
        self.assertNotEqual(x['answer_type'],'price')
        self.assertNotEqual(answer(q,text.replace('세정액 20밀리리터','세정액'))['decision'],'supported')

    def test_received_place_cannot_fill_performed_place(self):
        q = '솔빛 정원 안내판 교체에서 실제 교체 장소와 보고를 받은 장소는 각각 어디인가요?'
        body = '솔빛 정원 안내판 교체를 전부 마쳤다고 보고했다. 보고를 받은 곳은 접수실이고, 교체한 장소는 북쪽 벽이다.'
        self.assertEqual(answer(q,body)['decision'],'supported')
        self.assertNotEqual(answer(q,body.split('이고')[0]+'이다.')['decision'],'supported')

    def test_first_grant_excludes_reauthorization(self):
        q = '교체 허가를 받은 솔빛 정원 안내판 교체의 최초 협의 결과를 찾아 주세요.'
        self.assertNotEqual(answer(q,'담당자는 5월 6일 솔빛 정원 안내판 교체를 재허가했다.')['decision'],'supported')

    def test_record_day_does_not_fill_relative_decision_day(self):
        body = '메모 정리: 5월 7일 / 이서경\n담당자는 5월 6일 바닥을 확인했다. 담당자는 이날 솔빛 정원 안내판 교체를 다시 허가했다.'
        x = answer('솔빛 정원 안내판 교체를 다시 허가한 자료를 찾아 주세요.',body)
        self.assertEqual(x['decision'],'supported')
        self.assertEqual(tuple(x['evidence'][0]['event_date']), (5,6))

