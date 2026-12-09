import unittest
from doc_service.search import explain


def answer(question, body):
    document={'text':body,'metadata':{'title':'','tags':[],'summary':'','category':''}}
    return explain(question,document)


class NamedSearchTests(unittest.TestCase):
    def test_new_operation_and_alias_scope(self):
        body='서림 회관 객석 재도장을 좌석 도색이라 줄여 부른다. 좌석 도색 대상 아홉 줄 중 뒤쪽 네 줄의 도색을 5월 8일에 마쳤다고 조하리가 보고했다. 좌석 도색 대상 아홉 줄 전체는 아직 끝나지 않았다.'
        for q,ok in [('아홉 줄 중 뒤쪽 네 줄의 좌석 도색을 끝냈다는 기록을 찾아줘.',True),
                     ('좌석 도색 아홉 줄 전체가 끝났다고 보고한 기록을 찾아줘.',False),
                     ('좌석도색 대상 아홉 줄 중 뒤쪽 네 줄을 마친 날은 언제야?',True),
                     ('좌석 도색 대상 앞쪽 두 줄을 마친 날은 언제야?',False)]:
            with self.subTest(q=q):
                self.assertEqual(answer(q,body)['decision']=='supported',ok)

    def test_request_dimension_and_subject_are_mandatory(self):
        body='은새 정원 꽃단지 관수를 화분 관수라 줄여 부른다. 화분 관수 대상 여섯 통 전체는 아직 끝나지 않았다. 사용한 물의 양은 따로 측정하지 않았다.'
        self.assertEqual(answer('화분 관수에 실제로 쓴 물은 모두 몇 리터였어?',body)['decision'],'insufficient_evidence')

    def test_permission_is_not_a_word_in_a_title(self):
        body='울림 자료실 배포 허가증 갱신의 약칭은 허가증 갱신이다. 정미라는 허가증 갱신 제안서를 접수했지만 시행 결재는 보류하여 아직 승인을 받지 못했다.'
        self.assertEqual(answer('허가증 갱신 제안서는 접수됐지만 시행 결재는 보류된 기록을 찾아줘.',body)['decision'],'supported')
        self.assertEqual(answer('허가증 갱신을 허용한 사실이 적힌 자료를 찾아줘.',body)['decision'],'insufficient_evidence')

    def test_parallel_roles_must_all_be_present(self):
        body='오래극장 무대 바닥 광택의 약칭은 무대 광택이다. 정미라가 보고서를 제출했고 한누리는 수령 서명을 했다.'
        q='무대광택 보고서를 낸 사람과 수령 서명한 사람은 누구야?'
        self.assertEqual(answer(q,body)['decision'],'supported')
        self.assertNotEqual(answer(q,body.replace('한누리는 수령 서명을 했다','한누리는 바닥을 점검했다'))['decision'],'supported')

    def test_assignment_and_background_cannot_exchange_causes(self):
        body='담소 회관 강의실 보수의 약칭은 강의실 보수다. 5월 4일 강의실 보수의 시행 승인을 철회했다. 통로가 좁아 휠체어 접근이 어렵기 때문이다. 별도 안건인 창고 수선은 예산 부족으로 불허했다.'
        q='창고 수선 기록을 보다가 강의실 보수 건이 보여서요. 강의실 보수의 시행 승인은 왜 철회됐나요?'
        result=answer(q,body)
        self.assertEqual(result['decision'],'supported')
        quotes=' '.join(x['quote'] for x in result['evidence'])
        self.assertIn('휠체어',quotes)
        self.assertNotIn('예산 부족',quotes)

    def test_explicit_primary_heading_and_unknown_requested_field(self):
        body='작업명은 안뜰 문패 채색이다. 안뜰 문패 채색을 6월 4일에 마쳤다고 보고했다.'
        self.assertEqual(answer('안뜰 문패 채색을 마친 날은 언제였나요?',body)['decision'],'supported')
        body='가람 공방 표지 재가공의 약칭은 표지 재가공이다. 점검 주기는 매주 수요일이다. 보관 온도는 8도이다.'
        q='표지 재가공의 점검 주기와 보관 온도는 무엇인가요?'
        self.assertEqual(answer(q,body)['decision'],'supported')
        self.assertNotEqual(answer(q,body.split(' 보관 온도')[0])['decision'],'supported')

    def test_unresolved_companion_and_unrelated_event_never_fill_answer(self):
        heading='은새 정원 꽃단지 관수를 화분 관수라 줄여 부른다. '
        q='화분 관수에서 사용한 물의 양과 기계 번호를 알려줘.'
        self.assertNotEqual(answer(q,heading+'실제로 쓴 물은 5리터였다.')['decision'],'supported')
        q='화분 관수 전체가 완료됐다고 보고한 자료를 찾아줘.'
        self.assertNotEqual(answer(q,heading+'화분 관수의 호스 점검 작업 전체를 마쳤다고 보고했다.')['decision'],'supported')

    def test_decision_request_does_not_change_on_unrelated_document(self):
        q='가람 공방 탁자 도장의 제안서는 접수됐지만 시행 결재는 보류된 기록을 찾아줘.'
        yes='가람 공방 탁자 도장의 약칭은 탁자 도장이다. 탁자 도장 제안서는 접수되었지만 시행 결재는 보류되어 아직 승인을 받지 못했다.'
        for body in (yes,'도시 기록의 약칭은 도시지다.','빈 문서.'):
            with self.subTest(body=body):
                c=answer(q,body)['query_constraints']
                self.assertEqual((c['question_mode'],c['state_kind'],c['state_requirement']),('filter','approved','not_approved'))
