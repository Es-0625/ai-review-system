from pathlib import Path
import hashlib,json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORKSPACE=ROOT.parents[1]
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
baseline=load(HERE/'copied-before.json');protected=load(HERE/'protected-before.json');product=load(HERE/'product-changes.json');detail=load(HERE/'detail-changes.json')
changed=[];source_bytes=0
for row in protected['files']:
 source_bytes+=row['bytes']
 try:b=ext(WORKSPACE/row['path']).read_bytes();same=sha(b)==row['sha256'] and len(b)==row['bytes']
 except OSError:same=False
 if not same:changed.append(row['path'])
allowed={r['path']:('before-product',r) for r in product['changed_files']}
allowed.update({r['path']:('before-detail',r) for r in detail['changed_files']})
metadata=['records/copy-completion.json','records/preparation-dependencies.json'];differences=[];unexpected=[];backup_bad=[];policy=0
for row in baseline['files']:
 rel=row['path'];p=ROOT/rel;b=ext(p).read_bytes()
 if rel.startswith(('candidate/v08/','plan-v08/')):policy+=1
 if sha(b)==row['sha256']:continue
 differences.append(rel)
 if rel in allowed:
  folder,entry=allowed[rel]
  if sha(b)!=entry['after_sha256'] or entry['before_sha256']!=row['sha256']:unexpected.append(rel)
  if sha(ext(HERE/folder/rel).read_bytes())!=row['sha256']:backup_bad.append(rel)
 elif rel in metadata:
  if sha((HERE/'before'/p.name).read_bytes())!=row['sha256']:backup_bad.append(rel)
 else:unexpected.append(rel)
result={'status':'passed' if not changed and not unexpected and not backup_bad and len(differences)==15 else 'failed','scope':protected['scope'],'selected_original_files':len(protected['files']),'selected_original_bytes':source_bytes,'original_changes':changed,'copied_baseline_files':len(baseline['files']),'copy_changed_paths':differences,'product_changed_files':2,'diagnostic_changed_files':11,'location_metadata_changes':2,'unexpected_copy_changes':unexpected,'backup_mismatches':backup_bad,'policy_v08_and_plan_files_unchanged':policy,'whole_workspace_audit':False}
put(HERE/'preservation-check.json',result);assert result['status']=='passed'
focus=load(HERE/'focused-run-01/summary.json');storage=load(HERE/'storage-run-01/summary.json');t02=load(HERE/'t02-run-01/summary.json');analysis=load(HERE/'t02-analysis.json');unit=load(HERE/'detail-check-01/summary.json');lock=load(HERE/'product-code-lock.json')
assert focus['status']==storage['status']=='passed_local_group' and focus['candidate_sha256']==storage['candidate_sha256']==lock['sha256']
assert len(unit['checks'])==11 and all(c['passed'] for c in unit['checks']) and len(analysis['checks'])==41 and all(c['passed'] for c in analysis['checks'])
product_files={r['path']:r for r in lock['files']};restoration=[]
# The exact non-diagnostic product source is still recoverable without altering
# this measured working copy or its raw output.
for row in detail['changed_files']:
 rel=row['path'];snapshot=product_files.get(rel) or product_files.get(rel.removeprefix('candidate/'))
 if snapshot is None:raise AssertionError('Product snapshot path missing '+rel)
 backup=HERE/'before-detail'/rel
 assert sha(backup.read_bytes())==snapshot['sha256']
 restoration.append({'path':rel,'source_backup':backup.relative_to(ROOT).as_posix(),'sha256':snapshot['sha256']})
put(HERE/'product-restoration-map.json',{'product_sha256':lock['sha256'],'instructions':'Apply these original product bytes to a NEW copy only; omit diagnostic-only detail-observer module. Keep this measured copy and raw failures unchanged.','restore_files':restoration,'omit_diagnostic_added_file':'candidate/test/support/detail-observer-v01.mjs'})
summary={'schema_version':'N05-CANCEL-DETAIL-EVIDENCE-0.1','date':'2026-12-12','timezone':'Asia/Seoul','M1_complete':False,'stage':'N05-P3','semantic_policy':'0.8','other_policy':'0.5','product_change':'already_aborted_signal_blocks_worker_creation_in_preflight_and_monitor_entry','product_candidate_sha256':lock['sha256'],'diagnostic_candidate_sha256':t02['candidate_sha256'],'product_local_checks':{'focused':focus['passed'],'storage':storage['passed'],'total':focus['passed']+storage['passed'],'failed':focus['failed']+storage['failed'],'cancelled':focus['cancelled']+storage['cancelled'],'new_boundary_tests':9,'same_product_code_both_groups':True,'full_suite':False},'diagnostic_observer_checks':{'passed':11,'total':11},'diagnostic_syntax_checks':{'passed':12,'total':12},'analysis_checks':{'passed':41,'total':41},'t02':{'executions':1,'passed':t02['passed'],'failed':t02['failed'],'cancelled':t02['cancelled'],'timeout_ms':45000,'root_reads':analysis['root_reads'],'root_seconds':analysis['root_inclusive_ms']/1000,'outer_phase_read_seconds':analysis['outer_phase_read_ms']/1000,'stages':analysis['aggregate_stages'],'cancellation':analysis['cancellation'],'automatic_retry':False,'input_assertions_and_timeout_unchanged':True,'legacy_path_version':'controller-v05/meaning0.5_shared_mechanics_not_live_meaning0.8'},'preservation':result,'actual_model_calls':0,'actual_environment_or_transport_probes':0,'full_suite_rerun':False,'new_full_proof':None,'protection':{'R3_B_future_proposal':'undetermined','R3_B_future_intent':'recognized','R3_B_transformation':'preparation_only','physical_identity':'open','blocks_current':False,'scope':'no_merge_no_delete','approval_ids_only':['DEC01','DEC02','DEC03'],'approval_expanded':False,'user_final_semantic_review':'not_run'},'next_actual_evaluation_ready':False,'prior_phase_result':{'passed':3,'cancelled':7,'post_abort_worker_creation':1,'unchanged':True},'prior_full_suite':{'files':119,'passed':1790,'failed':0,'cancelled':10,'status':'not_passed','unchanged':True},'next_change_candidate':'one_independent_read_scoped_verified_immutable_plan_context_no_cross_run_cache','next_change_implemented':False,'limits':analysis['limits']}
put(ROOT/'cancel-evidence-summary-v01.json',summary)
print(json.dumps({'preservation':{k:result[k] for k in ['status','selected_original_files','selected_original_bytes','policy_v08_and_plan_files_unchanged']},'product_local_passed':summary['product_local_checks']['total'],'t02_cancelled':t02['cancelled'],'restoration_files':len(restoration)},ensure_ascii=False))
