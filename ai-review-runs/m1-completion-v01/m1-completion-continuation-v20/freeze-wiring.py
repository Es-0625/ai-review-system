from pathlib import Path
import json,hashlib,re
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-n05-stage-wiring-v01'
pending=[p for p in I.rglob('*') if p.is_file() and 'tests' not in p.relative_to(I).parts and p.name!='source-lock.json'];seen=set()
while pending:
 p=pending.pop().resolve()
 if p in seen:continue
 assert p.is_file(),p
 p.relative_to(W);seen.add(p)
 if p.suffix=='.mjs':
  t=p.read_text(encoding='utf-8')
  refs=re.findall(r"from\s+['\"]([^'\"]+)['\"]",t)+re.findall(r"new URL\(['\"]([^'\"]+)['\"]\s*,",t)
  for r in refs:
   if r.startswith('.'):
    q=(p.parent/r).resolve()
    if q==I/'source-lock.json':continue
    pending.append(q)
files=[{'path':p.relative_to(W).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(seen)]
(I/'source-lock.json').write_text(json.dumps({'schema_version':'F01-N05-WIRING-SOURCES-0.1','files':files},indent=2)+'\n',encoding='utf-8')
print(json.dumps({'locked_files':len(files)}))
