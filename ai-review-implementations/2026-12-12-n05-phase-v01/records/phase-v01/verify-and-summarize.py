from pathlib import Path
import json,hashlib,re,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORKSPACE=ROOT.parents[1]
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,d):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write('\n')
before=load(HERE/'protected-before.json');copy=load(HERE/'copied-before.json');instrument=load(HERE/'instrumentation-manifest.json')
changed=[];original_bytes=0
for row in before['files']:
    p=WORKSPACE/row['path'];original_bytes+=row['bytes']
    try:b=ext(p).read_bytes();same=len(b)==row['bytes'] and sha(b)==row['sha256']
    except OSError:same=False
    if not same:changed.append(row['path'])
edits={r['path']:r for r in instrument['changed_files']};metadata={'records/copy-completion.json','records/preparation-dependencies.json'}
copy_changes=[];unexpected=[];backups_bad=[];policy_count=0
for row in copy['files']:
    p=ROOT/row['path'];b=ext(p).read_bytes();same=sha(b)==row['sha256']
    if row['path'].startswith(('candidate/v08/','plan-v08/')):policy_count+=1
    if not same:
        copy_changes.append(row['path'])
        if row['path'] in edits:
            e=edits[row['path']]
            if sha(b)!=e['after_sha256'] or e['before_sha256']!=row['sha256']:unexpected.append(row['path'])
            backup=HERE/'before-instrumentation'/row['path']
        elif row['path'] in metadata:backup=HERE/'before-copy-metadata'/p.name
        else:unexpected.append(row['path']);continue
        if sha(ext(backup).read_bytes())!=row['sha256']:backups_bad.append(row['path'])
preserve={'status':'passed' if not changed and not unexpected and not backups_bad else 'failed','scope':before['scope'],'selected_original_files':len(before['files']),'selected_original_bytes':original_bytes,'original_changes':changed,'copied_baseline_files':len(copy['files']),'allowed_copy_changes':copy_changes,'expected_instrumented_changes':15,'expected_location_metadata_changes':2,'unexpected_copy_changes':unexpected,'backup_mismatches':backups_bad,'v08_policy_and_plan_files_unchanged':policy_count,'whole_workspace_rehashed':False,'prior_18504_file_check_is_historical':True}
put(HERE/'preservation-check.json',preserve)
a=load(HERE/'measurement-analysis.json');run=load(HERE/'fixed-run-v01/summary.json');unit_dir=next(p for p in HERE.glob('observer-check-*') if (p/'summary.json').exists());unit=load(unit_dir/'summary.json')
streams=[]
for desc in a['traces']['streams']:
    p=HERE/'fixed-run-v01/traces'/desc['file'];b=p.read_bytes();assert sha(b)==desc['sha256']
    rows=[json.loads(line) for line in b.decode('utf-8').splitlines() if line]
    streams.append(rows)
checks=[]
def check(name,condition):checks.append({'name':name,'passed':bool(condition)})
check('preservation',preserve['status']=='passed' and len(copy_changes)==17)
check('fixed_counts',a['counts']=={'selected':10,'passed':3,'cancelled':7,'failed':0} and run['passed']==3 and run['cancelled']==7 and run['failed']==0)
check('stable_measured_code',run['candidate_sha256']==run['candidate_sha256_after'])
check('spec_tap_match',run['count_match'] and run['test_count']==10)
check('no_collection_intervention_or_retry',run['intervention'] is None and not run['automatic_retry'])
check('all_trace_records_integrity',a['traces']['record_integrity']=='passed' and not a['traces']['errors'])
missing_worker_stream=[];workers=0;exits=0
for c in a['cases']:
    rows=next(s for s in streams if s[0]['main_thread'] and any(r['stage']=='test.enter' and r['test_id']==c['case_id'] for r in s))
    rows=[r for r in rows if r['test_id']==c['case_id']]
    ended=[r for r in rows if r['type']=='span_end']
    for stage in c['main_stages']:
        current=[r for r in ended if r['stage']==stage['stage']]
        check(c['case_id']+':'+stage['stage']+':count_sum',len(current)==stage['completed_count'] and abs(sum(r['duration_ms'] for r in current)-stage['inclusive_sum_ms'])<0.00001)
    created=[r for r in rows if r['stage']=='worker.created'];closed=[r for r in rows if r['stage']=='worker.exit'];workers+=len(created);exits+=len(closed)
    for r in created:
        if not any(s[0]['pid']==r['pid'] and s[0]['thread_id']==r['meta']['worker_thread_id'] for s in streams):missing_worker_stream.append({'case_id':c['case_id'],'pid':r['pid'],'worker_thread_id':r['meta']['worker_thread_id'],'exit_observed':any(e['meta']['worker_thread_id']==r['meta']['worker_thread_id'] for e in closed),'internal_timing':'unavailable'})
    check(c['case_id']+':same_as_prior_serial',c['verdict']['status']==c['prior_serial_status'])
