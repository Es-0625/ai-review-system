from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,sys,time
root=Path(__file__).resolve().parents[1]
baseline=json.loads((root/'records/preservation-baseline-reference.json').read_bytes())
label=sys.argv[1]
assert label and all(c.isalnum() or c=='-' for c in label)
rows=[];total=0;start=time.monotonic()
for source in baseline['sources']:
    folder=Path(source['source_root']);manifest=Path(source['manifest_ref']);raw=manifest.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==source['sha256']
    files=json.loads(raw)['files']
    def check(item):
        try:
            path=folder/item['path'];path.resolve().relative_to(folder.resolve())
            data=path.read_bytes()
            if len(data)!=item['bytes'] or hashlib.sha256(data).hexdigest()!=item['sha256']:return item['path']
        except Exception as exc:return {'path':item['path'],'error':str(exc)}
    with ThreadPoolExecutor(max_workers=16) as pool:bad=[x for x in pool.map(check,files) if x is not None]
    rows.append({**source,'files_checked':len(files),'mismatches':bad});total+=len(files)
    print(json.dumps({'source':folder.name,'files':len(files),'mismatches':len(bad)}),flush=True)
result={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed' if all(not x['mismatches'] for x in rows) else 'failed','files':total,'sources':rows,'elapsed_seconds':round(time.monotonic()-start,2)}
with (root/'records'/f'{label}.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':result['status'],'files':total}),flush=True)
if result['status']!='passed':raise SystemExit(1)

