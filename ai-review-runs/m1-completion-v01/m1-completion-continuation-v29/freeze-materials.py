from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;B=H/'regression-v01'
def desc(p):
 b=p.read_bytes();return {'path':p.relative_to(H).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
files=sorted([p for p in B.rglob('*') if p.is_file()])+[H/n for n in ['PLAN-v01.md','CRITERIA-v01.md','prepare-materials.py','check-materials.mjs','freeze-materials.py']]
assert all(p.name!='frozen-manifest.json' for p in files)
manifest={'schema_version':'F01-ATTRIBUTION-REGRESSION-FREEZE-0.1','path_base':'parent of regression-v01','files':[desc(p) for p in files],'status':'fixed_for_planning_not_execution','generation_inputs':9,'calibration_outputs':10,'repetitions':3,'planned_observations':57,'planned_model_dispatches_if_all_gates_pass':84,'expectations_model_visible':False,'actual_model_calls':0,'execution_authority':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
with (B/'frozen-manifest.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(manifest,f,ensure_ascii=False,indent=2);f.write('\n')
with (H/'freeze-descriptor-v01.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(desc(B/'frozen-manifest.json'),f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'frozen_files':len(files),'source_originals_edited':0,'actual_model_calls':0}))