check('parent_observed_all_worker_exits',workers==exits==21 and all(not c['cleanup_observation']['workers_missing_exit'] for c in a['cases']))
check('missing_worker_streams_explicit',len(missing_worker_stream)==2 and all(r['exit_observed'] for r in missing_worker_stream))
check('no_model_or_probe',run['actual_model_calls']==run['actual_environment_or_transport_probes']==0 and run['new_full_proof'] is None)
check('no_trace_write_error_markers',not re.search('N05_PHASE_TRACE_(UNAVAILABLE|WRITE_FAILED)',(HERE/'fixed-run-v01/raw.stderr.txt').read_text(encoding='utf-8')))
verification={'status':'passed' if all(c['passed'] for c in checks) else 'failed','check_count':len(checks),'checks':checks,'meaning_accuracy_established':False,'test_outcomes_replaced':False,'missing_worker_internal_streams':missing_worker_stream}
put(HERE/'analysis-cross-check.json',verification)
assert verification['status']=='passed'
tap=(HERE/'fixed-run-v01/raw.tap').read_text(encoding='utf-8');duration=float(re.search(r'^# duration_ms ([0-9.]+)',tap,re.M).group(1))
metrics=[]
for c in a['cases']:
    def stage(n):return next((s for s in c['main_stages'] if s['stage']==n),None)
    evidence=stage('evidence.read_batch');fixture=stage('fixture.isolated_total') or stage('fixture.create')
    metrics.append({'case_id':c['case_id'],'test_name':c['name'],'source_file':c['file'],'timeout_ms':c['timeout_ms'],'prior_serial_status':c['prior_serial_status'],'current_status':c['verdict']['status'],'tap_duration_ms':c['verdict']['duration_ms'],'fixture_ms':fixture['inclusive_sum_ms'] if fixture else None,'evidence_reads':evidence['completed_count'] if evidence else 0,'evidence_read_inclusive_ms':evidence['inclusive_sum_ms'] if evidence else 0,'signal_lag_from_nominal_ms':c['timeout_observation']['signal_lag_from_nominal_ms'],'abort_to_cleanup_end_ms':c['cleanup_observation']['abort_to_cleanup_end_ms'],'workers_created':c['cleanup_observation']['workers_created'],'worker_exits_observed':c['cleanup_observation']['workers_exit_observed'],'worker_streams':c['worker_trace_count'],'main_trace_coverage':c['main_coverage']})
out={'schema_version':'N05-PHASE-EVIDENCE-0.1','date':'2026-12-12','timezone':'Asia/Seoul','M1_complete':False,'stage':'N05-P3','task_status':'measurement_and_diagnosis_complete_not_product_fix','semantic_policy':'0.8','other_policy':'0.5','candidate_sha256':run['candidate_sha256'],'candidate_sha256_after':run['candidate_sha256_after'],'source_candidate_sha256':'f32eaee6b410747281d7bb777ed1a586c9577451f71e059ff9c5235bf959e47e','observer_checks':{'passed':17,'total':17,'intentional_cancelled_controls':2,'product_regression':False},'syntax_checks':{'passed':17,'total':17},'fixed_diagnostic':{'selection':10,'files':5,'repetitions':1,'file_concurrency':1,'passed':run['passed'],'failed':run['failed'],'cancelled':run['cancelled'],'skipped':run['skipped'],'todo':run['todo'],'duration_ms':duration,'measurement_status':run['status'],'test_status':run['test_status'],'verdicts_same_as_prior_serial':10,'retry':False,'process_cleanup_intervention':False},'trace_integrity':{'streams':a['traces']['count'],'valid_streams':24,'main_complete':5,'worker_partial':19,'censored_spans':sum(len(c['censored']) for c in a['cases']),'workers_created':workers,'worker_exits_observed':exits,'workers_without_internal_stream':len(missing_worker_stream),'internal_trace_coverage_complete':False},'analysis_cross_checks':{'passed':len(checks),'total':len(checks),'status':verification['status']},'preservation':preserve,'cases':metrics,'actual_model_calls':0,'actual_environment_or_transport_probes':0,'full_119_file_rerun':False,'new_full_proof':None,'prior_full_suite':{'files':119,'total':1800,'passed':1790,'failed':0,'cancelled':10,'status':'not_passed','source_unchanged':True},'protection':{'R3_B_future_proposal':'undetermined','R3_B_future_intent':'recognized','R3_B_transformation':'preparation_only','R3_B_physical_identity':'open','R3_B_identity_blocks_current':False,'scope':'no_merge_no_delete','approval_ids_only':['DEC01','DEC02','DEC03'],'approval_expanded':False,'user_final_semantic_review':'not_run','policy_files_changed':0},'next_actual_evaluation_ready':False,'limits':a['limits']+['Two Workers have parent creation/exit observations but no internal trace; no internal execution duration is inferred.','Initial runner inspectPreparation passed outside traced tests; its elapsed time is not measured.','Twenty-four valid trace streams do not mean complete Worker timing coverage.','This source selection is not a whole-workspace preservation audit.']}
put(ROOT/'phase-evidence-summary-v01.json',out)
print(json.dumps({'preservation':{k:preserve[k] for k in ['status','selected_original_files','selected_original_bytes','v08_policy_and_plan_files_unchanged']},'analysis_checks':len(checks),'worker_streams_unavailable':missing_worker_stream,'fixed_duration_ms':duration},ensure_ascii=False))
