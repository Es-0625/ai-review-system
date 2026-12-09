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

    def test_foreign_operation_and_another_report_do_not_fill_same_work(self):
        heading='대상 업무는 밤뜰 강의실 보수이며 약칭은 강의실 보수다. '
        for source in ('창고 수선 작업을 허용했다.','창고 수선을 승인했다.'):
            with self.subTest(source=source):
                self.assertNotEqual(answer('강의실 보수 시행 승인을 받은 자료를 찾아줘.',heading+source)['decision'],'supported')
        q='강의실 보수를 마친 날과 보고서를 받은 날짜는 각각 언제인가요?'
        performed='강의실 보수 전체를 6월 1일에 마쳤다고 보고했다. '
        other='창고 수선 보고서는 6월 3일에 받았다.'
        self.assertNotEqual(answer(q,heading+performed+other)['decision'],'supported')

    def test_date_of_other_action_is_not_performance_date(self):
        q='문패 채색을 마친 날이 기록된 자료를 보여줘.'
        body='공회당 표찰 새칠의 약칭은 문패 채색이다. 6월 2일에 구입한 붓으로 문패 채색을 마쳤다.'
        self.assertNotEqual(answer(q,body)['decision'],'supported')

    def test_source_value_must_remain_asserted(self):
        q='은새 온실 가지치기에서는 입회자가 누구였어?'
        source='가람 유리정원 나무 정리의 약칭은 은새 온실 가지치기다. 입회자는 정서빈이 아니었다.'
        self.assertNotEqual(answer(q,source)['decision'],'supported')

    def test_uncounted_work_name_is_not_a_partial_quantity_label(self):
        from doc_service.document_request import extent
        scope=extent('자료실 영수증 정리에서 영수증 세 장의 정리를 오늘 끝냈다.')
        self.assertEqual((scope['extent'],scope['quantity'],scope['total'],scope['part_label']),('unspecified',3,None,None))

    def test_attribute_of_new_form_section_has_its_own_bearer(self):
        head='작업명은 별빛 공방 양식 교열이다. '
        q='별빛 공방 양식 교열 수정안은 저녁 칸을 구분하려고 어떤 테두리를 넣었나요?'
        self.assertNotEqual(answer(q,head+'아침 칸에 점선 테두리를 넣었다.')['decision'],'supported')
        good=answer(q,head+'저녁 칸에 점선 테두리를 넣었다.')
        self.assertEqual(good['evidence'][0]['value'],'점선 테두리')

    def test_work_referent_can_change_without_a_second_alias_declaration(self):
        header='물안개 극장 객석 도장의 약칭은 좌석 도장이다. '
        q='좌석 도장 전체를 마친 날은 언제야?'
        for title,ok in [('문틀 연마',False),('좌석 도장',True)]:
            with self.subTest(title=title):
                body=header+title+' 전체를 3월 5일에 마쳤다고 보고했다.'
                self.assertEqual(answer(q,body)['decision']=='supported',ok)
                for evidence in (title+'의 입회자는 윤가람이다.',title+'에서 입회자는 윤가람이다.',
                                 title+' 현장 입회자는 윤가람이다.',title+' 전체를 마쳤다. 입회자는 윤가람이다.'):
                    self.assertEqual(answer('좌석 도장에서 입회자는 누구야?',header+evidence)['decision']=='supported',ok)

    def test_uninterpreted_coordinate_is_still_required(self):
        header='물안개 극장 객석 도장의 약칭은 좌석 도장이다. 정소리가 보고서를 제출했다.'
        for requested in ('보고서를 낸 사람과 새 장비의 식별 번호','새 장비의 식별 번호 및 보고서를 낸 사람'):
            with self.subTest(requested=requested):
                self.assertNotEqual(answer('좌석 도장 '+requested+'를 알려주세요.',header)['decision'],'supported')

    def test_attribute_requires_every_locating_event_condition(self):
        header='물안개 극장 객석 도장의 약칭은 좌석 도장이다. '
        for condition,fact,ok in [
                ('승인된','좌석 도장을 승인했다.',True),('승인된','좌석 도장은 아직 승인을 받지 못했다.',False),
                ('대상 여덟 줄 전체를 마친','좌석 도장 대상 여덟 줄 전체를 마쳤다.',True),
                ('대상 여덟 줄 전체를 마친','좌석 도장 대상 여덟 줄 중 두 줄만 마쳤다.',False)]:
            with self.subTest(condition=condition,fact=fact):
                r=answer('좌석 도장 '+condition+' 기록에서 입회자는 누구였어?',header+fact+' 입회자는 윤가람이다.')
                self.assertEqual(r['decision']=='supported',ok)
                if ok:self.assertIn(fact,str(r['evidence']))

    def test_item_amount_requires_its_own_positive_assertion(self):
        q='좌석 도장의 사포와 붓 비용은 각각 얼마야?'
        header='물안개 극장 객석 도장의 약칭은 좌석 도장이다. '
        for first,ok in [('사포 비용은 4,500원이다.',True),('사포 비용은 4,500원이 아니었다.',False),
                ('사포 비용은 4,500원이라는 말을 들었지만 확인되지 않았다.',False),
                ('천 비용은 미정이었고 사포 비용은 4,500원이다.',True)]:
            with self.subTest(first=first):
                self.assertEqual(answer(q,header+first+' 붓 비용은 2,000원이다.')['decision']=='supported',ok)

    def test_explicit_price_possessor_matches_for_each_item(self):
        header='한결 기술원 도장 자판 재배열의 약칭은 자판 재배열이다. '
        q='자판 재배열의 케이블과 걸쇠 비용은 각각 얼마야?'
        for separator in ('. ', '이고 '):
            for other,ok in [('자판 재배열',True),('다른 보관실 선반 보수',False),('새별 기술원 도장 자판 재배열',False)]:
                with self.subTest(separator=separator,other=other):
                    first='5,300원이다' if separator=='. ' else '5,300원'
                    source=other+'의 케이블 비용은 '+first+separator+'자판 재배열의 걸쇠 비용은 1,500원이다.'
                    self.assertEqual(answer(q,header+source)['decision']=='supported',ok)
        source='한결 기술원 도장 자판 재배열에서 케이블 비용은 5,300원이다. 걸쇠 비용은 1,500원이다.'
        self.assertEqual(answer(q,header+source)['decision'],'supported')

    def test_full_qualified_names_and_declared_aliases_are_not_interchangeable_across_work(self):
        full='달오름 생활관 무대 문양 연삭'
        other='샛별 생활관 무대 문양 연삭'
        short='문양 연삭'
        q=full+' 전체를 마친 날은 언제야?'
        for heading in (full+'의 약칭은 '+short+'이다. ',full+'을 '+short+'이라 줄여 부른다. '):
            for source,ok in [(full,True),(short,True),('문양연삭',True),(other,False)]:
                with self.subTest(heading=heading,source=source):
                    result=answer(q,heading+source+' 전체를 6월 3일에 마쳤다고 보고했다.')
                    self.assertEqual(result['decision']=='supported',ok)
            body=heading+full+' 전체를 6월 3일에 마쳤다고 보고했다.'
            self.assertNotEqual(answer(other+' 전체를 마친 날은 언제야?',body)['decision'],'supported')

    def test_explicit_organization_applies_to_approval_and_scoped_performance(self):
        full='새뜰 연수원 목재 문양 연삭'
        foreign='푸른 연수원 목재 문양 연삭'
        header=full+'의 약칭은 문양 연삭이다. '
        for subject,ok in [(full,True),(foreign,False)]:
            for q,end in [('문양 연삭을 승인한 자료를 찾아줘.','을 승인했다.'),
                          ('문양 연삭 전체를 마친 날은 언제야?','의 양식 전체를 6월 1일에 연삭 완료했다고 보고했다.')]:
                with self.subTest(subject=subject,q=q):
                    self.assertEqual(answer(q,header+'실무자는 '+subject+end)['decision']=='supported',ok)

    def test_genitive_qualifier_matches_the_named_organization(self):
        full='고운 하천 연구소 표본 유리 연삭'
        short='유리 연삭'
        heading=full+'의 약칭은 '+short+'이다. '
        body=heading+short+'에서 입회자는 윤가람이다.'
        for organization,ok in [('고운 하천 연구소',True),('다른 하천 연구소',False),('고운 하천 연구',False)]:
            for subject in (short,'표본 '+short):
                with self.subTest(organization=organization,subject=subject):
                    query=organization+'의 '+subject+'에서 입회자는 누구였어?'
                    self.assertEqual(answer(query,body)['decision']=='supported',ok)
            event=heading+organization+'의 '+short+' 전체를 3월 5일에 마쳤다고 보고했다.'
            self.assertEqual(answer(short+' 전체를 마친 날은 언제야?',event)['decision']=='supported',ok)

    def test_same_observation_contradiction_preserves_both_sources_for_either_filter(self):
        head='달숲 수련원 문틀의 광택 작업을 문틀 광택이라 줄여 부른다. '
        name='문틀 광택 대상 여덟 줄 전체'
        done=name+'를 7월 2일 오후 2시 현재 마쳤다.'
        open_work=name+'는 7월 2일 오후 2시 현재 아직 끝나지 않았다.'
        for statements in [(done,open_work),(open_work,done)]:
            body=head+' '.join(statements)
            for filter_text in ('를 마친','가 아직 끝나지 않은'):
                with self.subTest(order=statements,filter_text=filter_text):
                    result=answer(name+filter_text+' 기록을 찾아줘.',body)
                    self.assertEqual(result['decision'],'ambiguous')
                    self.assertEqual(result['evidence'],[])
                    self.assertEqual({e['state'] for e in result['conflicts']},{'done','not_done'})
                    self.assertEqual({body[e['start']:e['end']] for e in result['conflicts']},set(statements))

    def test_opposite_claim_with_other_time_scope_or_owner_cannot_dispute_completion(self):
        head='달숲 수련원 나무 문틀 광택의 약칭은 문틀 광택이다. '
        name='문틀 광택 대상 여덟 줄'
        done=name+' 전체를 7월 2일 오후 2시 현재 마쳤다.'
        for earlier in [name+' 전체는 7월 1일 오후 2시 현재 아직 끝나지 않았다.',
                        name+' 전체는 7월 2일 오전 9시 현재 아직 끝나지 않았다.',
                        name+' 전체는 2025년 7월 2일 오후 2시 현재 아직 끝나지 않았다.',
                        '다른 수련원 나무 문틀 광택 대상 여덟 줄 전체는 7월 2일 오후 2시 현재 아직 끝나지 않았다.',
                        '지붕 도장 대상 여덟 줄 전체는 7월 2일 오후 2시 현재 아직 끝나지 않았다.']:
            with self.subTest(earlier=earlier):
                positive=done.replace('7월','2026년 7월') if '2025년' in earlier else done
                result=answer(name+' 전체를 마친 기록을 찾아줘.',head+earlier+' '+positive)
                self.assertEqual(result['decision'],'supported')
                self.assertFalse(result['conflicts'])
                self.assertEqual(result['evidence'][0]['quote'],positive)
        part=name+' 중 뒤쪽 두 줄을 7월 2일 오후 2시 현재 마쳤다.'
        whole=name+' 전체는 7월 2일 오후 2시 현재 아직 끝나지 않았다.'
        result=answer(name+' 중 뒤쪽 두 줄을 마친 기록을 찾아줘.',head+part+' '+whole)
        self.assertEqual(result['decision'],'supported')
        self.assertFalse(result['conflicts'])
