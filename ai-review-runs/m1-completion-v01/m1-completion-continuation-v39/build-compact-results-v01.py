"""Make a compact report projection; retain full original results separately."""
from pathlib import Path
import hashlib
import json
C=Path(__file__).resolve().parent
p=C/'results-v01.json'
raw=p.read_bytes()
j=json.loads(raw)
assert j['observed']==57 and j['counts']=={'valid':57,'failed':0,'unavailable':0,'not_run':0}
keys=['status','observed','counts','accounting','calibration','generation','repeat_consistency','repeat_groups',
      'contrasts','expectation_issues','derived_reporting_view','all_eight_label_diagnostics',
      'R3_B','user_final','approval_expanded','M1_complete','closed_trial_resume']
out={key:j[key] for key in keys}
out['schema_version']='C39-COMPACT-RESULTS-0.1'
out['full_local_results']={'record_ref':str(p.resolve()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
out['projection_note']='Full repeated artifact descriptors and host explanations remain in the immutable local results and comparison report; no outcome or failure is omitted.'
out['rows']=[{key:r[key] for key in ['observation_id','phase','case_id','repeat','status','observed',
             'meaning_valid','meaning_labels','fixed_expected_M06','comparison','host_disagreements',
             'host_undetermined','failure','expectation_issue_pending','user_final']} for r in j['rows']]
with (C/'RESULTS-SUMMARY-v01.json').open('x',encoding='utf-8',newline='\n') as stream:
    stream.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'compact_projection_saved','rows':len(out['rows']),'source_sha256':out['full_local_results']['sha256']}))
