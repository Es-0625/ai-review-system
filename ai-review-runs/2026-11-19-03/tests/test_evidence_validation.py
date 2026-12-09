from pathlib import Path
import copy, importlib.util, json, sys, unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
if importlib.util.find_spec('evidence_validation'):
    from evidence_validation import audit_evidence, summarize_evidence
else:
    audit_evidence=summarize_evidence=None

class EvidenceAuditTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(audit_evidence),'Evidence auditor is not implemented')
        self.task={'task_id':'Q1','actor':'P01','question_form':'completion_inquiry','requested_state':None,
            'query':'소식지 배포 뒤 안내판도 부착을 완료했나요?','accepted_document_ids':['D1'],'answerability':'answerable'}
        self.focus={'task_id':'Q1','business_id':'B','focus_quote':'안내판도 부착을 완료했나요?','background_quotes':['소식지 배포 뒤']}
        self.docs={'D1':'소식지 배포는 완료했다. 안내판 부착은 완료하지 않았다.'}
        self.catalog={'businesses':[{'business_id':'A','owner':'P01','name':'소식지','aliases':['소식지']},
            {'business_id':'B','owner':'P01','name':'안내판','aliases':['안내판']}],
            'entries':[{'evidence_id':'E1','doc_id':'D1','business_id':'A','action':'completion','state':'done','quote':'소식지 배포는 완료했다'},
                       {'evidence_id':'E2','doc_id':'D1','business_id':'B','action':'completion','state':'not_done','quote':'안내판 부착은 완료하지 않았다'}]}
    def explanations(self,clause=None,observation=True):
        e={'query_constraints':{'target_terms':['안내판'],'question_mode':'inquiry','state_requirement':None,'focus_text':self.focus['focus_quote']},
           'state':{'status':'unknown','evidence':[]},
           'target_evidence':{'available':True,'kind':'done','observations':[]}}
        if clause:
            if observation:e['target_evidence']['observations']=[{'clause':clause,'state':'not_done'}]
            else:e['state']={'status':'supported','evidence':[{'clause':clause}]}
        return {'D1':e}
    def run_audit(self,exp):return audit_evidence(self.task,exp,self.catalog,self.docs,self.focus)
    def test_correct_inquiry_evidence_is_verified(self):
        r=self.run_audit(self.explanations('안내판 부착은 완료하지 않았다'))
        self.assertEqual(r['counts']['correct_target'],1);self.assertTrue(r['gold_correct_evidence_used'])
        self.assertEqual(r['focus_target_status'],'matched')
    def test_wrong_work_inside_gold_is_caught_for_inquiry(self):
        r=self.run_audit(self.explanations('소식지 배포는 완료했다'))
        self.assertEqual(r['counts']['wrong_target'],1);self.assertTrue(r['gold_wrong_evidence_used'])
    def test_old_state_evidence_also_caught(self):
        exp=self.explanations('소식지 배포는 완료했다',False);exp['D1'].pop('target_evidence')
        r=self.run_audit(exp)
        self.assertEqual(r['counts']['wrong_target'],1);self.assertEqual(r['observation_fields_missing'],1)
    def test_same_document_id_does_not_make_evidence_correct(self):
        exp=self.explanations('소식지 배포는 완료했다');exp['D1']['query_constraints']['target_terms']=['소식지']
        r=self.run_audit(exp);self.assertEqual(r['focus_target_status'],'wrong_target');self.assertTrue(r['gold_wrong_evidence_used'])
    def test_source_fabrication_is_separate(self):
        r=self.run_audit(self.explanations('안내판 부착을 모두 마쳤다고 확인했다'))
        self.assertEqual(r['counts']['not_in_source'],1)
    def test_source_present_but_no_catalog_match_is_unverified(self):
        self.docs['D1']+=' 안내판에 새 고정핀을 달았다.'
        r=self.run_audit(self.explanations('안내판에 새 고정핀을 달았다'))
        self.assertEqual(r['counts']['unannotated'],1)
    def test_mixed_targets_in_one_used_quote_not_counted_correct(self):
        r=self.run_audit(self.explanations(self.docs['D1']))
        self.assertEqual(r['counts']['mixed_targets'],1);self.assertFalse(r['gold_correct_evidence_used'])
    def test_duplicate_channels_do_not_double_count(self):
        exp=self.explanations('안내판 부착은 완료하지 않았다')
        exp['D1']['state']['evidence']=[{'clause':'안내판 부착은 완료하지 않았다'}]
        r=self.run_audit(exp);self.assertEqual(r['counts']['correct_target'],1)
    def test_empty_evidence_not_success(self):
        r=self.run_audit(self.explanations());self.assertEqual(r['counts']['correct_target'],0)
        self.assertTrue(r['gold_reference_evidence_available']);self.assertTrue(r['gold_no_evidence_used'])
    def test_no_gold_is_not_explanation_unavailable(self):
        self.task.update(accepted_document_ids=[],answerability='unanswerable')
        r=self.run_audit(self.explanations());self.assertTrue(r['gold_absent']);self.assertFalse(r['gold_explanation_unavailable'])
    def test_failed_response_is_unavailable_not_clean_pass(self):
        r=self.run_audit({});self.assertTrue(r['gold_explanation_unavailable']);self.assertEqual(r['focus_target_status'],'unavailable')
    def test_pdf_whitespace_can_be_grounded(self):
        r=self.run_audit(self.explanations('안내판\n부착은 완료하지 않았다'))
        self.assertEqual(r['counts']['correct_target'],1)
    def test_same_alias_of_different_owner_cannot_confuse_focus(self):
        self.catalog['businesses'].append({'business_id':'C','owner':'P02','name':'안내판','aliases':['안내판']})
        r=self.run_audit(self.explanations('안내판 부착은 완료하지 않았다'))
        self.assertEqual(r['focus_target_status'],'matched')
    def test_nonsemantic_other_is_not_applicable(self):
        self.task['question_form']='other'
        r=self.run_audit(self.explanations());self.assertEqual(r['status'],'not_applicable')
    def test_other_question_with_used_state_evidence_is_audited(self):
        self.task['question_form']='other'
        exp=self.explanations('소식지 배포는 완료했다',False)
        exp['D1']['query_constraints']['state_kind']='done'
        r=self.run_audit(exp);self.assertEqual(r['status'],'applicable')
        self.assertEqual(r['counts']['wrong_target'],1)
    def test_only_non_gold_explanation_is_missing_not_empty_gold(self):
        exp={'D2':self.explanations()['D1']}
        r=self.run_audit(exp)
        self.assertTrue(r['gold_explanation_unavailable']);self.assertFalse(r['gold_no_evidence_used'])
    def test_missing_constraints_is_unavailable(self):
        exp=self.explanations();exp['D1'].pop('query_constraints')
        self.assertEqual(self.run_audit(exp)['focus_target_status'],'unavailable')
    def test_malformed_ranking_evidence_is_not_silently_skipped(self):
        exp=self.explanations();exp['D1']['state']['evidence']=[{'state':'done'}]
        self.assertEqual(self.run_audit(exp)['counts']['malformed'],1)
    def test_none_observation_list_is_reported_as_malformed(self):
        exp=self.explanations();exp['D1']['target_evidence']['observations']=None
        r=self.run_audit(exp)
        self.assertEqual(r['counts']['malformed'],1);self.assertEqual(r['observation_fields_missing'],1)
    def test_summary_does_not_count_zero_evidence_as_success(self):
        clean=self.run_audit(self.explanations());wrong=self.run_audit(self.explanations('소식지 배포는 완료했다'))
        s=summarize_evidence([clean,wrong]);self.assertEqual(s['gold_correct_evidence_tasks'],0)
        self.assertEqual(s['gold_no_evidence_tasks'],1);self.assertEqual(s['gold_wrong_evidence_tasks'],1)
    def test_historical_v063_wrong_evidence_detected(self):
        old=ROOT.parent/'2026-11-11-09'
        rows=[json.loads(l) for l in (old/'reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines()]
        r=next(x for x in rows if x['task_id']=='V063');e=r['improved']['candidate_explanations']['U017']
        docs={d['doc_id']:d['expected_text'] for d in json.loads((old/'holdout/bundle/assets/documents.json').read_text(encoding='utf8'))}
        clause=e['state']['evidence'][0]['clause']
        catalog={'businesses':[{'business_id':'newsletter','owner':'P03','aliases':['소식지']},{'business_id':'sign','owner':'P03','aliases':['안내판']}],
            'entries':[{'evidence_id':'legacy','doc_id':'U017','business_id':'newsletter','action':'completion','state':'done','quote':clause}]}
        focus={'task_id':'V063','business_id':'sign','focus_quote':'대피 안내판도 전부 벽에 붙어 있었나요?','background_quotes':[]}
        result=audit_evidence(r,{'U017':e},catalog,docs,focus)
        self.assertEqual(result['counts']['wrong_target'],1);self.assertTrue(result['gold_wrong_evidence_used'])

if __name__=='__main__':unittest.main()
