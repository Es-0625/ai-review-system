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
