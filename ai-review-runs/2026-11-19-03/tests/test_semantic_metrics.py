import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import metrics

class SemanticMetricTests(unittest.TestCase):
    def row(self,form,state,mode,actual_state,supported):
        return {'task_id':'X','question_form':form,'requested_state':state,'wrong_target_document_ids':['wrong'],
                'improved':{'execution_ok':True,'candidate_explanations':{
                    'wrong':{'query_constraints':{'question_mode':mode,'state':actual_state},'state':{'status':supported}}}}}
    def test_inquiry_and_filter_have_independent_counts(self):
        self.assertTrue(hasattr(metrics,'semantic_summary'),'Semantic diagnostics are not implemented')
        result=metrics.semantic_summary([self.row('approval_inquiry',None,'inquiry',None,'unknown'),
            dict(self.row('completion_filter','done','filter','done','supported'),task_id='Y')])
        self.assertEqual(result['form_correct'],2)
        self.assertEqual(result['form_total'],2)
        self.assertEqual(result['wrong_target_supported'],1)
        self.assertEqual(result['wrong_target_checked'],1)
    def test_failure_and_missing_explanation_are_not_passes(self):
        self.assertTrue(hasattr(metrics,'semantic_summary'),'Semantic diagnostics are not implemented')
        row=self.row('approval_filter','approved','filter','approved','unknown')
        row['improved']={'execution_ok':False,'candidate_explanations':{}}
        result=metrics.semantic_summary([row])
        self.assertEqual(result['form_total'],1)
        self.assertEqual(result['form_correct'],0)
        self.assertEqual(result['wrong_target_unavailable'],1)
    def test_negative_filter_direction_is_checked(self):
        self.assertTrue(hasattr(metrics,'semantic_summary'),'Semantic diagnostics are not implemented')
        result=metrics.semantic_summary([self.row('approval_filter','not_approved','filter','approved','unknown')])
        self.assertEqual(result['form_correct'],0)

    def test_unknown_everywhere_does_not_claim_gold_support(self):
        row=self.row('completion_filter','done','filter','done','unknown')
        row['accepted_document_ids']=['gold']
        row['improved']['candidate_explanations']['gold']=row['improved']['candidate_explanations']['wrong']
        result=metrics.semantic_summary([row])
        self.assertIn('filter_gold_supported',result,'Positive coverage is missing')
        self.assertEqual(result['filter_gold_supported'],0)
        self.assertEqual(result['filter_gold_all_unknown'],1)
        self.assertEqual(result['filter_total'],1)

if __name__=='__main__':unittest.main()
