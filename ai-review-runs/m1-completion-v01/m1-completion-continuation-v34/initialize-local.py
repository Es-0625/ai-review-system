"""Copy only source/tests and freeze retained evidence before the local-only revision."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent
W=H.parents[2]
old=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01'
new=old.with_name('wholeflow-attribution-regression-live-v02')
prior=H.parent/'m1-completion-continuation-v33'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def pin(p):
 b=p.read_bytes()
 return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
saved={}
for d in read(prior/'preservation-before.json')['records']:
 assert pin(Path(d['record_ref']))==d,d['record_ref']
 saved[d['record_ref']]=d
for root in [prior,old/'prepared-c32-v01']:
 for p in root.rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:
   d=pin(p);saved[d['record_ref']]=d
files=sorted([p for p in old.iterdir() if p.is_file() and p.suffix in ['.mjs','.md','.json']]+list((old/'tests').glob('*.mjs')))
for p in files+[H.parent/'START-HERE-v132.md',H.parent/'records/publication-receipt-attribution-regression-evaluation-v01.json']:
 d=pin(p);saved[d['record_ref']]=d
new.mkdir()
for p in files:
 target=new/p.relative_to(old);target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as f:f.write(p.read_bytes())
control=read(old/'prepared-c32-v01/evaluation-control.json')
assert control['action']=='pause' and control['authorized'] is False
out={'status':'preserved_before_local_revision','records':list(saved.values()),'copied_sources':len(files),
 'old_run_counts':read(prior/'results-v01.json')['counts'],'actual_model_calls':0,'actual_probe_calls':0,
 'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
with (H/'preservation-before.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':out['status'],'records':len(saved),'copied_sources':len(files),'new_folder':str(new)}))
