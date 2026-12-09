from pathlib import Path
import hashlib, json, shutil
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'2026-11-10-02'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'prior-run-ledger.json').exists()
old=sorted(p for d in ROOT.parent.iterdir() if d.is_dir() and d!=ROOT for p in d.rglob('*') if p.is_file())
save(ROOT/'prior-run-ledger.json',{'files':[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':sha(p)} for p in old]})
shutil.copyfile(ROOT.parent.parent/'ai-review-system-design.md',ROOT/'main-document-before.txt')
names=[p.name for p in SOURCE.glob('*.mjs')]+['build-run.py','inherited-rules-v05.txt','run-development-checks.py']
save(ROOT/'source-code-ledger.json',{'source_run':SOURCE.name,'files':[{'path':n,'sha256':sha(SOURCE/n)} for n in names+['protocol-v08.json']]})
for n in names:
 s=(SOURCE/n).read_text(encoding='utf-8')
 if n.endswith('.mjs'):
  s=s.replace('protocol-v08','protocol-v09').replace("'0.8'","'0.9'").replace("'0.5'","'0.6'").replace('개정은 0.8,','개정은 0.9,')
 (ROOT/n).write_text(s,encoding='utf-8')
p=json.loads((SOURCE/'protocol-v08.json').read_text(encoding='utf-8'))
p['prompt_revision']='0.9';p['output_schema_version']='0.6';p['validation_handoff']['validator_revision']='0.9'
for s in p['output_schemas'].values():
 s['properties']['schema_version']['const']='0.6';s['properties']['prompt_revision']['const']='0.9'
save(ROOT/'protocol-v09.json',p)
shutil.copytree(SOURCE/'development-fixture',ROOT/'development-fixture')
for rel in ['case-a/case-packet.json','case-a/run-config.json','case-a/inputs/01-plan.md','case-b/case-packet.json']:
 dest=ROOT/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(SOURCE/rel,dest)
print(json.dumps({'prior_files':len(old),'copied_code_files':len(names),'actual_model_calls':0}))
