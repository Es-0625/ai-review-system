from pathlib import Path
import hashlib,json,re,sys
sys.stdout.reconfigure(encoding='utf-8')
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-n05-stage-wiring-v01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
digest=lambda b:hashlib.sha256(b).hexdigest()
def verify(p,d):
 b=p.read_bytes();assert len(b)==d['bytes'] and digest(b)==d['sha256'],p
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
before=read(H/'preserved-sources-v01.json')
for d in before:verify(W/d['path'],d)
prior=read(H.parent/'m1-completion-continuation-v19/preservation-before.json')
for d in prior['files']:verify(Path(d['record_ref']),d)
checks=[]
stages=['red-v01','green-smoke-v01','green-smoke-v02','red-integration-v01','red-integration-v02','green-integration-v01','green-final-v01']
for stage in stages:
 folder=H/'local-checks'/stage
 for d in read(folder/'sources.json'):verify(folder/'sources'/d['path'],d)
 text=(folder/'stdout.txt').read_text(encoding='utf-8')
 def n(key):
  found=re.search(r'^\S+ '+key+r' (\d+)\s*$',text,re.M);assert found,(stage,key);return int(found[1])
 checks.append({'run':stage,'tests':n('tests'),'passed':n('pass'),'failed':n('fail'),'cancelled':n('cancelled'),'skipped':n('skipped'),'exit_code':read(folder/'exit.json')['exit_code']})
assert checks[-1]['tests']==checks[-1]['passed']==39 and checks[-1]['failed']==checks[-1]['exit_code']==0
tested=read(H/'local-checks/green-final-v01/sources.json')
for d in tested:verify(I/d['path'],d)
lock=read(I/'source-lock.json')
for d in lock['files']:verify(W/d['path'],d)
proof=H/'local-checks/green-final-v01/proof';receipts=[]
for p in sorted(proof.glob('case-*/external/*local-receipt.json')):
 x=read(p);assert x['synthetic_responses'] is True and x['actual_model_calls']==0
 for k,v in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}.items():assert x[k]==v
 receipts.append(x)
counts=read(H.parent/'m1-completion-continuation-v19/local-results-v01.json')['prior_trial_counts'];assert counts==prior['prior_trial_counts']
confirmation=read(H.parent/'m1-completion-continuation-v18/confirmation-v01.json')
assert confirmation['items'][1]['C03_value_change_approved'] is False and confirmation['items'][1]['delete_future_unknown_approved'] is False and confirmation['future_outputs_confirmed'] is False
invariants={'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
for k,v in invariants.items():assert confirmation[k]==v
result={'checks':checks,'final_local_tests':39,'actual_model_calls':0,'actual_semantic_accuracy_evaluation':'not_run',
 'isolated_monitored_F01_session_updated':True,'isolated_N05_receive_updated':True,'full_evaluation_controller_connected':False,
 'actual_environment_preflight':'not_run','actual_transport_preflight':'not_run','automatic_live_retry':False,
 'final_synthetic_session_turns':len(receipts),'synthetic_receipt_unavailable_generation_count':sum(x['observed_generation'] is None for x in receipts),'synthetic_receipt_unavailable_meaning_count':sum(x['observed_meaning'] is None for x in receipts),
 'zero_external_calls_basis':'Only authored local_simulation transport factories were injected; unavailable receipt counts were not changed to observed zero.',
 'prior_trial_counts':counts,'original_trial_regraded':False,**invariants}
verification={'status':'passed','preserved_sources_checked':len(before),'prior_pinned_sources_checked':len(prior['files']),'changed_original_sources':0,
 'production_dependency_files_checked':len(lock['files']),'current_files_equal_final_test_snapshot':len(tested),'all_seven_test_source_snapshots_preserved':True,
 'entire_raw_archive_rehashed':False,'local_tests_passed':39,'local_tests_failed':0,'actual_model_calls':0,**invariants}
put(H/'local-results-v01.json',result);put(H/'verification-summary-v01.json',verification)
print(json.dumps({'result':result,'verification':verification},ensure_ascii=False))
