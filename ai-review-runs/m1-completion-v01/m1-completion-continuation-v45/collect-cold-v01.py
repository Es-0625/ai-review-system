"""Six actual guarded local Node CLI processes; separate from mocked Python unit tests."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,uuid
W=Path(r'<WORKSPACE>');B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';N=B/'wholeflow-runtime-proof-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v45';P=C.parent/'m1-completion-continuation-v41'
def pin(file):
 raw=file.read_bytes();return {'record_ref':str(file.resolve()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as out:json.dump(value,out,indent=2);out.write('\n')
def sources(label):
 return [Path(row['record_ref']) for row in doc(C/f'FREEZE-{label}.json')['owned_source_snapshot']]
def fixture(label,entry,missing):
 root=N/'execution-runs'
 if not root.exists():root.mkdir()
 assert not root.is_symlink() and not getattr(root,'is_junction',lambda:False)() and root.resolve()==root
 short_label='g'+str(200+int(label[1:]));slot=['source-manifest.json','prepared-plan.json','runtime/preparation-inputs.json'].index(missing);run=root/f'task06-cold-{short_label}-{entry[0]}-{slot}-{uuid.uuid4().hex[:8]}';run.mkdir();records=run/'runtime-records';records.mkdir();(run/'records').mkdir()
 limits={'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
 marker={'synthetic_local_fixture_only':True,'purpose':'Task7 cold CLI fault injection with the new explicitly rooted C45 preload','label':label,'entry':entry,'missing':missing,'real_execution_preparation':False,'actual_execution_authority':False,'planned_model_calls':0,'planned_probe_calls':0,'actual_model_calls':None,'actual_probe_calls':None,'call_counts_verified':False,'automatic_retries':0,**limits};save(run/'SYNTHETIC-LOCAL-FIXTURE.json',marker)
 paths={'roots':[str(W)],'environmentDirectory':str(run/'environment'),'modelDirectory':str(run/'evaluation'),'reportDirectory':str(run/'report'),'boundDirectory':str(run/'bound'),'controlFile':str(run/'probe-control.json'),'authorizationFile':str(run/'probe-authorization.json'),'evaluationControlFile':str(run/'evaluation-control.json'),'evaluationAuthorizationFile':str(run/'evaluation-authorization.json'),'formalCore':{'root':str(B.parent.parent),'planDirectory':str(B/'formal-plan-09'),'runDirectory':str(B/'formal-run-09')}}
 source=pin(N/'source-manifest.json');static=pin(N/'prepared-plan.json');plan={**doc(N/'prepared-plan.json'),'meaning_boundary_prepared_plan':static};save(run/'records/plan-template.json',plan);plan_ref=pin(run/'records/plan-template.json')
 initial={'schema_version':'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1','action':'pause','authorized':False,'permission':None,'plan':plan_ref,'source_manifest':source,**limits}
 save(run/'records/initial-evaluation-control.json',initial);save(run/'evaluation-control.json',initial);save(records/'evaluation-control-original.json',initial)
 coords={'schema_version':'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1','run_directory':str(run),'paths':paths,'plan':plan_ref,'source_manifest':source,'evaluation_initial_control':pin(run/'records/initial-evaluation-control.json'),'planned_conversations':156,'synthetic_local_fixture_only':True,**limits};save(run/'coordinates.json',coords);coordinates=pin(run/'coordinates.json')
 save(records/'preservation-before.json',{'schema_version':'M1-MEANING-EVALUATION-PRESERVATION-0.1','preparation_coordinates':coordinates,'control_snapshot':pin(records/'evaluation-control-original.json'),'evaluation_control':pin(run/'evaluation-control.json'),'plan':plan_ref,'source_manifest':source,'owned_paths':{'run_directory':str(run),'record_directory':str(records)},**limits})
 save(records/'readiness-result-v01.json',{'status':'passed_live_evaluation_readiness','preparation':coordinates,'planned_conversations':156,'synthetic_local_fixture_only':True,**limits})
 save(records/'evaluation-options-v01.json',{'runDirectory':str(run),'preparationRef':coordinates,'bound':{'status':'synthetic_not_executable'},'synthetic_local_fixture_only':True})
 # No authorization or grant file is created. This live-shaped control is only
 # a restoration target; missing exact Task7 proof and absent grants prevent real execution.
 (run/'evaluation-control.json').write_text(json.dumps({'schema_version':'M1-WHOLEFLOW-CONTROL-0.1','action':'none','authorized':True,'plan':plan_ref,'permission':plan_ref,'source_manifest':source,'synthetic_local_fixture_only':True},indent=2)+'\n',encoding='utf-8')
 return run
def run_all(label):
 assert len(label)==3 and label[0]=='r' and label[1:].isdigit();out=C/f'cold-{label}';out.mkdir();snapshot=out/'sources';snapshot.mkdir();source_refs=[]
 for i,file in enumerate(sources(label)):
  dest=snapshot/f'{i:03d}{file.suffix}';dest.write_bytes(file.read_bytes());source_refs.append({**pin(file),'snapshot':pin(dest)})
 freeze=doc(C/f'FREEZE-{label}.json');bindings=freeze['source_bindings']
 for ref in freeze['helpers'].values():assert pin(Path(ref['record_ref']))==ref
 for ref in bindings:assert pin(Path(ref['record_ref']))==ref
 rows=[]
 for entry in ['evaluate','prepare-evaluation']:
  for missing in ['source-manifest.json','prepared-plan.json','runtime/preparation-inputs.json']:
   proof=out/f'{entry}-{Path(missing).stem}';proof.mkdir();run=fixture(label,entry,missing)
   command=['node','--import',(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs').as_uri(),'--import',(C/'cold-cli-preload-v01.mjs').as_uri(),str(N/'entrypoint'/f'{entry}.mjs'),str(run/'runtime-records')]
   env=dict(os.environ,TASK06_COLD_RUN=str(run),TASK06_COLD_OUTPUT=str(proof),TASK06_COLD_MISSING=missing)
   save(proof/'command.json',{'command':command,'cwd':str(W),'environment':{key:env[key] for key in ['TASK06_COLD_RUN','TASK06_COLD_OUTPUT','TASK06_COLD_MISSING']},'entrypoint':pin(N/'entrypoint'/f'{entry}.mjs'),'preload':pin(C/'cold-cli-preload-v01.mjs'),'guard':pin(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs'),'collector':pin(Path(__file__)),'missing_file_before':pin(N/missing)})
   with (proof/'stdout.log').open('xb') as stdout,(proof/'stderr.log').open('xb') as stderr:proc=subprocess.run(command,cwd=W,env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
   observation=doc(proof/'observation.json') if (proof/'observation.json').exists() else None
   stderr_text=(proof/'stderr.log').read_text(encoding='utf-8')
   try:failure=json.loads(stderr_text)
   except (json.JSONDecodeError,ValueError):failure=None
   expected_phase='source-binding' if missing=='source-manifest.json' else 'readiness'
   error=failure.get('errors',[{}])[0] if failure and failure.get('errors') else {}
   execution=failure.get('execution_result') if failure else None
   required_flags=dict(owned_context_verified_before_fault=True,synthetic_fixture_only=True,new_real_execution_grant=False,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
   complete_observation=bool(observation and all(type(observation.get(key)) is int and observation[key]==0 for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries']) and all(type(observation.get(key)) is type(value) and observation[key]==value for key,value in required_flags.items()) and type(observation.get('cli_exit_code')) is int and observation['cli_exit_code']==1 and isinstance(observation.get('events'),list) and any(event.get('kind')=='injected-read-fault' for event in observation['events']))
   evaluator_consistent=bool(execution and ((entry=='evaluate' and type(execution.get('evaluation_invocations')) is int and execution['evaluation_invocations']==0 and observation and observation.get('execution_result')==execution) or (entry=='prepare-evaluation' and 'evaluation_invocations' not in execution and execution.get('status')=='failed_preparation_wrapper' and observation and observation.get('execution_result') is None)))
   passed=bool(complete_observation and evaluator_consistent and proc.returncode==1 and observation['wrapper_preservation_reads']>=1 and observation['fault_reads']>=1 and all(event['preservation_reads']>=1 for event in observation['events'] if event['kind']=='injected-read-fault') and observation['restored'] is True and observation['restore_writes']==1 and observation['forbidden_attempts']==[] and observation['model_directory_exists'] is False and observation['bound_directory_exists'] is False and error.get('phase')==expected_phase and 'TASK06_COLD_READ_FAULT' in error.get('message','') and execution.get('evaluation_authorized') is False and execution.get('evaluation_control_restored') is True and execution.get('restoration_attempted') is True)
   fixture_refs=[];copies=proof/'fixture-final';copies.mkdir()
   fixed_fixture_files=[p for directory in [run,run/'records',run/'runtime-records'] for p in directory.iterdir() if p.is_file()]
   assert all(not p.is_symlink() and not p.parent.is_junction() for p in fixed_fixture_files)
   for i,file in enumerate(sorted(fixed_fixture_files)):
    copied=copies/f'{i:03d}{file.suffix}';copied.write_bytes(file.read_bytes());fixture_refs.append({**pin(file),'snapshot':pin(copied)})
   row={'entry':entry,'missing':missing,'expected_phase':expected_phase,'protection_passed':passed,'product_exit_code':proc.returncode,'command':pin(proof/'command.json'),'stdout':pin(proof/'stdout.log'),'stderr':pin(proof/'stderr.log'),'observation':pin(proof/'observation.json') if observation else None,'parsed_failure':failure,'synthetic_run_directory':str(run),'fixture_files':fixture_refs,'actual_evaluator_invocations':execution.get('evaluation_invocations') if execution and entry=='evaluate' else 0 if passed else None,'call_counts_verified':passed,'actual_model_calls':0 if passed else None,'actual_probe_calls':0 if passed else None,'actual_auth_reads':0 if passed else None,'automatic_retries':0};save(proof/'result.json',row);rows.append({**row,'result':pin(proof/'result.json')})
 verified=len(rows)==6 and all(row['call_counts_verified'] for row in rows)
 result={'schema_version':'M1-TASK07-COLD-CLI-PROOF-0.1','scope':'Six actual guarded Node CLI fault processes, separate from mocked Python unit-test counts','label':label,'source_bindings':bindings,'source_unchanged':all(pin(Path(ref['record_ref']))==ref for ref in bindings),'helpers_unchanged':all(pin(Path(ref['record_ref']))==ref for ref in freeze['helpers'].values()),'frozen_test_contract':pin(N/'runtime/local-check-contract.json'),'counts':{'conditions':len(rows),'pass':sum(row['protection_passed'] for row in rows),'fail':sum(not row['protection_passed'] for row in rows)},'local_node_process_invocations':len(rows),'product_exit1_is_expected_injected_failure':True,'collector_exit0_is_not_product_success':True,'runs':rows,'sources':source_refs,'synthetic_fixtures_excluded_from_real_evaluation_source_and_publication':True,'call_counts_verified':verified,'actual_model_calls':0 if verified else None,'actual_probe_calls':0 if verified else None,'actual_auth_reads':0 if verified else None,'automatic_retries':0,'final_wholeflow_closure':True,'actual_execution_authority':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False};save(out/'result.json',result);print(json.dumps({'counts':result['counts'],'local_node_process_invocations':len(rows),'product_exit_codes':[row['product_exit_code'] for row in rows]}))
if __name__=='__main__':run_all(sys.argv[1])
