from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01'
def read(p):return json.loads(p.read_text('utf-8'))
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,x):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
checks=[('preparation','green-preparation-v02',20),('integration','green-integration-v01',3),('prepared','green-prepared-v01',3)];rows=[]
for role,phase,n in checks:
 d=H/'checks'/phase;s=read(d/'summary.json');assert s['status']=='passed';assert s['counts']=={'tests':n,'pass':n,'fail':0,'cancelled':0,'skipped':0,'todo':0}
 for x in read(d/'plan.json')['source_bindings']:assert desc(Path(x['record_ref']))==x
 rows.append({'suite':role,'phase':phase,'tests':n,'pass':n,'actual_model_calls':s['actual_model_calls'],'summary':desc(d/'summary.json')})
pre=read(H/'preservation-before.json');changed=[x['record_ref'] for x in pre['records'] if not Path(x['record_ref']).is_file() or desc(Path(x['record_ref']))!=x];assert not changed,changed
own=[*read(B/'source-files.json'),'source-manifest.json','source-descriptor.json'];tested={'schema_version':'M1-TESTED-SOURCES-0.1','files':[{'path':n,**{k:v for k,v in desc(B/n).items() if k!='record_ref'}} for n in own]};put(H/'tested-sources-v01.json',tested)
ref=read(B/'run-v01/probe-result-ref.json');probe=read(Path(ref['record_ref']));assert probe['status'] in ['passed','unavailable'];assert probe['model_evaluation_authorized'] is False and probe['model_evaluation_status']=='not_run';assert probe['actual_model_calls'] in [0,None]
if probe['status']=='passed':assert probe['actual_model_calls']==0
for k,v in limits.items():assert probe[k]==v
exit=read(H/'actual-preflight-v01/exit.json');assert exit['launches']==1 and exit['automatic_retries']==0 and exit['exit_code']==0
transport=read(Path(probe['transport']['record_ref'])) if probe['transport'] else {};runtime=read(Path(probe['runtime_observation']['record_ref'])) if probe['runtime_observation'] else {}
for name in ['probe-control.json','evaluation-control.json']:
 c=read(B/'run-v01'/name);assert c['action']=='pause' and c['authorized'] is False
assert not (B/'run-v01/evaluation-authorization.json').exists();assert not (B/'run-v01/evaluation').exists();assert not (B/'run-v01/bound').exists()
v={'status':'passed','source_records_checked':pre['count'],'changed_original_sources':0,'tested_source_files':len(own),'total_local_checks':26,'actual_model_calls':probe['actual_model_calls'],'old_counts':pre['old_counts'],**limits};put(H/'verification-summary-v01.json',v)
observation={'status':probe['status'],'result':ref,'actual_model_calls':probe['actual_model_calls'],'probe_launch_attempts':1,'app_server_spawn_count':transport.get('spawn_count'),'turn_start_dispatch_count':transport.get('turn_start_dispatch_count'),'automatic_retries':0,'error':probe['error'],'runtime':runtime.get('runtime'),'isolation':{k:runtime.get('isolation',{}).get(k) for k in ['source_auth_unchanged','cleanup_status','access_expiry_checked','refresh_credential_copied','config_copied']} if runtime.get('isolation') else None,'owned_process':{k:transport.get('owned_process',{}).get(k) for k in ['exit_observed','close_observed']},'model_evaluation_authorized':False,'model_evaluation_status':'not_run',**limits};put(H/'preflight-observation-v01.json',observation)
result={'status':'completed_preflight_scope' if probe['status']=='passed' else 'completed_with_preflight_unavailable','new_package':str(B),'local_suites':rows,'total_local_checks':26,'source_files':len(read(B/'source-manifest.json')['files']),'historical_role_checks_rerun':False,'source_binding_is_not_statement_coverage':True,'preflight':observation,'actual_model_calls':probe['actual_model_calls'],'actual_model_accuracy':'not_evaluated','actual_model_consistency':'not_evaluated','live_evaluation_authorized':False,'old_counts':pre['old_counts'],'closed_probe_control':{'action':'pause','authorized':False},'evaluation_control':{'action':'pause','authorized':False},'user_semantic_items_pending':5,'narrow_regression_live_plan':'not_yet_fixed',**limits};put(H/'results-v01.json',result)
print(json.dumps({'status':result['status'],'local_checks':26,'preflight':probe['status'],'model_calls':probe['actual_model_calls'],'originals_preserved':pre['count'],'error':probe['error']},ensure_ascii=False))
