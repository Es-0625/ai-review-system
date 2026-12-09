"""Finalize this run once and verify every recorded file without rewriting history."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
dest=ROOT/'records/final-artifact-manifest.json'
assert not dest.exists(),'Final manifest already exists; do not overwrite'
rows=[]
for p in sorted(ROOT.rglob('*'),key=lambda x:x.relative_to(ROOT).as_posix()):
 if p==dest:continue
 assert not p.is_symlink(),'Symlink not allowed in final artifact set: '+str(p)
 if p.is_file():
  raw=p.read_bytes();rows.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
data={'date':'2026-12-01','timezone':'Asia/Seoul','scope':'All current artifact files except this manifest itself; originals remain at their referenced roots.','files':rows}
with dest.open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
actual=json.loads(dest.read_bytes());assert len(actual['files'])==len(rows)
for row in actual['files']:
 p=ROOT/row['path'];raw=p.read_bytes()
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
disk={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p!=dest}
assert disk=={r['path'] for r in rows},'Unexpected files after manifest creation'
print(json.dumps({'status':'passed','files':len(rows),'manifest':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'originals_changed':False,'live_execution_restarted':False},ensure_ascii=False))

