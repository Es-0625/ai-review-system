"""Check exact tested sources, scoped confirmations and unchanged consumed originals."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;W=H.parents[2];I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
before=read(H/'preservation-before.json');result=read(H/'local-results-v01.json')
for r in before['files']:
 raw=Path(r['record_ref']).read_bytes();assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['record_ref']
tested=read(H/'local-checks/green-v02/sources.json')
for r in tested:
 raw=(I/r['path']).read_bytes();assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']
for stage in ['red-v01','green-v01','red-alignment-v01','green-v02']:
 folder=H/'local-checks'/stage
 for r in read(folder/'sources.json'):
  raw=(folder/'sources'/r['path']).read_bytes();assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'],(stage,r['path'])
confirmation=read(H.parent/'m1-completion-continuation-v18/confirmation-v01.json')
assert confirmation['items'][1]['C03_value_change_approved'] is False
assert confirmation['items'][1]['delete_future_unknown_approved'] is False
assert confirmation['future_outputs_confirmed'] is False
assert result['actual_model_calls']==0 and result['actual_semantic_accuracy_evaluation']=='not_run'
assert result['checks'][-1]['passed']==56 and result['checks'][-1]['failed']==0
assert result['prior_trial_counts']==before['prior_trial_counts']
for key,value in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}.items():
 assert result[key]==value and before[key]==value and confirmation[key]==value
verification={'status':'passed','consumed_original_sources_checked':len(before['files']),'changed_original_sources':0,
 'current_files_equal_final_test_snapshot':len(tested),'all_four_check_source_snapshots_preserved':True,
 'prior_expanded_index_fingerprint_rechecked':True,'entire_raw_archive_rehashed':False,
 'local_tests_passed':56,'local_tests_failed':0,'actual_model_calls':0,'actual_semantic_accuracy_evaluation':'not_run',
 'live_controller_connected':False,'N05_live_intake_updated':False,'original_trial_regraded':False,
 'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
with (H/'verification-summary-v01.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(verification,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(verification))
