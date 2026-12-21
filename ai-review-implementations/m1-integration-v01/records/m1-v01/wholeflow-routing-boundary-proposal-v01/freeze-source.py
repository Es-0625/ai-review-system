"""Freeze current local runtime sources for each check; never changes previous proof records."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent
original=json.loads((H.parent/'wholeflow-independent-source-v01/manifest.json').read_text('utf-8'))['files']
files=list(original)
for r in original:
 b=Path(r['record_ref']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes'],r['record_ref']
for folder in ['routing','conversation','observation','controller','entrypoint']:
 for p in sorted((H/folder).iterdir()):
  if p.is_file() and p.suffix in ['.mjs','.json','.txt']:
   b=p.read_bytes();files.append({'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
assert files
text=json.dumps({'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','files':files},ensure_ascii=False,indent=2)+'\n'
(H/'source-manifest.json').write_text(text,encoding='utf-8',newline='\n')
b=(H/'source-manifest.json').read_bytes();(H/'source-descriptor.json').write_text(json.dumps({'record_ref':str(H/'source-manifest.json'),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)},indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'runtime_files':len(files),'actual_model_calls':0}))
