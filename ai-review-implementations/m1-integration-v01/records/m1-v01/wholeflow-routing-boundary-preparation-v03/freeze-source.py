"""Freeze exact inherited287 plus this package's explicit source list; exclusive outputs."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent
def ref(p):
 b=Path(p).read_bytes();return {'record_ref':str(Path(p).resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
prior=H.parent/'wholeflow-routing-boundary-proposal-v01/source-manifest.json'
files=json.loads(prior.read_text('utf-8'))['files'];assert len(files)==287
for f in files:assert ref(f['record_ref'])==f,f['record_ref']
names=json.loads((H/'source-files.json').read_text('utf-8'))
assert len(names)==len(set(names))
for name in names:
 p=H/name;assert p.resolve().is_relative_to(H);files.append(ref(p))
assert len({f['record_ref'] for f in files})==len(files)
for name,value in [('source-manifest.json',{'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','files':files})]:
 with (H/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
with (H/'source-descriptor.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(ref(H/'source-manifest.json'),f,indent=2);f.write('\n')
print(json.dumps({'source_files':len(files),'inherited_sources':287,'new_sources':len(names),'actual_model_calls':0}))
