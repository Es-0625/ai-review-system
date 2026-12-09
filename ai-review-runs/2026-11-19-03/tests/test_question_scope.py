"""Behavior regressions for inquiry/constraint distinction and target binding."""
import json
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'service'))
from doc_service.search import explain

def doc(text,title='가상 업무 기록',tags=None):
    return {'text':text,'metadata':{'title':title,'category':'업무보고','tags':tags or []}}

class QuestionScopeTests(unittest.TestCase):
    def test_approval_inquiries_do_not_require_approval(self):
        for q in ('모란 카드 추가 요금도 승인됐어?', '모란 카드 요금이 확정된 건지 확인해 줘.',
                  '모란 카드 추가 요금을 확정 요금으로 봐도 돼?', '모란 카드 요금이 승인됐는지 알려줘.'):
            with self.subTest(q=q):
                e=explain(q,doc('모란 카드 추가 요금은 승인되지 않았다.'))
                self.assertEqual(e['query_constraints'].get('question_mode'),'inquiry')
                self.assertIsNone(e['query_constraints']['state'])
                self.assertNotEqual(e['state']['status'],'contradicted')

    def test_positive_filters_still_require_positive_state(self):
        for q in ('모란 카드 추가 요금이 승인된 문서 찾아줘.', '모란 카드 요금을 확정한 기록을 보여줘.'):
            with self.subTest(q=q):
                good=explain(q,doc('모란 카드 요금 확정\n모란 카드 추가 요금을 승인했다.'))
                bad=explain(q,doc('모란 카드 요금 검토\n모란 카드 추가 요금은 승인되지 않았다.'))
                self.assertEqual(good['query_constraints'].get('question_mode'),'filter')
                self.assertEqual(good['query_constraints']['state'],'approved')
                self.assertGreater(good['score'],bad['score'])

    def test_negative_filter_keeps_negative_direction(self):
        q='모란 카드 추가 요금이 승인되지 않은 기록 찾아줘.'
        no=explain(q,doc('모란 카드 추가 요금은 승인되지 않았다.'))
        yes=explain(q,doc('모란 카드 추가 요금을 승인했다.'))
        self.assertEqual(no['query_constraints'].get('question_mode'),'filter')
        self.assertGreater(no['score'],yes['score'])

    def test_question_inside_explicit_draft_retains_role(self):
        e=explain('모란 초안에서 승인 여부를 확인해줘.',doc('제안 초안\n모란 계획의 승인 여부는 결정되지 않았다.'))
        self.assertEqual(e['query_constraints']['state'],'draft')
        self.assertEqual(e['query_constraints'].get('question_mode'),'inquiry')
        self.assertIsNone(e['query_constraints'].get('state_requirement'))

    def test_completion_question_is_not_done_filter(self):
        e=explain('모란 리허설은 다 끝났어?',doc('모란 리허설은 세 명 중 두 명만 마쳤고 나머지 한 명은 아직 미완료다.'))
        self.assertEqual(e['query_constraints'].get('question_mode'),'inquiry')
        self.assertIsNone(e['query_constraints']['state'])
        self.assertNotEqual(e['state']['status'],'supported')

    def test_completion_filter_is_explicit(self):
        e=explain('모란 단말 검수를 완료한 기록을 찾아줘.',doc('모란 단말 검수를 완료했다.'))
        self.assertEqual(e['query_constraints'].get('question_mode'),'filter')
        self.assertEqual(e['query_constraints']['state'],'done')
        self.assertEqual(e['state']['status'],'supported')

    def test_other_equipment_completion_never_supports_terminal(self):
        e=explain('모란 단말 검수 완료 기록',doc('모란 펌프 정비 완료\n모란 펌프 교체와 시험을 완료했다.'))
        self.assertNotEqual(e['state']['status'],'supported')

    def test_completion_action_refers_to_main_predicate(self):
        q='교환한 단말까지 최종 검수를 끝낸 날짜와 시간이 언제야? 실제 검사 완료 기준으로.'
        good=explain(q,doc('단말 검사 완료\n교환한 단말의 최종 검수를 9월 26일 완료했다.'))
        wrong=explain(q,doc('펌프 교체 완료\n두 펌프 교체를 9월 26일 완료했다.'))
        self.assertEqual(good['state']['status'],'supported')
        self.assertNotEqual(wrong['state']['status'],'supported')
        self.assertGreater(good['score'],wrong['score'])

    def test_target_mentioned_elsewhere_does_not_borrow_completion(self):
        e=explain('모란 단말 교체 완료 문서',doc('모란 설비 일지\n모란 단말 교체는 검토 중이다. 모란 펌프 교체를 완료했다.'))
        self.assertNotEqual(e['state']['status'],'supported')

    def test_metadata_target_cannot_create_body_evidence(self):
        e=explain('모란 단말 교체 완료 문서',doc('펌프 교체를 완료했다.','모란 단말 교체 완료',['단말 완료']))
        self.assertNotEqual(e['state']['status'],'supported')

    def test_layout_linebreak_preserves_target_predicate_connection(self):
        q='모란 단말 검수 완료 기록'
        joined=explain(q,doc('모란 단말의 최종 검수를 완료했다.'))
        wrapped=explain(q,doc('모란 단말의 최종\n검수를 완료했다.'))
        self.assertEqual(joined['state']['status'],'supported')
        self.assertEqual(wrapped['state']['status'],joined['state']['status'])

    def test_partial_quantities_do_not_support_all_filter(self):
        e=explain('모란 단말 검수를 전부 완료한 기록',doc('모란 단말 12대 중 10대만 검수를 완료했다. 남은 2대는 미완료다.'))
        self.assertNotEqual(e['state']['status'],'supported')

    def test_approval_for_other_target_cannot_satisfy_filter(self):
        e=explain('모란 카드 요금이 승인된 문서',doc('모란 펌프 정비 비용을 승인했다. 모란 카드 요금은 검토 중이다.'))
        self.assertNotEqual(e['state']['status'],'supported')

    def test_same_document_negative_target_is_preserved(self):
        q='모란 카드 추가 요금이 승인된 기록'
        e=explain(q,doc('모란 기본 임대 요금은 승인했다. 모란 카드 추가 요금은 승인하지 않았다.'))
        self.assertEqual(e['state']['status'],'contradicted')

    def test_known_h040_development_regression(self):
        tasks=json.loads((ROOT/'regression-dev/bundle/tasks.json').read_text(encoding='utf8'))
        q=next(t['query'] for t in tasks if t['task_id']=='H040')
        docs={d['doc_id']:d for d in json.loads((ROOT/'regression-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
        metadata={m['doc_id']:m['recorded_ai_response'] for m in json.loads((ROOT/'regression-dev/bundle/assets/metadata.json').read_text(encoding='utf8'))}
        def e(i):return explain(q,{'text':docs[i]['expected_text'],'metadata':metadata[i]})
        self.assertIsNone(e('T003')['query_constraints']['state'])
        self.assertGreater(e('T003')['score'],e('T005')['score'])

    def test_known_h053_wrong_target_regression(self):
        tasks=json.loads((ROOT/'regression-dev/bundle/tasks.json').read_text(encoding='utf8'))
        q=next(t['query'] for t in tasks if t['task_id']=='H053')
        docs={d['doc_id']:d for d in json.loads((ROOT/'regression-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
        metadata={m['doc_id']:m['recorded_ai_response'] for m in json.loads((ROOT/'regression-dev/bundle/assets/metadata.json').read_text(encoding='utf8'))}
        def e(i):return explain(q,{'text':docs[i]['expected_text'],'metadata':metadata[i]})
        self.assertNotEqual(e('T017')['state']['status'],'supported')
        self.assertGreater(e('T013')['score'],e('T017')['score'])

if __name__=='__main__':unittest.main()
