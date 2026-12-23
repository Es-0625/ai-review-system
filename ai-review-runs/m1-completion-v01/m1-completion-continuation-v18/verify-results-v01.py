"""Verify scoped approvals, local results and unchanged previously pinned sources."""
from pathlib import Path
import hashlib,json,re
H=Path(__file__).resolve().parent;W=H.parents[2];P=H.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
frozen=read(H/'preservation-before.json')
prior=read(P/'m1-completion-continuation-v17/routing-fixed156-v01/freeze.json')
confirmed=read(H/'confirmation-v01.json')
assert [i['status'] for i in confirmed['items']]==['confirmed','confirmed_relation_repair_only']
assert confirmed['items'][0]['scope']==['/decision/status','/decision/reason_code','/questions']
assert confirmed['items'][1]['C03_value_change_approved'] is False
assert confirmed['items'][1]['delete_future_unknown_approved'] is False
assert confirmed['execution_authority'] is False and confirmed['stop_policy_changed'] is False
diagnostic=read(H/'d13-diagnostic-explanation-v01.json')
assert diagnostic['diagnostic']['primary_code']=='F01_INTERMEDIATE_MEANING_VIOLATION'
assert [x['id'] for x in diagnostic['diagnostic']['findings']]==['M03','M05']
assert diagnostic['original_observation']['observation_status']=='invalid'
assert diagnostic['current_execution_authority'] is False
example=read(H/'example-check-v01.json')
assert example['status']=='failed' and example['semantic']['status']=='not_run'
assert any(x['id']=='V02' and x['result']=='failed' and 'affects empty' in x['detail'] for x in example['automatic']['checks'])
checks=[]
for stage,expected,total,passed,failed in [('red',1,1,0,1),('green',1,20,18,2),('green-v02',0,22,22,0)]:
 folder=H/'local-checks'/stage;receipt=read(folder/'exit.json');text=(folder/'stdout.txt').read_text(encoding='utf-8')
 assert receipt['exit_code']==expected
 assert [int(re.search(r'^\S+ '+key+r' (\d+)$',text,re.M).group(1)) for key in ['tests','pass','fail']]==[total,passed,failed]
 checks.append({'stage':stage,'exit_code':expected,'tests':total,'passed':passed,'failed':failed,'new_model_calls':0})
refs={item['path']:item for item in prior['files']}
for item in diagnostic['evidence_refs']:
 p=Path(item['record_ref']);refs[p.relative_to(W).as_posix()]={'path':p.relative_to(W).as_posix(),'sha256':item['sha256'],'bytes':item['bytes']}
for item in [confirmed['subject_input'],confirmed['subject_output'],confirmed['user_reply_record']]:refs[item['path']]=item
for item in refs.values():
 raw=(W/item['path']).read_bytes();assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256'],item['path']
for item in [confirmed,diagnostic]:
 assert item['R3_B']=='undetermined' and item['user_final']=='not_run' and item['approval_expanded'] is False and item['M1_complete'] is False
result={'status':'passed','scoped_user_confirmations':2,'original_trial_counts_unchanged':{'valid':24,'invalid':1,'unavailable':0,'not_run':131},
 'snapshot_files':len(frozen['files']),'previously_pinned_files_reverified':len(prior['files']),
 'end_of_task_hash_checks':len(refs),'changed_checked_sources':0,
 'whole_expanded_snapshot_rehashed_twice':False,
 'preservation_scope_note':'The expanded read-only snapshot is retained once. End checks rehash the previous pinned set and every consumed D13 diagnostic/approval source, not all expanded raw monitor logs twice.',
 'local_checks':checks,'schema_example':'failed_preserved','diagnostic_actual_record_replay':'passed',
 'prompt_addenda_active':False,'live_controller_connected':False,'new_model_calls':0,
 'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
with (H/'verification-summary-v01.json').open('x',encoding='utf-8',newline='\n') as stream:stream.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
