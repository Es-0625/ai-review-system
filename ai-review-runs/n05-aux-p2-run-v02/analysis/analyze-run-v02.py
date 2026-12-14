"""Read preserved actual outputs; do not replay tests or change verdicts."""
from pathlib import Path, PureWindowsPath
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import json,hashlib,os

root=Path(__file__).resolve().parents[1];workspace=root.parents[1];records=root/'records/run-v02'
base=workspace/'ai-review-implementations/n05-aux-p2-v02'
run=base/'records/p2-v02/process-run-01'
def ext(p):
 s=str(p.resolve());return Path(s if s.startswith('\\\\?\\') else '\\\\?\\'+s) if os.name=='nt' else p
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(ext(p).read_text('utf-8'))
def write(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def fp(p,relative):
 b=ext(p).read_bytes();return {'path':p.relative_to(relative).as_posix(),'sha256':sha(b),'bytes':len(b)}
def verify(r):
 b=ext(workspace/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256'],r['path']
originals=read(records/'preservation-before.json')
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(verify,originals['files']))
for a in originals['aliases']:
 p=workspace/a['path'];assert (p.is_symlink() or p.is_junction()) and os.readlink(p)==a['target']
coordinates=read(records/'run-coordinates.json');plan=read(base/coordinates['plan']['path'])
assert sha((base/coordinates['plan']['path']).read_bytes())==coordinates['plan']['sha256']
for row in plan['required_files']:
 b=(base/row['path']).read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'],row['path']
actual_sources=sorted(f.relative_to(base).as_posix() for part in ['candidate','reference'] for f in (base/part).rglob('*') if f.is_file())
assert actual_sources==sorted(r['path'] for r in plan['required_files'])
for runtime in [plan['node'],plan['python'],plan['support_image']]:assert sha(Path(runtime['path']).read_bytes())==runtime['sha256']
authorization=read(base/coordinates['authorization']['path'])
assert sha((base/coordinates['authorization']['path']).read_bytes())==coordinates['authorization']['sha256']
assert sha((workspace/authorization['source_ref']).read_bytes())==authorization['source_sha256']
assert authorization['approved'] is True and authorization['plan_sha256']==coordinates['plan']['sha256']
assert authorization['case_ids']==plan['case_ids'] and authorization['repeats_per_case']==1
summary=read(run/'summary.json')
assert summary['evidence_origin']=='actual_local_process_execution'
assert summary['actual_model_calls']==0 and summary['automatic_retries']==0 and summary['unconfirmed_case_starts']==0
assert summary['P3']==summary['P4']==summary['user_final_semantic_review']=='not_run'
assert summary['R3_B']=='undetermined' and summary['approval_ids_only']==['DEC01','DEC02','DEC03']
assert summary['approval_expanded'] is False and summary['full_proof_issued'] is False and summary['M1']=='incomplete'
outcomes={x['case_id']:x for x in summary['outcomes']};case_rows=[];reference_rows=[];unique_refs={}
for result in summary['results']:
 cid=result['case_id'];d=run/cid
 if result['actual_status']=='not_run':
  assert not d.exists() and cid not in outcomes
  case_rows.append({'case_id':cid,'execution_status':'not_run','external_status':'not_run','reason':result['reason'],'evidence_files':0})
  continue
 j=read(d/'job-summary.json');c=read(d/'collected.json');report=read(d/'case-result.json');outer=read(d/'outer-assessment.json')
 assert j==c['job'] and result['actual_status']==outer['status']==outcomes[cid]['status']
 assert {k:v for k,v in outer.items() if k!='case_result_sha256'}==outcomes[cid]
 assert sha((d/'case-result.json').read_bytes())==outer['case_result_sha256']
 for origin,refs in [('collector',c['raw']),('outer',outer['evidence_raw'])]:
  for ref in refs:
   file=(d/ref['path']).resolve();assert file.is_relative_to(d.resolve())
   b=file.read_bytes();assert len(b)==ref['bytes'] and sha(b)==ref['sha256'],str(file)
   key=cid+'/'+ref['path'];assert key not in unique_refs or unique_refs[key]==ref['sha256']
   unique_refs[key]=ref['sha256'];reference_rows.append({'origin':origin,'case_id':cid,**ref})
 env=[]
 for stage in ['controller','helper_received','root','host']:
  trace=read(d/('environment-'+stage+'.json'));shape=trace['actual'];keys=shape['keys']
  assert keys==sorted(set(keys)) and all(k==k.upper() for k in keys)
  assert sha(json.dumps(keys,ensure_ascii=False,separators=(',',':')).encode())==shape['key_names_sha256']
  assert shape==plan['environment_contract']['stages'][stage]
  assert trace['run_id']==j['run_id'] and trace['shard_id']==cid and trace['plan_sha256']==coordinates['plan']['sha256']
  assert trace['status']=='passed' and trace['added_keys']==trace['removed_keys']==[] and trace['values_recorded'] is False
  env.append({'stage':stage,'status':trace['status'],'key_count':len(keys),'key_names_sha256':shape['key_names_sha256'],'added_key_count':0,'removed_key_count':0})
 assert report['environment_trace']['sha256']==sha((d/report['environment_trace']['path']).read_bytes())
 assert report['host_assertions']=='passed' and report['phase']=='complete' and report['actual_model_calls']==0
 images=Counter(PureWindowsPath(p['image']).name.lower() if p.get('image') else 'unknown' for p in j['processes'])
 process_rows=[];events=[json.loads(line) for line in (d/'job-events.jsonl').read_text('utf-8').splitlines()]
 for i,p in enumerate(j['processes']):
  known=bool(p.get('image') and p.get('creation_filetime') and p.get('image_identity',{}).get('status')=='verified' and p.get('in_owned_job') is True)
  created=[e for e in events if e['event']=='process_created' and e['pid']==p['pid']]
  exited=[e for e in events if e['event']=='process_exited' and e['pid']==p['pid']]
  assert len(created)==len(exited)==1 and p['created_ms']==created[0]['t_ms'] and p['exit_ms']==exited[0]['t_ms']
  if known:
   pin=plan['node'] if PureWindowsPath(p['image']).name.lower()=='node.exe' else plan['support_image']
   assert os.path.normcase(p['image'])==os.path.normcase(pin['path']) and p['image_identity']['sha256']==pin['sha256']
  process_rows.append({'entry':i+1,'image_name':PureWindowsPath(p['image']).name.lower() if p.get('image') else None,
   'identity_evidence':'established' if known else 'not_established','recorded_in_owned_job':p.get('in_owned_job'),
   'image_identity_status':p.get('image_identity',{}).get('status'),'creation_identity_present':p.get('creation_filetime') is not None,
   'exit_code':p.get('exit_code'),'exit_observation':p.get('exit_observation'),
   'created_event_seq':created[0]['seq'],'exit_event_seq':exited[0]['seq'],
   'notification_recorded_delta_ms':p['exit_ms']-p['created_ms'],
   'delta_is_process_lifetime':False,'raw_membership_false_is_api_successful_negative':False if not known else None})
 transport=None
 if cid=='R03':
  invocation=read(d/'artifacts/invocation.json');messages=[json.loads(s) for s in (d/'artifacts/stdin.raw.jsonl').read_text('utf-8').splitlines() if s.strip()]
  dispatches=sum(x.get('method')=='turn/start' for x in messages)
  assert invocation['executable']==plan['node']['path']
  assert Path(invocation['args'][0]).resolve()==(base/'candidate/auxiliary-p2-v01/fixtures/appserver.mjs').resolve()
  assert dispatches==report['transport']['turn_start_dispatch_count']==0 and report['transport']['spawn_count']==1
  assert report['transport']['status']=='failed' and report['controls']==['sent'] and report['close']['signal']=='SIGTERM'
  transport={'target':'pinned local authored appserver fixture','model_execution':False,'process_spawn_count':1,
   'stdin_methods':[x.get('method') for x in messages],'turn_start_dispatch_count':dispatches,'status':report['transport']['status'],
   'expected_negative_transport_result':True,'before_dispatch_gate_reached':True,'controls':report['controls'],
   'child_close':{'code':report['close']['code'],'signal':report['close']['signal']},'model_configuration_is_not_model_execution':True}
 relevant=['input.json','job-config.json','job-summary.json','job-events.jsonl','collected.json','case-result.json','outer-assessment.json','raw.spec.txt','raw.stderr.txt','native-events.jsonl']
 case_rows.append({'case_id':cid,'execution_status':'started_once','external_status':outer['status'],'external_errors':outer['errors'],
  'native_counts':c['counts'],'collection_status':c['status'],'collection_errors':[e['code'] for e in c['errors']],
  'host_assertions':report['host_assertions'],'case_phase':report['phase'],'case_failure':outer['case_failure'],
  'environment_status':outer['environment_status'],'environment_stages':env,
  'role_status':outer['process_roles']['status'],'role_errors':outer['process_roles']['errors'],
  'reported_role_candidate_counts':outer['process_roles']['counts'],'role_candidate_counts_are_not_verification':True,
  'job_total_processes':j['total_processes'],'observed_image_counts':dict(sorted(images.items())),
  'identity_evidence_established':sum(p['identity_evidence']=='established' for p in process_rows),
  'identity_evidence_missing':sum(p['identity_evidence']=='not_established' for p in process_rows),'process_entries':process_rows,
  'job_status':j['status'],'job_complete':j['owned_tree_observation_complete'],'job_quiescent':j['quiescent'],'job_active_processes':j['active_processes'],
  'job_intervention_count':len(j['interventions']),'job_errors':j['errors'],'safety':outer['safety'],'requires_stop':outer['requires_stop'],
  'case_result_present':True,'outer_assessment_present':True,'transport':transport,
  'max_listeners_warning_count':(d/'raw.stderr.txt').read_text('utf-8').count('MaxListenersExceededWarning'),
  'collector_raw_references_verified':len(c['raw']),'outer_raw_references_verified':len(outer['evidence_raw']),
  'private_evidence_fingerprints':[fp(d/n,d) for n in relevant]} )

started=[r for r in case_rows if r['execution_status']=='started_once'];deferred=[r for r in case_rows if r['execution_status']=='not_run']
assert len(started)==summary['actual_reproduction_cases_started']==summary['actual_reproduction_cases_requested']==3
assert [r['case_id'] for r in started]==['R01','R02','R03'] and [r['case_id'] for r in deferred]==['R04','R05','R06','R07','R08']
assert summary['stop_reason']=='preflight_or_binding_failure' and started[-1]['requires_stop'] is True
files=[]
for d,dirs,names in os.walk(run,followlinks=False):
 for n in dirs:
  p=Path(d)/n;assert not p.is_symlink() and not p.is_junction()
 for n in names:
  p=Path(d)/n;assert not p.is_symlink();files.append(fp(p,workspace))
sealed=files+[fp(base/coordinates['authorization']['path'],workspace),fp(workspace/authorization['source_ref'],workspace)]
write(records/'actual-run-seal.json',{'scope':'actual run and exact execution authorization','files':sorted(sealed,key=lambda r:r['path']),'file_count':len(sealed),'bytes':sum(r['bytes'] for r in sealed)})
write(records/'raw-reference-audit.json',{'status':'passed','references':reference_rows,'unique_file_references':len(unique_refs)})
aggregate={'planned_cases':len(plan['case_ids']),'attempted_cases':len(started),'not_run_cases':len(deferred),
 'external_passed':sum(r['external_status']=='passed' for r in started),'external_failed':sum(r['external_status']=='failed' for r in started),
 'native_tests':sum(r['native_counts']['test_count'] for r in started),'native_passed':sum(r['native_counts']['passed'] for r in started),
 'native_failed':sum(r['native_counts']['failed'] for r in started),'collection_passed':sum(r['collection_status']=='passed' for r in started),
 'environment_stage_checks':sum(len(r['environment_stages']) for r in started),'environment_stage_passed':sum(s['status']=='passed' for r in started for s in r['environment_stages']),
 'safety_settled':sum(r['safety']=='settled' for r in started),'role_checks_passed':sum(r['role_status']=='passed' for r in started),
 'job_process_entries':sum(r['job_total_processes'] for r in started),'identity_evidence_established':sum(r['identity_evidence_established'] for r in started),
 'identity_evidence_missing':sum(r['identity_evidence_missing'] for r in started),'warning_cases':sum(r['max_listeners_warning_count']>0 for r in started)}
driver=read(records/'execution-driver.json');probe=read(run/'environment-preflight/environment.json')
preservation={'original_files_unchanged':len(originals['files']),'original_bytes_unchanged':originals['bytes'],'original_aliases_unchanged':len(originals['aliases']),
 'fixed_dependencies_verified':len(plan['required_files']),'actual_run_files':len(files),'actual_run_bytes':sum(r['bytes'] for r in files),
 'collector_reference_checks':sum(r['collector_raw_references_verified'] for r in started),'outer_reference_checks':sum(r['outer_raw_references_verified'] for r in started),
 'total_reference_checks':len(reference_rows),'unique_referenced_files_verified':len(unique_refs),'local_run_seal_sha256':sha((records/'actual-run-seal.json').read_bytes())}
write(records/'preservation-after.json',{'status':'passed',**preservation,'candidate_modified':False,'plan_unchanged':True,'expected_outputs_unchanged':True})
evidence={'schema_version':'N05-P2-ACTUAL-RUN-REPORT-0.2','status':summary['status'],'evidence_origin':summary['evidence_origin'],
 'current_plan':coordinates['plan'],'actual_output_relative_path':coordinates['output'],'repeats_per_case':1,'concurrency':1,
 'aggregate':aggregate,'cases':case_rows,'driver':{k:driver[k] for k in ['status','exit_code','elapsed_seconds','automatic_retry']},
 'fresh_environment_preflight':{k:probe[k] for k in ['status','platform','pointer_bits','empty_job_probe','journal_fault_probe','current_helper_identity_probe','empty_job_negative_membership_probe','process_assignment_tested','fixture_processes_started','model_calls']},
 'continuation':{'stop_reason':summary['stop_reason'],'boundary_failures':summary['boundary_failures'],'observed_identity_failure_stopped_later_cases':True,
  'later_cases_started_after_R03':0,'deferred_directory_count':0,'all_possible_stop_paths_proven':False},
 'diagnosis':{'new_failure':'R03 one process identity unavailable','unknown_image_is_conhost':'unconfirmed',
  'missing_membership_false_means_outside_owned_job':'not_established','api_return_and_last_error_detail':'not_recorded',
  'short_lifetime_or_observation_delay':'hypothesis_not_proven','notification_timestamp_delta_is_lifetime':False,
  'role_support_count_in_failed_output':'candidate_assignment_not_verified_role'},
 'prior_actual_comparison':{'source':'ai-review-runs/n05-aux-p2-run-v01','prior_plan':'p2-plan-v02.json','prior_started':8,'prior_external_passed':0,
  'prior_R03_environment':'failed','prior_R03_target_scenario':'not_reached','current_R03_environment':'passed','current_R03_target_scenario':'reached',
  'prior_R03_case_and_outer_reports':'absent','current_R03_case_and_outer_reports':'present','prior_stop_reason':None,'identical_condition_repeat':False},
 'preservation':preservation,'candidate_modified':False,'fixed_expectations_modified':False,'results_rewritten':False,
 'actual_model_calls':0,'automatic_retries':0,'P2':'failed','P3':'not_run','P4':'not_run','M1':'incomplete','R3_B':'undetermined',
 'approval_ids_only':['DEC01','DEC02','DEC03'],'approval_expanded':False,'user_final_semantic_review':'not_run','full_proof_issued':False}
write(root/'p2-actual-evidence-v02.json',evidence)
write(root/'analysis-source-snapshot-v02.json',{'scope':'read-only actual evidence audit; raw inputs remain local',
 'published_source':[fp(Path(__file__).resolve(),root)],'private_execution_wrapper_fingerprints':[fp(records/n,root) for n in ['prepare-run.py','execute-once.py']]})
print(json.dumps({'status':'audit_passed','actual_batch_status':summary['status'],'aggregate':aggregate,'preservation':preservation},ensure_ascii=False))
