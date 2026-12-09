from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];WS=ROOT.parents[1]
latest=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v04'
lastpin='ef2d4a568783122f86b193401165dd9ced1bc60a153c4aa27e55ac71c389cbb6'
assert hashlib.sha256((latest/'records/final-artifact-manifest.json').read_bytes()).hexdigest()==lastpin
sources=json.loads((latest/'records/originals-after-v04.json').read_bytes())['sources']
sources=[{'source_root':x['source_root'],'sha256':x['sha256']} for x in sources]+[{'source_root':str(latest),'sha256':lastpin}]
rows=[]
for source in sources:
 root=Path(source['source_root']);manifest=root/'records/final-artifact-manifest.json';raw=manifest.read_bytes();assert hashlib.sha256(raw).hexdigest()==source['sha256'];files=json.loads(raw)['files']
 def check(x):
  b=(root/x['path']).read_bytes();return None if len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] else x['path']
 with ThreadPoolExecutor(max_workers=16) as pool:bad=[x for x in pool.map(check,files) if x]
 rows.append({**source,'files':len(files),'mismatches':bad});print(json.dumps({'root':root.name,'files':len(files),'mismatches':len(bad)}),flush=True)
result={'status':'passed' if not any(x['mismatches'] for x in rows) else 'failed','files':sum(x['files'] for x in rows),'sources':rows}
with (ROOT/'records/original-preservation.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({'status':result['status'],'files':result['files']}),flush=True)
if result['status']!='passed':raise SystemExit(1)
