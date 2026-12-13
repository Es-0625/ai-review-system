from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, hashlib, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; WS=ROOT.parents[1]
SOURCE=ROOT.parent/'n05-formal-v01'
HISTORICAL=ROOT.parent/'2026-12-03-n05-m07-comparison-controller-v01'
def ext(p):
 s=str(p.resolve()); return Path(s if s.startswith('\\\\?\\') else '\\\\?\\'+s)
def load(p): return json.loads(ext(p).read_text(encoding='utf-8-sig'))
def digest(b): return hashlib.sha256(b).hexdigest()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(v,f,ensure_ascii=False,indent=2); f.write('\n')
assert (HERE/'copied-before.json').exists(), 'Completed copy required'
assert not (HERE/'copy-result.json').exists(), 'Do not overwrite completed preparation'
copied=load(HERE/'copied-before.json')['files']
protected={r['path']:r for r in load(SOURCE/'records/formal-v01/protected-before.json')['files']}
for row in copied:
 rel=(SOURCE/row['path']).relative_to(WS).as_posix(); protected[rel]={**row,'path':rel}
for row in load(SOURCE/'records/formal-v01/new-run-preservation-manifest.json')['files']:
 rel=(SOURCE/row['path']).relative_to(WS).as_posix(); protected[rel]={**row,'path':rel}
for name in ['new-run-preservation-manifest.json','publication-receipt.json']:
 p=SOURCE/'records/formal-v01'/name; b=p.read_bytes(); rel=p.relative_to(WS).as_posix(); protected[rel]={'path':rel,'bytes':len(b),'sha256':digest(b)}
archive=ROOT/'historical/comparison-v01'; archive.mkdir(parents=True,exist_ok=True)
plan=load(SOURCE/'comparison-plan/plan.json')
pins={}
for v in plan['variants']:
 for row in v['code_files']+v['plan_files']: pins[row['path']]=row
for row in plan['sources']:
 for key in ['input','output','original_meaning']: pins[row[key]['path']]=row[key]
for name in ['plan.json','bundle-manifest.json']:
 p=SOURCE/'comparison-plan'/name; b=p.read_bytes(); rel='comparison-plan/'+name; pins[rel]={'path':rel,'bytes':len(b),'sha256':digest(b)}
origins=[]; archived=[]
for rel,pin in sorted(pins.items()):
 matches=[]
 for base in [HISTORICAL,SOURCE]:
  p=base/rel
  if p.is_file():
   value=p.read_bytes()
   if len(value)==pin['bytes'] and digest(value)==pin['sha256']: matches.append((p,value))
 assert matches, 'No preserved source matches historical pin: '+rel
 source,b=matches[0]
 target=archive/rel; target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists(): assert target.read_bytes()==b, 'Partial archive differs: '+rel
 else:
  with target.open('xb') as f: f.write(b)
 archived.append({'path':rel,'bytes':len(b),'sha256':digest(b)})
 origin=source.relative_to(WS).as_posix(); origins.append({'path':rel,'source':origin,'bytes':len(b),'sha256':digest(b)})
 protected[origin]={'path':origin,'bytes':len(b),'sha256':digest(b)}
manifest={'schema_version':'N05-HISTORICAL-COMPARISON-ARCHIVE-0.1','purpose':'Preserved meaning 0.1/0.2 compatibility; not current meaning acceptance or user approval','files':archived}
put(archive/'archive-manifest.json',manifest)
raw=(archive/'archive-manifest.json').read_bytes()
put(ROOT/'candidate/evaluation/comparison-bundle-lock.json',{'schema_version':'N05-HISTORICAL-COMPARISON-BINDING-0.1','relative_bundle':'historical/comparison-v01','manifest':{'path':'archive-manifest.json','bytes':len(raw),'sha256':digest(raw)}})
put(HERE/'historical-archive-provenance.json',{'package_pins':sum(len(v['code_files'])+len(v['plan_files']) for v in plan['variants']),'source_records':len(plan['sources'])*3,'plan_files':2,'archive_files':len(archived),'expectations_changed':False,'sources':origins,'archive_manifest_sha256':digest(raw)})
backup=HERE/'before-metadata'; backup.mkdir(); pins=load(ROOT/'candidate/acceptance-v01/dependency-pins.json'); put(HERE/'dependency-pins-before.json',pins); rebindings=[]
for name in ['copy-completion.json','preparation-dependencies.json']:
 p=ROOT/'records'/name; b=p.read_bytes(); (backup/name).write_bytes(b); data=json.loads(b)
 if name=='copy-completion.json': data['target']=str(ROOT); field='target'
 else: data['historical_preparation']['record_ref']=str(ROOT/'records/preparation.json'); field='historical_preparation.record_ref'
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 pins['rebinding']['records/'+name]['current_sha256']=digest(p.read_bytes()); rebindings.append({'path':'records/'+name,'field':field,'previous_sha256':digest(b),'current_sha256':digest(p.read_bytes())})
(ROOT/'candidate/acceptance-v01/dependency-pins.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf-8',newline='\n')
put(HERE/'rebinding.json',{'files':rebindings,'original_seed_before_refs_retained':True})
put(HERE/'protected-before.json',{'scope':'Selected previous source, historical originals and sealed failure/execution records; not all workspace','files':list(protected.values())})
result={'status':'prepared','copied_files':len(copied),'copied_bytes':sum(r['bytes'] for r in copied),'historical_files':len(archived),'protected_files':len(protected),'actual_model_calls':0}
put(HERE/'copy-result.json',result); print(json.dumps(result))
