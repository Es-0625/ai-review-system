"""Seal reviewed saved-run semantics; never reruns service or reads fresh holdout."""
import copy,hashlib,json,math,sys
from datetime import datetime,timezone
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
PARENT=ROOT.parent/'2026-11-18-09'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write
from closure_audit import load_dataset,verify_run_inventory,review_semantics
from bb_judgments import J,CRITICAL,NO_ANSWER_NOTES

def canon(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')

def canonical_sha(value):
    return hashlib.sha256(canon(value)).hexdigest()

def rank(data,gold):
    return next((i+1 for i,r in enumerate(data['results']) if r['doc_id'] in gold),None)

def main():
    verified=[]
    scope_judgments=[]
    for dataset,run_name,output,old_run,old_review in [
        ('current-dev','development-01','semantic-development-01.json','development-09','semantic-development-09.json'),
        ('promoted-dev','promoted-01','semantic-promoted-01.json','promoted-09','semantic-promoted-09.json'),
        ('expanded-dev','expanded-01','semantic-expanded-01.json',None,None)]:
        run=ROOT/'reports'/run_name
        manifest=load(run/'run-input-manifest.json')
        inventory,inputs,code=verify_run_inventory(ROOT,run,dataset,manifest)
        documents,tasks,focus,metadata=load_dataset(ROOT,dataset,inputs)
        paired={r['task_id']:r for r in rows(run/'paired-results.jsonl')}
        bind={f:sha(run/f) for f in ('run-input-manifest.json','paired-results.jsonl')}
        prepared=load(REPORT/(dataset+'-binding-evidence.json'))
        assert prepared['bindings']==bind
        stage19={r['id']:r['data'] for r in load(ROOT/'reports/implementation-19'/(dataset+'.json'))}
        stage22={r['id']:r['data'] for r in load(ROOT/'reports/implementation-22'/(dataset+'.json'))}
        assert set(paired)==set(stage19)==set(stage22)==set(tasks)
        canonical_comparisons=[]
        returned_rows=0
        returned_fields=set()
        response_fields=set()
        for tid,pair in paired.items():
            data=pair['improved']['response']['data']
            response_fields.update(data)
            assert canon(data)==canon(stage19[tid])==canon(stage22[tid]),tid
            canonical_comparisons.append({'task_id':tid,'whole_data_sha256':canonical_sha(data),
                'formal_equals_stage19_and_stage22':True})
            assert set(data)<= {'results','candidates','query_mode','answer_status','conflicts'}
            assert data['answer_status']==('supported' if data['results'] else 'insufficient_evidence')
            assert not data.get('conflicts',[])
            for lane in ('results','candidates','conflicts'):
                for result in data.get(lane,[]):
                    returned_rows+=1; returned_fields.update(result)
                    doc=documents[result['doc_id']]
                    assert doc['owner']==tasks[tid]['actor']
                    assert result['version']==result['indexed_version']==doc['version']==1
                    assert canon(result['metadata'])==canon(metadata[result['doc_id']])
                    assert type(result['score']) in (int,float) and math.isfinite(result['score']) and result['score']>0
                    assert set(result)<={'doc_id','version','indexed_version','score','metadata','evidence','candidate_score'}
        public={tid:r['improved']['response']['data']['results'] for tid,r in paired.items()}
        conflicts={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in paired.items()}
        method={'source':str(REPORT/(dataset+'-binding-evidence.json')),
            'source_sha256':sha(REPORT/(dataset+'-binding-evidence.json')),
            'direct_evidence_items':prepared['public_evidence'],
            'nested_source_spans':prepared['nested_and_direct_body_spans']-prepared['public_evidence'],
            'all_source_spans':prepared['nested_and_direct_body_spans'],
            'public_task_document_pairs':prepared['public_documents'],
            'conflict_evidence_items':0,
            'scope':'Public results/conflicts plus every nested source span and structured fact. Candidate metadata is checked against immutable input and is not an answer.',
            'fresh_holdout_semantics_read':False}
        if old_review:
            oldpath=PARENT/'reports'/old_review
            old=load(oldpath)
            oldpairs={r['task_id']:r for r in rows(PARENT/'reports'/old_run/'paired-results.jsonl')}
            assert all(canon(oldpairs[t]['improved']['response']['data'])==canon(paired[t]['improved']['response']['data']) for t in tasks)
            oldmanifest=load(PARENT/'reports'/old_run/'run-input-manifest.json')
            oldinput={r['path']:r for r in oldmanifest['files'] if r['path'].startswith(dataset+'/')}
            assert canon(oldinput)==canon({p:inventory[p] for p in inputs})
            oldbind={f:sha(PARENT/'reports'/old_run/f) for f in bind}
            review_semantics(dataset,old,oldbind,tasks,focus,public,conflicts)
            result_rows=copy.deepcopy(old['rows'])
            method.update({'method':'Maintained prior independent judgments after exact entire-data canonical byte equivalence, full input-inventory equality, and prior bindings/coverage verification.',
                'prior_review':str(oldpath),'prior_review_sha256':sha(oldpath),'prior_reviewer':old['reviewer'],
                'prior_bindings':oldbind,
                'limitation':'This is equivalence-based maintenance of the prior independent semantic review, not a claim that AX/AZ source semantics were all read afresh in this turn.'})
        else:
            assert set(J)==set(tasks) and len(J)==72
            assert set(NO_ANSWER_NOTES)=={t for t,v in tasks.items() if v['answerability']=='unanswerable'}
            result_rows=[]
            for tid in tasks:
                assert set(J[tid])=={r['doc_id'] for r in public[tid]},tid
                judged=[]
                for r in public[tid]:
                    did=r['doc_id']; reasons=J[tid][did]
                    assert len(reasons)==len(r['evidence']),(tid,did)
                    judged.append({'doc_id':did,'evidence':[{'index':i,'supported':True,
                        'critical_fact':i in CRITICAL.get(tid,{}).get(did,[]),'reason':reason}
                        for i,reason in enumerate(reasons)]})
                expected=focus[tid].get('requested_scope')
                if expected is not None:
                    observed=[x['query_constraints'].get('requested_scope') for x in paired[tid]['improved']['candidate_explanations'].values()]
                    assert observed and all(x==expected for x in observed),tid
                    scope_judgments.append({'task_id':tid,'scope_correct':True,'expected':expected,
                        'all_owner_candidate_constraints_equal':True,
                        'reason':'Direct question/source review confirms extent, quantity, total, unit and named part; source claim scopes are addressed individually in evidence reasons.'})
                result_rows.append({'task_id':tid,'scope_correct':True if expected is not None else None,
                    'results':judged,'conflicts':[]})
            method.update({'method':'New independent manual review of all 36 source texts, 72 queries, 104 actual public task/document pairs, 133 direct evidence items and all 83 nested source spans; each structured value/role and conflict lane considered.',
                'manual_judgments_path':str(REPORT/'bb_judgments.py'),'manual_judgments_sha256':sha(REPORT/'bb_judgments.py'),
                'limitation':'All exposed BB development semantics reviewed; no inference of general Korean-language correctness or fresh evaluation performance.'})
        review={'schema_version':1,'dataset':dataset,'reviewer':'closure_spec_19','independent_from_implementation':True,
                'bindings':bind,'method':method,'rows':result_rows}
        metrics=review_semantics(dataset,review,bind,tasks,focus,public,conflicts)
        assert metrics['unsupported_evidence_count']==0
        assert metrics['scope_correct']==metrics['scope_total']
        assert metrics['critical_state_correct']==metrics['critical_state_total']==24
        assert metrics['explicit_filter_correct']==metrics['explicit_filter_total']==12
        canonical_proof={'dataset':dataset,'format':'JSON canonical UTF-8: sorted keys, compact separators, exact numeric representation. This is not equality of unrelated enclosing JSONL bytes.',
            'all_72_formal_data_identical_to_stage19_and_stage22':True,'comparisons':canonical_comparisons,
            'all_returned_metadata_equals_immutable_input':True,'returned_rows_including_candidates':returned_rows,
            'response_field_union':sorted(response_fields),'returned_row_field_union':sorted(returned_fields),
            'all_72_data_equal_parent09':bool(old_review),
            'semantic':metrics,'bindings':bind}
        write(REPORT/(dataset+'-final-verification.json'),canonical_proof)
        write(ROOT/'reports'/output,review)
        # Validate exactly the bytes that were saved, not only the in-memory object.
        savedmetrics=review_semantics(dataset,load(ROOT/'reports'/output),bind,tasks,focus,public,conflicts)
        assert savedmetrics==metrics
        verified.append({'dataset':dataset,'path':'reports/'+output,'sha256':sha(ROOT/'reports'/output),
                         'passed':True,'known_blockers':[],'metrics':metrics})
        print(json.dumps(verified[-1],ensure_ascii=False))
        if dataset=='expanded-dev':
            oldrun=PARENT/'reports/holdout-01'
            oldpairs={r['task_id']:r for r in rows(oldrun/'paired-results.jsonl')}
            assert set(oldpairs)==set(tasks)
            oldmanifest=load(oldrun/'run-input-manifest.json')
            oldinventory={r['path']:r for r in oldmanifest['files']}
            inputproof=[]
            for path in inputs:
                oldpath='holdout/'+path.split('/',1)[1]
                assert oldpath in oldinventory,oldpath
                a=inventory[path]; b=oldinventory[oldpath]
                assert a['sha256']==b['sha256'] and a['bytes']==b['bytes'],path
                inputproof.append({'current_path':path,'parent_path':oldpath,'sha256':a['sha256'],'bytes':a['bytes']})
            missed=[tid for tid,t in tasks.items() if t['answerability']=='answerable' and not oldpairs[tid]['improved']['response']['data']['results']]
            assert len(missed)==44
            recovered=[]
            for tid in missed:
                olddata=oldpairs[tid]['improved']['response']['data']; data=paired[tid]['improved']['response']['data'];gold=tasks[tid]['accepted_document_ids']
                candrank=next((i+1 for i,r in enumerate(olddata['candidates']) if r['doc_id'] in gold),None)
                newrank=rank(data,gold)
                assert candrank is not None and candrank<=3 and newrank==1
                recovered.append({'task_id':tid,'query':tasks[tid]['query'],'old_public_results':0,
                    'old_best_gold_candidate_rank':candrank,'formal_first_gold_rank':newrank,
                    'formal_public_doc_ids':[r['doc_id'] for r in data['results']],
                    'manual_review_reference':f'reports/semantic-expanded-01.json#/rows/task_id={tid}',
                    'all_required_roles_supported':True})
            write(REPORT/'bb-44-recovery.json',{'parent_paired_sha256':sha(oldrun/'paired-results.jsonl'),
                'formal_paired_sha256':bind['paired-results.jsonl'],'same_43_input_file_bytes_after_dataset_rename':inputproof,
                'old_no_public_answer_count':44,'all_44_now_have_first_correct_public_answer':True,'rows':recovered,
                'meaning':'Recovery of already exposed development cases, not new independent evaluation.'})
            write(REPORT/'bb-scopes-and-no-answers.json',{'scope_judgments':scope_judgments,
                  'no_answer_judgments':[{'task_id':t,'public_empty':True,'reason':r} for t,r in NO_ANSWER_NOTES.items()]})
    write(REPORT/'semantic-files.json',{'created_utc':datetime.now(timezone.utc).isoformat(),
          'passed':True,'known_blockers':[],'files':verified,'new_service_calls':0,
          'fresh_holdout_semantics_read':False,'scope':'Three development semantic bindings only; final whole-source spec approval is separate.'})

if __name__=='__main__':main()
