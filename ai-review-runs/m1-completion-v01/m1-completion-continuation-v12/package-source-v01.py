"""Bound old source manifest plus finite new entrypoint import closure. No execution."""
from pathlib import Path
import json,hashlib,re
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
S=R/'wholeflow-independent-source-v01';S.mkdir(exist_ok=False)
def ref(p):
 p=p.resolve();b=p.read_bytes();return {'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
old=R/'wholeflow-observation-source-v02/manifest.json';original=json.loads(old.read_text(encoding='utf-8'))
files={}
for v in original['files']:
 assert ref(Path(v['record_ref']))==v;files[v['record_ref']]=v
seeds=[R/'prepare-independent-wholeflow-v01.mjs',R/'execute-independent-wholeflow-v01.mjs',R/'wholeflow-independent-entrypoint-v01/environment.mjs',R/'wholeflow-independent-failure-v01/policy.json']
seen=set();todo=seeds[:];edges=[]
while todo:
 p=todo.pop().resolve()
 if p in seen:continue
 seen.add(p);assert len(seen)<512
 v=ref(p);files[str(p)]=v
 if p.suffix!='.mjs':continue
 s=p.read_text(encoding='utf-8')
 imports=re.findall(r'''(?:\bfrom\s*|\bimport\s*\(?\s*)['"](\.[^'"]+)['"]''',s)+re.findall(r'''(?:new\s+URL|readText|read|readBound)\(\s*['"](\.[^'"]+)['"]''',s)
 for spec in imports:
  q=(p.parent/spec).resolve()
  if q.is_dir():continue
  assert q.is_file(),q;edges.append({'from':str(p),'to':str(q)});todo.append(q)
new={'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','files':sorted(files.values(),key=lambda v:v['record_ref']),'original_manifest':ref(old),'new_roots':[ref(p) for p in seeds],'static_edges':edges,'scope':'Old249 retained plus finite static new driver/environment/failure closure and explicit failure policy; exact source binding is not statement coverage.','source_binding_is_not_statement_coverage':True,'actual_model_calls':0}
put(S/'manifest.json',new);put(S/'descriptor.json',ref(S/'manifest.json'));print(json.dumps({'source_files':len(files),'old':len(original['files']),'new':len(files)-len(original['files']),'static_scanned':len(seen)}))
