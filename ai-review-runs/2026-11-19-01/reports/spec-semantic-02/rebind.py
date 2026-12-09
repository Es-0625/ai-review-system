"""Rebind unchanged official216 data and prior reviewed semantics to held stage24."""
import copy,json,sys
from datetime import datetime,timezone
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write,code_files
from closure_audit import verify_run_inventory,load_dataset,review_semantics

def canon(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')

def main():
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    original_code=load(ROOT/'reports/specification-01/review.json')['approval_bindings']['code_sha256']
    assert set(code)==set(original_code) and len(code)==144
    changed={p for p in code if code[p]!=original_code[p]}
    assert changed=={'service/doc_service/request_roles.py','service/doc_service/source_facts.py','tests/test_request_facts.py'}
    scoped=load(ROOT/'reports/spec-service-preflight-04/review.json')
    assert scoped['passed'] and not scoped['known_blockers']
    probe=load(ROOT/'reports/spec-service-preflight-04/recheck-result.json')
    assert probe['code_sha256']==code
    results=[]
    for dataset,base,semantic_base in [
        ('current-dev','development','semantic-development'),
        ('promoted-dev','promoted','semantic-promoted'),
        ('expanded-dev','expanded','semantic-expanded')]:
        run=ROOT/'reports'/(base+'-02');oldrun=ROOT/'reports'/(base+'-01')
        assert load(run/'summary.json')['status']=='completed' and not (run/'failure.json').exists()
        manifest=load(run/'run-input-manifest.json')
        inventory,inputs,codeset=verify_run_inventory(ROOT,run,dataset,manifest)
        assert {p:inventory[p]['sha256'] for p in codeset}==code
        oldmanifest=load(oldrun/'run-input-manifest.json')
        oldinputs={r['path']:r for r in oldmanifest['files'] if r['path'].startswith(dataset+'/')}
        assert canon(oldinputs)==canon({p:inventory[p] for p in inputs}) and len(inputs)==43
        docs,tasks,focus,metadata=load_dataset(ROOT,dataset,inputs)
        current={r['task_id']:r for r in rows(run/'paired-results.jsonl')}
        old={r['task_id']:r for r in rows(oldrun/'paired-results.jsonl')}
        stage={r['id']:r for r in load(ROOT/'reports/implementation-24'/(dataset+'.json'))}
        assert set(current)==set(old)==set(stage)==set(tasks) and len(tasks)==72
        for tid in tasks:
            assert canon(current[tid]['improved']['response']['data'])==canon(old[tid]['improved']['response']['data'])==canon(stage[tid]['data']),tid
            assert all(canon(current[tid][arm]['response']['data'])==canon(old[tid][arm]['response']['data']) for arm in ('body','metadata')),tid
            cx=current[tid]['improved']['candidate_explanations'];ox=old[tid]['improved']['candidate_explanations']
            assert set(cx)==set(ox)
            assert all(canon(cx[d]['query_constraints'])==canon(ox[d]['query_constraints']) for d in cx),(tid,'query_constraints')
        explanation_changes=[tid for tid in tasks if canon(current[tid]['improved']['candidate_explanations'])!=canon(old[tid]['improved']['candidate_explanations'])]
        public={tid:r['improved']['response']['data']['results'] for tid,r in current.items()}
        conflicts={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in current.items()}
        bind={f:sha(run/f) for f in ('run-input-manifest.json','paired-results.jsonl')}
        oldbind={f:sha(oldrun/f) for f in bind}
        old_review_path=ROOT/'reports'/(semantic_base+'-01.json')
        old_review=load(old_review_path)
        previous_metrics=review_semantics(dataset,old_review,oldbind,tasks,focus,public,conflicts)
        review={'schema_version':1,'dataset':dataset,'reviewer':'closure_spec_19','independent_from_implementation':True,
          'bindings':bind,'method':{
            'method':'Maintain the complete prior independent semantic rows after exact canonical-byte equality of all72 response.data, full43-file input inventory, every owner candidate query constraint and prior saved-review bindings/coverage.',
            'prior_review_path':str(old_review_path),'prior_review_sha256':sha(old_review_path),'prior_bindings':oldbind,
            'prior_method':old_review.get('method'),
            'all_72_full_data_equal_official01_and_stage24':True,'same_43_input_files':True,
            'all_candidate_query_constraints_equal':True,'candidate_explanation_changed_task_ids':explanation_changes,
            'direct_evidence_items':previous_metrics['covered_evidence'],
            'nested_source_spans':{'current-dev':57,'promoted-dev':38,'expanded-dev':83}[dataset],
            'narrow_change_review':{'path':'reports/spec-service-preflight-04/review.json','sha256':sha(ROOT/'reports/spec-service-preflight-04/review.json')},
            'limitation':'No new corpus-wide rereading claim: AX/AZ retain the prior independent chain; BB retains the36-source/72-query direct review from official01. Q1 is separately rechecked on stage24. No fresh holdout semantics read.'},
          'rows':copy.deepcopy(old_review['rows'])}
        metrics=review_semantics(dataset,review,bind,tasks,focus,public,conflicts)
        assert metrics==previous_metrics and metrics['covered_tasks']==72 and metrics['unsupported_evidence_count']==0
        output=ROOT/'reports'/(semantic_base+'-02.json')
        write(output,review)
        assert review_semantics(dataset,load(output),bind,tasks,focus,public,conflicts)==metrics
        results.append({'dataset':dataset,'candidate':base+'-02','path':output.relative_to(ROOT).as_posix(),'sha256':sha(output),
            'bindings':bind,'passed':True,'known_blockers':[],'metrics':metrics,'inputs_identical':43,
            'full_improved_data_identical':72,'body_metadata_data_identical':144,
            'all_candidate_query_constraints_identical':True,'candidate_explanation_changed_task_ids':explanation_changes})
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    write(REPORT/'verification.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'known_blockers':[],
        'reviewer':'closure_spec_19','results':results,'current_code_sha256':code,
        'changed_source_hashes':[{'path':p,'before_sha256':original_code[p],'after_sha256':code[p]} for p in sorted(changed)],
        'new_service_calls':0,'fresh_holdout_semantics_read':False,'large_original_preservation_rehashed':False,
        'prior_full_preservation':{'path':'reports/specification-01/verification.json','sha256':sha(ROOT/'reports/specification-01/verification.json'),'files':67519}})
    print(json.dumps(results,ensure_ascii=False))

if __name__=='__main__':main()
