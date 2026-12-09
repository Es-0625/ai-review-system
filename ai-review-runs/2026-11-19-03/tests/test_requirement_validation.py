"""Independent reference-bound scope and requirement validation cases."""
from copy import deepcopy
import unittest

try:
    from scope_validation import valid_scope, relation, audit_claim_scope, audit_requirement
except ImportError:
    valid_scope = relation = audit_claim_scope = audit_requirement = None


def scope(extent='whole', quantity=10, total=10, unit='개', part_label=None, expression='열 개 전체'):
    return dict(extent=extent,quantity=quantity,total=total,unit=unit,part_label=part_label,expression=expression)


class RequirementValidation(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(audit_requirement,'Scope/requirement evaluator missing')
        self.whole=scope()
        self.part=scope('part',4,None,'개','첫','첫 네 개')
        self.quote='장식물 열 개 전체는 미완료지만 첫 네 개는 완료했다'
        self.refs=[dict(evidence_id='R1',action='completion',state='not_done',claim_scope=self.whole),
                   dict(evidence_id='R2',action='completion',state='done',claim_scope=self.part)]

    def test_scope_schema_rejects_bool_count_and_unknown_extent(self):
        self.assertFalse(valid_scope(scope(quantity=True)))
        self.assertFalse(valid_scope(scope(extent='all')))
        self.assertFalse(valid_scope(scope(quantity=0)))
        self.assertTrue(valid_scope(self.part))

    def test_absent_explicit_scope_can_be_empty_but_no_counts_hidden(self):
        empty=scope('unspecified',None,None,None,None,'')
        self.assertTrue(valid_scope(empty))
        self.assertFalse(valid_scope(scope(expression='')))

    def test_bare_count_does_not_prove_scope_relation(self):
        bare=scope('unspecified',4,None,'개',None,'네 개')
        self.assertEqual(relation(bare,bare),'unknown')

    def test_explicit_unresolved_request_is_not_generic(self):
        unresolved=scope('unspecified',None,None,None,None,'첫 네 개 또는 다섯 개')
        absent=scope('unspecified',None,None,None,None,'')
        self.assertEqual(relation(self.part,unresolved),'unknown')
        self.assertEqual(relation(self.part,absent),'same')
        fit=audit_requirement('correct_target',self.part,[self.refs[1]],unresolved,'done','completion_filter',{'status':'supported'})
        self.assertEqual(fit['status'],'mismatched')

    def test_whole_request_without_count_accepts_explicit_whole_count(self):
        general=scope('whole',None,None,None,None,'전체')
        self.assertEqual(relation(self.whole,general),'same')
        self.assertEqual(relation(general,self.whole),'unknown')

    def test_same_scope_requires_known_named_part(self):
        self.assertEqual(relation(self.part,self.part),'same')
        other=scope('part',4,None,'개','뒤','뒤 네 개')
        self.assertEqual(relation(self.part,other),'disjoint')

    def test_unit_mismatch_not_same_fact(self):
        self.assertEqual(relation(self.whole,scope(unit='대')),'disjoint')

    def test_missing_part_identity_is_not_proven_same(self):
        self.assertEqual(relation(self.part,scope('part',4,None,'개',None,'네 개 부분')),'unknown')

    def test_requested_parent_total_needs_explicit_claim_total(self):
        requested=scope('part',4,10,'개','첫','열 개 중 첫 네 개')
        self.assertEqual(relation(self.part,requested),'unknown')
        fit=audit_requirement('correct_target',self.part,[self.refs[1]],requested,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['status'],'matched')

    def test_subset_does_not_establish_whole(self):
        self.assertEqual(relation(self.part,self.whole),'part_of')
        fit=audit_requirement('correct_target',self.part,[self.refs[1]],self.whole,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['status'],'matched')
        self.assertEqual(fit['expected_status'],'unknown')

    def test_whole_failure_does_not_disprove_named_part(self):
        fit=audit_requirement('correct_target',self.whole,[self.refs[0]],self.part,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['expected_status'],'unknown')

    def test_opposite_state_same_extent_is_contradicted(self):
        fit=audit_requirement('correct_target',self.whole,[self.refs[0]],self.whole,'done','completion_filter',{'status':'contradicted'})
        self.assertEqual(fit['status'],'matched')

    def test_same_negative_scope_supports_negative_requirement(self):
        fit=audit_requirement('correct_target',self.whole,[self.refs[0]],self.whole,'not_done','completion_filter',{'status':'supported'})
        self.assertEqual(fit['expected_status'],'supported')

    def test_wrong_subset_support_is_detected(self):
        fit=audit_requirement('correct_target',self.part,[self.refs[1]],self.whole,'done','completion_filter',{'status':'supported'})
        self.assertEqual(fit['status'],'mismatched')

    def test_reference_scope_separates_compound_sentence(self):
        result=audit_claim_scope('correct_target',self.part,self.refs,'completion',self.quote)
        self.assertEqual(result['status'],'matched')
        self.assertEqual(result['reference_ids'],['R2'])

    def test_wrong_scope_and_outside_expression_detected(self):
        bad=scope('part',5,None,'개','첫','첫 네 개')
        self.assertEqual(audit_claim_scope('correct_target',bad,self.refs,'completion',self.quote)['status'],'mismatched')
        bad=deepcopy(self.part);bad['expression']='없는 구간'
        self.assertEqual(audit_claim_scope('correct_target',bad,self.refs,'completion',self.quote)['status'],'invalid')

    def test_missing_reference_is_unavailable(self):
        self.assertEqual(audit_claim_scope('correct_target',self.part,[],'completion',self.quote)['status'],'unavailable')
        fit=audit_requirement('correct_target',self.part,[],self.whole,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['status'],'unavailable')

    def test_wrong_business_is_unavailable_not_successful_abstention(self):
        fit=audit_requirement('wrong_target',self.part,[self.refs[1]],self.whole,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['status'],'unavailable')

    def test_conflicting_same_scope_reference_not_selected(self):
        refs=[self.refs[1],dict(self.refs[1],evidence_id='R3',state='not_done')]
        fit=audit_requirement('correct_target',self.part,refs,self.part,'done','completion_filter',{'status':'supported'})
        self.assertEqual(fit['status'],'conflicting_reference')

    def test_inquiry_does_not_turn_into_filter(self):
        fit=audit_requirement('correct_target',self.part,[self.refs[1]],self.whole,None,'completion_inquiry',{'status':'unknown'})
        self.assertEqual(fit['expected_status'],'unknown')

    def test_missing_or_invalid_fit_is_not_success(self):
        args=('correct_target',self.part,[self.refs[1]],self.part,'done','completion_filter')
        self.assertEqual(audit_requirement(*args,None)['status'],'missing')
        self.assertEqual(audit_requirement(*args,{'status':'passed'})['status'],'invalid')

    def test_approval_does_not_inherit_completion_scope(self):
        ref=dict(evidence_id='A',action='approval',state='approved')
        fit=audit_requirement('correct_target',None,[ref],None,'approved','approval_filter',{'status':'supported'})
        self.assertEqual(fit['status'],'matched')

    def test_reference_unknown_remains_unknown(self):
        ref=dict(self.refs[1],state='uncertain')
        fit=audit_requirement('correct_target',self.part,[ref],self.part,'done','completion_filter',{'status':'unknown'})
        self.assertEqual(fit['status'],'matched')


if __name__=='__main__':unittest.main()


class IntegratedScopeValidation(unittest.TestCase):
    def fixture(self):
        from evidence_validation import audit_evidence
        query='장식물 열 개 전체가 완료된 기록을 찾아줘'
        text='장식물 열 개 전체는 미완료지만 첫 네 개는 완료했다'
        whole=scope();part=scope('part',4,None,'개','첫','첫 네 개')
        entries=[dict(evidence_id='R1',doc_id='D',business_id='B',action='completion',state='not_done',quote=text,claim_scope=whole),
                 dict(evidence_id='R2',doc_id='D',business_id='B',action='completion',state='done',quote=text,claim_scope=part)]
        obs=[dict(clause=text,state='done',observed_state='done',claim_scope=part,fit={'status':'unknown'}),
             dict(clause=text,state='not_done',observed_state='not_done',claim_scope=whole,fit={'status':'contradicted'})]
        task=dict(task_id='Q',query=query,actor='P',question_form='completion_filter',requested_state='done',accepted_document_ids=['D'])
        catalog=dict(businesses=[dict(business_id='B',owner='P',name='장식물',aliases=['장식물'])],entries=entries)
        focus=dict(business_id='B',requested_scope=whole)
        exp={'D':dict(query_constraints={'target_terms':['장식물'],'state_kind':'done','requested_scope':whole},
                      target_evidence={'available':True,'observations':obs},state={'evidence':deepcopy(obs)},
                      requirement_fit={'status':'contradicted','evidence':deepcopy(obs)})}
        return audit_evidence,task,exp,catalog,{'D':text},focus

    def test_same_quote_different_scopes_remain_separate(self):
        f,*args=self.fixture();result=f(*args)
        self.assertEqual(len(result['used_evidence']),2)
        self.assertEqual(result['polarity_counts']['matched'],2)
        self.assertEqual(result['scope_counts']['matched'],2)
        self.assertEqual(result['requirement_fit_counts']['matched'],2)

    def test_wrong_claim_alias_does_not_get_hidden(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['target_evidence']['observations'][0]['state']='not_done'
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['state_alias_counts']['mismatched'],1)

    def test_requested_scope_is_checked_independently(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['query_constraints']['requested_scope']=scope('part',4,None,'개','첫','열 개 전체')
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['requested_scope_status'],'mismatched')

    def test_wrong_condition_without_wrong_claim_is_detected(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['target_evidence']['observations'][0]['fit']={'status':'supported'}
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['polarity_counts']['matched'],2)
        self.assertGreater(result['requirement_fit_counts']['mismatched']+result['requirement_fit_counts']['invalid'],0)

    def test_wrong_document_requirement_summary_is_detected(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['requirement_fit']['status']='supported'
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['requirement_summary_counts']['mismatched'],1)

    def test_empty_observations_are_not_condition_verification_success(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['target_evidence']['observations']=[]
        exp['D']['state']['evidence']=[]
        exp['D']['requirement_fit']={'status':'unknown','evidence':[]}
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['requirement_summary_counts']['unavailable'],1)

    def test_invalid_source_scope_blocks_condition_success(self):
        f,task,exp,cat,docs,focus=self.fixture()
        for group in (exp['D']['target_evidence']['observations'],exp['D']['state']['evidence'],exp['D']['requirement_fit']['evidence']):
            for item in group:item['claim_scope']['expression']='원문에 없는 범위'
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['scope_counts']['invalid'],2)
        self.assertEqual(result['requirement_fit_counts']['matched'],0)
        self.assertEqual(result['requirement_summary_counts']['unavailable'],1)

    def test_unresolved_request_cannot_match_absent_scope(self):
        f,task,exp,cat,docs,focus=self.fixture()
        task['query']='장식물 네 개 또는 다섯 개를 완료한 기록'
        focus['requested_scope']=scope('unspecified',None,None,None,None,'네 개 또는 다섯 개')
        exp['D']['query_constraints']['requested_scope']=scope('unspecified',None,None,None,None,'')
        self.assertEqual(f(task,exp,cat,docs,focus)['requested_scope_status'],'mismatched')

    def test_invalid_ranking_scope_cannot_hide_behind_valid_observation(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['state']['evidence'][0]['claim_scope']['expression']='원문 밖 위조 범위'
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['scope_counts']['invalid'],1)
        self.assertEqual(result['requirement_summary_counts']['unavailable'],1)

    def test_invalid_fit_channel_scope_cannot_hide_behind_valid_observation(self):
        f,task,exp,cat,docs,focus=self.fixture()
        exp['D']['requirement_fit']['evidence'][0]['claim_scope']['expression']='원문 밖 위조 범위'
        result=f(task,exp,cat,docs,focus)
        self.assertEqual(result['scope_counts']['invalid'],1)
        self.assertEqual(result['requirement_summary_counts']['unavailable'],1)
