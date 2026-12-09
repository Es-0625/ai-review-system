import copy
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'service'))
from doc_service import search
from doc_service.dispatcher import Service


def document(text, title='', tags=None):
    return {'text': text, 'metadata': {'title': title or text.splitlines()[0], 'category': '업무보고', 'tags': tags or []}}


@contextmanager
def service_case(mode):
    with tempfile.TemporaryDirectory() as temp:
        svc=Service(ROOT/'guard/bundle/assets',Path(temp)/'state',search_mode=mode)
        try:yield svc
        finally:svc.close()


class IntentTests(unittest.TestCase):
    def explain(self, query, doc):
        self.assertTrue(hasattr(search, 'explain'), 'Improved search explanation is not implemented')
        return search.explain(query, doc)

    def better(self, query, good, bad):
        self.assertGreater(self.explain(query, good)['score'], self.explain(query, bad)['score'])

    def test_duplicate_terms_in_query_and_fields_do_not_add_score(self):
        first = document('모란 운송 일정 초안', tags=['모란 일정'])
        repeated = copy.deepcopy(first)
        repeated['metadata']['title'] = '모란 운송 일정 초안 '*30
        repeated['metadata']['tags'] = ['모란 일정 '*50]
        self.assertEqual(self.explain('모란 일정', first)['score'], self.explain('모란 일정 일정', repeated)['score'])

    def test_draft_beats_latest_approval_when_draft_requested(self):
        self.better('모란 초기 제안 초안을 찾아줘', document('제안 초안\n모란 초기 제안을 2월 3일 작성했다. 승인되지 않았다.'),
                    document('최종 확정\n모란 계획을 3월 8일 승인했다. 초기 제안은 사용하지 않는다.', tags=['초안 초기 제안 '*10]))

    def test_approval_question_is_not_approval_requirement(self):
        info = self.explain('모란 초기 제안의 확정 여부가 나온 초안', document('제안 초안\n모란 제안은 확정되지 않았다.'))
        self.assertEqual(info['query_constraints']['state'], 'draft')
        self.assertEqual(info['state']['status'], 'supported')

    def test_approval_future_plan_is_not_completed(self):
        self.better('모란 배포 완료 기록', document('배포 완료\n모란 화면 배포를 3월 8일 완료했다.'),
                    document('배포 승인\n모란 화면 배포는 승인되었다. 배포 완료 예정일은 3월 9일이다.'))

    def test_negated_completion_does_not_count_as_done(self):
        info = self.explain('모란 배포 완료 기록', document('모란 배포 점검\n배포를 완료하지 않았다.'))
        self.assertEqual(info['state']['status'], 'contradicted')

    def test_partial_completion_does_not_satisfy_all(self):
        self.better('모란 교육을 모두 완료한 기록', document('교육 완료\n모란 기본 과정과 보안 과정을 모두 완료했다.'),
                    document('모란 교육 점검\n기본 과정은 마쳤지만 보안 과정은 미이수다. 전체 교육을 완료 처리할 수 없다.'))

    def test_other_action_completion_is_not_deployment_completion(self):
        info = self.explain('모란 배포 완료 기록', document('모란 비용 정산\n서버 대금 지급을 완료했다. 배포는 아직 진행하지 않았다.'))
        self.assertNotEqual(info['state']['status'], 'supported')

    def test_requested_unfinished_state_prefers_unfinished(self):
        self.better('모란 조치가 승인됐지만 아직 적용하지 않은 계획',
                    document('조치 승인\n모란 조치는 승인되었다. 아직 적용하지 않았다.'),
                    document('조치 완료\n모란 조치를 적용하고 완료했다.'))

    def test_metadata_cannot_invent_body_completion_evidence(self):
        info = self.explain('모란 배포 완료', document('모란 배포 계획\n배포를 완료하지 않았다.', '모란 배포 완료', ['완료 '*50]))
        self.assertEqual(info['state']['status'], 'contradicted')

    def test_date_requested_matches_event_not_maximum_document_date(self):
        self.better('모란 3월 8일 배포 완료', document('배포 완료\n모란 배포를 3월 8일 완료했다.'),
                    document('배포 완료\n모란 배포를 3월 9일 완료했다.'))

    def test_period_binding_distinguishes_usage_month_from_payment_month(self):
        self.better('모란 10월 이용료 지급 정산', document('모란 정산\n10월 이용료를 11월 5일 지급했다.'),
                    document('모란 정산\n9월 이용료를 10월 5일 지급했다.'))

    def test_negated_period_reference_is_not_support(self):
        info = self.explain('모란 12월 이용료 정산', document('모란 이전 기간 정산\n10월 이용료를 11월 5일 지급했다. 12월 이용료를 지급한 것은 아니다.'))
        self.assertEqual(info['time']['status'], 'contradicted')

    def test_unknown_state_is_explicit_and_not_relabelled(self):
        info = self.explain('모란 배포 완료', document('모란 메모\n담당자는 연락처를 남겼다.'))
        self.assertEqual(info['state']['status'], 'unknown')
        self.assertFalse(info['state']['evidence'])

    def test_no_implicit_latest_preference_for_ambiguous_query(self):
        one = document('모란 일정\n3월 1일 내용을 기록했다.')
        two = document('모란 일정\n4월 1일 내용을 기록했다.')
        self.assertEqual(self.explain('모란 일정', one)['score'], self.explain('모란 일정', two)['score'])

    def test_zero_lexical_match_cannot_be_created_by_state_bonus(self):
        self.assertEqual(self.explain('은하 완료', document('종료 기록\n마쳤다.'))['score'], 0)

    def test_record_ids_are_not_search_features(self):
        one = document('모란 일정 초안')
        two = dict(one, doc_id='some-gold-id', family_id='irrelevant', accepted_document_ids=['oracle'])
        self.assertEqual(self.explain('모란 일정', one), self.explain('모란 일정', two))

    def test_future_or_contradicted_approval_and_payment_are_not_supported(self):
        for query,text in [('모란 최종 승인 문서','모란 최종 승인 예정\n승인은 다음 주에 진행할 계획이다.'),
                           ('모란 최종 승인 문서','모란 최종 승인\n승인하지 않았다. 아직 검토 중이다.'),
                           ('모란 실제 지급 정산','모란 정산 계획\n대금을 다음 달에 지급할 예정이다.'),
                           ('모란 실제 지급 정산','모란 업무 기록\n실제 지급 예정일은 12월 5일이다.')]:
            with self.subTest(text=text):self.assertNotEqual(self.explain(query,document(text))['state']['status'],'supported')

    def test_completion_question_does_not_require_incompletion(self):
        for text in ('모란 배포 기록\n배포를 완료했다.','모란 배포 기록\n배포를 완료하지 않았다.'):
            self.assertIsNone(self.explain('모란 배포 완료 여부 기록',document(text))['query_constraints']['state'])

    def test_explicit_partial_and_nonnegative_adverb(self):
        self.assertEqual(self.explain('모란 교육을 모두 완료한 기록',document('모란 교육 기록\n전체 교육의 일부 과정만 완료했다.'))['state']['status'],'contradicted')
        self.assertEqual(self.explain('모란 배포 완료 기록',document('모란 배포 기록\n배포를 문제없이 완료했다.'))['state']['status'],'supported')

    def test_coordinated_other_action_does_not_create_support(self):
        self.assertNotEqual(self.explain('모란 배포 완료 기록',document('모란 업무 기록\n배포를 준비하고 대금 지급을 완료했다.'))['state']['status'],'supported')

    def test_other_event_or_future_date_is_not_completed_event_date(self):
        for text in ('모란 배포 완료\n배포를 3월 9일 완료했다. 회의는 3월 8일 열었다.',
                     '모란 배포 완료\n배포를 3월 9일 완료했다. 3월 8일은 배포 완료 예정일이었다.'):
            self.assertEqual(self.explain('모란 3월 8일 배포 완료',document(text))['time']['status'],'contradicted')

    def test_explicit_year_mismatch_is_not_matching_time(self):
        self.assertEqual(self.explain('모란 2025년 3월 8일 배포 완료',document('모란 배포 완료\n배포를 2026년 3월 8일 완료했다.'))['time']['status'],'contradicted')

    def test_completion_substring_in_name_is_not_evidence(self):
        self.assertNotEqual(self.explain('모란 배포 완료 기록',document('모란 배포 기록\n박완료 담당자가 참석했다.'))['state']['status'],'supported')

    def test_unrelated_negation_does_not_negate_duration(self):
        self.assertEqual(self.explain('모란 반년 제안 초안',document('모란 제안 초안\n6개월을 제안했으며 자동 연장은 포함하지 않았다.'))['time']['status'],'supported')

    def test_repeated_body_heading_does_not_push_evidence_out_of_window(self):
        first=document('모란 일정\n모란 초기 제안을 작성했다.')
        repeated=document('모란 일정\n모란 일정\n모란 일정\n모란 일정\n모란 초기 제안을 작성했다.')
        self.assertEqual(self.explain('모란 초기 제안 초안',first)['score'],self.explain('모란 초기 제안 초안',repeated)['score'])

    def test_approval_person_mention_does_not_override_explicit_negation(self):
        self.assertNotEqual(self.explain('모란 최종 승인 문서',document('모란 최종 승인\n승인 담당자는 김담당이다. 승인하지 않았다.'))['state']['status'],'supported')

    def test_mixed_approval_targets_do_not_become_global_approval(self):
        self.assertEqual(self.explain('모란 최종 승인 문서',document('모란 최종 승인\n설계안은 승인했다. 배포안은 승인하지 않았다.'))['state']['status'],'unknown')

    def test_completion_rate_and_goal_are_not_completed_facts(self):
        for text in ('모란 교육 기록\n전체 교육 완료율은 40%이다.','모란 교육 기록\n전체 교육 완료 목표를 기록했다.'):
            self.assertNotEqual(self.explain('모란 교육을 모두 완료한 기록',document(text))['state']['status'],'supported')

    def test_year_and_day_cannot_be_combined_across_events(self):
        self.assertEqual(self.explain('모란 2025년 3월 8일 배포 완료',document('모란 배포 완료\n배포를 2025년 3월 9일 완료했다. 배포를 2026년 3월 8일 완료했다.'))['time']['status'],'contradicted')


