"""Verify every protected original by the recorded digest; no source mutations."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
label=sys.argv[1] if len(sys.argv)>1 else ''
if not label or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in label):raise SystemExit('Unique audit label required')
manifest=ROOT/'records/originals-before.json'
raw=manifest.read_bytes();base=json.loads(raw);workspace=Path(base['root'])
def check(row):
    file=workspace/row['path']
    try:
        if not file.is_file():return {'path':row['path'],'issue':'missing_or_nonfile'}
        h=hashlib.sha256()
        with file.open('rb') as f:
            while block:=f.read(1024*1024):h.update(block)
        if file.stat().st_size!=row['bytes'] or h.hexdigest()!=row['sha256']:return {'path':row['path'],'issue':'changed'}
    except Exception as e:return {'path':row['path'],'issue':type(e).__name__+': '+str(e)}
with ThreadPoolExecutor(max_workers=8) as pool:issues=[x for x in pool.map(check,base['files']) if x]
result={'date':'2026-12-01','timezone':'Asia/Seoul','baseline_ref':str(manifest),'baseline_sha256':hashlib.sha256(raw).hexdigest(),'checked_files':len(base['files']),'unchanged_files':len(base['files'])-len(issues),'passed':not issues,'issues':issues}
out=ROOT/'records'/('preservation-'+label+'.json')
with out.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(bool(issues))

