from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
rows=[]
def patch(rel,old,new):
 p=ROOT/rel;b=p.read_bytes();s=b.decode('utf-8');assert s.count(old)==1,rel
 backup=HERE/'before-product'/rel;backup.parent.mkdir(parents=True,exist_ok=True)
 with backup.open('xb') as f:f.write(b)
 p.write_bytes(s.replace(old,new).encode('utf-8'))
 rows.append({'path':rel,'before_sha256':hashlib.sha256(b).hexdigest(),'after_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
patch('candidate/controller-latency-v01/monitor.mjs','export function monitorFor({options,plan,binding,store}){','export function monitorFor({options,plan,binding,store}){\n throwIfCancelled(options.signal);')
patch('candidate/controller-latency-v01/conditions.mjs',"  const start_ms=performance.now();","  throwIfCancelled(options.signal);\n  const start_ms=performance.now();")
for rel in [x['path'] for x in rows]:
 p=ROOT/rel;p.write_bytes(("import {throwIfCancelled} from './cancellation.mjs';\n"+p.read_text(encoding='utf-8')).encode('utf-8'))
for row in rows:row['after_sha256']=hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()
with (HERE/'product-changes.json').open('x',encoding='utf-8') as f:json.dump({'status':'applied','changed_files':rows,'added_module':'candidate/controller-latency-v01/cancellation.mjs','policy_changes':0,'timeout_changes':0},f,indent=2)
print(json.dumps({'changed_product_files':len(rows),'new_shared_guard':1,'semantic_policy_changed':False}))
