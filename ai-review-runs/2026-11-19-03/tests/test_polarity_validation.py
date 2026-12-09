from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from evidence_validation import audit_evidence,summarize_evidence,validate_annotations

class PolarityAuditTests(unittest.TestCase):
    def setUp(self):
        self.quote='보람 안내판 교체는 승인을 받았으나 아직 설치 전으로 전체 미완료다'
        self.task={'task_id':'Q','actor':'P01','question_form':'approval_inquiry','requested_state':None,'accepted_document_ids':['D']}
        self.focus={'business_id':'B'};self.docs={'D':self.quote}
        self.catalog={'businesses':[{'business_id':'B','owner':'P01','aliases':['보람 안내판']}],
            'entries':[{'evidence_id':'A','doc_id':'D','business_id':'B','action':'approval','state':'approved','quote':self.quote},
                       {'evidence_id':'C','doc_id':'D','business_id':'B','action':'completion','state':'not_done','quote':self.quote}]}
    def exp(self,state='approved'):
        return {'D':{'query_constraints':{'target_terms':['보람','안내판'],'state_kind':'approved'},'state':{'evidence':[]},
            'target_evidence':{'available':True,'kind':'approved','observations':[{'clause':self.quote,'state':state}]}}}
    def audit(self,exp=None):return audit_evidence(self.task,self.exp() if exp is None else exp,self.catalog,self.docs,self.focus)
    def polarity(self,result):
        self.assertIn('polarity',result['used_evidence'][0],'Declared state must be checked independently of business identity')
        return result['used_evidence'][0]['polarity']
    def test_correct_approval_with_completion_negative_is_matched(self):
        self.assertEqual(self.polarity(self.audit())['status'],'matched')
    def test_same_business_wrong_approval_is_not_a_success(self):
        r=self.audit(self.exp('not_approved'));self.assertEqual(r['counts']['correct_target'],1)
        self.assertEqual(self.polarity(r)['status'],'mismatched')
    def test_completion_uses_completion_reference_in_same_sentence(self):
        self.task['question_form']='completion_inquiry'
        self.assertEqual(self.polarity(self.audit(self.exp('not_done')))['status'],'matched')
    def test_completion_positive_against_not_done_is_mismatch(self):
        self.task['question_form']='completion_filter';self.task['requested_state']='done'
        self.assertEqual(self.polarity(self.audit(self.exp('done')))['status'],'mismatched')
    def test_opposite_attribute_declaration_is_separate(self):
        self.assertEqual(self.polarity(self.audit(self.exp('done')))['status'],'attribute_mismatch')
    def test_uncertain_cannot_pass_decisive_reference(self):
        self.assertEqual(self.polarity(self.audit(self.exp('uncertain')))['status'],'mismatched')
    def test_uncertain_reference_can_match_uncertain(self):
        self.catalog['entries'][0]['state']='uncertain'
        self.assertEqual(self.polarity(self.audit(self.exp('uncertain')))['status'],'matched')
    def test_conflicting_references_are_not_arbitrarily_selected(self):
        extra=copy.deepcopy(self.catalog['entries'][0]);extra.update(evidence_id='A2',state='not_approved');self.catalog['entries'].append(extra)
        self.assertEqual(self.polarity(self.audit())['status'],'conflicting_reference')
    def test_duplicate_same_reference_is_not_a_conflict(self):
        extra=copy.deepcopy(self.catalog['entries'][0]);extra['evidence_id']='A2';self.catalog['entries'].append(extra)
        self.assertEqual(self.polarity(self.audit())['status'],'matched')
    def test_missing_state_is_not_success(self):
        self.assertEqual(self.polarity(self.audit(self.exp(None)))['status'],'missing')
    def test_invalid_state_is_reported(self):
        self.assertEqual(self.polarity(self.audit(self.exp('maybe approved')))['status'],'invalid')
    def test_unannotated_quote_is_unavailable(self):
        self.catalog['entries']=self.catalog['entries'][1:]
        self.assertEqual(self.polarity(self.audit())['status'],'unavailable')
    def test_wrong_business_never_passes_polarity(self):
        self.catalog['entries'][0]['business_id']='OTHER'
        r=self.audit();self.assertEqual(r['counts']['wrong_target'],1)
        self.assertEqual(self.polarity(r)['status'],'unavailable')
    def test_conflicting_declarations_cannot_be_deduped_to_success(self):
        e=self.exp();e['D']['state']['evidence']=[{'clause':self.quote,'state':'not_approved'}]
        r=self.audit(e);self.assertEqual(len(r['used_evidence']),1)
        self.assertEqual(self.polarity(r)['status'],'mismatched')
    def test_no_evidence_counts_zero_polarity_success(self):
        e=self.exp();e['D']['target_evidence']['observations']=[]
        s=summarize_evidence([self.audit(e)])
        self.assertEqual(s.get('polarity_counts',{}).get('matched'),0)
        self.assertEqual(s.get('gold_polarity_matched_tasks'),0)
    def test_summary_separates_target_from_polarity(self):
        s=summarize_evidence([self.audit(self.exp('not_approved'))])
        self.assertEqual(s['used_evidence_counts']['correct_target'],1)
        self.assertEqual(s.get('polarity_counts',{}).get('mismatched'),1)
        self.assertEqual(s.get('gold_polarity_mismatched_tasks'),1)
    def test_historical_x019_misapproval_detected_without_changing_raw(self):
        old=ROOT.parent/'2026-11-12-01'
        r=next(json.loads(x) for x in (old/'reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines() if json.loads(x)['task_id']=='X019')
        exp=r['improved']['candidate_explanations']['W034'];quote=next(e['clause'] for e in exp['target_evidence']['observations'] if e['state']=='not_approved')
        cat={'businesses':[{'business_id':'K2','owner':'P01','aliases':['출하대 조명']}],
             'entries':[{'evidence_id':'historical-approval','doc_id':'W034','business_id':'K2','action':'approval','state':'approved','quote':quote}]}
        result=audit_evidence(r,{'W034':exp},cat,{'W034':quote},{'business_id':'K2'})
        item=next(e for e in result['used_evidence'] if e['clause']==quote)
        self.assertIn('polarity',item);self.assertEqual(item['polarity']['status'],'mismatched')
    def test_reference_approval_cannot_have_completion_state(self):
        self.catalog['entries'][0]['state']='done'
        with self.assertRaises(AssertionError):
            validate_annotations([], [{'doc_id':'D','owner':'P01','text':self.quote}], self.catalog, [])
    def test_reference_completion_cannot_have_approval_state(self):
        self.catalog['entries'][1]['state']='not_approved'
        with self.assertRaises(AssertionError):
            validate_annotations([], [{'doc_id':'D','owner':'P01','text':self.quote}], self.catalog, [])
    def test_other_question_declared_attribute_filters_business_reference_first(self):
        self.task['question_form']='other'
        self.catalog['entries'][1]['business_id']='OTHER'
        e=self.exp();e['D']['query_constraints']['state_kind']=None
        r=self.audit(e)
        self.assertEqual(r['counts']['correct_target'],1)
        self.assertEqual(self.polarity(r)['status'],'matched')
    def test_other_question_mixed_declared_attributes_are_not_chosen_arbitrarily(self):
        self.task['question_form']='other'
        self.catalog['entries'][1]['business_id']='OTHER'
        e=self.exp();e['D']['query_constraints']['state_kind']=None
        e['D']['target_evidence']['observations'].append({'clause':self.quote,'state':'not_done'})
        r=self.audit(e)
        self.assertEqual(r['counts']['mixed_targets'],1)
        self.assertEqual(self.polarity(r)['status'],'unavailable')

if __name__=='__main__':unittest.main()
