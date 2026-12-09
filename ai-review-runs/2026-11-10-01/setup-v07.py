"""One-time new workspace preparation. Never modify any prior run."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-03-01';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'prior-run-ledger.json').exists(),'Preparation already performed'
files=[p for d in ROOT.parent.iterdir() if d.is_dir() and d!=ROOT for p in d.rglob('*') if p.is_file()]
save(ROOT/'prior-run-ledger.json',{'files':[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]})
shutil.copyfile(MAIN,ROOT/'main-document-before.txt')
names=['protocol-v06.json','build-run.py','inherited-rules-v05.txt','quality-checks.mjs','quality-checks.test.mjs','format-checks.mjs','format-checks.test.mjs','protocol-checks.mjs','protocol-checks.test.mjs','comparison-text.mjs','comparison-text.test.mjs','stage-validator.mjs','stage-quality.test.mjs','prepare-integration.py','run-development-checks.py','record-agent.py']
for name in names:
 text=(OLD/name).read_text(encoding='utf-8-sig')
 if name!='inherited-rules-v05.txt':
  text=text.replace('protocol-v06','protocol-v07').replace('v06_builder','v07_builder').replace('rules06','rules07').replace('개정 0.6','개정 0.7').replace("'0.6'","'0.7'").replace('"0.6"','"0.7"').replace("'0.3'","'0.4'").replace('"0.3"','"0.4"').replace('schema_version=0.3, prompt_revision=0.6','schema_version=0.4, prompt_revision=0.7')
 (ROOT/name.replace('protocol-v06','protocol-v07')).write_text(text,encoding='utf-8')
print(json.dumps({'prior_files':len(files),'copied_baseline_files':len(names),'model_outputs':0}))
