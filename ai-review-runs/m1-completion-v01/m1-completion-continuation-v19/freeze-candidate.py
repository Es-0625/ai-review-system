"""Freeze a local package version; each failed check keeps its own source snapshot."""
from pathlib import Path
import hashlib,json,os
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';I=R/'wholeflow-f01-stage-contract-v01'
old=R/'general-m07-candidate-proposal-v02/candidate'
sources=[p for p in I.rglob('*') if p.is_file() and p.suffix in ['.mjs','.json','.txt'] and 'tests' not in p.relative_to(I).parts and p.name!='source-lock.json']
sources += list((old/'vendor/f01').glob('*.mjs'))+[old/'vendor/basis/f01-rules-v07.json',old/'schema/contract.json',old/'src/contracts.mjs']
files=[]
for p in sorted(set(sources)):
 raw=p.read_bytes();files.append({'path':Path(os.path.relpath(p,I)).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
value={'schema_version':'F01-STAGE-SOURCE-LOCK-0.1','contract_version':'F01-CONTRACT-0.4','files':files,'live_execution_authority':False}
lock=I/'source-lock.json'
if lock.exists():
 old_bytes=lock.read_bytes();sha=hashlib.sha256(old_bytes).hexdigest();saved=H/('source-lock-before-'+sha[:12]+'.json')
 if not saved.exists():saved.write_bytes(old_bytes)
lock.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'files':len(files),'local_lock_written':True,'actual_model_calls':0}))
