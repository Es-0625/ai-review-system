"""Preserve prior files and observe the chosen executable without invoking runtime or credentials."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;H=D.parent;W=D.parents[2]
P=H/'m1-completion-continuation-v34'
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def pin(p):
 b=p.read_bytes()
 return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(name,o):
 with (D/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
records={}
for d in read(P/'preservation-before.json')['records']+read(P/'source-manifest-v01.json')['files']:
 assert pin(Path(d['record_ref']))==d,d['record_ref']
 records[d['record_ref']]=d
for root in [P,N]:
 for p in sorted(root.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:
   d=pin(p);records[d['record_ref']]=d
runtime_prior=H/'m1-completion-continuation-v31/runtime-selection-v01.json'
for p in [runtime_prior,H/'START-HERE-v133.md',H/'records/publication-receipt-attribution-state-policy-local-v01.json']:
 d=pin(p);records[d['record_ref']]=d
previous=read(H/'m1-completion-continuation-v33/results-v01.json')
assert previous['counts']=={'valid':30,'failed':1,'unavailable':0,'not_run':26}
old_counts=read(H/'m1-completion-continuation-v32/preservation-before.json')['old_counts']
assert old_counts=={'valid':108,'invalid':1,'unavailable':0,'not_run':47}
invariants={'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
put('preservation-before.json',{'status':'captured_before_probe','records':list(records.values()),'old_counts':old_counts,'prior_actual_counts':previous['counts'],'prior_actual_observations':31,'actual_model_calls':0,**invariants})
selection=read(runtime_prior);exe=Path(selection['executable']);observed=pin(exe) if exe.is_file() else None
matches=observed is not None and observed['sha256']==selection['sha256']
put('runtime-file-observation-v01.json',{'status':'file_identity_matches_prior_selection' if matches else 'unavailable_or_changed','selection_reference':pin(runtime_prior),'observed_file':observed,'cli_version_executed':False,'authentication_read':False,'environment_verified':False,'transport_verified':False,'actual_model_calls':0,'actual_probe_calls':0,**invariants})
if matches:
 with (D/'runtime-selection-v01.json').open('xb') as f:f.write(runtime_prior.read_bytes())
print(json.dumps({'status':'preserved_and_runtime_file_matches' if matches else 'blocked_runtime_identity','records':len(records),'authentication_read':False,'actual_model_calls':0}))
if not matches:raise SystemExit(1)

