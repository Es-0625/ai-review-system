"""Read-only verification of all pre-existing files in the preserved manifest."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,re,sys
root=Path(__file__).resolve().parents[1]; ws=root.parents[1]
label=sys.argv[1] if len(sys.argv)==2 else ''
if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',label): raise SystemExit('Unique label required')
out=root/'records'/('preservation-'+label+'.json')
if out.exists(): raise SystemExit('Refuse overwrite')
raw=(root/'records/source-manifest.json').read_bytes();manifest=json.loads(raw)
def verify(row):
    p=ws/row['path']
    try:
        with p.open('rb') as f:
            sha=hashlib.file_digest(f,'sha256').hexdigest()
        size=p.stat().st_size
        return None if size==row['bytes'] and sha==row['sha256'] else {'path':row['path'],'status':'changed','actual_sha256':sha,'actual_bytes':size}
    except Exception as e: return {'path':row['path'],'status':'unavailable','reason':str(e)}
with ThreadPoolExecutor(max_workers=8) as pool: issues=[r for r in pool.map(verify,manifest['files']) if r]
result={'date':'2026-11-30','timezone':'Asia/Seoul','status':'passed' if not issues else 'failed','protected_files':len(manifest['files']),'unchanged':len(manifest['files'])-len(issues),'manifest_sha256':hashlib.sha256(raw).hexdigest(),'issues':issues}
with out.open('x',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k!='issues'}))
raise SystemExit(bool(issues))
