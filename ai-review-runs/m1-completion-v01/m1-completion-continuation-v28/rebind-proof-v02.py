from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01'
def read(p):return json.loads(p.read_text('utf-8'))
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
p=read(B/'local-proof/proof.json');files={d['record_ref']:d for d in read(B/'source-manifest.json')['files']};changes=[]
for kind in ['checks','additional_checks']:
 for c in p.get(kind,[]):
  original=c['covered_sources'];keep=[d for d in original if files.get(d['record_ref'])==d];assert keep
  if len(keep)!=len(original):
   changes.append({'kind':kind,'role':c['role'],'plan':c['plan'],'retained':len(keep),'excluded_outside_current_closure':[d for d in original if d not in keep]})
   c['covered_sources']=keep
p['coverage_rebinding']={'scope':'only exact unchanged source descriptors present in the new manifest','prior_proof':desc(B/'local-proof/proof.json'),'changes':changes,'test_sources_changed':False,'tests_reexecuted':False}
put(B/'local-proof/proof-v02.json',p);put(B/'local-proof/proof-ref-v02.json',desc(B/'local-proof/proof-v02.json'));put(H/'proof-rebinding-v02.json',p['coverage_rebinding'])
source=(H/'prepare-run.mjs').read_text('utf-8').replace('proof-ref.json','proof-ref-v02.json')
with (H/'prepare-run-v02.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print(json.dumps({'new_proof':'proof-v02.json','adjusted_checks':len(changes),'excluded_source_bindings':sum(len(x['excluded_outside_current_closure']) for x in changes),'source_manifest_changed':False}))
