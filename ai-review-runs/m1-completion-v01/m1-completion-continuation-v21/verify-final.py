from pathlib import Path
import hashlib,json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
H=Path(__file__).resolve().parent;W=H.parents[2];E=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def verify(p,d):
 b=p.read_bytes();assert len(b)==d['bytes'] and hashlib.sha256(b).hexdigest()==d['sha256'],str(p)
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
originals=read(H/'preserved-sources-v01.json')
for d in originals:verify(Path(d['record_ref']),d)
checks=[]
for folder in sorted((H/'local-checks').iterdir()):
 if not folder.is_dir():continue
 for d in read(folder/'sources.json'):verify(folder/'sources'/d['path'],d)
 text=(folder/'stdout.txt').read_text(encoding='utf-8')
 def n(key):
  match=re.search(r'^\S+ '+key+r' (\d+)\s*$',text,re.M);assert match,(folder.name,key);return int(match[1])
 checks.append({'run':folder.name,'tests':n('tests'),'passed':n('pass'),'failed':n('fail'),'cancelled':n('cancelled'),'skipped':n('skipped'),'exit_code':read(folder/'exit.json')['exit_code']})
expected={'controls-v01':12,'final-contract-report-v01':18}
final_runs=list(expected)
for name in final_runs:
 row=next(x for x in checks if x['run']==name);assert row['passed']==row['tests']==expected[name] and row['failed']==row['cancelled']==row['skipped']==row['exit_code']==0,row
 inventory=read(H/'local-checks'/name/'sources.json')
 for d in inventory:
  if not d['path'].startswith('tests/'):verify(E/d['path'],d)
lock=read(E/'source-manifest.json')
for d in lock['files']:verify(Path(d['record_ref']),d)
prior=read(H.parent/'m1-completion-continuation-v20/local-results-v01.json')
confirmation=read(H.parent/'m1-completion-continuation-v18/confirmation-v01.json')
assert confirmation['items'][1]['C03_value_change_approved'] is False and confirmation['items'][1]['delete_future_unknown_approved'] is False and confirmation['future_outputs_confirmed'] is False
invariants={'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
for k,v in invariants.items():assert confirmation[k]==v
calls=[];evaluations=[];reports=[]
evidence_runs=['green-admission-fullflow-v01','controls-v01','final-contract-report-v01']
for name in evidence_runs:
 folder=H/'local-checks'/name
 if (folder/'calls.jsonl').exists():
  for line in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines():
   item=json.loads(line);assert item['actual_model_calls']==0;calls.append(item)
 for p in (folder/'proof/fixtures').glob('case-*/execution/records/*-pair-result.json'):
  result=read(p);assert result['actual_model_calls']==0 and result['automatic_retries']==0
  for k,v in invariants.items():assert result[k]==v
  observed=[r.get('simulated_model_calls',0 if r['status']=='not_run' else None) for r in result['rows']]
  evaluations.append({'run':name,'path':str(p.relative_to(H)),'rows':len(result['rows']),'statuses':{s:sum(r['status']==s for r in result['rows']) for s in ['valid','invalid','unavailable','not_run']},'stop_reason':result['stop_reason'],'actual_model_calls':result['actual_model_calls'],'simulated_calls_total':sum(observed) if all(type(n)==int and n>=0 for n in observed) else None,'simulated_count_unavailable_rows':sum(n is None for n in observed)})
 for p in (folder/'proof/fixtures').glob('case-*/whole-report/*-observation-report.json'):
  report=read(p)
  for k,v in invariants.items():assert report[k]==v
  assert report['overall_accuracy']=='pending_user_confirmation' and report['observation_is_quality_pass'] is False
  reports.append({'path':str(p.relative_to(H)),'planned_conversations':report['planned_conversations']})
selected=[x for x in checks if x['run'] in final_runs]
result={'checks':checks,'accepted_local_runs':final_runs,'replayed_normal_execution':'green-admission-fullflow-v01: preserved failed test assertion; six saved normal conversations rechecked without regeneration','accepted_test_executions':sum(x['tests'] for x in selected),
 'actual_model_calls':0,'actual_semantic_accuracy_evaluation':'not_run','full_evaluation_controller_connected':True,'N05_report_path_connected':True,
 'actual_environment_preflight':'not_run','actual_transport_preflight':'not_run','automatic_live_retry':False,
 'journalled_local_runner_invocations':len(calls),'journal_count_scope':'Inner authored response runner only; injected transport failures may bypass this journal. Preserve per-evaluation simulated count availability separately.','whole_controller_evaluations':evaluations,'whole_reports':reports,
 'prepared_cases':26,'prepared_conversations':156,'prepared_execution_authority':False,'prior_trial_counts':prior['prior_trial_counts'],'original_trial_regraded':False,
 'zero_external_calls_basis':'Only authored local simulation factories; no live grant, environment probe, or model transport was invoked.',**invariants}
verification={'status':'passed','preserved_sources_checked':len(originals),'changed_original_sources':0,'production_dependency_files_checked':len(lock['files']),
 'accepted_run_production_snapshots_match_current':True,'all_test_source_snapshots_preserved':True,'test_runs_preserved':len(checks),'entire_raw_archive_rehashed':False,
 'local_test_executions_passed':sum(x['passed'] for x in selected),'local_test_executions_failed':0,'actual_model_calls':0,**invariants}
put(H/'local-results-v01.json',result);put(H/'verification-summary-v01.json',verification)
print(json.dumps({'verification':verification,'journalled_local_runner_invocations':len(calls),'whole_evaluations':len(evaluations),'whole_reports':len(reports)},ensure_ascii=False))
