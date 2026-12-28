from pathlib import Path
import hashlib,json,re
H=Path(__file__).resolve().parent;W=H.parents[2];B=H/'regression-v01'
read=lambda p:json.loads(p.read_text('utf-8'))
def match(p,d):
 b=p.read_bytes();assert len(b)==d['bytes'] and hashlib.sha256(b).hexdigest()==d['sha256'],str(p)
freeze=read(B/'frozen-manifest.json');match(B/'frozen-manifest.json',read(H/'freeze-descriptor-v01.json'))
for d in freeze['files']:match(H/d['path'],d)
old=read(H/'preservation-before.json')
for d in old['records']:match(Path(d['record_ref']),d)
pins=read(B/'source-pins.json')
for d in pins.values():match(Path(d['record_ref']),d)
for d in read(Path(pins['active_source_manifest']['record_ref']))['files']:match(Path(d['record_ref']),d)
e=read(B/'checker-expectations.json');plan=read(B/'plan.json');s=read(B/'schedule.json');check=read(H/'material-check-v01.json')
assert check['status']=='passed_material_structure_only' and check['semantic_accuracy']=='not_evaluated';assert check['generation_inputs']==9 and check['calibration_pairs']==check['calibration_meaning_requests']==10
assert len(e['generation'])==9 and len(e['calibration'])==10;assert s['repetitions']==plan['repetitions']==3
assert len(s['rows'])==s['planned_observations']==plan['planned_observations']==57
assert len(s['dispatches'])==s['planned_model_dispatches_if_all_gates_pass']==plan['planned_model_dispatches_if_all_gates_pass']==84
assert 10*3+9*3==57 and 10*3+9*3*2==84
assert [x['case_id'] for x in s['rows'][:30]]==[f'AC{i:02}' for _ in range(3) for i in range(1,11)]
assert [x['case_id'] for x in s['rows'][30:]]==[f'AG{i:02}' for _ in range(3) for i in range(1,10)]
assert len({x['observation_id'] for x in s['rows']})==57 and all(x['planned_status']=='not_run' for x in s['rows'])
for key in ['actual_model_calls','actual_probe_calls']:assert check[key]==0
for x in [plan,s,e,freeze]:
 assert x['user_final']=='not_run' and x['R3_B']=='undetermined' and x['approval_expanded'] is False and x['M1_complete'] is False and x['closed_trial_resume'] is False
assert plan['execution_authority'] is False and plan['new_live_runner_connected'] is False
for k in ['prior_probe_control','prior_evaluation_control']:
 c=read(Path(pins[k]['record_ref']));assert c['action']=='pause' and c['authorized'] is False
assert old['old_counts']=={'valid':108,'invalid':1,'unavailable':0,'not_run':47}
assert not (Path(pins['prior_evaluation_control']['record_ref']).parent/'evaluation-authorization.json').exists()
text=(H/'PLAN-v01.md').read_text('utf-8')+(H/'CRITERIA-v01.md').read_text('utf-8');assert not re.search(r'\b(TBD|TODO)\b',text)
for token in ['57','84','30/30','27/27','9/9','10/10','AC01','AG09','R3_B=undetermined','user_final=not_run']:assert token in text,token
result={'status':'passed_planning_scope_only','frozen_files_checked':len(freeze['files']),'original_records_checked':len(old['records']),'changed_original_sources':0,'generation_inputs':9,'calibration_outputs':10,'repetitions':3,'planned_observations':57,'planned_model_dispatches_if_all_gates_pass':84,'actual_model_calls':0,'actual_probe_calls':0,'semantic_accuracy':'not_evaluated','candidate_prompt_changed':False,'production_controller_changed':False,'new_live_runner_connected':False,'expectations_model_visible':False,'prior_control_unchanged_and_paused':True,'old_counts':old['old_counts'],'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
with (H/'verification-v01.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(result))
