from pathlib import Path
import hashlib,json,sys
sys.stdout.reconfigure(encoding='utf-8')
here=Path(__file__).resolve().parents[1]; records=here/'records'
read=lambda name:json.loads((records/name).read_text(encoding='utf-8'))
audit=read('read-only-result-audit.json'); derived=read('derived-analysis.json')
preserved=read('protected-after.json'); binding=read('run-binding.json')
root=Path(binding['ROOT']); run=Path(binding['directory'])
assert audit['status']=='passed_read_only_audit' and preserved['status']=='passed'
assert derived['planned']==18 and derived['actual_model_calls']==5
assert (derived['valid'],derived['failed'],derived['unavailable'],derived['not_run'])==(4,1,0,13)
def artifact(path,base):
    data=path.read_bytes()
    return {'path':path.relative_to(base).as_posix(),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
def desc(ref):
    path=Path(ref['record_ref'])
    base,label=(root,'implementation_root') if path.is_relative_to(root) else (here,'evaluation_root')
    return {'base':label,'path':path.relative_to(base).as_posix(),'sha256':ref['sha256'],'bytes':ref['bytes']}
observed={row['source']:row for row in audit['observations']}
rows=[]
for row in derived['rows']:
    item={k:row[k] for k in ['batch','source','slot','status','validity','actual_model_calls']}
    if row['actual_model_calls']==1:
        checked=observed[row['source']]
        item.update({k:checked[k] for k in ['relationship','policy','decision_count','matched_decisions','mismatched_candidates','group_mismatches','runtime_cleanup','source_auth_unchanged']})
        item.update({'adopted':row['validity']=='passed','profile':row['profile'],'unadopted_raw_profile':row['raw_profile'] if row['validity']!='passed' else None,'applied_decisions':row['applied_decisions'],'raw_response':row['raw_response'],'validation':row['validation'],'subjects':row['subjects']})
    rows.append(item)
stages=[]
for name in ['EP01-probe','EP01-inspect','EP01-batch']:
    s=read(name+'-summary.json')
    item={k:s[k] for k in ['stage','batch','finished_at','child_exit_code','child_signal','child_error','parse_error','status','validity','actual_model_calls']}
    item['stdout']=desc(s['stdout']);item['stderr']=desc(s['stderr'])
    if s.get('artifact'):item['artifact']=desc(s['artifact'])
    if s.get('environmentEvidenceRef'):item['environment_evidence']=desc(s['environmentEvidenceRef'])
    stages.append(item)
out={
 'schema_version':'N05-S06-ACTUAL-EVIDENCE-0.1','client_date':'2026-12-11','timezone':'Asia/Seoul',
 'scope':'fixed_D11_outputs_M07_and_other_assessment_not_new_report_generation',
 'candidate_sha256':audit['candidate_sha256'],'model_settings':binding['model_settings'],
 'implementation_root':'ai-review-implementations/2026-12-11-n05-live-v01',
 'evaluation_root':'ai-review-evaluations/2026-12-11-n05-s06-live-v01',
 'run_directory':run.relative_to(root).as_posix(),
 'local_proof':{'previous_passed_tests_reverified':1519,'previous_test_files':97,'full_tests_rerun_this_turn':0,'code_unchanged':True},
 'probe':{'status':audit['probe']['status'],'actual_model_calls':0,'spawn_count':1,'checks_count':len(audit['probe']['checks']),'all_checks_passed':all(c['status']=='passed' for c in audit['probe']['checks'])},
 'counts':{k:derived[k] for k in ['planned','actual_model_calls','generation_model_calls','valid','failed','unavailable','not_run','complete_groups']},
 'expected_comparison':audit['expected_comparison'],
 'consistency':{'complete_groups':0,'planned_groups':6,'status':'unassessed','is_accuracy_rate':False},
 'stages':stages,'rows':rows,
 'approval':{'applied_observations':4,'existing_distinct_user_decisions':3,'expanded':False,'new_user_final':'not_run','whole_M07_user_final':'not_run','R3_B_existing_approved_status':'unchanged'},
 'R3_B':{'raw_protection_observations':1,'valid_adopted_repeats':0,'proposal':'undetermined','transformation':'preparation_only','intent':'recognized','identity':'open','identity_blocks':False,'identity_scope':'no_merge_no_delete','new_other_candidates_user_final':'not_run'},
 'preservation':preserved,
 'local_analysis_artifacts':[artifact(records/n,here) for n in ['derived-analysis.json','read-only-result-audit.json','protected-before.json','protected-after.json']],
 'automatic_retries':0,'late_batches_started':False,'original_verdicts_replaced':0,'M1_complete':False,'next_actual_evaluation_ready':False,
 'semantic_review':{'fixed_expectation_authority':'AI_development_expectation','fixed_expectation_user_final':'not_run','OC-0015':'relevance_boundary_concern','OC-0034':'actual_supported_expected_needs_review','final_user_confirmation':'not_run'},
 'limitations':['No complete three-repeat group','Expected-table agreement is not semantic accuracy','Failed R3-B is not adopted','Catalog omissions and future-dependency positive coverage not established','Historical mid-file termination cause unresolved','Whole 72/control12/independent-data evaluation not performed','Raw records and private expected tables excluded from public archive']
}
assert out['expected_comparison']['observed_decisions']==165
assert out['expected_comparison']['matched_decisions']==163
target=here/'actual-evidence-summary-v01.json'
with target.open('x',encoding='utf-8',newline='\n') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':'written','file':target.name,'counts':out['counts'],'raw_response_hashes':len(observed),'preserved_files':preserved['file_count']},ensure_ascii=False))
