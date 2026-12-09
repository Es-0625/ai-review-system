"""Read-only final spec binding verification; no service/test/holdout execution."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,sys
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
PARENT=ROOT.parent/'2026-11-18-09'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write,code_files
from closure_audit import (verify_inventory,verify_run_inventory,load_dataset,review_semantics,
    check_test_report,verify_test_provenance,verify_regressions)
from closure_generation import verify_generation_contract,verify_generation_parent,REQUIRED_DEVELOPMENT_GATES
from closure_continuation import verify_prior_ledger,historical_trial_path,candidate_minimum

def canon(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')

def main():
    started=datetime.now(timezone.utc).isoformat()
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    assert len(code)==144
    contract=verify_generation_contract(ROOT)
    testpath=ROOT/'reports/final-search-02/result.json'
    svcpath=ROOT/'reports/final-service-02/result.json'
    parent_ids=check_test_report(load(ROOT/'reports/parent-inherited-tests.json'),set(),1128)
    parent_service_ids=check_test_report(load(ROOT/'reports/parent-inherited-service-tests.json'),set(),61,service=True)
    test_ids=check_test_report(load(testpath),parent_ids,1128)
    service_ids=check_test_report(load(svcpath),parent_service_ids,61,service=True)
    assert len(parent_ids)==1128 and len(parent_service_ids)==61 and len(test_ids)==1194 and len(service_ids)==61
    inherited=[]
    for base in (PARENT/'tests',PARENT/'service/tests'):
        for path in sorted(base.rglob('*.py')):
            rel=path.relative_to(PARENT).as_posix()
            assert (ROOT/rel).is_file() and sha(path)==sha(ROOT/rel),rel
            inherited.append({'path':rel,'sha256':sha(path)})
    assert len(inherited)==56
    # Confirm previously reviewed, unchanged harness/service boundaries.
    harness=load(ROOT/'reports/spec-preflight-02/review.json')
    assert harness['passed'] and not harness['known_blockers']
    for item in harness['changed_source_hashes']:assert code[item['path']]==item['sha256']
    service=load(ROOT/'reports/spec-service-preflight-03/review.json')
    assert service['passed'] and not service['known_blockers']
    for item in service['held_files']:assert code[item['path']]==item['sha256']
    print('Current144 code files, inherited1128+61 IDs,1194+61 success and56 inherited test-source files bound.',flush=True)
    checked=[]
    for dataset,run_name,audit_name,semantic_name in [
        ('current-dev','development-01','development-audit-01.json','semantic-development-01.json'),
        ('promoted-dev','promoted-01','promoted-audit-01.json','semantic-promoted-01.json'),
        ('expanded-dev','expanded-01','expanded-audit-01.json','semantic-expanded-01.json')]:
        run=ROOT/'reports'/run_name
        manifest=load(run/'run-input-manifest.json')
        inventory,inputs,codeset=verify_run_inventory(ROOT,run,dataset,manifest)
        assert {p:inventory[p]['sha256'] for p in codeset}==code
        summary=load(run/'summary.json')
        assert summary['status']=='completed' and not (run/'failure.json').exists()
        bind={f:sha(run/f) for f in ('run-input-manifest.json','paired-results.jsonl')}
        audit=load(ROOT/'reports'/audit_name)
        assert audit['dataset']==dataset and audit['bindings']==bind
        assert audit['passed'] is True and audit['numeric_passed'] is True and audit['semantic_available'] is True
        required=REQUIRED_DEVELOPMENT_GATES|({'known_error_regression_proof'} if dataset=='current-dev' else set())
        assert required<=audit['gates'].keys() and all(x['passed'] is True for x in audit['gates'].values())
        docs,tasks,focus,metadata=load_dataset(ROOT,dataset,inputs)
        paired={r['task_id']:r for r in rows(run/'paired-results.jsonl')}
        public={tid:r['improved']['response']['data']['results'] for tid,r in paired.items()}
        conflicts={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in paired.items()}
        semantic=load(ROOT/'reports'/semantic_name)
        metrics=review_semantics(dataset,semantic,bind,tasks,focus,public,conflicts)
        assert metrics==audit['semantic_review']
        assert metrics['covered_tasks']==72 and metrics['unsupported_evidence_count']==0
        # Independently count saved public success; don't use audit labels as truth.
        ranks={tid:next((i+1 for i,r in enumerate(public[tid]) if r['doc_id'] in task['accepted_document_ids']),None)
               for tid,task in tasks.items() if task['answerability']=='answerable'}
        hit1=sum(r==1 for r in ranks.values());hit3=sum(r is not None and r<=3 for r in ranks.values())
        noanswer=[tid for tid,t in tasks.items() if t['answerability']=='unanswerable']
        assert hit1>=48 and hit3>=54 and len(noanswer)==12 and all(not public[t] for t in noanswer)
        assert all(r['doc_id'] in tasks[t]['accepted_document_ids'] for t in tasks for r in public[t])
        assert hit1==audit['public_metrics']['arms']['improved']['hit1_correct']
        assert hit3==audit['public_metrics']['arms']['improved']['hit3_correct']
        bykind={}
        for kind in sorted({t['kind'] for t in tasks.values() if t['answerability']=='answerable'}):
            tids=[t for t in ranks if tasks[t]['kind']==kind]
            h=sum(ranks[t] is not None and ranks[t]<=3 for t in tids)
            assert h*3>=len(tids)*2
            bykind[kind]={'hit3':h,'total':len(tids)}
        old={r['task_id']:r for r in rows(historical_trial_path(ROOT,dataset))}
        parity=sum(canon(paired[t][arm]['response']['data'])==canon(old[t][arm]['response']['data'])
                   for t in paired for arm in ('body','metadata'))
        assert parity==144
        cp=verify_test_provenance(ROOT,testpath,'search',inventory,codeset)
        sp=verify_test_provenance(ROOT,svcpath,'service',inventory,codeset)
        assert audit['tests']['sha256']==sha(testpath) and audit['service_tests']['sha256']==sha(svcpath)
        assert audit['tests']['source_provenance_sha256']==sha(cp) and audit['service_tests']['source_provenance_sha256']==sha(sp)
        checked.append({'dataset':dataset,'candidate':run_name,'bindings':bind,
            'audit_path':'reports/'+audit_name,'audit_sha256':sha(ROOT/'reports'/audit_name),
            'semantic_path':'reports/'+semantic_name,'semantic_sha256':sha(ROOT/'reports'/semantic_name),
            'input_files':len(inputs),'code_files':len(codeset),'all_gates_passed':True,
            'gate_names':sorted(audit['gates']),'public':{'hit1':hit1,'hit3':hit3,'denominator':60,'unanswerable_empty':12},
            'candidate_metrics':{k:audit['candidate_metrics']['arms']['improved'][k] for k in ('hit1_correct','hit3_correct')},
            'candidate_minimum':candidate_minimum(dataset,audit['public_metrics']['arms']),
            'form_direction_gate':audit['gates']['question_form_and_direction'],
            'per_kind_hit3':bykind,'semantic':metrics,'body_metadata_parent_data_equal':parity})
    known=verify_regressions(ROOT/'reports/known-errors-proof-01.json',checked[0]['bindings']['paired-results.jsonl'],sha(testpath),test_ids)
    assert len(known)==7
    print('Three exact run/input/code/audit/semantic bindings and432 baseline data responses verified.',flush=True)
    ledger=verify_prior_ledger(ROOT)
    originals=len(verify_inventory(ROOT.parents[1],ledger))
    assert originals==54894
    print('54894 original artifact byte/hash entries verified.',flush=True)
    parent=verify_generation_parent(ROOT,preservation=True)
    assert parent['files']==12625 and parent['expanded_files']==43
    assert parent['parent_search_tests']==parent_ids and parent['parent_service_tests']==parent_service_ids
    # Presence checks only; no fresh semantic file is opened.
    markers=['closure-code-seal.json','closure-holdout-first-open.json','closure-input-build.json',
             'closure-input-seal.json','closure-holdout-attempt.json','closure-holdout-audit-attempt.json']
    marker_state={name:(ROOT/'reports'/name).exists() for name in markers}
    assert not any(marker_state.values()),marker_state
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    out={'started_utc':started,'finished_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'known_blockers':[],
         'reviewer':'closure_spec_19','scope':'Final pre-fresh-evaluation spec verification only',
         'code_sha256':code,'code_file_count':len(code),'generation_contract':{'path':'reports/generation-contract-freeze.json','sha256':sha(ROOT/'reports/generation-contract-freeze.json'),'contract':contract},
         'search_tests':{'path':'reports/final-search-02/result.json','sha256':sha(testpath),'passed':len(test_ids),'inherited_ids':len(parent_ids),'added_ids':sorted(test_ids-parent_ids),
             'provenance_sha256':sha(ROOT/'reports/final-search-02/source-provenance.json'),'provenance_source_and_fixture_files':len(load(ROOT/'reports/final-search-02/source-provenance.json')['files'])},
         'service_tests':{'path':'reports/final-service-02/result.json','sha256':sha(svcpath),'passed':len(service_ids),'inherited_ids':len(parent_service_ids),
             'provenance_sha256':sha(ROOT/'reports/final-service-02/source-provenance.json'),'provenance_source_and_fixture_files':len(load(ROOT/'reports/final-service-02/source-provenance.json')['files'])},
         'inherited_test_sources':inherited,'development':checked,
         'known_regression_proof':{'path':'reports/known-errors-proof-01.json','sha256':sha(ROOT/'reports/known-errors-proof-01.json'),'passed_cases':known},
         'preservation':{'prior_files':originals,'parent09_files':parent['files'],'total_files':originals+parent['files'],
             'prior_fixed_ledger_sha256':sha(ROOT/'reports/prior-artifact-ledger.json'),'parent09_fixed_ledger_sha256':sha(ROOT/'reports/parent09-artifact-ledger.json'),
             'parent09_exact_file_inventory_and_source_input_seals':True,'expanded_exact_input_files':parent['expanded_files']},
         'future_marker_presence':marker_state,'new_test_or_service_runs':0,'fresh_holdout_semantics_read':False}
    write(REPORT/'verification.json',out)
    print(json.dumps({'passed':True,'code_files':len(code),'tests':[len(test_ids),len(service_ids)],'preserved':originals+parent['files'],
         'development':[{'dataset':r['dataset'],'public':r['public'],'candidate_metrics':r['candidate_metrics'],'form':r['form_direction_gate']} for r in checked],
         'verification_sha256':sha(REPORT/'verification.json')},ensure_ascii=False))

if __name__=='__main__':main()
