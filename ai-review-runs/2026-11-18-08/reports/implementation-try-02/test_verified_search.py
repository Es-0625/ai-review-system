"""Search decisions are grounded in one source event or typed answer passage."""
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.dispatcher import Service
from doc_service.search import explain, rebuild


def doc(text, title='자료'):
    return {'text': text, 'metadata': {'title': title, 'category': '업무', 'tags': []}}


class VerifiedSearchTests(unittest.TestCase):
    def result(self, query, body):
        result = explain(query, doc(body))
        self.assertIn('decision', result)
        for ev in result.get('evidence', []):
            self.assertLess(ev['start'], ev['end'])
            self.assertEqual(body[ev['start']:ev['end']], ev['quote'])
        return result

    def test_wrapped_first_sentence_preserves_event_date_count_and_receipt(self):
        body = ('구리 천 봉투 분류 담당 이담은 8월 1일에 봉투 서른 통 전량의\n'
                '분류를 마쳤다는 보고가 8월 3일 사무실에 도착했다. '
                '팀장은 8월 4일 그 완료 보고의 확인란에 서명했다.')
        r = self.result('8월 1일 구리 천 봉투 분류에서 서른 통 전량을 마쳤다는 보고 문서를 찾아주세요.', body)
        self.assertEqual('supported', r['decision'])
        fact = r['evidence'][0]
        self.assertEqual('done', fact['state'])
        self.assertEqual((30, 30, '통'), tuple(fact['claim_scope'][k] for k in ('quantity','total','unit')))
        self.assertIn('\n', fact['quote'])
        for day in (3, 4):
            with self.subTest(day=day):
                self.assertNotEqual('supported', self.result(f'8월 {day}일 구리 천 봉투 분류에서 서른 통 전량을 마친 문서를 찾아주세요.', body)['decision'])

    def test_signature_on_different_object_is_not_a_job_signature(self):
        body = ('산길 소포 분류 담당 유담은 7월 9일 소포 다섯 통 전부의 분류를 마쳤다고 보고했다. '
                '시설담당은 7월 9일 봉투 수신란에 날인했다.')
        q = '7월 9일 산길 소포 분류가 끝났다고 시설담당이 날인한 자료를 찾아주세요.'
        self.assertNotEqual('supported', self.result(q, body)['decision'])

    def test_background_and_refusal_reason(self):
        q = '변경 회의록 말고 보관소 쪽을 찾고 있어요. 5월 3일 달빛 책 배부 허가가 철회된 기록을 보여주세요.'
        r = self.result(q, '5월 3일 보관소 기록이다. 운영장은 달빛 책 배부 허가를 철회했다.')
        self.assertIsNone(r['query_constraints']['document_role_requirement'])
        self.assertEqual('supported', r['decision'])
        q = '달빛 책 배부가 4월 7일 불허된 까닭이 무엇이었나요?'
        self.assertNotEqual('supported', self.result(q, '담당은 4월 9일 달빛 책 배부 안건을 결재해 승인 표시를 남겼다.')['decision'])

    def test_reporting_uncertainty_is_explicit(self):
        q = '해솔 표지 교체가 실제로 끝났는지 확인할 수 있나요?'
        for body, decision in [('해솔 표지 교체가 끝났다는 말이 돌았지만 현장에서는 확인할 수 없었다.', 'supported'),
                               ('해솔 표지 교체 관련 노트를 샀다.', 'insufficient_evidence')]:
            with self.subTest(body=body):
                r = self.result(q, body)
                self.assertEqual(decision, r['decision'])
                if decision == 'supported':
                    self.assertEqual('source_reported_uncertain', r['evidence'][0]['parser_status'])

    def test_partial_postponement_is_not_complete_nor_whole(self):
        body = ('8월 2일 햇살 표지 교체 근무 기록. 서쪽 네 개의 표지 교체를 마쳤다. '
                '동쪽 세 개의 표지 교체는 다음 근무까지 미뤘다.')
        r = self.result('8월 2일 햇살 표지 교체 때 동쪽 세 개도 이날 끝냈나요?', body)
        self.assertEqual('supported', r['decision'])
        fact = r['evidence'][0]
        self.assertEqual(('not_done', '동쪽', 3), (fact['state'],fact['claim_scope']['part_label'],fact['claim_scope']['quantity']))

    def test_detail_question_requires_an_answer_of_the_requested_type(self):
        body = '산들 책 배부용 손수레의 대여료는 8,200원이다. 수레는 창고 뒤편에 두었다.'
        self.assertEqual('supported', self.result('산들 책 배부에 쓴 손수레의 대여료는 얼마인가요?', body)['decision'])
        for q in ('산들 책 배부에 쓴 손수레 대여 업체 전화번호가 뭔가요?', '산들 책 배부에 쓴 손수레 바퀴 하나의 가격은 얼마인가요?'):
            self.assertNotEqual('supported', self.result(q, body)['decision'])

    def test_public_service_separates_abstentions_and_candidates(self):
        with tempfile.TemporaryDirectory() as temp, closing(Service(ROOT / 'bundle/assets', Path(temp), search_mode='improved')) as svc:
            for owner, name in [('P01','own'),('P02','other')]:
                d = dict(doc('산들 책 배부용 손수레를 창고 뒤편에 두었다.'), doc_id=name, owner_id=owner, version=1, state='ready', created_at=svc.repo.now())
                d.update(original_sha256='0'*64,size_bytes=1)
                svc.repo.put('documents', owner, name, d)
                rebuild(svc, d)
            args = {'query':'산들 책 배부용 손수레 대여 업체 전화번호를 알려주세요.', 'limit':1}
            req = {'request_id':'test', 'token':'synthetic-P01-token', 'op':'search', 'args':args}
            r = svc.dispatch(req)
            self.assertTrue(r['ok'], r)
            self.assertEqual([], r['data']['results'])
            self.assertEqual('insufficient_evidence', r['data']['answer_status'])
            self.assertEqual(['own'], [row['doc_id'] for row in r['data']['candidates']])
            self.assertEqual(r, svc.dispatch(req))
            self.assertEqual(1, svc.repo.usage('P01')['monthly_queries'])

