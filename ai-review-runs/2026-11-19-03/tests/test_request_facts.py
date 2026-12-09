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

    def test_amount_belongs_to_requested_owner_and_dimension(self):
        q = '솔빛 정원 선반 정비의 받침 자재비 상한은 얼마인가요?'
        prefix = '담당자가 솔빛 정원 선반 정비의 받침 교체를 허가했다. '
        for body,ok in [('받침 자재비 상한은 9,000원으로 정했다.',True),
                        ('복사기 자재비 상한은 9,000원으로 정했다.',False),
                        ('받침 자재비 상한은 9,000원이라고 가정했다.',False)]:
            with self.subTest(body=body):
                self.assertEqual(answer(q,prefix+body)['decision']=='supported',ok)

    def test_attribute_bearer_and_role_both_match(self):
        q = '솔빛 정원 안내판 교체에서 안내판을 어떤 재료로 만들고 바탕을 무슨 색으로 정했나요?'
        prefix='솔빛 정원 안내판 교체를 허가했다. '
        for subject,ok in [('안내판',True),('안내판 옆의 상자',False),('상자',False)]:
            body=prefix+subject+'는 합판으로 만들고 노란색 바탕을 쓰기로 했다.'
            with self.subTest(subject=subject):
                self.assertEqual(answer(q,body)['decision']=='supported',ok)

    def test_two_dated_roles_must_belong_to_same_work_report(self):
        q='솔빛 정원 안내판 교체가 실제로 끝난 날짜·시각과 이서경이 그 보고를 접수한 날짜·시각을 함께 확인해 주세요.'
        pre='솔빛 정원 안내판 교체를 5월 3일 오전 10시에 끝냈다고 보고했다. '
        for receiver,object_name,ok in [('이서경','그 보고',True),('한유라','그 보고',False),('이서경','창고 철거 보고',False)]:
            with self.subTest(receiver=receiver,object_name=object_name):
                text=pre+receiver+'은 5월 4일 오전 9시에 '+object_name+'를 받았다.'
                self.assertEqual(answer(q,text)['decision']=='supported',ok)

    def test_source_plan_and_facts_are_independent(self):
        from doc_service.request_roles import parse_request
        from doc_service.source_facts import read_facts
        q='솔빛 정원 안내판 교체에서 안내판 열 개 전체의 교체가 끝났는지 확인해 주세요.'
        pos='솔빛 정원 안내판 교체에서 안내판 열 개 전체의 교체를 마쳤다.'
        other='서쪽 문을 수리했다.'
        before=read_facts(pos)
        first=answer(q,pos)['query_constraints']
        second=answer(q,other)['query_constraints']
        for k in ('state_kind','question_mode','state_requirement','requested_scope'):
            self.assertEqual(first[k],second[k],k)
        answer('솔빛 정원 안내판 교체로 받은 보고는 언제 왔나요?',pos)
        self.assertEqual(read_facts(pos),before)
        self.assertEqual(parse_request(q).roles,('completion',))

    def test_missing_companion_attribute_cannot_be_satisfied_by_another_answer(self):
        text='솔빛 정원 안내판 교체를 허가했다. 안내판은 합판으로 만들고 노란색 바탕을 쓰기로 했다.'
        for q in ('솔빛 정원 안내판 교체의 안내판 재료와 바탕색, 무게는 각각 무엇인가요?',
                  '솔빛 정원 안내판 교체에서 안내판은 어떤 재료로 만들고 바탕색과 제조사는 어떻게 정했나요?'):
            with self.subTest(q=q):
                self.assertNotEqual(answer(q,text)['decision'],'supported')

    def test_other_work_between_performance_and_receipt_breaks_link(self):
        q='솔빛 정원 안내판 교체가 실제로 끝난 날짜·시각과 이서경이 그 보고를 접수한 날짜·시각을 함께 확인해 주세요.'
        pre='솔빛 정원 안내판 교체를 5월 3일 오전 10시에 끝냈다고 보고했다. '
        rec='이서경은 5월 5일 오전 9시에 그 보고를 받았다.'
        self.assertEqual(answer(q,pre+rec)['decision'],'supported')
        self.assertNotEqual(answer(q,pre+'달빛 마당 차양 철거를 5월 4일 오후 2시에 마쳤다고 보고했다. '+rec)['decision'],'supported')
        self.assertNotEqual(answer(q,pre+'달빛 마당 차양 철거 보고서를 새로 제출했다. '+rec)['decision'],'supported')

    def test_unknown_nominal_work_name_keeps_its_material_bearer(self):
        q='해솔 도서관 표지 코팅에서 표지를 어떤 재료로 만들고 바탕을 무슨 색으로 정했나요?'
        source='해솔 도서관 표지 코팅을 승인했다. 표지는 합판으로 만들고 노란색 바탕을 쓰기로 했다.'
        self.assertEqual(answer(q,source)['decision'],'supported')
        self.assertNotEqual(answer(q,source.replace('표지는 합판','받침은 합판'))['decision'],'supported')

    def test_signature_is_of_requested_record(self):
        q='솔빛 정원 안내판 교체 서류에서 이서경이 보관을 확인하며 서명한 날짜와 보관 메모를 작성한 날짜는 언제인가요?'
        pre='보관 메모 작성: 5월 9일 / 정산 담당\n솔빛 정원 안내판 교체 서류를 묶었다. '
        sig='이서경은 5월 8일 이 묶음의 문서를 확인하고 서명했다.'
        self.assertEqual(answer(q,pre+sig)['decision'],'supported')
        self.assertNotEqual(answer(q,pre+'이서경은 5월 8일 창고 철거 보고서에 서명했다.')['decision'],'supported')

    def test_subordinate_date_does_not_answer_work_or_archival_date(self):
        q='솔빛 정원 안내판 교체를 실제로 조립한 날짜는 언제인가요?'
        text='솔빛 정원 안내판 교체를 위해 5월 3일 구매한 자재로 안내판을 조립해 마쳤다고 보고했다.'
        self.assertNotEqual(answer(q,text)['decision'],'supported')
        sign_q='솔빛 정원 안내판 교체 서류에서 이서경이 보관을 확인하며 서명한 날짜와 보관 메모를 작성한 날짜는 언제인가요?'
        header='보관 메모 작성: 5월 9일 / 이서경\n솔빛 정원 안내판 교체 서류를 묶었다. '
        self.assertNotEqual(answer(sign_q,header+'이서경은 5월 8일 도착한 문서를 확인하고 서명했다.')['decision'],'supported')

    def test_every_coordinated_field_is_an_obligation(self):
        work='솔빛 정원 안내판 교체를 5월 3일 끝냈다고 보고했다. 교체한 장소는 북쪽 벽이다.'
        fields=(
            ('실제 교체 장소와 담당자의 이름은 각각 무엇인가요?',work),
            ('실제 교체 장소와 허가한 사람은 각각 누구인가요?',work),
            ('실제로 끝난 날짜와 담당자의 이름을 함께 알려 주세요.',work),
            ('안내판 재료와 바탕색, 유통기한은 각각 무엇인가요?','솔빛 정원 안내판 교체를 허가했다. 안내판은 합판으로 만들고 노란색 바탕을 쓰기로 했다.'),
            ('실제 교체 장소와 발급 창구는 각각 어디인가요?',work))
        for (tail,body) in fields:
            with self.subTest(tail=tail):
                self.assertNotEqual(answer('솔빛 정원 안내판 교체에서 '+tail,body)['decision'],'supported')
        self.assertEqual(answer('솔빛 정원 안내판 교체에서 실제 교체 장소와 담당자의 이름은 각각 무엇인가요?',work+' 현장 작업 담당자는 안미소이다.')['decision'],'supported')

    def test_extended_counter_uses_existing_validation(self):
        from doc_service.request_roles import explicit_scope
        for t in ('8개 중 북문 줄 9개','1.5개 중 북문 줄 1개','1,000개 중 북문 줄 4개','0개 전체','1.5개 전체','1.5함 전체','8개 중 북문 줄 2장'):
            with self.subTest(t=t):
                scope=explicit_scope(t)
                self.assertEqual(scope['extent'],'unspecified')
                self.assertTrue(scope['expression'])
                self.assertTrue(all(scope[k] is None for k in ('quantity','total','unit','part_label')))
        q='솔빛 정원 안내판 교체에서 안내판 1.5개 전체의 교체가 끝났는지 확인해 주세요.'
        self.assertNotEqual(answer(q,'솔빛 정원 안내판 교체에서 안내판 다섯 개 전체의 교체를 마쳤다.')['decision'],'supported')

    def test_new_same_operation_does_not_transfer_the_work_owner(self):
        for venue,ok in [('달빛 마당',False),('솔빛 정원',True)]:
            for tail,q in [('에서 안내판 열 개 전체의 교체를 마쳤다.','에서 안내판 열 개 전체의 교체가 끝났는지 확인해 주세요.'),
                           ('를 허가했다.','를 허락했는지 확인해 주세요.')]:
                with self.subTest(venue=venue,tail=tail):
                    text='솔빛 정원 안내판 교체를 논의했다. 담당자는 '+venue+' 안내판 교체'+tail
                    self.assertEqual(answer('솔빛 정원 안내판 교체'+q,text)['decision']=='supported',ok)

    def test_command_and_question_share_coordinated_members(self):
        place='바람 온실 창틀 수리에서 수리를 마쳤다. 실제 작업 장소는 서쪽 벽이다.'
        person=' 현장 작업 담당자는 정해리이다.'
        for ending in ('이름을 알려 주세요.','이름은 무엇인가요?'):
            q='바람 온실 창틀 수리에서 실제 수행 장소와 담당자의 '+ending
            with self.subTest(ending=ending):
                self.assertNotEqual(answer(q,place)['decision'],'supported')
                positive=answer(q,place+person)
                self.assertEqual(positive['decision'],'supported')
                self.assertEqual({x.get('requested_role') for x in positive['evidence']},{'work_place','responsible_person'})
        q='바람 온실 창틀 수리에서 실제 수행 장소와 담당 부서의 연락처를 알려 주세요.'
        self.assertNotEqual(answer(q,place)['decision'],'supported')
        q='바람 온실 창틀 수리에서 창틀 재료 및 바탕색은 각각 무엇인가요?'
        colored='바람 온실 창틀 수리를 허가했다. 창틀은 노란색 바탕을 쓰기로 했다.'
        self.assertNotEqual(answer(q,colored)['decision'],'supported')
        both=answer(q,colored.replace('노란색','합판으로 만들고 노란색'))
        self.assertEqual({x.get('requested_role') for x in both['evidence']},{'material','background_color'})

    def test_assertion_and_completion_argument_share_one_predicate(self):
        q='바람 온실 창틀 수리가 끝났는지 확인해 주세요.'
        for suffix,positive in [
            ('를 마쳤다고 보고했다.',True),
            ('를 마쳤다고 보고하지 않았다.',False),
            ('를 마쳤다는 말은 사실이 아니다.',False),
            ('의 논의를 마쳤다.',False),
            ('의 점검을 끝냈다.',False),
            ('를 논의했지만 새벽 마당 창틀 수리를 마쳤다.',False),
            ('를 논의했고 바람 온실 창틀 수리를 마쳤다.',True)]:
            with self.subTest(suffix=suffix):
                self.assertEqual(answer(q,'바람 온실 창틀 수리'+suffix)['decision']=='supported',positive)







    def test_completed_suboperation_keeps_its_own_operation(self):
        project='바람 온실 창틀 수리'
        for action in ('부착','세척'):
            with self.subTest(action=action):
                body=project+'의 보호판 '+action+'을 마쳤다.'
                parent=answer(project+'가 끝났는지 확인해 주세요.',body)
                child=answer(project+'의 보호판 '+action+'이 끝났는지 확인해 주세요.',body)
                self.assertNotEqual(parent['decision'],'supported')
                self.assertEqual(child['decision'],'supported')
                self.assertEqual(child['evidence'][0]['operation'],action)
        original=project+'를 마쳤다.'
        self.assertEqual(answer(project+'가 끝났는지 확인해 주세요.',original)['decision'],'supported')

    def test_generic_work_noun_preserves_the_governed_operation(self):
        project='푸른 공원 의자 수리'
        parent=project+'가 끝났는지 확인해 주세요.'
        child=project+'의 등판 세척이 끝났는지 확인해 주세요.'
        parent_day=project+'가 실제로 끝난 날짜는 언제인가요?'
        child_day=project+'의 등판 세척이 실제로 끝난 날짜는 언제인가요?'
        for noun in ('작업','업무'):
            for predicate,expected in [('마쳤다','done'),('마치지 못했다','not_done')]:
                text=project+'의 등판 세척 '+noun+('을' if noun=='작업' else '를')+' 5월 3일 '+predicate+'.'
                with self.subTest(noun=noun,predicate=predicate):
                    self.assertNotEqual(answer(parent,text)['decision'],'supported')
                    right=answer(child,text)
                    self.assertEqual((right['decision'],right['evidence'][0]['state']),('supported',expected))
                    if expected=='done':
                        self.assertNotEqual(answer(parent_day,text)['decision'],'supported')
                        self.assertEqual(answer(child_day,text)['decision'],'supported')
        text=project+'의 등판 코팅 작업을 5월 3일 마쳤다.'
        for query in (parent,parent_day):
            with self.subTest(unknown=True,query=query):
                self.assertNotEqual(answer(query,text)['decision'],'supported')
        self.assertEqual(answer(parent,project+' 작업을 마쳤다.')['decision'],'supported')
