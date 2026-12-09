from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-10-01';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
assert not (ROOT/'prior-run-ledger.json').exists()
files=sorted(p for d in ROOT.parent.iterdir() if d.is_dir() and d!=ROOT for p in d.rglob('*') if p.is_file())
(ROOT/'prior-run-ledger.json').write_text(json.dumps({'files':[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(MAIN,ROOT/'main-document-before.txt')
names=[p.name for p in OLD.glob('*.mjs')]+['protocol-v07.json','build-run.py','inherited-rules-v05.txt','prepare-integration.py','run-development-checks.py','record-agent.py','collect-results.py','narrative-triage.py','inspect-observations.py']
for name in names:
 text=(OLD/name).read_text(encoding='utf-8-sig')
 if name!='inherited-rules-v05.txt':
  text=text.replace('protocol-v07','protocol-v08').replace('v07_builder','v08_builder').replace('rules07','rules08').replace('개정 0.7','개정 0.8').replace("'0.7'","'0.8'").replace('"0.7"','"0.8"').replace("'0.4'","'0.5'").replace('"0.4"','"0.5"').replace('schema_version=0.4, prompt_revision=0.7','schema_version=0.5, prompt_revision=0.8')
 (ROOT/name.replace('protocol-v07','protocol-v08')).write_text(text,encoding='utf-8')
print(json.dumps({'prior_files':len(files),'copied_files':len(names),'model_outputs':0}))
