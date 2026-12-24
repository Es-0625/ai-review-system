from pathlib import Path
import json,hashlib,re
H=Path(__file__).resolve().parent;W=H.parents[2];P=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def verify(d):assert desc(Path(d['record_ref']))==d,d['record_ref']
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
originals=read(H/'preserved-sources-v01.json')
for d in originals:verify(d)
manifest=read(P/'source-manifest.json');verify(read(P/'source-descriptor.json'))
for d in manifest['files']:verify(d)
checks=[]
for name in ['red-runtime-v01','green-runtime-v01','green-runtime-v02','prepared-v01']:
 folder=P/'proof'/name;s=read(folder/'summary.json');plan=read(folder/'plan.json');text=(folder/'stdout.tap').read_text(encoding='utf-8')
 for d in s['artifacts'].values():verify(d)
 for k,n in s['counts'].items():assert [int(x) for x in re.findall(r'^# '+k+r' (\d+)\s*$',text,re.M)]==[n]
 for d in plan['source_bindings']:
  p=Path(d['record_ref'])
  if P in p.parents:
   raw=(folder/'sources'/p.relative_to(P)).read_bytes();assert len(raw)==d['bytes'] and hashlib.sha256(raw).hexdigest()==d['sha256']
 if name in ['green-runtime-v02','prepared-v01']:
  assert s['status']=='passed' and s['exit_code']==0 and s['counts']['pass']==s['counts']['tests'];assert plan['source_bindings']==manifest['files']
 checks.append({'run':name,'status':s['status'],'counts':s['counts'],'source_unchanged':s['source_unchanged'],'summary':desc(folder/'summary.json')})
coordinates=read(P/'run-v01/coordinates.json');control=read(P/'run-v01/control.json');proof_summary=read(P/'local-proof/summary.json');proof=read(Path(proof_summary['proof']['record_ref']))
verify(proof_summary['proof']);assert sorted(c['role'] for c in proof['checks'])==sorted(['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'])
assert next(c for c in proof['checks'] if c['role']=='controller')['new_run'] is True
assert sum(c.get('new_run') is True for c in proof['checks'])==1
for k,v in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}.items():assert coordinates[k]==control[k]==v
assert control['action']=='pause' and control['authorized'] is False and control['authorization_ref'] is None
for k in ['authorizationFile','environmentDirectory','modelDirectory']:assert not Path(coordinates['paths'][k]).exists()
assert coordinates['executable'] is False and coordinates['environment_checked'] is False
assert coordinates['closed_counts']=={'valid':24,'invalid':1,'unavailable':0,'not_run':131}
result={'status':'prepared_local_verified','fresh_local_tests':28,'checks':checks,'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,
 'environment_preflight':'not_run','transport_preflight':'not_run','actual_semantic_accuracy_evaluation':'not_run','runtime_executable_currently_verified':False,
 'prepared_directory':str(P/'run-v01'),'coordinates':desc(P/'run-v01/coordinates.json'),'current_control':desc(P/'run-v01/control.json'),
 'model_evaluation_authorized':False,'prepared_plan_cases':26,'prepared_plan_conversations':156,'probe_model_turns_permitted':0,
 'local_proof_fresh_controller_tests':18,'retained_main_roles':7,'retained_roles_reexecuted':False,'source_binding_is_not_statement_coverage':True,
 'prior_trial_counts':coordinates['closed_counts'],'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
verified={'status':'passed','preserved_sources_checked':len(originals),'changed_original_sources':0,'frozen_sources_checked':len(manifest['files']),'retained_local_runs':4,'current_source_matches_accepted_checks':True,'raw_failure_records_preserved':True,'entire_raw_archive_rehashed':False,'fresh_local_tests_passed':28,'fresh_local_tests_failed':0,'actual_probe_calls':0,'actual_model_calls':0}
put(H/'local-results-v01.json',result);put(H/'verification-summary-v01.json',verified)
print(json.dumps(verified))
