from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';P=R/'wholeflow-stage-preflight-v01'
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
pins=read(P/'base-pins.json');refs={}
for d in [*read(Path(pins['stage_manifest']['record_ref']))['files'],*pins.values()]:
 assert desc(Path(d['record_ref']))==d;refs[d['record_ref']]=d
names=['base-pins.json','preparation.mjs','authorization.mjs','probe.mjs','entrypoint/prepare.mjs','entrypoint/probe.mjs','tests/support.mjs','tests/runtime.test.mjs','tests/prepared.test.mjs']
put(P/'source-files.json',names)
for name in names:
 d=desc(P/name);refs[d['record_ref']]=d
put(P/'source-manifest.json',{'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','files':list(refs.values())});put(P/'source-descriptor.json',desc(P/'source-manifest.json'))
print(json.dumps({'sources':len(refs),'own_files':len(names),'actual_probe_calls':0}))
