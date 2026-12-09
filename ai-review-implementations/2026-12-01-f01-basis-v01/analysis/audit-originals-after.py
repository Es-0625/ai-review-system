from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
prior=json.loads((ROOT/'records/original-preservation.json').read_bytes())
rows=[]
for ref in prior['sources']:
 source=Path(ref['source_root']);manifest=source/'records/final-artifact-manifest.json'
 raw=manifest.read_bytes();assert hashlib.sha256(raw).hexdigest()==ref['sha256']
 files=json.loads(raw)['files']
 def check(x):
  p=source/x['path']
  if not p.is_file():return x['path']
  b=p.read_bytes()
  return None if len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'] else x['path']
 with ThreadPoolExecutor(max_workers=16) as pool:bad=[x for x in pool.map(check,files) if x]
 actual={p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p!=manifest}
 expected={x['path'] for x in files};extra=sorted(actual-expected)
 row={'source_root':str(source),'manifest_sha256':ref['sha256'],'files':len(files),'mismatches':bad,'unlisted_files':extra};rows.append(row)
 print(json.dumps({'root':source.name,'files':len(files),'mismatches':len(bad),'unlisted':len(extra)}),flush=True)
result={'date':'2026-12-01','status':'passed' if all(not r['mismatches'] and not r['unlisted_files'] for r in rows) else 'failed','files':sum(r['files'] for r in rows),'sources':rows}
with (ROOT/'records/original-preservation-after.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':result['status'],'files':result['files']}),flush=True)
if result['status']!='passed':raise SystemExit(1)

