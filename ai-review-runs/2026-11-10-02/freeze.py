"""Freeze after development verification, before any experimental output."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-10-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'frozen-input-ledger.json').exists()
assert not list(ROOT.glob('case-*/outputs/*.json'))
assert read(ROOT/'development-validation.json')['pass'] is True
old=read(OLD/'protocol-v07.json');new=read(ROOT/'protocol-v08.json')
keys=['assignment','time_metric','time_calculation','classification','readiness','output_policy','quality_metric']
preserved={k:old[k]==new[k] for k in keys};assert all(preserved.values())
assert all(new['$defs'][k]==v for k,v in old['$defs'].items())
for phase,schema in new['output_schemas'].items():
 s=json.loads(json.dumps(schema));s['properties']['schema_version']['const']='0.4';s['properties']['prompt_revision']['const']='0.7'
 s['properties'].pop('c4_assessment',None)
 if 'c4_assessment' in s['required']:s['required'].remove('c4_assessment')
 assert s==old['output_schemas'][phase],phase
h=json.loads(json.dumps(new['validation_handoff']));h['validator_revision']='0.7';assert h==old['validation_handoff']
for c in ['a','b']:
 a=read(ROOT/f'case-{c}/run-config.json');b=read(OLD/f'case-{c}/run-config.json')
 assert all(a[k]==b[k] for k in ['packet','common','coordinator','criteria','target_catalog','roles'])
prior=read(ROOT/'prior-run-ledger.json')['files'];assert all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior)
names=['protocol-v08.json','protocol-v08.md','inherited-rules-v05.txt','build-run.py']
files=sorted(set([ROOT/n for n in names]+list(ROOT.glob('*.mjs'))+[p for c in ['a','b'] for p in (ROOT/f'case-{c}').rglob('*') if p.is_file()]))
result={'phase':'before any experimental agent','prompt_revision':'0.8','output_schema_version':'0.5','preserved_contracts':preserved,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in files]}
(ROOT/'frozen-input-ledger.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'frozen_files':len(files),'prior_preserved':len(prior),'experimental_outputs_before_freeze':0}))