class ServiceTests(unittest.TestCase):
    def test_cli_improved_option_reaches_real_dispatcher(self):
        with tempfile.TemporaryDirectory() as temp:
            requests=[{'request_id':str(i),'token':'synthetic-P01-token','op':op,'args':args} for i,(op,args) in enumerate([
                ('ingest',{'path':'assets/pdf/R031.pdf','client_document_id':'R031'}),
                ('process',{'doc_id':'R031','expected_version':1}),('search',{'query':'해오름 최종 승인'})])]
            command=[sys.executable,'-B','-X','utf8','-m','doc_service','--assets',str(ROOT/'guard/bundle/assets'),
                     '--state-dir',str(Path(temp)/'state'),'--search-mode','improved']
            result=subprocess.run(command,cwd=ROOT/'service',input=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in requests).encode(),
                                  capture_output=True,timeout=30,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            self.assertEqual(result.returncode,0,result.stderr)
            responses=[json.loads(line) for line in result.stdout.decode().splitlines()]
            self.assertTrue(all(r['ok'] for r in responses))
            self.assertEqual(responses[-1]['data']['results'][0]['doc_id'],'R031')
            rejected=subprocess.run(command[:-1]+['metadata'],cwd=ROOT/'service',input=b'',capture_output=True,timeout=30,
                                    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
            self.assertEqual(rejected.returncode,2)
    def test_backup_restore_works_in_each_search_mode(self):
        self.assertIn('search_mode',Service.__init__.__code__.co_varnames)
        for mode in ('body','metadata','improved'):
            with self.subTest(mode=mode),service_case(mode) as svc:
                def call(rid,op,args):return svc.dispatch({'request_id':rid,'token':'synthetic-P01-token','op':op,'args':args})
                self.assertTrue(call('i','ingest',{'path':'assets/pdf/R031.pdf','client_document_id':'R031'})['ok'])
                self.assertTrue(call('p','process',{'doc_id':'R031','expected_version':1})['ok'])
                self.assertTrue(call('b','backup',{'snapshot_name':'copy'})['ok'])
                restored=call('r','restore',{'snapshot_name':'copy'})
                self.assertTrue(restored['ok'],restored)
                self.assertEqual(call('q','search',{'query':'해오름'})['data']['results'][0]['version'],2)
                svc.close()
    def test_real_dispatcher_modes_owner_version_edit_and_quota(self):
        self.assertIn('search_mode', Service.__init__.__code__.co_varnames, 'Mode selection missing')
        for mode in ('body', 'metadata', 'improved'):
            with self.subTest(mode=mode), service_case(mode) as svc:
                def call(rid, op, args, owner='P01'):
                    return svc.dispatch({'request_id':rid,'token':f'synthetic-{owner}-token','op':op,'args':args})
                self.assertTrue(call('i','ingest',{'path':'assets/pdf/R031.pdf','client_document_id':'R031'})['ok'])
                self.assertTrue(call('p','process',{'doc_id':'R031','expected_version':1})['ok'])
                self.assertEqual(call('foreign','search',{'query':'해오름'},'P02')['data']['results'], [])
                first=call('q','search',{'query':'해오름'})
                self.assertEqual(first['data']['results'][0]['doc_id'],'R031')
                self.assertEqual(call('retry','search',{'query':'해오름'})['data']['results'],first['data']['results'])
                self.assertTrue(call('edit','edit',{'doc_id':'R031','expected_version':1,'tags':['새로운검색단서']})['ok'])
                found=call('new','search',{'query':'새로운검색단서'})['data']['results']
                self.assertEqual(bool(found),mode!='body')
                if found:self.assertEqual(found[0]['version'],2)
                self.assertTrue(call('del','delete',{'doc_id':'R031','expected_version':2})['ok'])
                self.assertEqual(call('after','search',{'query':'해오름'})['data']['results'],[])
                svc.quotas['monthly_queries']=svc.repo.usage('P01')['monthly_queries']
                self.assertEqual(call('quota','search',{'query':'해오름'})['error']['code'],'QUOTA_EXCEEDED')
                svc.close()

    def test_mode_is_pinned_to_state_and_invalid_mode_rejected(self):
        self.assertIn('search_mode',Service.__init__.__code__.co_varnames,'Mode selection missing')
        with tempfile.TemporaryDirectory() as temp:
            state=Path(temp)/'state'
            svc=Service(ROOT/'guard/bundle/assets',state,search_mode='improved');svc.close()
            with self.assertRaises(ValueError):Service(ROOT/'guard/bundle/assets',state,search_mode='metadata')
            with self.assertRaises(ValueError):Service(ROOT/'guard/bundle/assets',Path(temp)/'bad',search_mode='oracle')


if __name__=='__main__':unittest.main()
