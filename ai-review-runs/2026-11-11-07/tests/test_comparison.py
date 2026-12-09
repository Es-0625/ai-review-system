import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'service'))
try:
    from comparison import evaluate, summarize, project_body_index, validate_rankings
except ImportError:
    evaluate=summarize=project_body_index=validate_rankings=None

def response(ids, scores=None, ok=True):
    return {'ok':ok,'data':{'results':[{'doc_id':d,'version':1,'score':s} for d,s in zip(ids,scores or list(range(len(ids),0,-1)))]} if ok else None,
            'error':None if ok else {'code':'INTERNAL_ERROR'}}

class MetricTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(evaluate,'Comparison must be implemented before results can be reported')

    def test_multiple_gold_and_first_rank(self):
        value=evaluate({'accepted_document_ids':['B','C'],'answerability':'answerable'},response(['A','C','B']))
        self.assertFalse(value['hit1']); self.assertTrue(value['hit3'])
        self.assertEqual(value['first_relevant_rank'],2); self.assertEqual(value['reciprocal_rank'],.5)

    def test_missing_and_failed_are_not_excluded(self):
        task={'accepted_document_ids':['B'],'answerability':'answerable'}
        for resp in (response([]),response([],ok=False)):
            result=evaluate(task,resp)
            self.assertFalse(result['hit1']); self.assertEqual(result['reciprocal_rank'],0)
        self.assertFalse(evaluate(task,response([],ok=False))['execution_ok'])

    def test_negative_requires_successful_empty_response(self):
        task={'accepted_document_ids':[],'answerability':'unanswerable'}
        self.assertTrue(evaluate(task,response([]))['correct_empty'])
        self.assertFalse(evaluate(task,response([],ok=False))['correct_empty'])
        self.assertTrue(evaluate(task,response(['A']))['false_positive'])

    def test_tie_is_reported_without_invented_unique_winner(self):
        v=evaluate({'accepted_document_ids':['B'],'answerability':'answerable'},response(['A','B'],[3,3]))
        self.assertEqual(v['top_tie_ids'],['A','B'])
        self.assertTrue(v['gold_in_top_tie']); self.assertFalse(v['hit1'])

    def test_denominators_and_paired_changes_are_separate(self):
        cases=[({'accepted_document_ids':['A'],'answerability':'answerable'},response([]),response(['A'])),
               ({'accepted_document_ids':['B'],'answerability':'answerable'},response(['B']),response(['A'])),
               ({'accepted_document_ids':[],'answerability':'unanswerable'},response([]),response(['X']))]
        records=[]
        for i,(task,body,meta) in enumerate(cases):
            records.append({'task_id':str(i),'kind':'test','actor':'P01','answerability':task['answerability'],
                            'body':evaluate(task,body),'metadata':evaluate(task,meta)})
        out=summarize(records)
        self.assertEqual(out['answerable']['total'],2)
        self.assertEqual(out['answerable']['body']['hit1_correct'],1)
        self.assertEqual(out['answerable']['metadata']['hit1_correct'],1)
        self.assertEqual(out['paired']['hit1_gained'],1); self.assertEqual(out['paired']['hit1_lost'],1)
        self.assertEqual(out['unanswerable']['total'],1)
        self.assertEqual(out['unanswerable']['metadata']['false_positive_count'],1)

    def test_invalid_foreign_duplicate_or_ordered_rankings_fail(self):
        for result in (response(['foreign']),response(['A','A']),response(['A','B'],[1,2]),response(['B','A'],[1,1])):
            with self.subTest(result=result),self.assertRaises(AssertionError):
                validate_rankings(result,{'A':1,'B':1})


class ProjectionTests(unittest.TestCase):
    def test_only_index_fields_change_using_the_actual_dispatcher(self):
        self.assertIsNotNone(project_body_index,'The experimental field projection is required')
        import pymupdf
        from doc_service.dispatcher import Service
        from doc_service.search import score
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); bundle=root/'bundle'; assets=bundle/'assets'; assets.mkdir(parents=True)
            runtime=json.loads((ROOT.parent/'2026-11-11-06/bundle/runtime-contract.json').read_text(encoding='utf8'))
            (bundle/'runtime-contract.json').write_text(json.dumps(runtime),encoding='utf8')
            import hashlib
            docs=[]; metadata=[]
            for doc_id,owner in [('A','P01'),('B','P01'),('C','P02')]:
                (assets/'pdf').mkdir(exist_ok=True)
                path=assets/'pdf'/f'{doc_id}.pdf'
                with pymupdf.open() as pdf:
                    pdf.new_page().insert_text((50,70),'shared body')
                    pdf.save(path)
                docs.append({'doc_id':doc_id,'owner':owner,'path':f'assets/pdf/{doc_id}.pdf','sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
                metadata.append({'doc_id':doc_id,'version':1,'recorded_ai_response':{'title':'metadata alias','category':'업무보고','tags':['alias']}})
            for name,value in [('documents.json',docs),('metadata.json',metadata),('unsupported_inputs.json',[])]:
                (assets/name).write_text(json.dumps(value,ensure_ascii=False),encoding='utf8')
            svc=Service(assets,root/'state')
            try:
                def call(owner,op,args,ident):
                    return svc.dispatch({'request_id':ident,'token':f'synthetic-{owner}-token','op':op,'args':args})
                for d in docs:
                    self.assertTrue(call(d['owner'],'ingest',{'path':d['path'],'client_document_id':d['doc_id']},d['doc_id']+'i')['ok'])
                    self.assertTrue(call(d['owner'],'process',{'doc_id':d['doc_id'],'expected_version':1},d['doc_id']+'p')['ok'])
                before=svc.repo.inspect()
                full=call('P01','search',{'query':'alias','limit':20},'full')
                self.assertEqual([r['doc_id'] for r in full['data']['results']],['A','B'])
                self.assertEqual(full['data']['results'][0]['score'],score('alias','shared body metadata alias 업무보고 alias'))
                project_body_index(svc)
                after=svc.repo.inspect()
                for key in before:
                    if key!='index': self.assertEqual(after[key],before[key],key)
                body=call('P01','search',{'query':'alias','limit':20},'body')
                self.assertEqual(body['data']['results'],[])
                positive=call('P01','search',{'query':'shared','limit':20},'positive')
                self.assertEqual([r['doc_id'] for r in positive['data']['results']],['A','B'])
            finally: svc.close()

class InputTests(unittest.TestCase):
    def test_input_validation_rejects_wrong_answerability_distribution(self):
        from build_bundle import validate_inputs
        source=json.loads((ROOT/'authoring/documents-source.json').read_text(encoding='utf8'))['documents']
        metadata=json.loads((ROOT/'authoring/metadata-raw.json').read_text(encoding='utf8'))['rows']
        tasks=json.loads((ROOT/'authoring/queries-raw.json').read_text(encoding='utf8'))['rows']
        validate_inputs(source,metadata,tasks)
        changed=copy.deepcopy(tasks)
        for task in changed:
            if task['answerability']=='unanswerable':
                task['answerability']='answerable'
                task['accepted_document_ids']=[next(d['doc_id'] for d in source if d['owner']==task['actor'])]
        with self.assertRaises(AssertionError):validate_inputs(source,metadata,changed)

if __name__=='__main__': unittest.main()
