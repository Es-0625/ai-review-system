from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:
    import metrics
except ImportError:
    metrics=None


def response(ids=None,ok=True):
    return {'ok':ok,'data':{'results':[{'doc_id':v,'score':3-i} for i,v in enumerate(ids or [])]} if ok else None}


class MetricTests(unittest.TestCase):
    def setUp(self):self.assertIsNotNone(metrics,'Three-arm evaluator is not implemented')
    def test_multiple_gold_and_failure_denominator(self):
        task={'accepted_document_ids':['b','c'],'answerability':'answerable'}
        result=metrics.evaluate(task,response(['a','c']))
        self.assertEqual((result['hit1'],result['hit3'],result['rr']),(False,True,.5))
        failed=metrics.evaluate(task,response(ok=False))
        self.assertEqual(failed['rr'],0)
        self.assertFalse(failed['execution_ok'])
    def test_empty_is_not_success_when_dispatch_failed(self):
        task={'accepted_document_ids':[],'answerability':'unanswerable'}
        self.assertTrue(metrics.evaluate(task,response())['correct_empty'])
        self.assertFalse(metrics.evaluate(task,response(ok=False))['correct_empty'])
    def test_three_arms_and_pairwise_count_all_cases(self):
        rows=[]
        for ident,golds,answers in [('1',['b'],[['a'],['b'],['b']]),('2',['b'],[['b'],['a'],['a']]),('3',[],[['a'],[],[]])]:
            task={'task_id':ident,'accepted_document_ids':golds,'answerability':'answerable' if golds else 'unanswerable'}
            rows.append({**task,**{a:metrics.evaluate(task,response(ids)) for a,ids in zip(metrics.ARMS,answers)}})
        result=metrics.summarize(rows)
        self.assertEqual(result['answerable_total'],2)
        self.assertEqual(result['unanswerable_total'],1)
        self.assertEqual(result['arms']['improved']['hit1_correct'],1)
        self.assertEqual(result['pairs']['body_to_improved']['gained_ids'],['1'])
        self.assertEqual(result['pairs']['body_to_improved']['lost_ids'],['2'])
    def test_score_ties_are_recorded(self):
        result=metrics.evaluate({'accepted_document_ids':['b'],'answerability':'answerable'},
                                {'ok':True,'data':{'results':[{'doc_id':'a','score':2},{'doc_id':'b','score':2}]}})
        self.assertEqual(result['top_tie_ids'],['a','b'])
        self.assertTrue(result['gold_in_top_tie'])

if __name__=='__main__':unittest.main()
