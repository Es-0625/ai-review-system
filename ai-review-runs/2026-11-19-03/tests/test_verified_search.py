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

    def test_query_year_is_bound_to_source_event(self):
        body='큰길 시계 교체 담당자는 2025년 4월 9일에 시계 전부를 교체했다고 기록했다.'
        bad='2026년 4월 9일 큰길 시계 교체를 전부 마친 기록을 찾아주세요.'
        self.assertNotEqual('supported',self.result(bad,body)['decision'])

    def test_detail_does_not_borrow_dates_from_a_second_business(self):
        q='물빛 책 회수 인수 일지에서 담당자가 오전 8시 5분에 서명한 날짜와 실제 책을 거둔 날짜를 알려주세요.'
        bad='책상 정리 결재 서명일은 2월 4일이며 기안은 2월 3일 받았다. 별건인 물빛 책 회수는 3월 6일 승인됐다.'
        self.assertNotEqual('supported',self.result(q,bad)['decision'])

    def test_repeated_target_does_not_claim_other_object(self):
        q='반달 기기 검수를 마친 기록을 찾아주세요.'
        for body in ('반달 기기 검수를 보류한 채 반달 전지 검수를 마쳤다.',
                     '반달 전지 검수를 마친 뒤 반달 기기 검수를 시작했다.'):
            with self.subTest(body=body):
                self.assertNotEqual('supported',self.result(q,body)['decision'])

    def test_document_word_does_not_turn_detail_request_into_approval(self):
        q='물빛 봉투 가르기 변경안 결재지에서 낡은 이름표를 어떻게 다시 쓰기로 했나요?'
        body='당번이 물빛 봉투 가르기라고 부른다. 이름표는 뒤집어 빈 면에 글씨를 쓰기로 했다.'
        ev=self.result(q,body)['evidence']
        self.assertTrue(ev)
        self.assertIn('빈 면',ev[0]['quote'])

    def test_observed_object_of_imprint_is_extractive_answer(self):
        q='바다 받침 교체 안내에서 파란 도장은 어느 종이에 찍었다고 하나요?'
        b='바다 받침 교체에 대한 안내다. 파란 도장은 치수를 검토한 종이에 찍혔다.'
        self.assertEqual('supported',self.result(q,b)['decision'])

    def test_completion_certification_is_not_approval_of_the_job(self):
        q='5월 2일에 참빛 나무판 회수가 전부 끝난 사실을 확정한 서류만 찾아주세요.'
        c=self.result(q,'참빛 나무판 회수는 5월 2일 허가를 받았다.')['query_constraints']
        self.assertEqual(('done','done'),(c['state_kind'],c['state_requirement']))

    def test_named_extent_is_an_exact_span_before_its_predicate(self):
        q='푸른 탁자 교체 때 동쪽 세 개도 이날 끝냈나요?'
        b='푸른 탁자 교체 날짜를 정했다. 동쪽 세 개의 탁자 교체는 다음 근무까지 미뤘다.'
        e=self.result(q,b)
        self.assertEqual('동쪽 세 개',e['query_constraints']['requested_scope']['expression'])
        self.assertEqual('동쪽 세 개',e['evidence'][0]['claim_scope']['expression'])
        unrelated=self.result(q,'푸른 탁자 교체 안내에서 봄 일정을 공유했다.')
        self.assertEqual(e['query_constraints'],unrelated['query_constraints'])

    def test_dual_date_question_retains_both_requested_roles(self):
        q='다래 책 배부 보고가 운영실에 도착한 날과 실장이 확인란에 서명한 날은 각각 언제인가요?'
        b='6월 5일 다래 책 배부 보고가 운영실에 도착했다. 실장은 6월 6일 확인란에 서명했다.'
        self.assertEqual(2,len(self.result(q,b)['evidence']))

    def test_submitted_approval_decision_is_recognized(self):
        q='6월 1일 푸른 책 배부가 승인된 자료를 모아 주세요.'
        b='운영장은 6월 1일 푸른 책 배부 안건을 결재하고 승인란에 자필로 이름을 적었다.'
        self.assertEqual('supported',self.result(q,b)['decision'])

    def test_a_cited_record_role_must_be_in_the_body(self):
        q='3월 2일 이슬 안내판 회수가 허가됐다는 통지 원본을 찾아주세요.'
        b='회의록에서 이슬 안내판 회수는 3월 2일에 허가가 났다고 전했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_legacy_signed_installation_is_reachable_through_public_explanation(self):
        q='한들 그림 전시대 8개 전체를 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.'
        b=('전시대 인수증 정리본\n담당자가 서류를 정리했다. '
           '인수증 원본에는 한들 그림 전시대 8개 전체를 4월 8일에 설치했다는\n소견과 확인 서명이 남아 있다.')
        e=self.result(q,b)
        self.assertEqual('supported',e['decision'])
        self.assertEqual('operation_record',e['evidence'][0]['signed_object'])
        self.assertEqual(8,e['evidence'][0]['claim_scope']['total'])

    def test_legacy_reviewed_handover_authorization_is_reachable(self):
        q='나래 공방 장비 인계는 사진과 도면을 보완해 다시 낸 뒤에 결재가 났나요?'
        b=('안건 검토 결과를 남겼다. 사진에 공방 안쪽을 표시했다. '
           '보완 도면 검토를 마친 지역 장비 분과가 나래 공방 장비 인계를 결재했다.')
        e=self.result(q,b)
        self.assertEqual('supported',e['decision'])
        self.assertEqual('approved',e['evidence'][0]['state'])

    def test_application_and_hearsay_are_not_grants(self):
        q='큰길 깃발 교체를 승인한 자료를 찾아주세요.'
        for b in ('큰길 깃발 교체 승인을 요청했다.', '큰길 깃발 교체 허가가 났다는 소문이 돌았다.',
                  '큰길 깃발 교체는 아직 승인을 받지 못했다.'):
            with self.subTest(b=b):
                self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_duplicate_assertions_retain_their_source_positions(self):
        s='비단 우표 분류를 마쳤다.'
        q='비단 우표 분류가 끝났나요?'
        e=self.result(q,s+' '+s)
        observations=e['target_evidence']['observations']
        self.assertEqual([0,len(s)+1],[r['source_fact']['start'] for r in observations])

    def test_passage_dates_respect_year_and_event_role(self):
        q='2026년 4월 3일 해솔 장비 설치를 완료한 문서를 찾아주세요.'
        b='2025년 4월 3일 해솔 장비 설치를 완료했다. 2026년 4월 3일 그 보고를 접수했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_same_sentence_performed_date_is_not_a_signature_date(self):
        b=('보관소는 3월 5일 기록을 넘겼다. 작은길 받침 교체 담당자는 3월 2일에 '
           '받침 전부를 교체했다고 인계 기록에 쓰고 그 아래에 서명했다.')
        r=self.result('3월 2일 작은길 받침 교체를 전부 마친 인계 문서를 찾아주세요.',b)
        self.assertEqual('supported',r['decision'])
        self.assertIsNone(r['evidence'][0].get('signature_date'))
        self.assertEqual([3,2],list(r['evidence'][0]['event_date']))

    def test_browse_date_evidence_cites_heading_when_inherited(self):
        b='가상 3월 5일 개장 전 회의 기록. 운영장은 노을 선반 교체의 허가를 취소했다.'
        r=self.result('노을 선반 교체 3월 5일 기록',b)
        self.assertTrue(any('3월 5일' in x['quote'] for x in r['evidence']))

    def test_inferred_signing_day_cites_the_separate_days_statement(self):
        q='산길 액자 회수 인수 일지에서 오전 7시 5분에 서명한 날짜와 실제 액자를 거둔 날짜를 각각 알려주세요.'
        b=('5월 6일 보관실에서 붙인 인수 일지다. 5월 5일 산길 액자 회수를 끝냈다고 보고했다. '
           '담당자는 오전 7시 5분에 해당 회수 보고에 서명했다. 서명한 날과 액자를 거둔 날이 달라 두 날짜를 나누어 적었다.')
        self.assertTrue(any('날이 달라' in x['quote'] for x in self.result(q,b)['evidence']))

    def test_distinct_suboperation_cannot_donate_denial(self):
        q='낮달 작업대 교체 때 배수관 연결을 불허한 이유가 뭐였죠?'
        b='낮달 작업대 교체 중 배선 연결이 부품 누락으로 불허됐다고 기록했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_specific_receiver_and_complete_scope_survive_signed_record_bridge(self):
        q='해봄 기록함 정리에서 종이 원본 일곱 묶음 전량을 새 서랍으로 옮겼다고 서명한 인수증을 보여줘.'
        b='기록함 인수증을 정리했다. 해봄 기록함 정리 종이 원본 일곱 묶음 전량을 새 서랍으로 옮겼다고 이라미가 인수증에 서명했다.'
        self.assertEqual('supported',self.result(q,b)['decision'])
        self.assertNotEqual('supported',self.result(q,b.replace('새 서랍','다른 사무소'))['decision'])

    def test_attested_state_requires_its_own_predicate_and_object(self):
        cases=(
            ('푸른 책 배부가 승인된 자료를 찾아주세요.','운영장은 푸른 책 배부를 승인했다면 다음 주에 시행하겠다고 기록했다.'),
            ('바른 시계 교체를 마친 기록을 찾아주세요.','바른 시계 교체 회의가 열렸다. 탁자 다섯 개의 교체를 마쳤다.'),
            ('바른 시계 교체를 마친 기록을 찾아주세요.','바른 시계 교체는 작업 순서만 정했고 창고 정리를 마쳤다.'),
            ('4월 1일 푸른 책 배부를 전부 마친 기록을 찾아주세요.','4월 1일 기록이다. 푸른 책 배부는 지난달에 전부 마쳤다.'),
            ('산들 책 배부용 인쇄물의 낱개 가격은 얼마인가요?','산들 책 배부용 인쇄물 값은 모두 18,000원이고 봉투의 낱개 가격은 100원이다.'),
            ('다래 책 배부 보고가 운영실에 도착한 날과 실장이 확인란에 서명한 날은 각각 언제인가요?',
             '다래 책 배부 보고는 6월 5일에 완성되었고 6월 8일에 운영실에 도착했다. 확인란은 아직 비어 있다.'))
        for q,b in cases:
            with self.subTest(b=b):
                self.assertNotEqual('supported', self.result(q,b)['decision'])

    def test_source_target_is_independent_of_the_query(self):
        body='바른 시계 교체 회의가 열렸다. 탁자 다섯 개의 교체를 마쳤다.'
        table=self.result('탁자 교체를 마친 기록을 찾아주세요.',body)
        self.assertEqual('supported',table['decision'])
        self.assertIn('탁자',table['evidence'][0]['target_expression'])
        clock=self.result('바른 시계 교체를 마친 기록을 찾아주세요.',body)
        self.assertNotEqual('supported',clock['decision'])

    def test_service_distinguishes_opposite_and_agreeing_claims(self):
        q='3월 7일 푸른 책 배부를 허가했나요?'
        yes='3월 7일 운영장은 푸른 책 배부를 허가했다.'
        no='3월 7일 운영장은 푸른 책 배부의 시행 허가를 내주지 않았다.'
        for second,expected in ((yes,'supported'),(no,'ambiguous')):
            with self.subTest(second=second), tempfile.TemporaryDirectory() as temp, closing(Service(ROOT/'bundle/assets',Path(temp),search_mode='improved')) as svc:
                for i,b in enumerate((yes,second)):
                    d=dict(doc(b),doc_id=str(i),owner_id='P01',version=1,state='ready',created_at=svc.repo.now(),
                           original_sha256='0'*64,size_bytes=1)
                    svc.repo.put('documents','P01',str(i),d)
                    rebuild(svc,d)
                result=svc.dispatch({'request_id':'lookup','token':'synthetic-P01-token','op':'search','args':{'query':q}})['data']
                self.assertEqual(expected,result['answer_status'])
                self.assertEqual(2,len(result['candidates']))
                if expected=='supported':
                    self.assertEqual(2,len(result['results']))
                else:
                    self.assertEqual([],result['results'])
                    self.assertEqual(2,len(result['conflicts']))

    def test_requested_named_measure_or_date_must_be_supplied_as_requested(self):
        cases=(
            ('산길 직조틀 전체 무게가 몇 킬로그램인지 어디에 적혀 있나요?',
             '산길 직조틀 전체를 북쪽 창고 안에 두었다. 보관실 안내판은 오른쪽 문에 걸었다.'),
            ('산길 엽서 판매 신청의 최종 결정일은 며칠인가요?',
             '8월 8일 엽서 제출을 확인했다. 산길 엽서 판매 신청의 허가는 보류했다. 다른 작업의 결재일은 8월 7일이다.'),
            ('산길 안내소 방송을 녹음한 마이크 제품명이 뭔가요?',
             '산길 안내소에서 마이크를 사용하기로 했다. 운영진은 방송을 허가했다.'))
        for q,b in cases:
            with self.subTest(b=b):
                self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_posting_and_handover_require_assertions_for_the_requested_work(self):
        cases=(('새길 안내소 운항 시간표 게시를 허용했다는 의사록을 찾아주세요.',
                '새길 안내소 의사록이다. 운영위원회는 새길 안내소 운항 시간표 게시를 허용했다.'),
               ('햇빛 공방 직조틀 인계가 완료됐나요?',
                '햇빛 공방 직조틀을 창고에 인계한 사실을 담당자가 서명으로 확인했다.'))
        for q,b in cases:
            with self.subTest(b=b):
                self.assertEqual('supported',self.result(q,b)['decision'])
    def test_explicit_typed_measure_and_product_value_are_answerable(self):
        cases=(('금빛 직조틀 전체 무게가 몇 킬로그램인지 어디에 적혀 있나요?',
                '금빛 직조틀의 전체 무게는 24킬로그램이다.'),
               ('강변 안내소 녹음용 마이크 제품명이 뭔가요?',
                '강변 안내소 녹음용 마이크의 제품명은 바다소리300이다.'))
        for q,b in cases:
            with self.subTest(b=b):
                self.assertEqual('supported', self.result(q,b)['decision'])

    def test_nominal_subject_excludes_governing_conditions_and_record_locations(self):
        cases=(
            ('새 끈을 쓰는 조건으로 호박등 파도병 진열을 승인했다.','호박등 파도병','진열'),
            ('수정된 도면을 보고 구름솔 온실 받침 교체를 승인했다.','구름솔 온실 받침','교체'),
            ('끈을 달도록 한 뒤 새길 문패 회수를 허가했다.','새길 문패','회수'),
            ('양식 하단에 낮달 소포 분류 완료란이 인쇄돼 있으나 실제 분류 상태는 확인되지 않았다.','낮달 소포','분류'),
            ('규격을 다시 재기로 하고 초록 우산 회수의 허가를 취소했다.','초록 우산','회수'))
        from doc_service.verified_events import source_events
        from doc_service.verified_text import passages
        for b,target,op in cases:
            with self.subTest(b=b):
                facts=[f for f,i in source_events(b,passages(b)) if f['work_operation']==op]
                self.assertTrue(facts)
                self.assertEqual(target,facts[0]['target_expression'])
                ev=facts[0]['target_evidence']
                self.assertEqual(target,' '.join(b[ev['start']:ev['end']].split()))

    def test_requested_value_is_not_donated_by_a_second_source_object(self):
        cases=(
            ('다래 책 배부 보고가 운영실에 도착한 날과 실장이 확인란에 서명한 날은 각각 언제인가요?',
             '다래 책 배부 보고는 6월 8일에 운영실에 도착했다. 별도 가구 수리 확인란에 실장이 6월 9일 서명했다.'),
            ('산들 책 배부용 인쇄물의 가격은 얼마인가요?',
             '산들 책 배부용 인쇄물 가격은 아직 정하지 않았고, 봉투 가격은 100원이다.'),
            ('3월 7일 오전 푸른 책 배부를 전부 마친 자료를 찾아주세요.',
             '3월 7일 오후 푸른 책 배부를 전부 마쳤다.'))
        for q,b in cases:
            with self.subTest(b=b):
                self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_record_signature_is_independent_of_the_requested_signature(self):
        body='납품 인수증 보관 사본이다. 인수증 원본에는 열린길 전시대 8개 전체를 4월 8일에 설치했다는 소견과 확인 서명이 남아 있다.'
        queries=('열린길 전시대 8개 전체를 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.',
                 '열린길 전시대 8개 전체를 설치했다고 기재한 자료를 보여 주세요.')
        records=[self.result(q,body)['evidence'] for q in queries]
        self.assertTrue(all(records))
        for ev in records:
            f=ev[0]
            self.assertEqual(('설치','열린길 전시대','operation_record'),(f['operation'],f['target_expression'],f['signed_object']))

    def test_movement_receipt_names_the_source_object_separately_from_route_date_and_extent(self):
        q='해봄 기록함 정리에서 종이 원본 일곱 묶음 전량을 새 서랍으로 옮겼다고 서명한 인수증을 보여줘.'
        b='기록함 인수증을 정리했다. 해봄 기록함 정리 종이 원본 일곱 묶음 전량을 8월 21일 새 서랍으로 옮겼다고 이라미가 인수증에 서명했다.'
        f=self.result(q,b)['evidence'][0]
        self.assertEqual(('해봄 기록함 정리 종이 원본','이동'),(f['target_expression'],f['operation']))
        self.assertEqual(f['target_expression'],f['target_evidence']['quote'])
        self.assertEqual(f['target_expression'],b[f['target_evidence']['start']:f['target_evidence']['end']])

    def test_source_modality_must_assert_the_event(self):
        sources={
            '해솔 표지 교체가 끝났나요?':(
                '해솔 표지 교체를 마쳤나요?', '해솔 표지 교체를 마쳤다면 대금을 지급한다.',
                '해솔 표지 교체를 마쳤다고 가정했다.','해솔 표지 교체를 완료하지 못했다는 소문이 돌았다.'),
            '해솔 표지 교체를 승인했나요?':(
                '해솔 표지 교체를 승인했나요?', '해솔 표지 교체가 불허될 수도 있다고 말했다.')}
        for q,bodies in sources.items():
            for b in bodies:
                with self.subTest(body=b):
                    self.assertNotEqual('supported',self.result(q,b)['decision'])
        for b in ('해솔 표지 교체를 마쳤다고 담당자가 보고했다.',
                  '해솔 표지 교체가 끝났는지 물었으나 실제 완료 여부는 확인되지 않았다.'):
            with self.subTest(assertion=b):
                self.assertEqual('supported',self.result('해솔 표지 교체가 끝났나요?',b)['decision'])

    def test_receipt_day_does_not_supply_the_work_day(self):
        q='7월 3일 해솔 표지 교체를 마쳤다는 자료를 찾아주세요.'
        b='7월 3일 접수 기록이다. 해솔 표지 교체를 마쳤다고 보고했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        self.assertEqual('supported',self.result(q,b.replace('교체를 마쳤다고','교체를 7월 3일에 마쳤다고'))['decision'])

    def test_reason_cannot_transfer_from_an_independent_subject(self):
        q='해솔 표지 교체를 불허한 이유가 무엇인가요?'
        opening='해솔 표지 교체를 불허했다. '
        for b in (opening+'별개로 창고를 닫은 이유는 전기 고장 때문이다.',
                  opening+'창고를 닫은 이유는 전기 고장 때문이다.'):
            with self.subTest(body=b):
                self.assertNotEqual('supported',self.result(q,b)['decision'])
        self.assertEqual('supported',self.result(q,opening+'새 표지의 안전 확인서가 도착하지 않았기 때문이다.')['decision'])

    def test_modal_nouns_and_record_date_prefix_do_not_assert_the_work(self):
        q='해솔 표지 교체를 허가했나요?'
        for b in ('해솔 표지 교체는 불허될 가능성이 있다.',
                  '해솔 표지 교체 요청의 반려 여부를 검토할 예정이다.'):
            with self.subTest(body=b):
                self.assertNotEqual('supported',self.result(q,b)['decision'])
        q='7월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.'
        b='7월 3일에 접수된 보고서에는 해솔 표지 교체를 마쳤다고 적혀 있다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        b='7월 3일에 접수된 보고서에는 7월 2일 해솔 표지 교체를 마쳤다고 적혀 있다.'
        self.assertEqual('supported',self.result(q.replace('3일','2일'),b)['decision'])

    def test_separate_causal_topic_within_one_sentence_is_independent(self):
        q='해솔 표지 교체를 불허한 이유는 무엇인가요?'
        b='해솔 표지 교체를 불허했고, 별개로 창고를 닫은 이유는 전기 고장 때문이었다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_outer_uncertainty_governs_approval_and_refusal(self):
        q='해솔 표지 교체가 승인됐나요?'
        for b in ('해솔 표지 교체를 승인했는지는 확인할 수 없었다.',
                  '해솔 표지 교체가 반려됐는지 확인할 수 없었다.'):
            with self.subTest(body=b):
                result=self.result(q,b)
                self.assertEqual('supported',result['decision'])
                self.assertEqual('uncertain',result['evidence'][0]['state'])
                self.assertEqual('source_reported_uncertain',result['evidence'][0]['parser_status'])
                for explicit in ('승인된','불허된'):
                    f=self.result('해솔 표지 교체가 '+explicit+' 기록을 찾아주세요.',b)
                    self.assertNotEqual('supported',f['decision'])
        b='안전 여부를 확인할 수 없어 해솔 표지 교체를 불허했다.'
        self.assertEqual('not_approved',self.result(q,b)['evidence'][0]['state'])

    def test_nominalized_effect_cannot_supply_an_unrelated_cause(self):
        q='해솔 표지 교체를 불허한 이유는 무엇인가요?'
        intro='해솔 표지 교체를 불허했다. '
        for sentence in ('창고를 닫은 것은 전기 고장 때문이었다.',
                         '창고 폐쇄는 전기 고장 때문이었다.'):
            with self.subTest(cause=sentence):
                self.assertNotEqual('supported',self.result(q,intro+sentence)['decision'])
        for sentence in ('그렇게 결정한 것은 안전 검사표가 빠졌기 때문이다.',
                         '해솔 표지 교체를 불허한 것은 안전 검사표가 빠졌기 때문이다.',
                         '안전 검사표가 아직 도착하지 않았기 때문이다.'):
            with self.subTest(linked=sentence):
                self.assertEqual('supported',self.result(q,intro+sentence)['decision'])

    def test_signature_requires_a_positive_attestation_by_the_requested_signer(self):
        q='해솔 표지 교체가 끝났다고 팀장이 서명한 기록을 찾아주세요.'
        opening='해솔 표지 교체를 마쳤다. '
        for tail in ('팀장은 그 완료 보고에 서명하지 않았다.',
                     '팀장이 그 완료 보고에 서명했나요?',
                     '팀장이 그 완료 보고에 서명했다면 원부를 접수한다.',
                     '팀장은 그 완료 보고를 읽었고 서기는 그 완료 보고에 서명했다.',
                     '팀장은 그 완료 보고를 읽고 출석부에 서명했다.'):
            with self.subTest(tail=tail):
                self.assertNotEqual('supported',self.result(q,opening+tail)['decision'])
        e=self.result(q,opening+'팀장은 그 완료 보고에 서명했다.')
        self.assertEqual('supported',e['decision'])
        self.assertEqual('팀장',e['evidence'][0]['signer_expression'])

    def test_signed_record_without_an_identified_signer_does_not_invent_one(self):
        q='열린길 전시대 8개 전체를 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.'
        b='인수증 사본이다. 인수증 원본에는 열린길 전시대 8개 전체를 설치했다는 소견과 확인 서명이 남아 있다.'
        f=self.result(q,b)['evidence'][0]
        self.assertEqual('operation_record',f['signed_object'])
        self.assertIsNone(f.get('signer_expression'))

    def test_signature_date_is_governed_by_the_signing_predicate(self):
        q='해솔 표지 교체가 끝났다고 팀장이 서명한 기록을 찾아주세요.'
        opening='해솔 표지 교체를 마쳤다. '
        cases=(
            ('팀장은 4월 1일 도착한 보고를 살펴본 뒤 4월 3일 그 완료 보고에 서명했다.',(4,3)),
            ('팀장은 4월 1일 도착한 보고를 살펴본 뒤 그 완료 보고에 서명했다.',None),
            ('팀장은 4월 3일 그 완료 보고에 서명했고 4월 5일 원부를 전달했다.',(4,3)),
            ('팀장은 그 완료 보고에 서명했고 4월 5일 원부를 전달했다.',None),
            ('팀장은 4월 3일, 4월 1일에 접수한 그 완료 보고에 서명했다.',(4,3)),
            ('팀장은 4월 1일 문서 초안을 작성하고 나서 그 완료 보고에 서명했다.',None))
        for tail,wanted in cases:
            with self.subTest(tail=tail):
                r=self.result(q,opening+tail)
                self.assertEqual('supported',r['decision'])
                actual=r['evidence'][0].get('signature_date')
                self.assertEqual(wanted,tuple(actual) if actual else None)

    def test_requested_work_and_signing_days_must_each_match_their_own_fact(self):
        b='4월 1일 해솔 표지 교체를 마쳤다. 팀장은 4월 3일 그 완료 보고에 서명했다.'
        work='해솔 표지 교체가 끝났다고'
        signed='팀장이 서명한 기록을 찾아주세요.'
        queries=(
            (f'{work} 4월 3일 {signed}',True),
            (f'{work} 4월 1일 {signed}',False),
            (f'4월 1일 {work} {signed}',True),
            (f'4월 3일 {work} {signed}',False),
            (f'4월 1일 {work} 4월 3일 {signed}',True),
            (f'4월 3일 {work} 4월 1일 {signed}',False),
            (f'4월 1일 {work} 4월 2일 {signed}',False),
            (f'4월 2일 {work} 4월 3일 {signed}',False))
        for q,expected in queries:
            with self.subTest(query=q):
                self.assertEqual(expected,self.result(q,b)['decision']=='supported')

    def test_requested_report_arrival_is_independent_of_performance_and_signature(self):
        b=('5월 1일 산들 책 배부를 전부 마쳤다는 보고가 5월 3일 운영실에 도착했다. '
           '팀장은 5월 4일 그 완료 보고의 확인란에 서명했다.')
        for day,expected in ((1,False),(3,True),(4,False)):
            q=f'5월 1일 산들 책 배부를 전부 마쳤다는 보고가 5월 {day}일 도착한 기록을 찾아주세요.'
            with self.subTest(day=day):
                self.assertEqual(expected,self.result(q,b)['decision']=='supported')

    def test_arrival_day_belongs_to_the_received_report_and_asserted_receipt(self):
        work='5월 1일 산들 책 배부를 전부 마쳤다는 '
        tails=(
            ('보고가 5월 3일 운영실에 도착했다.',3),
            ('보고를 5월 3일 작성했다.',None),
            ('보고를 5월 2일 작성했고 5월 3일 운영실이 받았다.',3),
            ('보고를 5월 3일 작성하고 5월 4일 보낸 뒤 5월 5일 운영실이 받았다.',5),
            ('보고를 5월 3일 작성했다. 운영실이 그 보고를 5월 5일 접수했다.',5),
            ('보고를 5월 3일 작성했다. 운영실이 택배를 5월 5일 받았다.',None),
            ('보고를 작성했고 5월 3일 택배가 운영실에 도착했다.',None),
            ('보고가 5월 3일 운영실에 도착하지 않았다.',None),
            ('보고를 5월 3일 운영실이 받았는지 확인할 수 없었다.',None),
            ('보고를 5월 3일 작성했고 운영실이 받았다.',None))
        for tail,day in tails:
            body=work+tail
            with self.subTest(tail=tail):
                from doc_service.verified_events import source_events
                from doc_service.verified_text import passages
                facts=[f for f,_ in source_events(body,passages(body)) if f['state']=='done']
                self.assertEqual([(5,day)] if day else [],[f['report_received_date'] for f in facts if f.get('report_received_date')])
                for requested in (2,3,4,5):
                    q=work+f'보고가 5월 {requested}일 도착한 기록을 찾아주세요.'
                    self.assertEqual(day==requested,self.result(q,body)['decision']=='supported')

    def test_header_arrival_of_another_object_does_not_date_the_report(self):
        q='산들 책 배부를 전부 마쳤다는 보고가 5월 3일 도착한 기록을 찾아주세요.'
        for header in ('5월 3일 새 책상이 운영실에 도착했다.', '5월 3일 별도 수리 보고서가 도착했다.'):
            with self.subTest(header=header):
                self.assertNotEqual('supported',self.result(q,header+' 산들 책 배부를 전부 마쳤다고 기록했다.')['decision'])

    def test_source_work_date_is_not_a_signature_or_another_record_date(self):
        b='해솔 표지 교체를 4월 1일 마쳤고 팀장은 4월 3일 그 완료 보고에 서명했다.'
        controls=(
            ('4월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.',b,False),
            ('4월 1일 해솔 표지 교체를 마친 기록을 찾아주세요.',b,True),
            ('4월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.','4월 3일에 서명한 확인서에는 해솔 표지 교체를 마쳤다고 적혀 있다.',False),
            ('해솔 표지 교체를 마쳤다고 4월 5일 작성한 기록을 찾아주세요.','4월 5일 창고 문을 닫았다. 해솔 표지 교체를 마쳤다.',False))
        for q,body,expected in controls:
            with self.subTest(q=q,body=body):
                self.assertEqual(expected,self.result(q,body)['decision']=='supported')
        self.assertEqual('supported',self.result('해솔 표지 교체를 마쳤다고 4월 5일 작성한 기록을 찾아주세요.',
            '해솔 표지 교체를 마쳤다. 이 완료 보고를 4월 5일 작성했다.')['decision'])
        self.assertNotEqual('supported',self.result('4월 5일 해솔 표지 교체 일보','4월 5일 창고 문을 닫았다. 해솔 표지 교체 일보이다.')['decision'])
        self.assertNotEqual('supported',self.result('해솔 표지 교체가 끝났다고 4월 3일 팀장이 서명한 기록을 찾아주세요.',
            '해솔 표지 교체를 마쳤다. 팀장은 창고 폐쇄 보고를 읽었다. 팀장은 4월 3일 그 보고에 서명했다.')['decision'])

    def test_signing_year_must_be_bound_to_the_signing_date(self):
        body='해솔 표지 교체를 마쳤다. 팀장은 2025년 4월 3일 도착한 보고를 살펴본 뒤 2026년 4월 3일 그 완료 보고에 서명했다.'
        for year in (2025,2026):
            q=f'해솔 표지 교체가 끝났다고 {year}년 4월 3일 팀장이 서명한 기록을 찾아주세요.'
            with self.subTest(year=year):
                self.assertEqual(year==2026,self.result(q,body)['decision']=='supported')
        body='2025년 4월 3일에 접수된 기록에는 해솔 표지 교체를 2026년 4월 3일 마쳤다고 적혀 있다.'
        for year in (2025,2026):
            q=f'{year}년 4월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.'
            with self.subTest(work_year=year):
                self.assertEqual(year==2026,self.result(q,body)['decision']=='supported')

    def test_single_date_answers_require_the_named_predicate(self):
        q='해솔 표지 교체 보고의 서명 날짜를 알려주세요.'
        self.assertNotEqual('supported',self.result(q,'해솔 표지 교체 보고는 4월 1일에 작성했고 서명하지 않았다.')['decision'])
        self.assertEqual('supported',self.result(q,'해솔 표지 교체 보고에는 팀장이 4월 3일 서명했다.')['decision'])
        q='해솔 표지 교체 승인일은 언제인가요?'
        fact=self.result(q,'해솔 표지 교체를 4월 1일 승인했고 팀장은 4월 3일 그 결정에 서명했다.')['evidence'][0]
        self.assertEqual((4,1),fact['event_date'])

    def test_single_receipt_day_needs_report_receipt_and_its_own_year(self):
        q='해솔 표지 교체 보고가 도착한 날짜를 알려주세요.'
        for b,expected in (
            ('해솔 표지 교체 보고를 4월 3일 작성했다.',False),
            ('해솔 표지 교체 보고는 4월 3일 사무실에 도착했다.',True),
            ('해솔 표지 교체 보고는 4월 3일 사무실에 도착하지 않았다.',False)):
            with self.subTest(body=b):
                self.assertEqual(expected,self.result(q,b)['decision']=='supported')
        b='해솔 표지 교체를 2025년 4월 3일 마쳤다는 보고가 2026년 4월 3일 사무실에 도착했다.'
        for year in (2025,2026):
            query=f'해솔 표지 교체를 마쳤다는 보고가 {year}년 4월 3일 도착한 기록을 찾아주세요.'
            self.assertEqual(year==2026,self.result(query,b)['decision']=='supported')

    def test_dated_independent_act_cannot_supply_work_or_creation_day(self):
        q='4월 5일 해솔 표지 교체를 마친 기록을 찾아주세요.'
        self.assertNotEqual('supported',self.result(q,'4월 5일 창고 문을 닫았고 해솔 표지 교체를 마쳤다.')['decision'])
        q='해솔 표지 교체를 마쳤다고 4월 5일 작성한 기록을 찾아주세요.'
        self.assertNotEqual('supported',self.result(q,'4월 5일 창고의 낡은 기록을 버렸다. 해솔 표지 교체를 마쳤다.')['decision'])

    def test_date_pair_answers_require_asserted_receipt_and_signing(self):
        q='해솔 표지 교체에서 서명한 날짜와 보고가 도착한 날짜를 각각 알려주세요.'
        work='해솔 표지 교체를 마쳤다. '
        sign='팀장은 4월 3일 그 완료 보고에 서명했다. '
        arrival='4월 5일 그 완료 보고가 도착했다.'
        for b,expected in ((work+sign+arrival,True),
            (work+sign+'4월 5일 그 완료 보고가 도착하지 않았다.',False),
            (work+sign+'4월 5일 새 책상이 도착했다.',False),
            (work+'팀장은 4월 3일 출석부에 서명했다. '+arrival,False),
            (work+'4월 3일에 팀장이 그 완료 보고에 서명했나요? '+arrival,False)):
            with self.subTest(body=b):
                self.assertEqual(expected,self.result(q,b)['decision']=='supported')

    def test_permission_received_is_a_decision_and_not_document_receipt(self):
        q='해솔 표지 교체가 승인됐나요?'
        for permission in ('운영진의 승인을 받았다','시행 허가를 받았다','운영장의 결재를 받았다'):
            body='5월 8일 적은 회의 메모다. 해솔 표지 교체는 5월 6일 '+permission+'.'
            with self.subTest(permission=permission):
                f=self.result(q,body)['evidence'][0]
                self.assertEqual(('approved','decision',(5,6)),(f['state'],f['date_role'],f['event_date']))
                self.assertNotEqual((5,6),f.get('record_date'))
                self.assertFalse(f.get('report_received_date'))

    def test_date_of_an_intervening_act_cannot_date_the_following_decision(self):
        base='운영진은 5월 2일 '
        for act in ('구매한 안내표를 보고','대여했던 책상을 살핀 뒤','받은 안내판을 검토하고'):
            body=base+act+' 해솔 표지 교체를 승인했다.'
            with self.subTest(act=act):
                r=self.result('해솔 표지 교체가 승인됐나요?',body)
                self.assertEqual('supported',r['decision'])
                f=r['evidence'][0]
                self.assertFalse(f.get('event_date'))
                self.assertFalse(f.get('record_date'))
                self.assertNotEqual('supported',self.result('5월 2일 해솔 표지 교체가 승인된 기록을 찾아주세요.',body)['decision'])
                dated=body.replace('해솔 표지','5월 4일 해솔 표지')
                self.assertEqual((5,4),self.result('해솔 표지 교체가 승인됐나요?',dated)['evidence'][0]['event_date'])

    def test_work_and_signing_day_questions_use_the_same_evidence_with_or_without_a_clock(self):
        work='4월 1일 물빛 책 회수를 마쳤다. '
        sign='4월 3일 오전 8시 5분에 담당자가 그 회수 보고에 서명했다.'
        cases=((work+sign,True),
               (work+sign.replace('서명했다','서명하지 않았다'),False),
               (work+sign.replace('그 회수 보고','출석부'),False),
               (work+sign.replace('그 회수 보고','그 진열 보고'),False),
               (work.replace('마쳤다.','마쳤나요?')+sign,False),
               (work+sign.replace('담당자가','행사장이'),False),
               (work+'팀장은 책상 설치 보고를 읽었다. '+sign.replace('그 회수 보고','그 보고'),False))
        for clock in ('','오전 8시 5분에 '):
            q=f'물빛 책 회수 인수 일지에서 담당자가 {clock}서명한 날짜와 실제 책을 거둔 날짜를 알려주세요.'
            for body,want in cases:
                with self.subTest(clock=clock,body=body):
                    self.assertEqual(want,self.result(q,body)['decision']=='supported')

    def test_signing_clock_and_day_must_belong_to_the_same_act(self):
        q='물빛 책 회수 인수 일지에서 담당자가 오전 8시 5분에 서명한 날짜와 실제 책을 거둔 날짜를 알려주세요.'
        work='4월 1일 물빛 책 회수를 마쳤다. '
        for tail in (
                '담당자는 4월 3일 오전 8시 5분에 접수한 보고에 오후 3시에 서명했다.',
                '담당자는 4월 3일에 접수한 보고에 오전 8시 5분에 서명했다.',
                '4월 3일 오전 8시 5분에 서랍을 열고 오후 3시에 담당자가 그 회수 보고에 서명했다.'):
            with self.subTest(tail=tail):
                self.assertNotEqual('supported',self.result(q,work+tail)['decision'])

    def test_signer_and_clock_also_constrain_single_and_paired_receipt_date_answers(self):
        first='6월 8일 다래 책 배부 보고가 운영실에 도착했다. '
        signed='팀장은 6월 9일 오전 8시 5분에 그 완료 보고에 서명했다.'
        questions=('다래 책 배부 보고에 팀장이 오전 8시 5분에 서명한 날짜를 알려주세요.',
                   '다래 책 배부 보고가 운영실에 도착한 날과 팀장이 오전 8시 5분에 서명한 날은 각각 언제인가요?')
        for q in questions:
            for s,want in ((signed,True),(signed.replace('팀장','반장'),False),(signed.replace('8시 5분','8시 5분에 알림을 듣고 9시 2분'),False)):
                with self.subTest(query=q,signature=s):
                    self.assertEqual(want,self.result(q,first+s)['decision']=='supported')

    def test_query_clock_filters_bind_each_explicit_time_to_its_action(self):
        b='4월 1일 오전 8시 5분에 해솔 표지 교체를 마쳤다. 4월 3일 오후 3시에 팀장이 그 완료 보고에 서명했다.'
        work='해솔 표지 교체가 끝났다고'
        head=lambda tm:f'{work} 팀장이 {tm} 서명한 기록을 찾아주세요.'
        cases=((head('오후 3시에'),True),(head('오전 8시 5분에'),False),
            (head('오후에'),True),(head('오전에'),False),
            ('오전 8시 5분에 '+head('오후 3시에'),True),('오후 3시에 '+head('오전 8시 5분에'),False),
            ('오전 8시 5분에 '+work+' 팀장이 서명한 기록을 찾아주세요.',True),
            ('오후 3시에 '+work+' 팀장이 서명한 기록을 찾아주세요.',False))
        for query,want in cases:
            with self.subTest(q=query):
                r=self.result(query,b)
                self.assertEqual(want,r['decision']=='supported')
                if want:self.assertEqual('해솔 표지',r['evidence'][0]['target_evidence']['quote'])

    def test_receipt_and_written_clocks_cannot_substitute_for_work_or_signing(self):
        initial='오전 8시 5분에 해솔 표지 교체를 마쳤다는 '
        for verb,tail,request in (
                ('received','보고가 오후 3시에 사무실에 도착했다.','보고가 {} 도착한 기록'),
                ('recorded','보고를 오후 3시에 작성했다.','보고를 {} 작성한 기록')):
            b=initial+tail
            for time,want in (('오후 3시에',True),('오전 8시 5분에',False)):
                q='해솔 표지 교체를 마쳤다는 '+request.format(time)+'을 찾아주세요.'
                with self.subTest(role=verb,time=time):
                    self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_direct_clock_answer_needs_time_of_requested_action(self):
        q='해솔 표지 교체를 마친 시각은 몇 시였나요?'
        b='해솔 표지 교체를 마쳤다. 오후 3시에 팀장이 그 완료 보고에 서명했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        q='해솔 표지 교체 완료 보고에 팀장이 서명한 시각은 몇 시였나요?'
        b='오전 8시 5분에 해솔 표지 교체를 마쳤다. 팀장이 그 완료 보고에 서명했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        b='오전 8시 5분에 해솔 표지 교체를 마쳤다. 오후 3시에 팀장이 그 완료 보고에 서명했다.'
        r=self.result(q,b)
        self.assertEqual('supported',r['decision'])
        self.assertTrue(any('오후 3시' in x['quote'] for x in r['evidence']))
        b='해솔 표지 교체를 마쳤고 팀장은 오후 3시에 그 완료 보고에 서명했다.'
        self.assertNotEqual('supported',self.result('해솔 표지 교체가 끝난 시각은 몇 시였나요?',b)['decision'])
        b='4월 1일 오전 8시 5분에 해솔 표지 교체를 마쳤다. 4월 3일 오후 3시에 팀장이 그 완료 보고에 서명했다.'
        for tm,want in (('오전 8시 5분에',True),('오후 3시에',False)):
            with self.subTest(clock=tm):
                self.assertEqual(want,self.result(f'{tm} 해솔 표지 교체를 마친 날짜를 알려주세요.',b)['decision']=='supported')

    def test_original_record_grammar_uses_the_same_temporal_role_constraints(self):
        b='납품 인수증 보관 사본이다. 인수증 원본에는 열린길 전시대 8개 전체를 오전 8시 5분에 설치했다는 소견과 확인 서명이 남아 있다.'
        base='열린길 전시대 8개 전체를 '
        queries=((base+'오전 8시 5분에 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.',True),
                 (base+'오후 3시에 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.',False),
                 (base+'설치했다고 오전 8시 5분에 확인 서명까지 남긴 자료를 보여 주세요.',False))
        for q,want in queries:
            with self.subTest(query=q):
                self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_explicit_clock_also_constrains_decision_dates_and_record_context(self):
        b='4월 1일 오전 8시 5분에 해솔 표지 교체를 승인했다. 오후 3시에 팀장이 그 결정에 서명했다.'
        for tm,want in (('오전 8시 5분에',True),('오후 3시에',False)):
            q=tm+' 해솔 표지 교체 승인일은 언제인가요?'
            self.assertEqual(want,self.result(q,b)['decision']=='supported')
        b='오전 8시 5분에 해솔 표지 교체를 마쳤다. 이 완료 보고를 오후 3시에 작성했다.'
        for tm,want in (('오후 3시에',True),('오전 8시 5분에',False)):
            q=f'해솔 표지 교체를 마쳤다고 {tm} 작성한 기록을 찾아주세요.'
            self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_daypart_inside_a_proper_name_is_not_a_time_requirement(self):
        from doc_service.verified_events import requested_times
        self.assertEqual([],requested_times('남새벽 수리실에서 오전길 표지를 교체했나요?'))
        self.assertEqual([{'role':'event','value':'오전'}],requested_times('남새벽 수리실에서 오전에 표지를 교체했나요?'))

    def test_legacy_query_display_and_verified_target_have_separate_time_boundaries(self):
        from doc_service.search_intent import query_constraints
        q='아침에 큰길 표지 교체를 마친 기록을 찾아주세요.'
        public=query_constraints(q)
        self.assertEqual(['아침에','큰길','표지'],public['target_terms'])
        self.assertEqual('아침에 큰길 표지',public['target_expression'])
        r=self.result(q,'아침에 큰길 표지 교체를 마쳤다.')
        self.assertEqual('supported',r['decision'])
        self.assertEqual('큰길 표지',r['evidence'][0]['target_evidence']['quote'])

    def test_location_requires_the_asked_object_and_location_relation(self):
        q='해솔 전시실 장비 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        bad='해솔 전시실 장비 점검록이다. 출입구 쪽에 장비 두 대를 설치했다. 설명서는 나중에 쓰기로 했다.'
        self.assertNotEqual('supported',self.result(q,bad)['decision'])
        good=bad+' 초록 장 안쪽에 장치별 설명서를 모아 두었다.'
        ev=self.result(q,good)['evidence']
        self.assertTrue(any('초록 장 안쪽' in f['quote'] for f in ev))

    def test_received_record_type_and_stored_count_stay_with_their_items(self):
        q='해솔 책 배부 확인서 초안은 언제 운영실에 들어왔나요?'
        bad='해솔 책 배부 확인서 초안을 작성했다. 4월 3일 운영실에 서명본이 도착했다.'
        self.assertNotEqual('supported',self.result(q,bad)['decision'])
        good='해솔 책 배부 확인서 초안을 작성했다. 4월 3일 운영실에 확인서 초안이 도착했다.'
        self.assertEqual('supported',self.result(q,good)['decision'])
        q='해솔 장비 점검 매듭 사진 두 장은 어디에 있나요?'
        b='해솔 장비 점검 기록이다. 뒤쪽에는 설치 사진을 찍는 자리를 남겼고 창 밑의 끈은 천 위에 놓았다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])

    def test_method_questions_need_the_requested_distinction_or_instrument(self):
        q='해솔 소리관 녹음 목록에서 이름이 같은 두 파일을 어떻게 구별했나요?'
        b='해솔 소리관 녹음 목록이다. 파일 이름은 나중에 정했다. 수납함은 색깔로 구별했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        ev=self.result(q,b+' 이름이 같은 두 파일은 녹음 날짜를 괄호에 넣었다.')['evidence']
        self.assertTrue(any('날짜를 괄호' in f['quote'] for f in ev))
        q='해솔 소리관 녹음 확인증은 서명할 때 무엇으로 고정했나요?'
        self.assertNotEqual('supported',self.result(q,'해솔 소리관 녹음 확인증에 담당자가 서명했다. 의자는 고무끈으로 고정했다.')['decision'])

    def test_planned_date_and_completed_date_are_different_detail_slots(self):
        q='회의 때 해솔 안내소 운항표를 전체 게시하기로 한 날짜는 언제인가요?'
        b='3월 5일 해솔 안내소 회의 메모. 운항표 전체 게시는 3월 7일 실제로 끝냈다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        self.assertNotEqual('supported',self.result(q,b+' 별도 조명 교체 예정일은 3월 6일이다.')['decision'])
        ev=self.result(q,b+' 해솔 안내소 운항표 전체 게시 예정일은 3월 6일이다.')['evidence']
        self.assertTrue(any('3월 6일' in f['quote'] for f in ev))

    def test_handover_and_receipt_dates_require_one_named_transfer(self):
        q='해솔 기구실 장비를 다 넘긴 날과 통제실에서 그 확인증을 받은 날이 각각 언제였나요?'
        bad='3월 5일 통제실 가구 장부. 3월 4일 솔빛 창고 책상 세 개를 인계했다. 3월 5일 책상 확인증을 받았다.'
        self.assertNotEqual('supported',self.result(q,bad)['decision'])
        good='3월 5일 기구실 인계 접수 기록이다. 통제실에는 해솔 기구실 장비 전부를 3월 4일 인계했다는 확인증이 이튿날 실제로 들어왔다.'
        r=self.result(q,good)
        self.assertEqual('supported',r['decision'])
        self.assertTrue(any('이튿날' in e['quote'] for e in r['evidence']))

    def test_thematically_related_date_is_not_an_unparsed_date_answer(self):
        b='4월 7일 해솔 기록실 이전을 검토했다. 출입증 수수료의 면제일은 아직 정하지 않았다.'
        self.assertNotEqual('supported',self.result('해솔 기록실 이전 때 출입증 수수료 면제일은 언제인가요?',b)['decision'])

    def test_initial_decision_cannot_answer_a_resubmission_inquiry(self):
        q='해솔 작업실 장비 인계는 도면을 보완해 다시 낸 뒤에 결재가 났나요?'
        b='해솔 작업실 장비 인계를 불허했다. 도면을 보완해 다시 내라고 통지했다.'
        self.assertNotEqual('supported',self.result(q,b)['decision'])
        good='보완 도면 검토를 마친 운영진이 해솔 작업실 장비 인계를 결재했다.'
        self.assertEqual('supported',self.result(q,good)['decision'])

    def test_color_and_measured_value_have_to_belong_to_the_asked_item(self):
        for q,b in (
            ('해솔 안내소 출입증은 어떤 색인가요?','해솔 안내소 기록. 출입증은 보관했고 안내소 봉투는 초록색이다.'),
            ('해솔 안내소 출입증의 폭은 몇 밀리미터인가요?','해솔 안내소 기록. 출입증은 보관했고 안내소 봉투의 폭은 62밀리미터다.')):
            with self.subTest(query=q):
                self.assertNotEqual('supported',self.result(q,b)['decision'])
        self.assertEqual('supported',self.result('해솔 안내소 출입증은 어떤 색인가요?',
            '해솔 안내소 장부. 출입증은 초록색이다.')['decision'])

    def test_evidence_item_belongs_to_the_requested_equipment(self):
        q='해솔 전시관 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        start='해솔 전시관 음향기 두 대를 설치했다. '
        for text,want in (
                ('복사기 설명서를 빨간 서랍 안에 모아 두었다.',False),
                ('복사기의 사용 설명서를 빨간 서랍 안에 모아 두었다.',False),
                ('복사기에 딸린 설명서를 빨간 서랍 안에 모아 두었다.',False),
                ('다른 장치의 사용 설명서를 빨간 서랍 안에 모아 두었다.',False),
                ('음향기 설명서를 빨간 서랍 안에 모아 두지 않았다.',False),
                ('음향기 설명서를 빨간 서랍 안에 모아 두었다면 찾을 수 있다.',False),
                ('그 뒤 복사기를 시운전했다. 그 장치의 설명서를 빨간 서랍 안에 모아 두었다.',False),
                ('음향기 설명서를 파란 서랍 안에 모아 두었다.',True),
                ('음향기에 딸린 설명서를 파란 서랍 안에 모아 두었다.',True),
                ('음향기 설명서를 빨간 서랍이 아니라 파란 서랍 안에 모아 두었다.',True),
                ('그 장치의 사용 설명서를 파란 서랍 안에 모아 두었다.',True)):
            with self.subTest(text=text):
                r=self.result(q,start+text)
                self.assertEqual(want,r['decision']=='supported')
                if want:self.assertTrue(any('음향기' in e['quote'] for e in r['evidence']))
        q='복사기 옆의 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        self.assertNotEqual('supported',self.result(q,start+'복사기 설명서를 빨간 서랍 안에 모아 두었다.')['decision'])

    def test_a_document_subject_cannot_lend_its_color_or_cost_to_another_unit(self):
        start='해솔 전시관 조명기 설치를 마쳤다. '
        examples=(('해솔 전시관 조명기 안내 카드는 어떤 색인가요?',
                   '냉각기의 안내 카드는 초록색이다.','조명기 안내 카드는 초록색이다.'),
                  ('해솔 전시관 조명기 설치용 거치대 한 개의 단가는 얼마인가요?',
                   '냉각기용 거치대의 개당 단가는 500원이다.','조명기용 거치대의 개당 단가는 500원이다.'))
        for q,other,same in examples:
            with self.subTest(q=q):
                self.assertNotEqual('supported',self.result(q,start+other)['decision'])
                self.assertEqual('supported',self.result(q,start+same)['decision'])

    def test_arrival_date_of_a_same_type_record_requires_its_own_equipment(self):
        q='해솔 전시관 음향기 교체 확인서 초안은 언제 운영실에 들어왔나요?'
        first='해솔 전시관 음향기 교체를 마쳤다. '
        for name,want in (('카메라',False),('음향기',True)):
            with self.subTest(name=name):
                self.assertEqual(want,self.result(q,first+f'{name} 확인서 초안이 5월 7일 운영실에 도착했다.')['decision']=='supported')

    def test_explicit_conditional_item_does_not_cite_an_unrelated_previous_action(self):
        q='새별 마당 우천 때 쓸 안내 멘트는 어느 교대에 넘기기로 했어요?'
        b='새별 마당 장부다. 교대장에 새별 마당 안내 카드 스무 장을 배부했다. 우천 시 안내 멘트는 오후에 인계한다.'
        ev=self.result(q,b)['evidence']
        self.assertEqual(['우천 시 안내 멘트는 오후에 인계한다.'],[x['quote'] for x in ev])

    def test_anaphoric_equipment_material_follows_the_acted_on_object(self):
        q='해솔 전시관 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        start='해솔 전시관 음향기를 설치했다. '
        answer=' 그 장치의 설명서를 서랍 안에 모아 두었다.'
        for prior,want in (
                ('음향기 옆에서 송신기를 시운전했다.',False),
                ('송신기를 음향기 옆에서 시운전했다.',False),
                ('송신기 옆에서 음향기를 시운전했다.',True),
                ('음향기를 송신기 옆에서 시운전했다.',True),
                ('송신기와 음향기를 함께 시운전했다.',False),
                ('음향기 옆에서 송신기가 시운전되었다.',False)):
            with self.subTest(prior=prior):
                r=self.result(q,start+prior+answer)
                self.assertEqual(want,r['decision']=='supported')
                if want:self.assertTrue(any(f['quote']==prior for f in r['evidence']))
        other='음향기 옆에서 송신기를 시운전하고 그 장치의 설명서를 서랍 안에 모아 두었다.'
        self.assertNotEqual('supported',self.result(q,start+other)['decision'])

    def test_document_can_name_the_work_of_a_priced_material(self):
        q='산들 보관실 받침 교체용 청회색 받침 한 개의 단가를 알려주세요.'
        b='산들 보관실 납품 계산서다. 이번 업무는 산들 보관실 받침 교체다. 청회색 받침의 낱개 값은 500원이다.'
        r=self.result(q,b)
        self.assertEqual('supported',r['decision'])
        self.assertTrue(any('산들 보관실 받침 교체다' in x['quote'] for x in r['evidence']))

    def test_dated_report_keeps_the_named_work_assigned_to_its_reporter(self):
        q='산들 그림책 배부 보고가 운영실에 도착한 날과 실장이 확인란에 서명한 날은 각각 언제인가요?'
        b='산들 그림책 배부를 맡은 가람이 5월 1일에 스무 권 전량의 배부를 끝냈다는 보고가 5월 3일 운영실에 도착했다. 실장은 5월 4일 그 완료 보고의 확인란에 서명했다.'
        self.assertEqual('supported',self.result(q,b)['decision'])

    def test_only_a_single_equipment_argument_can_own_an_anaphoric_manual(self):
        q='해솔 전시관 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        opening='해솔 전시관 음향기 설치 기록이다. '
        ending=' 그 장치의 설명서를 낮은 서랍 안에 모아 두었다.'
        variants=[]
        for one,two in (('송신기','음향기'),('음향기','송신기')):
            for joiner in (', ', '·', ' 및 ', '와 ', ' 또는 ', ' / '):
                variants.append((one+joiner+two+'를 함께 시운전했다.',False))
            variants.append((one+'를, '+two+'를 시운전했다.',False))
            variants.append((one+'뿐만 아니라 '+two+'도 함께 시운전했다.',False))
            variants.append((one+'를 '+two+'도 시운전했다.',False))
        variants.extend((('팀장과 담당자가 음향기를 함께 시운전했다.',True),
                         ('음향기를 송신기와 함께 시운전했다.',False),
                         ('송신기를 음향기와 함께 시운전했다.',False),
                         ('음향기와 송신기를 한 대씩 시운전했다.',False),
                         ('송신기를 교체했고, 담당자가 음향기를 시운전했다.',True),
                         ('음향기를 교체했고, 담당자가 송신기를 시운전했다.',False),
                         ('송신기 옆에서, 담당자는 음향기를 시운전했다.',True)))
        for prior,want in variants:
            with self.subTest(prior=prior):
                self.assertEqual(want,self.result(q,opening+prior+ending)['decision']=='supported')

    def test_property_requires_the_asserted_bearer_and_positive_value(self):
        examples=(
            ('해솔 안내소 출입증은 어떤 색인가요?', '해솔 안내소 장부. ', (
                ('출입증 옆의 스티커는 초록색이다.',False),
                ('출입증의 봉투는 초록색이다.',False),
                ('출입증은 초록색이 아니다.',False),
                ('출입증이 초록색이면 가져온다.',False),
                ('출입증은 초록색이 아니고 봉투는 파란색이다.',False),
                ('출입증의 색상은 초록색이다.',True),
                ('출입증은 초록색이 아니라 파란색이다.',True))),
            ('해솔 안내소 출입증의 무게는 몇 킬로그램인가요?', '해솔 안내소 장부. ', (
                ('출입증 옆의 상자는 2킬로그램이다.',False),
                ('출입증의 무게는 2킬로그램이 아니다.',False),
                ('출입증의 무게는 2킬로그램이다.',True))),
            ('산들 책 배부에 쓴 손수레의 대여료는 얼마인가요?', '', (
                ('산들 책 배부용 손수레의 대여료는 8,200원이 아니다.',False),
                ('산들 책 배부용 손수레 옆에 둔 수레의 대여료는 8,200원이다.',False),
                ('산들 책 배부용 손수레의 대여료가 8,200원이라면 대여하겠다.',False),
                ('산들 책 배부용 손수레의 대여료는 8,200원이다.',True),
                ('산들 책 배부용 손수레의 대여료는 8,200원이 아니라 6,100원이다.',True))))
        for q,prefix,rows in examples:
            for clause,expected in rows:
                with self.subTest(clause=clause):
                    self.assertEqual(expected,self.result(q,prefix+clause)['decision']=='supported')

    def test_storage_requires_the_stored_object_not_a_location_modifier(self):
        q='해솔 전시관 음향기 시운전 뒤 장치별 설명서는 어디에 모아 두었나요?'
        base='해솔 전시관 음향기 두 대를 설치했다. '
        for clause,expected in (
                ('음향기 설명서 옆의 전단을 빨간 서랍 안에 모아 두었다.',False),
                ('음향기 설명서의 봉투를 빨간 서랍 안에 모아 두었다.',False),
                ('음향기 설명서를 빨간 서랍 안에 모아 두었다.',True)):
            with self.subTest(clause=clause):
                self.assertEqual(expected,self.result(q,base+clause)['decision']=='supported')

    def test_a_missing_product_name_and_a_foreign_charge_are_not_property_values(self):
        for q,source in (
            ('강변 안내소 녹음용 마이크 제품명이 뭔가요?','강변 안내소 녹음용 마이크의 제품명은 미정이다.'),
            ('산들 책 배부에 쓴 손수레의 대여료는 얼마인가요?','산들 책 배부용 손수레의 판매 가격은 8,200원이다.'),
            ('해솔 안내소 출입증은 어떤 색인가요?','해솔 안내소 장부. 출입증은 초록색 스티커에 찍었다.')):
            with self.subTest(source=source):
                self.assertNotEqual('supported',self.result(q,source)['decision'])

    def test_costs_require_the_same_transaction_and_basis_in_both_directions(self):
        labels=('구입 비용','대여료','판매 가격','인쇄비')
        for requested in labels:
            query='산들 책 배부에 쓴 손수레의 '+requested+'는 얼마인가요?'
            for stated in labels:
                source='산들 책 배부용 손수레의 '+stated+'는 8,200원이다.'
                with self.subTest(requested=requested,stated=stated):
                    self.assertEqual(requested==stated,self.result(query,source)['decision']=='supported')
        for requested,stated,expected in (
                ('구입 단가','구입 총액',False),('구입 총액','구입 단가',False),
                ('구입 단가','구입 단가',True),('구입 총액','구입 총액',True),
                ('구입 비용','임차료',False),('대여료','구매 금액',False),
                ('구입 단가','대여 단가',False),('대여 단가','구입 단가',False),
                ('구입 비용','총액',False)):
            query='산들 책 배부에 쓴 손수레의 '+requested+'는 얼마인가요?'
            source='산들 책 배부용 손수레의 '+stated+'는 8,200원이다.'
            with self.subTest(requested=requested,stated=stated):
                self.assertEqual(expected,self.result(query,source)['decision']=='supported')

    def test_total_price_requires_quantity_and_counter_of_the_priced_item(self):
        for query_count in ('두 대','2대'):
            q='산들 책 배부용 손수레 '+query_count+'의 구입 총액은 얼마인가요?'
            for description,want in (
                    ('손수레 두 대의',True),('손수레 2대의',True),
                    ('손수레 세 대의',False),('손수레의',False),
                    ('손수레 두 묶음의',False),
                    ('책상 두 대를 나른 손수레의',False),
                    ('손수레는 두 대를 옮겼다. 손수레의',False)):
                b='산들 책 배부용 '+description+' 구입 총액은 8,200원이다.'
                with self.subTest(q=q,b=b):
                    self.assertEqual(want,self.result(q,b)['decision']=='supported')
        q='산들 작업대에 쓴 골판 표지 열여섯 장의 구입 총액은 얼마인가요?'
        for count,want in (('16장',True),('열여섯 묶음',False),('열다섯 장',False)):
            b='산들 작업대에 쓴 골판 표지 '+count+'의 구입 총액은 14,400원이다.'
            with self.subTest(b=b):
                self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_preposed_count_must_modify_the_priced_material(self):
        q='산들 책 배부용 두 대의 손수레 구입 총액은 얼마인가요?'
        for phrase,want in (('두 대의 손수레',True),('손수레 두 대',True),
                            ('탁자 두 대의 손수레',False),('손수레 세 대',False)):
            b='산들 책 배부용 '+phrase+'의 구입 총액은 3,000원이다.'
            with self.subTest(phrase=phrase):
                self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_a_count_modifier_cannot_erase_the_requested_total_quantity(self):
        for modifier in ('총','모두','도합'):
            q='산들 책 배부에 쓴 손수레 '+modifier+' 두 대의 구입 총액은 얼마인가요?'
            for phrase,want in (('두 대',True),(modifier+' 2대',True),
                                ('세 대',False),('',False),('두 묶음',False)):
                b=('산들 책 배부용 손수레 '+phrase).rstrip()+'의 구입 총액은 8,200원이다.'
                with self.subTest(q=q,b=b):
                    self.assertEqual(want,self.result(q,b)['decision']=='supported')

    def test_a_detected_but_unlinked_quantity_is_not_an_unconstrained_price(self):
        for description in ('손수레 창고에서 두 대','손수레 최소 두 대','손수레 두 대 정도'):
            q='산들 책 배부에 쓴 '+description+'의 구입 총액은 얼마인가요?'
            for stated in ('세 대',''):
                b=('산들 책 배부용 손수레 '+stated).rstrip()+'의 구입 총액은 8,200원이다.'
                with self.subTest(q=q,b=b):
                    self.assertNotEqual('supported',self.result(q,b)['decision'])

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

