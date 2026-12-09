from pathlib import Path
import sys, unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import metrics,run_comparison

class EvidenceReportingTests(unittest.TestCase):
    def test_no_gold_and_missing_gold_explanation_are_separate(self):
        rows=[{'task_id':'absent','question_form':'completion_filter','requested_state':'done','accepted_document_ids':[],
               'improved':{'execution_ok':True,'candidate_explanations':{}}},
              {'task_id':'missing','question_form':'completion_filter','requested_state':'done','accepted_document_ids':['D1'],
               'improved':{'execution_ok':False,'candidate_explanations':{}}}]
        result=metrics.semantic_summary(rows)
        self.assertEqual(result.get('filter_gold_absent'),1)
        self.assertEqual(result.get('filter_gold_unavailable'),1)
    def test_failed_response_excludes_offline_explanations(self):
        fn=getattr(run_comparison,'evidence_explanations',None)
        self.assertTrue(callable(fn),'No failure-aware evidence adapter')
        row={'improved':{'execution_ok':False,'candidate_explanations':{'D1':{'state':{'status':'supported'}}}}}
        self.assertEqual(fn(row),{})
    def test_successful_response_preserves_explanations(self):
        fn=getattr(run_comparison,'evidence_explanations',None)
        self.assertTrue(callable(fn),'No evidence adapter')
        exp={'D1':{'state':{'status':'unknown'}}}
        self.assertEqual(fn({'improved':{'execution_ok':True,'candidate_explanations':exp}}),exp)

if __name__=='__main__':unittest.main()
