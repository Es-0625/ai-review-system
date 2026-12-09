"""Verify unchanged evidence/contracts and freeze code before the first experiment call."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-02-06'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'frozen-input-ledger.json').exists(),'Already frozen'
assert not list(ROOT.glob('case-*/outputs/*.json')),'Model outputs already exist'
old=read(OLD/'protocol-v05.json');new=read(ROOT/'protocol-v06.json')
preserved={k:old[k]==new[k] for k in ['assignment','time_metric','time_calculation','classification','readiness','output_policy']}
assert all(preserved.values())
for k,v in old['$defs'].items():assert new['$defs'][k]==v,k
for phase,schema in new['output_schemas'].items():
 s=json.loads(json.dumps(schema));s['properties']['schema_version']['const']='0.2';s['properties']['prompt_revision']['const']='0.5'
 for key in ['quality_calculations','quality_conflicts']:
  s['properties'].pop(key,None)
  if key in s['required']:s['required'].remove(key)
 assert s==old['output_schemas'][phase],phase
for case in ['a','b']:
 c=read(ROOT/f'case-{case}/run-config.json');original=read(OLD/f'round-1/case-{case}/run-config.json')
 assert all(c[k]==original[k] for k in ['packet','common','coordinator','criteria','target_catalog','roles'])
prior=read(ROOT/'prior-run-ledger.json')['files'];assert all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior)
names=['protocol-v06.json','protocol-v06.md','inherited-rules-v05.txt','quality-checks.mjs','format-checks.mjs','protocol-checks.mjs','stage-validator.mjs','build-run.py']
files=[ROOT/n for n in names]+[p for case in ['a','b'] for p in (ROOT/f'case-{case}').rglob('*') if p.is_file()]
save(ROOT/'frozen-input-ledger.json',{'phase':'before any experimental agent','prompt_revision':'0.6','output_schema_version':'0.3','preserved_contracts':preserved,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(files)]})
print(json.dumps({'frozen_files':len(files),'prior_preserved':len(prior),'experimental_outputs_before_freeze':0}))
